#!/usr/bin/env python3
"""Animated maps in a dark Cold-War style for the Mauer video.

Usage:
    python3 tools/map_cold.py M1_01 M1_02 M1_03        render maps/<id>.mp4
    python3 tools/map_cold.py --still M1_03 6.8 out.png  one frame for checking

Geodata (geo/):
    ne_subset.geojson          Natural Earth 10m (public domain): German states,
                               countries, lakes, rivers, clipped to Central Europe
    berlin_west_ost.geojson    West/East Berlin, built from the 12 Bezirke
                               (Amt fuer Statistik Berlin-Brandenburg, CC BY) split
                               along the 1989 wall line (Geoportal Berlin, GeoNutzV)

Zones 1945: Soviet = MV, BB, ST, SN, TH; British = SH, HH, NI, NW; American = BY, HE,
Bremen, northern Baden-Wuerttemberg; French = RP, Saarland, southern BW. The US/French
line in BW follows the old Kreis borders (Karlsruhe/Pforzheim/Leonberg/Boeblingen/
Nuertingen/Goeppingen/Ulm US; Rastatt/Calw/Tuebingen/Reutlingen/Muensingen/Ehingen F).
1949: Saarland stays French (protectorate until 1957).
"""
import json
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from shapely.geometry import LineString, Polygon, shape
from shapely.ops import unary_union

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEO = os.path.join(ROOT, "geo")
W, H, SS, FPS = 1920, 1080, 2, 30
R, LON0, LAT0 = 6371.0, 10.5, 51.0

F_BOLD = "/usr/share/fonts/opentype/linux-libertine/LinLibertine_RB.otf"
F_REG = "/usr/share/fonts/opentype/linux-libertine/LinLibertine_RZ.otf"
F_ITAL = "/usr/share/fonts/opentype/ebgaramond/EBGaramond12-Italic.otf"

SEA = (13, 24, 30)
GRAT = (22, 37, 45)
LAND = (35, 41, 44)
LAND_EDGE = (55, 62, 66)
DE_NEUTRAL = (58, 64, 67)
SOV = (138, 46, 42)
BRIT = (93, 112, 72)
US = (59, 95, 128)
FR = (143, 112, 64)
BRD = US
DDR = SOV
CITY = (196, 188, 170)
WB_HI = (86, 132, 176)
EB_HI = (160, 62, 55)
INK = (236, 229, 211)


# ---------------------------------------------------------------- projection
def proj(lon, lat):
    lon, lat = np.radians(np.asarray(lon, float)), np.radians(np.asarray(lat, float))
    l0, p0 = math.radians(LON0), math.radians(LAT0)
    k = np.sqrt(2 / (1 + math.sin(p0) * np.sin(lat) + math.cos(p0) * np.cos(lat) * np.cos(lon - l0)))
    x = R * k * np.cos(lat) * np.sin(lon - l0)
    y = R * k * (math.cos(p0) * np.sin(lat) - math.sin(p0) * np.cos(lat) * np.cos(lon - l0))
    return x, y


def P(lon, lat):
    x, y = proj(lon, lat)
    return float(x), float(y)


def rings(geom):
    """shapely (multi)polygon -> list of (exterior xy array, [hole xy arrays]) in km."""
    out = []
    for p in getattr(geom, "geoms", [geom]):
        if p.is_empty or p.geom_type != "Polygon":
            continue
        ex = np.array(p.exterior.coords)
        ex = np.stack(proj(ex[:, 0], ex[:, 1]), 1)
        hs = []
        for h in p.interiors:
            a = np.array(h.coords)
            hs.append(np.stack(proj(a[:, 0], a[:, 1]), 1))
        out.append((ex, hs))
    return out


def lines(geom):
    out = []
    for g in getattr(geom, "geoms", [geom]):
        if g.is_empty:
            continue
        if g.geom_type in ("Polygon", "MultiPolygon"):
            for p in getattr(g, "geoms", [g]):
                for r in [p.exterior, *p.interiors]:
                    a = np.array(r.coords)
                    out.append(np.stack(proj(a[:, 0], a[:, 1]), 1))
        elif g.geom_type == "LineString":
            a = np.array(g.coords)
            out.append(np.stack(proj(a[:, 0], a[:, 1]), 1))
        elif g.geom_type in ("MultiLineString", "GeometryCollection"):
            out += lines(g)
    return out


# ---------------------------------------------------------------- geodata
def load():
    fs = json.load(open(os.path.join(GEO, "ne_subset.geojson")))["features"]
    st = {f["properties"]["name"]: shape(f["geometry"]) for f in fs if f["properties"]["layer"] == "state"}
    cn = {}
    merge = {"CZE": "CS", "SVK": "CS", "SVN": "YU", "HRV": "YU", "BIH": "YU", "SRB": "YU",
             "MNE": "YU", "KOS": "YU", "MKD": "YU", "LTU": "SU", "LVA": "SU", "BLR": "SU",
             "UKR": "SU", "RUS": "SU", "EST": "SU", "MDA": "SU"}
    for f in fs:
        if f["properties"]["layer"] == "country" and f["properties"]["iso"] != "DEU":
            k = merge.get(f["properties"]["iso"], f["properties"]["iso"])
            cn.setdefault(k, []).append(shape(f["geometry"]))
    cn = {k: unary_union(v) for k, v in cn.items()}
    lakes = unary_union([shape(f["geometry"]) for f in fs if f["properties"]["layer"] == "lake"])
    keep = {"Rhein", "Rhine", "Elbe", "Oder", "Donau", "Danube", "Main", "Weser", "Mosel", "Ems", "Vltava"}
    rivers = [shape(f["geometry"]) for f in fs
              if f["properties"]["layer"] == "river" and f["properties"]["name"] in keep]

    # US / French line through Baden-Wuerttemberg (lon, lat), extended past the state.
    cut = [(7.6, 48.955), (8.22, 48.955), (8.33, 48.88), (8.45, 48.845), (8.60, 48.865),
           (8.72, 48.835), (8.83, 48.765), (8.80, 48.66), (8.90, 48.575), (9.05, 48.58),
           (9.18, 48.585), (9.26, 48.565), (9.36, 48.57), (9.47, 48.58), (9.58, 48.565),
           (9.70, 48.53), (9.76, 48.45), (9.80, 48.38), (9.90, 48.36), (9.98, 48.32),
           (10.06, 48.28), (10.7, 48.28)]
    north = Polygon(cut + [(10.7, 50.2), (7.6, 50.2)])
    bw = st["Baden-Württemberg"]
    bw_n, bw_s = bw.intersection(north), bw.difference(north)

    U = unary_union
    z = {
        "sov": U([st[k] for k in ("Mecklenburg-Vorpommern", "Brandenburg", "Sachsen-Anhalt",
                                  "Sachsen", "Thüringen", "Berlin")]),
        "brit": U([st[k] for k in ("Schleswig-Holstein", "Hamburg", "Niedersachsen", "Nordrhein-Westfalen")]),
        "us": U([st["Bayern"], st["Hessen"], bw_n]),
        "bremen": st["Bremen"],
        "fr": U([st["Rheinland-Pfalz"], bw_s]),
        "saar": st["Saarland"],
    }
    west = U([z["brit"], z["us"], z["bremen"], z["fr"], z["saar"]])
    igb = z["sov"].boundary.intersection(west.buffer(0.01))
    bf = json.load(open(os.path.join(GEO, "berlin_west_ost.geojson")))["features"]
    wb = shape([f for f in bf if f["properties"]["name"] == "West-Berlin"][0]["geometry"])
    eb = shape([f for f in bf if f["properties"]["name"] == "Ost-Berlin"][0]["geometry"])
    sector = wb.buffer(0.0004).intersection(eb.buffer(0.0004)).boundary.intersection(
        wb.boundary.buffer(0.0006))
    germany = U(list(st.values()))

    G = {"countries": {k: rings(v) for k, v in cn.items()},
         "country_lines": [l for v in cn.values() for l in lines(v)],
         "lakes": rings(lakes), "rivers": [l for r in rivers for l in lines(r)],
         "zones": {k: rings(v) for k, v in z.items()},
         "zone_lines": {k: lines(v) for k, v in z.items()},
         "brd_lines": lines(U([z["brit"], z["us"], z["bremen"], z["fr"]])),
         "igb": lines(igb), "germany_lines": lines(germany),
         "wb": rings(wb), "eb": rings(eb), "wb_lines": lines(wb),
         "berlin_lines": lines(U([wb.buffer(0.0004), eb.buffer(0.0004)]).buffer(-0.0004)), "sector": lines(sector)}
    return G


def graticule():
    out = []
    for lon in range(-2, 27):
        lat = np.linspace(42, 60, 120)
        out.append(np.stack(proj(np.full_like(lat, lon), lat), 1))
    for lat in range(42, 61):
        lon = np.linspace(-4, 28, 200)
        out.append(np.stack(proj(lon, np.full_like(lon, lat)), 1))
    return out


# ---------------------------------------------------------------- drawing
class View:
    def __init__(self, cx, cy, s):
        self.cx, self.cy, self.s = cx, cy, s

    def px(self, xy, k=SS):
        return np.stack([((xy[:, 0] - self.cx) / self.s + W / 2) * k,
                         ((self.cy - xy[:, 1]) / self.s + H / 2) * k], 1)

    def pt(self, x, y, k=1):
        return ((x - self.cx) / self.s + W / 2) * k, ((self.cy - y) / self.s + H / 2) * k


def fill(img, v, rs, color):
    """Fill exteriors in drawing order (holes are covered by the layers drawn later)."""
    d = ImageDraw.Draw(img)
    col = tuple(int(c) for c in color)
    w, h = img.size
    for ex, _ in rs:
        q = v.px(ex)
        if q[:, 0].max() < 0 or q[:, 0].min() > w or q[:, 1].max() < 0 or q[:, 1].min() > h:
            continue
        d.polygon(q.ravel().tolist(), fill=col)


def stroke(draw, v, ls, color, width, alpha=255, k=SS):
    if alpha <= 0:
        return
    col = tuple(int(c) for c in color) + (int(alpha),)
    for l in ls:
        q = v.px(l, k)
        if q[:, 0].max() < 0 or q[:, 0].min() > W * k or q[:, 1].max() < 0 or q[:, 1].min() > H * k:
            continue
        draw.line(q.ravel().tolist(), fill=col, width=int(width), joint="curve")


def dashed(draw, v, ls, color, width, alpha, dash=14, gap=10):
    col = tuple(int(c) for c in color) + (int(alpha),)
    for l in ls:
        q = v.px(l)
        seg = np.hypot(*np.diff(q, axis=0).T)
        pos, on, acc, cur = 0.0, True, 0.0, [tuple(q[0])]
        for i in range(1, len(q)):
            a, b, L = q[i - 1], q[i], seg[i - 1]
            t0 = 0.0
            while L - t0 > 1e-6:
                lim = (dash if on else gap) * SS - acc
                step = min(lim, L - t0)
                t0 += step
                acc += step
                p = tuple(a + (b - a) * (t0 / L))
                if on:
                    cur.append(p)
                if acc >= (dash if on else gap) * SS - 1e-6:
                    if on and len(cur) > 1:
                        draw.line(cur, fill=col, width=int(width))
                    on, acc, cur = not on, 0.0, [p]
        if on and len(cur) > 1:
            draw.line(cur, fill=col, width=int(width))


def lerp(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def ramp(t, t0, dur=0.45):
    return max(0.0, min(1.0, (t - t0) / dur))


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def ease3(t):
    t = max(0.0, min(1.0, t))
    return 4 * t ** 3 if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2


_tcache = {}


def label(text, font, size, color=INK, tracking=0.12, glow=0.85):
    key = (text, font, size, color, tracking, glow)
    if key in _tcache:
        return _tcache[key]
    lines_ = text.split("\n")
    f = ImageFont.truetype(font, size)
    asc, desc = f.getmetrics()
    lh = int((asc + desc) * 1.02)
    ws = [sum(f.getlength(c) for c in ln) + tracking * size * (len(ln) - 1) for ln in lines_]
    pad = int(size * 0.7)
    im = Image.new("RGBA", (int(max(ws)) + 2 * pad, lh * len(lines_) + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, (ln, w) in enumerate(zip(lines_, ws)):
        x = pad + (max(ws) - w) / 2
        for c in ln:
            d.text((x, pad + i * lh), c, font=f, fill=color + (255,))
            x += f.getlength(c) + tracking * size
    if glow:
        a = im.split()[3].filter(ImageFilter.GaussianBlur(size * 0.22))
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        sh.putalpha(a.point(lambda q: int(min(255, q * glow * 1.6))))
        im = Image.alpha_composite(sh, im)
    im.info["pad"] = pad
    _tcache[key] = im
    return im


def put(img, lab, x, y, alpha, anchor="mm"):
    if alpha <= 0.01:
        return
    w, h = lab.size
    if anchor == "mm":
        x, y = x - w / 2, y - h / 2
    elif anchor == "lt":
        pad = 0
        x, y = x - pad, y - pad
    if alpha < 0.999:
        a = lab.split()[3].point(lambda q: int(q * alpha))
        lab = lab.copy()
        lab.putalpha(a)
    img.alpha_composite(lab, (int(round(x)), int(round(y))))


# ---------------------------------------------------------------- scene state
def germany_view(push):
    cx, cy = P(10.45, 51.2)
    return View(cx, cy, 0.97 * push)


def state(mid, t):
    """All animated parameters of map <mid> at time t (seconds)."""
    s = dict(cols={}, zone_line=1.0, brd_line=0.0, igb=0.0, berlin_fill=CITY, wb_fill=CITY,
             eb_fill=CITY, sector=0.0, wb_glow=0.0, labels=[], ring=None, credit=0.0)
    neutral = DE_NEUTRAL
    if mid == "M1_01":
        s["view"] = germany_view(1.0 - 0.025 * ease(t / 4.8))
        order = [("sov", SOV, 0.55), ("brit", BRIT, 0.95), ("us", US, 1.35), ("bremen", US, 1.35),
                 ("fr", FR, 1.75), ("saar", FR, 1.75)]
        for k, c, t0 in order:
            s["cols"][k] = lerp(neutral, c, ease(ramp(t, t0, 0.4)))
        s["zone_line"] = 0.35 + 0.65 * ease(ramp(t, 0.55, 1.6))
        s["header"] = ("1945", "DIE VIER BESATZUNGSZONEN", ease(ramp(t, 0.0, 0.5)))
        s["labels"] = [
            ("SOWJETISCHE\nZONE", 12.25, 51.55, ease(ramp(t, 0.65))),
            ("BRITISCHE\nZONE", 9.05, 52.45, ease(ramp(t, 1.05))),
            ("AMERIKANISCHE\nZONE", 11.15, 49.05, ease(ramp(t, 1.45))),
            ("FRANZÖSISCHE\nZONE", 8.78, 48.12, ease(ramp(t, 1.85)), 22),
        ]
        s["city_label"] = ease(ramp(t, 2.2))
    elif mid == "M1_02":
        s["view"] = germany_view(0.975 - 0.03 * ease(t / 7.0))
        m = ease(ramp(t, 1.25, 1.1))
        s["cols"] = {"sov": lerp(SOV, DDR, m), "brit": lerp(BRIT, BRD, m), "us": US,
                     "bremen": US, "fr": lerp(FR, BRD, m), "saar": FR}
        s["zone_line"] = 1.0 - m
        s["brd_line"] = m
        s["igb"] = ease(ramp(t, 2.1, 0.8))
        y = ease(ramp(t, 0.1, 0.45))
        s["header"] = ("1945", "DIE VIER BESATZUNGSZONEN", 1 - y)
        s["header2"] = ("1949", "ZWEI DEUTSCHE STAATEN", y)
        out = 1 - ease(ramp(t, 1.0, 0.5))
        s["labels"] = [
            ("SOWJETISCHE\nZONE", 12.25, 51.55, out),
            ("BRITISCHE\nZONE", 9.05, 52.45, out),
            ("AMERIKANISCHE\nZONE", 11.15, 49.05, out),
            ("FRANZÖSISCHE\nZONE", 8.78, 48.12, out, 22),
            ("BUNDESREPUBLIK\nDEUTSCHLAND", 10.25, 49.1, ease(ramp(t, 2.75, 0.5)), 32),
            ("DDR", 12.35, 51.55, ease(ramp(t, 4.7, 0.5)), 46),
        ]
        s["saar_label"] = ease(ramp(t, 3.3, 0.5))
        s["city_label"] = 1.0
    elif mid == "M1_03":
        g0 = germany_view(0.945)
        bx, by = P(13.40, 52.505)
        z = ease3(ramp(t, 2.3, 2.5))
        s0, s1 = g0.s, 0.072
        sc = math.exp(math.log(s0) + (math.log(s1) - math.log(s0)) * z)
        # Berlin's screen position glides from where it is to the frame centre.
        sx0, sy0 = g0.pt(bx, by)
        sx, sy = sx0 + (W / 2 - sx0) * z, sy0 + (H / 2 - sy0) * z
        s["view"] = View(bx - (sx - W / 2) * sc, by + (sy - H / 2) * sc, sc)
        s["zoom"] = z
        s["cols"] = {"sov": DDR, "brit": BRD, "us": BRD, "bremen": BRD, "fr": BRD, "saar": FR}
        s["zone_line"], s["brd_line"], s["igb"] = 0.0, 1.0, 1.0
        far = 1 - ease(ramp(t, 2.3, 0.6))
        s["labels"] = [
            ("BUNDESREPUBLIK\nDEUTSCHLAND", 10.25, 49.1, far, 32),
            ("DDR", 12.35, 51.55, far, 46),
        ]
        s["saar_label"] = far
        s["city_label"] = 0.0
        s["ring"] = (t - 1.55) if 1.55 <= t <= 3.2 else None
        s["berlin_tag"] = ease(ramp(t, 1.6, 0.4)) * (1 - ease(ramp(t, 2.85, 0.4)))
        d = ease(ramp(t, 4.25, 0.5))
        s["ddr_side"] = d
        hi = ease(ramp(t, 6.3, 0.6))
        s["wb_fill"] = lerp(CITY, WB_HI, hi)
        s["eb_fill"] = lerp(CITY, EB_HI, hi)
        s["sector"] = ease(ramp(t, 4.6, 0.6))
        s["wb_glow"] = hi
        s["wb_label"] = ease(ramp(t, 6.45, 0.5))
        s["eb_label"] = ease(ramp(t, 6.85, 0.5))
        s["credit"] = ease(ramp(t, 4.6, 0.6))
    elif mid == "M2_01":
        # Picks up where M1_03 ends; the 1961 border closes around West Berlin.
        bx, by = P(13.40, 52.505)
        s["view"] = View(bx, by, 0.072 * (1 - 0.035 * ease(t / 3.0)))
        s["zoom"] = 1.0
        s["cols"] = {"sov": DDR, "brit": BRD, "us": BRD, "bremen": BRD, "fr": BRD, "saar": FR}
        s["zone_line"], s["brd_line"], s["igb"] = 0.0, 1.0, 1.0
        s["city_label"] = 0.0
        s["ddr_side"] = 1.0
        s["wb_fill"], s["eb_fill"] = WB_HI, EB_HI
        w = ease(ramp(t, 0.3, 2.0))
        s["wall"] = w
        s["sector"] = 1 - w
        s["wb_glow"] = 0.35
        s["wb_label"], s["eb_label"], s["credit"] = 1.0, 1.0, 1.0
        s["header2"] = ("1961", "DIE STADT WIRD GETEILT", ease(ramp(t, 0.05, 0.45)))
    elif mid == "M4_01":
        # The finished border, then a zoom onto the crossing in the Friedrichstrasse.
        z = ease3(ramp(t, 0.5, 2.2))
        ax, ay = P(13.40, 52.505)
        bx, by = P(13.3904, 52.5075)
        sc = math.exp(math.log(0.072) + (math.log(0.036) - math.log(0.072)) * z)
        s["view"] = View(ax + (bx - ax) * z, ay + (by - ay) * z, sc)
        s["zoom"] = 1.0
        s["cols"] = {"sov": DDR, "brit": BRD, "us": BRD, "bremen": BRD, "fr": BRD, "saar": FR}
        s["zone_line"], s["brd_line"], s["igb"] = 0.0, 1.0, 1.0
        s["city_label"] = 0.0
        s["ddr_side"] = 1 - ease(ramp(t, 0.5, 0.6))
        s["wb_fill"], s["eb_fill"] = WB_HI, EB_HI
        s["wall"], s["sector"], s["wb_glow"] = 1.0, 0.0, 0.35
        s["wb_label"] = s["eb_label"] = 1 - ease(ramp(t, 0.6, 0.5))
        s["credit"] = 1.0
        s["header2"] = ("1963", "DER BEKANNTESTE GRENZÜBERGANG", ease(ramp(t, 0.05, 0.45)))
        s["pin"] = ease(ramp(t, 2.3, 0.5))
        s["pin_ring"] = (t - 2.3) if t >= 2.3 else None
    elif mid == "M6_01":
        # Germany again; the camera drifts south-west from Berlin onto Poessneck in Thuringia.
        g0 = germany_view(0.97)
        z = ease3(ramp(t, 1.2, 2.8))
        ax, ay = g0.cx, g0.cy
        bx, by = P(11.595, 50.698)
        sc = math.exp(math.log(g0.s) + (math.log(g0.s * 0.42) - math.log(g0.s)) * z)
        s["view"] = View(ax + (bx - ax) * z, ay + (by - ay) * z, sc)
        s["zoom"] = 0.0
        s["cols"] = {"sov": DDR, "brit": BRD, "us": BRD, "bremen": BRD, "fr": BRD, "saar": BRD}
        s["zone_line"], s["brd_line"], s["igb"] = 0.0, 1.0, 1.0
        far = 1 - ease(ramp(t, 1.6, 0.6))
        s["labels"] = [
            ("BUNDESREPUBLIK\nDEUTSCHLAND", 10.25, 49.1, ease(ramp(t, 0.2, 0.5)) * far, 32),
            ("DDR", 12.35, 51.55, ease(ramp(t, 0.2, 0.5)) * far, 46),
        ]
        s["city_label"] = far
        s["header2"] = ("1979", "EINE KLEINSTADT IN THÜRINGEN", ease(ramp(t, 0.05, 0.45)))
        s["pin"] = ease(ramp(t, 3.7, 0.5))
        s["pin_ring"] = (t - 3.7) if t >= 3.7 else None
        s["pin_at"] = (11.595, 50.698, "PÖSSNECK", "Thüringen, DDR")
    elif mid == "M7_01":
        # From Poessneck down to the border: the balloon's night flight to Naila.
        g0 = germany_view(0.97)
        z = ease3(ramp(t, 0.2, 1.9))
        ax, ay = P(11.595, 50.698)
        bx, by = P(11.62, 50.40)
        s0, s1 = g0.s * 0.42, g0.s * 0.05
        sc = math.exp(math.log(s0) + (math.log(s1) - math.log(s0)) * z)
        s["view"] = View(ax + (bx - ax) * z, ay + (by - ay) * z, sc)
        s["zoom"] = 0.0
        s["cols"] = {"sov": DDR, "brit": BRD, "us": BRD, "bremen": BRD, "fr": BRD, "saar": BRD}
        s["zone_line"], s["brd_line"], s["igb"] = 0.0, 1.0, 1.0
        lab = ease(ramp(t, 1.6, 0.5))
        s["labels"] = [("DDR", 11.80, 50.49, lab, 46), ("BAYERN", 11.48, 50.27, lab, 46)]
        s["city_label"] = 0.0
        s["header2"] = ("16. SEPTEMBER 1979", "DER FLUG IN DIE FREIHEIT", ease(ramp(t, 0.05, 0.45)))
        s["flight"] = ease(ramp(t, 2.2, 3.6))
        s["pin"] = ease(ramp(t, 5.7, 0.5))
        s["pin_ring"] = (t - 5.7) if t >= 5.7 else None
        s["pin_at"] = (11.71, 50.29, "NAILA", "Bayern, BRD")
    return s


# ---------------------------------------------------------------- frame
class Renderer:
    def __init__(self):
        self.G = load()
        self.grat = graticule()
        yy, xx = np.mgrid[0:H, 0:W]
        r = np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2))
        self.vig = (1 - 0.42 * np.clip(r - 0.35, 0, None) ** 1.6)[..., None].astype(np.float32)
        self.rng = np.random.default_rng(7)

    def wall_part(self, v, f):
        """The West-Berlin boundary drawn up to fraction f, starting at the Brandenburger Tor."""
        if not hasattr(self, "_wall"):
            sx, sy = P(13.3777, 52.5163)
            self._wall = []
            for a in self.G["wb_lines"]:
                i = int(np.argmin(np.hypot(a[:, 0] - sx, a[:, 1] - sy)))
                if np.allclose(a[0], a[-1]):
                    a = np.concatenate([a[i:], a[1:i + 1]])
                c = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(a, axis=0).T))])
                self._wall.append((a, c / c[-1]))
        out = []
        for a, c in self._wall:
            n = int(np.searchsorted(c, f, side="right"))
            if n >= 2:
                out.append(a[:n])
        return out

    def frame(self, mid, t):
        G, s = self.G, state(mid, t)
        v = s["view"]
        img = Image.new("RGB", (W * SS, H * SS), SEA)
        dr = ImageDraw.Draw(img, "RGBA")
        stroke(dr, v, self.grat, GRAT, 2)
        for k, rs in G["countries"].items():
            fill(img, v, rs, LAND)
        stroke(dr, v, G["country_lines"], LAND_EDGE, 2, 255)
        for k in ("sov", "brit", "us", "bremen", "fr", "saar"):
            fill(img, v, G["zones"][k], s["cols"].get(k, DE_NEUTRAL))
        zoom = s.get("zoom", 0.0)
        # Natural Earth lakes are too coarse close up: they melt into the DDR while zooming.
        fill(img, v, G["lakes"], lerp(SEA, DDR, ease(zoom * 1.6)))
        # Berlin city shape (Bezirke-based)
        fill(img, v, G["wb"], s["wb_fill"])
        fill(img, v, G["eb"], s["eb_fill"])
        dr = ImageDraw.Draw(img, "RGBA")
        stroke(dr, v, G["rivers"], (24, 52, 64), 2 + 2 * zoom, 150)
        for k in ("sov", "brit", "us", "bremen", "fr", "saar"):
            stroke(dr, v, G["zone_lines"][k], INK, 3, 120 * s["zone_line"])
        stroke(dr, v, G["brd_lines"], INK, 3, 120 * s["brd_line"])
        stroke(dr, v, G["zone_lines"]["saar"], INK, 3, 110 * s["brd_line"])
        stroke(dr, v, G["zone_lines"]["sov"], INK, 3, 110 * s["brd_line"])
        stroke(dr, v, G["igb"], (245, 236, 214), 5, 235 * s["igb"])
        stroke(dr, v, G["berlin_lines"], (246, 240, 226), 3 + 3 * zoom, 230)
        if s["sector"] > 0:
            dashed(dr, v, G["sector"], (246, 240, 226), 4, 220 * s["sector"])
        img = img.resize((W, H), Image.LANCZOS).convert("RGBA")

        if s["wb_glow"] > 0:
            gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            gd = ImageDraw.Draw(gl)
            stroke(gd, v, G["wb_lines"], (150, 200, 255), 7, 255, k=1)
            gl = gl.filter(ImageFilter.GaussianBlur(9))
            a = gl.split()[3].point(lambda q: int(q * s["wb_glow"]))
            gl.putalpha(a)
            img.alpha_composite(gl)
            ln = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            stroke(ImageDraw.Draw(ln), v, G["wb_lines"], (214, 234, 255), 3, 255 * s["wb_glow"], k=1)
            img.alpha_composite(ln)

        if s.get("wall", 0) > 0:
            part = self.wall_part(v, s["wall"])
            gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            stroke(ImageDraw.Draw(gl), v, part, (255, 236, 200), 12, 255, k=1)
            gl = gl.filter(ImageFilter.GaussianBlur(7))
            img.alpha_composite(gl)
            ln = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ld = ImageDraw.Draw(ln)
            stroke(ld, v, part, (40, 38, 36), 9, 255, k=1)
            stroke(ld, v, part, (250, 244, 230), 4, 255, k=1)
            img.alpha_composite(ln)

        # sea and neighbour names (fade out while zooming)
        nz = 1 - ease(zoom * 3)
        for txt, lon, lat in (("NORDSEE", 7.3, 54.55), ("OSTSEE", 12.9, 54.85)):
            put(img, label(txt, F_ITAL, 26, (120, 150, 160), 0.25, 0.4), *v.pt(*P(lon, lat)), 0.9 * nz)
        for txt, lon, lat in (("POLEN", 17.2, 52.4), ("TSCHECHOSLOWAKEI", 15.4, 49.75),
                              ("ÖSTERREICH", 14.2, 47.55), ("SCHWEIZ", 8.2, 47.0),
                              ("FRANKREICH", 4.9, 48.35), ("BELGIEN", 4.75, 50.55),
                              ("NIEDERLANDE", 5.25, 52.6), ("DÄNEMARK", 9.35, 55.95)):
            put(img, label(txt, F_REG, 19, (128, 134, 134), 0.22, 0.5), *v.pt(*P(lon, lat)), 0.95 * nz)

        for item in s["labels"]:
            txt, lon, lat, a = item[:4]
            size = item[4] if len(item) > 4 else 28
            put(img, label(txt, F_BOLD, size, INK, 0.12), *v.pt(*P(lon, lat)), a)
        if s.get("saar_label", 0) > 0:
            put(img, label("Saarland\n(französisch)", F_ITAL, 19, INK, 0.0), *v.pt(*P(6.05, 49.05)),
                s["saar_label"])
        if s.get("city_label", 0) > 0:
            x, y = v.pt(*P(13.40, 52.51))
            put(img, label("Berlin", F_ITAL, 24, INK, 0.0), x + 62, y - 4, s["city_label"])
        if s.get("ring") is not None:
            x, y = v.pt(*P(13.40, 52.51))
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            od = ImageDraw.Draw(ov)
            for k in range(2):
                tt = s["ring"] - 0.35 * k
                if 0 <= tt <= 1.2:
                    rr = 28 + 70 * ease(tt / 1.2)
                    al = int(230 * (1 - tt / 1.2))
                    od.ellipse((x - rr, y - rr, x + rr, y + rr), outline=(246, 240, 226, al), width=3)
            img.alpha_composite(ov)
        if s.get("berlin_tag", 0) > 0:
            x, y = v.pt(*P(13.40, 52.51))
            put(img, label("BERLIN", F_BOLD, 34, INK, 0.16), x + 120, y - 46, s["berlin_tag"])
        if s.get("ddr_side", 0) > 0:
            for lon in (12.62, 14.18):
                put(img, label("DDR", F_BOLD, 54, (240, 214, 206), 0.2), *v.pt(*P(lon, 52.50)), s["ddr_side"])
        if s.get("wb_label", 0) > 0:
            put(img, label("WEST-BERLIN", F_BOLD, 40, (255, 255, 255), 0.14), *v.pt(*P(13.255, 52.475)),
                s["wb_label"])
        if s.get("eb_label", 0) > 0:
            put(img, label("OST-BERLIN", F_BOLD, 26, (250, 232, 226), 0.14), *v.pt(*P(13.655, 52.448)),
                s["eb_label"])
        if s.get("flight", 0) > 0:
            u = np.linspace(0, 1, 120)
            a0, a1 = np.array(P(11.60, 50.52)), np.array(P(11.71, 50.29))
            nrm = np.array([-(a1 - a0)[1], (a1 - a0)[0]])
            path = a0[None] + (a1 - a0)[None] * u[:, None] + nrm[None] * (0.12 * np.sin(np.pi * u))[:, None]
            n = max(2, int(len(path) * s["flight"]))
            dr2 = ImageDraw.Draw(img, "RGBA")
            q = v.px(path[:n], 1)
            for i in range(0, len(q) - 1, 2):
                dr2.line((*q[i], *q[i + 1]), fill=(255, 236, 200, 240), width=5)
            x0, y0 = v.pt(*path[0])
            dr2.ellipse((x0 - 9, y0 - 9, x0 + 9, y0 + 9), fill=(250, 246, 236, 255), outline=(30, 28, 26, 255), width=3)
            hx, hy = q[-1]
            r = 16
            if s.get("pin", 0) > 0.5:
                hx, hy = hx, hy - 40 * (s["pin"] - 0.5)
            dr2.line((hx - 6, hy - 14, hx - 3, hy - 2), fill=(30, 28, 26, 255), width=2)
            dr2.line((hx + 6, hy - 14, hx + 3, hy - 2), fill=(30, 28, 26, 255), width=2)
            dr2.ellipse((hx - r, hy - 2 * r - 12, hx + r, hy - 12), fill=(214, 120, 60, 255), outline=(30, 28, 26, 255), width=3)
            dr2.rectangle((hx - 5, hy - 2, hx + 5, hy + 6), fill=(90, 66, 44, 255), outline=(30, 28, 26, 255))
        if s.get("pin", 0) > 0:
            plon, plat, ptitle, psub = s.get("pin_at", (13.3904, 52.5075, "CHECKPOINT CHARLIE", "Friedrichstraße"))
            x, y = v.pt(*P(plon, plat))
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            od = ImageDraw.Draw(ov)
            tt = s.get("pin_ring")
            if tt is not None:
                for k2 in range(3):
                    u = ((tt - 0.45 * k2) % 1.35) / 1.35 if tt - 0.45 * k2 >= 0 else None
                    if u is not None:
                        rr = 14 + 60 * ease(u)
                        od.ellipse((x - rr, y - rr, x + rr, y + rr), outline=(255, 236, 200, int(220 * (1 - u))),
                                   width=3)
            a = int(255 * s["pin"])
            od.ellipse((x - 11, y - 11, x + 11, y + 11), fill=(255, 236, 200, a), outline=(30, 28, 26, a), width=3)
            img.alpha_composite(ov)
            put(img, label(ptitle, F_BOLD, 40, (255, 255, 255), 0.14), x + 56, y - 34, s["pin"], "lm")
            put(img, label(psub, F_ITAL, 26, INK, 0.0, 1.0), x + 62, y + 22, s["pin"], "lm")
        for key in ("header", "header2"):
            if key in s and s[key][2] > 0:
                yr, sub, a = s[key]
                put(img, label(yr, F_BOLD, 92, INK, 0.06), 84, 150, a, "lm")
                put(img, label(sub, F_REG, 24, (200, 194, 178), 0.22), 88, 226, a, "lm")
        if s["credit"] > 0:
            put(img, label("Geodaten: Natural Earth · Amt für Statistik Berlin-Brandenburg (CC BY) · "
                           "Geoportal Berlin (bearb.)", F_ITAL, 18, (175, 170, 160), 0.0, 0.7),
                W - 26, H - 22, 0.9 * s["credit"], "rb")

        a = np.asarray(img.convert("RGB"), np.float32) * self.vig
        a += self.rng.normal(0, 4.0, (H, W, 1)).astype(np.float32)
        return np.clip(a, 0, 255).astype(np.uint8)


def put_rb(img, lab, x, y, alpha):
    w, h = lab.size
    put(img, lab, x - w, y - h, alpha, "lt")


_put = put


def put(img, lab, x, y, alpha, anchor="mm"):  # noqa: F811  (adds right-bottom anchor)
    w, h = lab.size
    pad = lab.info.get("pad", 0)
    if anchor == "rb":
        return _put(img, lab, x - w + pad, y - h + pad, alpha, "lt")
    if anchor == "lm":
        return _put(img, lab, x - pad, y - h / 2, alpha, "lt")
    return _put(img, lab, x, y, alpha, anchor)


DUR = {"M1_01": 4.8, "M1_02": 7.0, "M1_03": 8.9, "M2_01": 3.0, "M4_01": 4.2, "M6_01": 8.0, "M7_01": 7.1}


def render(mid, rnd):
    os.makedirs(os.path.join(ROOT, "maps"), exist_ok=True)
    out = os.path.join(ROOT, "maps", f"{mid}.mp4")
    n = round(DUR[mid] * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset",
                          "medium", "-crf", "16", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(rnd.frame(mid, i / FPS).tobytes())
        if i % 30 == 0:
            print(f"{mid} {i}/{n}", flush=True)
    p.stdin.close()
    p.wait()
    print("wrote", out)


if __name__ == "__main__":
    args = sys.argv[1:]
    rnd = Renderer()
    if args and args[0] == "--still":
        Image.fromarray(rnd.frame(args[1], float(args[2]))).save(args[3])
    else:
        for mid in args or list(DUR):
            render(mid, rnd)
