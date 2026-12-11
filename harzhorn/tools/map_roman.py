#!/usr/bin/env python3
"""Animated maps for the Harzhorn video: old parchment over real relief, with the Roman frontier.

    python3 tools/map_roman.py M1_01 M1_02 M1_03          render maps/<id>.mp4
    python3 tools/map_roman.py --still M1_03 3.5 out.png  one frame for checking
    add --rebuild to redraw the cached base layers in build/

Data (geo/):
    dem_z9.npz, dem_z10.npz  elevation from Terrain Tiles (AWS open data, terrarium), tools/fetch_dem.py
    ne_subset.geojson        Natural Earth 10m (public domain): countries, German states, rivers, lakes
The camera works in Web Mercator pixels of zoom 9 ("world pixels"). The relief comes from the z9 layer,
and from the sharper z10 layer when the camera is close to the Harzhorn. Rivers, coast and all symbols
are vectors drawn per frame, so their width stays the same at every zoom.
"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from shapely.geometry import Point, box as sbox, shape
from shapely.ops import linemerge, substring, unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BUILD = os.path.join(ROOT, "build")
W, H, FPS, SS = 1920, 1080, 30, 2
FONT_DIR = "/usr/share/fonts/opentype"
F_CAPS = f"{FONT_DIR}/linux-libertine/LinLibertine_RZ.otf"
F_BOLD = f"{FONT_DIR}/linux-libertine/LinLibertine_RB.otf"
F_ITAL = f"{FONT_DIR}/ebgaramond/EBGaramond12-Italic.otf"
INK = (52, 36, 22)
RED = (150, 30, 24)
ROMAN = (165, 36, 28)
RIVER = (78, 112, 124)
RIVER_TXT = (56, 86, 98)
GOLD = (186, 136, 38)
SEA = (146, 163, 156)
PAPER = (240, 228, 196)
Image.MAX_IMAGE_PIXELS = None
WORLD = 256 * 2 ** 9


def world(lon, lat):
    """lon/lat -> world pixel (Web Mercator, zoom 9)"""
    r = math.radians(lat)
    return (lon + 180) / 360 * WORLD, (1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * WORLD


GEO = json.load(open(os.path.join(ROOT, "geo", "ne_subset.geojson"), encoding="utf-8"))
EXTENT = sbox(1.5, 45.0, 18.5, 57.0)


def feats(layer, names=None):
    return [shape(f["geometry"]) for f in GEO["features"] if f["properties"]["layer"] == layer
            and (names is None or f["properties"].get("name") in names)]


def polys(g):
    return [g] if g.geom_type == "Polygon" else [p for p in getattr(g, "geoms", []) if p.geom_type == "Polygon"]


def lines(g):
    if g.geom_type == "LineString":
        yield list(g.coords)
    elif g.geom_type == "Polygon":
        yield list(g.exterior.coords)
        for i in g.interiors:
            yield list(i.coords)
    elif hasattr(g, "geoms"):
        for x in g.geoms:
            yield from lines(x)


# ---------------------------------------------------------------- frontier geometry
def river_part(names, a, b):
    """piece of a river between the points nearest to a and b (lon, lat), in the direction a -> b"""
    m = unary_union(feats("river", names))
    if m.geom_type != "LineString":
        m = linemerge(m)
    parts = [m] if m.geom_type == "LineString" else list(m.geoms)
    line = min(parts, key=lambda l: l.distance(Point(a)) + l.distance(Point(b)))
    da, db = line.project(Point(a)), line.project(Point(b))
    pts = list(substring(line, min(da, db), max(da, db)).coords)
    return pts if da <= db else pts[::-1]


RHEINBROHL, EINING = (7.33, 50.50), (11.78, 48.85)
# Upper Germanic-Raetian Limes about AD 200 (forts and turning points), Main section between them
LIMES_N = [RHEINBROHL, (7.52, 50.40), (7.72, 50.335), (7.89, 50.22), (8.13, 50.17), (8.40, 50.22), (8.57, 50.27),
           (8.62, 50.34), (8.67, 50.43), (8.80, 50.49), (8.89, 50.46), (8.89, 50.39), (8.94, 50.29),
           (8.99, 50.21), (8.98, 50.08)]
LIMES_S = [(9.25, 49.70), (9.37, 49.58), (9.42, 49.43), (9.47, 49.31), (9.50, 49.20), (9.56, 49.08),
           (9.63, 48.87), (9.69, 48.80), (9.80, 48.80), (10.09, 48.84), (10.25, 48.93), (10.60, 49.04),
           (10.75, 49.11), (10.97, 49.07), (11.40, 48.95), EINING]
LOWER_RHINE_NL = [(5.34, 51.975), (5.12, 52.09), (4.88, 52.085), (4.49, 52.16), (4.40, 52.21)]
_FR = None


def frontier():
    """(rhine, nederrijn, limes, danube) as lon/lat lists, all running from north-west to south-east"""
    global _FR
    if _FR is None:
        rhine = river_part({"Rhine", "Rhein"}, (6.06, 51.86), RHEINBROHL)
        nederrijn = river_part({"Nederrijn"}, (5.34, 51.97), (6.03, 51.95))
        main = river_part({"Main"}, (8.98, 50.08), (9.25, 49.70))
        danube = river_part({"Donau"}, EINING, (17.2, 48.1))
        _FR = rhine, nederrijn, LIMES_N + main[1:-1] + LIMES_S, danube
    return _FR


def roman_ring():
    rhine, nederrijn, limes, danube = frontier()
    ring = LOWER_RHINE_NL[::-1] + nederrijn + rhine + limes[1:] + danube[1:]
    return ring + [(18.5, 48.0), (18.5, 44.0), (0.5, 44.0), (0.5, 52.6), (4.2, 52.6)]


# ---------------------------------------------------------------- relief layers
class Layer:
    """a raster layer: relief + parchment colours (+ optional Roman colouring) at one zoom level"""

    def __init__(self, name, roman):
        d = np.load(os.path.join(ROOT, "geo", f"dem_{name}.npz"))
        self.z, tx0, ty0 = int(d["z"]), int(d["x0"]), int(d["y0"])
        self.s = 2 ** (self.z - 9)                      # layer pixels per world pixel
        self.ox, self.oy = tx0 * 256, ty0 * 256           # layer origin in its own zoom
        h, w = d["dem"].shape
        self.w, self.h = w, h
        p = os.path.join(BUILD, f"relief_{name}.jpg")
        pr = os.path.join(BUILD, f"relief_{name}_roman.jpg")
        if "--rebuild" in sys.argv or not os.path.exists(p) or (roman and not os.path.exists(pr)):
            print(f"building relief {name} ...", flush=True)
            self.build(d["dem"].astype(np.float32), p, pr if roman else None)
        self.img = Image.open(p).convert("RGB")
        self.rom = Image.open(pr).convert("RGB") if roman else None

    def lp(self, lon, lat):
        x, y = world(lon, lat)
        return x * self.s - self.ox, y * self.s - self.oy

    def wbox(self):
        """layer extent in world pixels"""
        return (self.ox / self.s, self.oy / self.s, (self.ox + self.w) / self.s, (self.oy + self.h) / self.s)

    def raster(self, geoms, holes=True):
        m = Image.new("L", (self.w, self.h), 0)
        d = ImageDraw.Draw(m)
        for g in geoms:
            for p in polys(g):
                d.polygon([self.lp(*c) for c in p.exterior.coords], fill=255)
                if holes:
                    for i in p.interiors:
                        d.polygon([self.lp(*c) for c in i.coords], fill=0)
        return np.asarray(m, np.float32) / 255

    def build(self, dem, out, out_roman):
        from scipy.ndimage import gaussian_filter
        cell = 190.0 / self.s
        landf = self.raster(feats("country") + feats("state")) * (1 - self.raster(feats("lake")))
        landf = gaussian_filter(landf, 0.6 * self.s)
        z = gaussian_filter(np.maximum(dem, 0), 1.0 * self.s) * 3.0
        gy, gx = np.gradient(z, cell)
        slope = np.arctan(np.hypot(gx, gy))
        aspect = np.arctan2(-gx, gy)
        az, alt = math.radians(360 - 315 + 90), math.radians(42)
        hs = np.clip(math.sin(alt) * np.cos(slope) + math.cos(alt) * np.sin(slope) * np.cos(az - aspect), 0, 1)
        shade = 1 + (hs - math.sin(alt)) * 0.95
        stops = [(0, (229, 216, 178)), (150, (224, 208, 166)), (400, (211, 190, 147)), (800, (194, 170, 128)),
                 (1500, (176, 154, 118)), (2500, (190, 178, 160)), (4000, (232, 228, 220))]
        zz = np.clip(dem, 0, 4000)
        col = np.stack([np.interp(zz, [s[0] for s in stops], [s[1][k] for s in stops]) for k in range(3)], -1)
        col = col.astype(np.float32) * shade[..., None]
        near = gaussian_filter(landf, 9 * self.s)
        sea = np.array(SEA, np.float32)[None, None, :] * (1 + 0.10 * np.clip(near * 3, 0, 1))[..., None]
        img = col * landf[..., None] + sea * (1 - landf[..., None])
        Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(out, quality=94)
        if out_roman:
            rm = Image.new("L", (self.w, self.h), 0)
            ImageDraw.Draw(rm).polygon([self.lp(*c) for c in roman_ring()], fill=255)
            rmf = np.asarray(rm, np.float32) / 255
            band = np.clip((rmf - gaussian_filter(rmf, 16 * self.s)) * 2.4, 0, 1)
            a = (0.16 * gaussian_filter(rmf, 1.5) + 0.42 * band) * landf
            rom = img * (1 - a[..., None]) + np.array(ROMAN, np.float32) * a[..., None]
            Image.fromarray(np.clip(rom, 0, 255).astype(np.uint8)).save(out_roman, quality=94)

    def view(self, wb, roman_k):
        """render the world-pixel box wb at W x H"""
        b = tuple(v * self.s - o for v, o in zip(wb, (self.ox, self.oy, self.ox, self.oy)))
        im = self.img.resize((W, H), Image.LANCZOS, box=b)
        if roman_k > 0 and self.rom is not None:
            im = Image.blend(im, self.rom.resize((W, H), Image.LANCZOS, box=b), roman_k)
        return im


# ---------------------------------------------------------------- vector data (prepared once)
MAJOR = {"Rhine", "Rhein", "Rhin", "Nederrijn", "Lek", "Waal", "Elbe", "Donau", "Danube", "Weser", "Oder"}
MINOR = {"IJssel", "Ems", "Main", "Mosel", "Inn", "Vltava", "Maas", "Schelde", "Warta", "Saale"}


class Vec:
    def __init__(self):
        # close the slivers between neighbouring country/state polygons, keep only real coasts
        land = unary_union(feats("country") + feats("state")).buffer(0.02).buffer(-0.02).intersection(EXTENT)
        from shapely.geometry import Polygon
        land = unary_union([Polygon(p.exterior, [i for i in p.interiors if Polygon(i).area > 0.05])
                            for p in polys(land) if p.area > 0.002])
        self.coast = [ln for ln in lines(land.simplify(0.002))]
        self.lakes = [ln for g in feats("lake") if g.area > 0.01 for ln in lines(g.intersection(EXTENT))]
        self.rivers = [(ln, 2.8 if g_major else 1.9)
                       for g, g_major in [(g, True) for g in feats("river", MAJOR)] + [(g, False) for g in feats("river", MINOR)]
                       for ln in lines(g.intersection(EXTENT))]
        self.germany = [ln for ln in lines(unary_union(feats("state")).buffer(0.003).simplify(0.002))]
        self.states = {f["properties"]["name"]: shape(f["geometry"]) for f in GEO["features"]
                       if f["properties"]["layer"] == "state"}


# ---------------------------------------------------------------- drawing helpers
def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def ramp(t, t0, d=0.5):
    return ease((t - t0) / d) if d > 0 else float(t >= t0)


_lab = {}


def label(text, size, color=INK, font=F_CAPS, tracking=0.14, halo=PAPER):
    """RGBA text with a soft paper-coloured halo, at supersampled scale"""
    key = (text, size, color, font, tracking)
    if key not in _lab:
        f = ImageFont.truetype(font, int(size * SS))
        sp = size * SS * tracking
        tw = sum(f.getlength(c) for c in text) + sp * (len(text) - 1)
        pad = int(size * SS * 0.6)
        im = Image.new("RGBA", (int(tw) + 2 * pad, int(size * SS * 1.5) + 2 * pad), (0, 0, 0, 0))
        m = Image.new("L", im.size, 0)
        dm = ImageDraw.Draw(m)
        x = pad
        for c in text:
            dm.text((x, pad), c, font=f, fill=255)
            x += f.getlength(c) + sp
        glow = m.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(size * SS * 0.16))
        im.paste(Image.new("RGBA", im.size, halo + (255,)), (0, 0), glow.point(lambda v: int(v * 0.85)))
        im.paste(Image.new("RGBA", im.size, color + (255,)), (0, 0), m)
        _lab[key] = im.crop(im.getbbox())
    return _lab[key]


def put(lay, im, x, y, alpha, anchor="mm"):
    if alpha <= 0.01:
        return
    if alpha < 1:
        im = im.copy()
        im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    w, h = im.size
    ox = {"l": 0, "m": w / 2, "r": w}[anchor[0]]
    oy = {"t": 0, "m": h / 2, "b": h}[anchor[1]]
    lay.alpha_composite(im, (int(x - ox), int(y - oy)))


def path_upto(pts, frac):
    if frac >= 1:
        return pts
    seg = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
    L, acc, out = sum(seg) * frac, 0.0, [pts[0]]
    for (a, b), s in zip(zip(pts, pts[1:]), seg):
        if acc + s >= L:
            k = (L - acc) / s if s else 0
            out.append((a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k))
            return out
        out.append(b)
        acc += s
    return out


def smooth_path(pts, n=24):
    """Catmull-Rom spline through screen points"""
    if len(pts) < 3:
        return pts
    P = [pts[0]] + pts + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in range(2)))
    out.append(pts[-1])
    return out


def arrow(d, pts, prog, color, width):
    """tapered campaign arrow along screen points, drawn up to prog"""
    pts = path_upto(smooth_path(pts), prog)
    if len(pts) < 3:
        return
    left, right, n = [], [], len(pts)
    for i, p in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dy) or 1
        nx, ny = -dy / ln, dx / ln
        hw = width * (0.35 + 0.65 * i / max(1, n - 1)) / 2
        left.append((p[0] + nx * hw, p[1] + ny * hw))
        right.append((p[0] - nx * hw, p[1] - ny * hw))
    d.polygon(left + right[::-1], fill=color + (225,))
    ex, ey = pts[-1]
    bx, by = pts[max(0, n - 4)]
    ln = math.hypot(ex - bx, ey - by) or 1
    ux, uy = (ex - bx) / ln, (ey - by) / ln
    L = width * 1.9
    d.polygon([(ex + ux * L, ey + uy * L), (ex - uy * L * 0.85, ey + ux * L * 0.85),
               (ex + uy * L * 0.85, ey - ux * L * 0.85)], fill=color + (240,))


def swords(d, x, y, s, alpha, col=INK):
    """two crossed swords, the map sign for a battle"""
    a = int(255 * alpha)
    if a <= 2:
        return
    for sgn in (1, -1):
        ang = math.radians(45 * sgn)
        ux, uy = math.sin(ang), -math.cos(ang)
        tip = (x + ux * s, y + uy * s)
        pom = (x - ux * s * 0.85, y - uy * s * 0.85)
        gx, gy = x - ux * s * 0.45, y - uy * s * 0.45
        for wdt, c in ((s * 0.30, PAPER + (int(a * 0.8),)), (s * 0.15, col + (a,))):
            d.line([pom, tip], fill=c, width=int(wdt))
        d.line([(gx - uy * s * 0.28, gy + ux * s * 0.28), (gx + uy * s * 0.28, gy - ux * s * 0.28)],
               fill=col + (a,), width=int(s * 0.13))
        d.ellipse([pom[0] - s * 0.1, pom[1] - s * 0.1, pom[0] + s * 0.1, pom[1] + s * 0.1], fill=col + (a,))


def pulse(d, x, y, t, t0, r=13, col=RED):
    pr = (t - t0) / 1.1
    if 0 < pr < 1:
        rr = r * SS * (1 + 3.2 * pr)
        d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=col + (int(210 * (1 - pr)),), width=int(3 * SS))


def pin(d, x, y, t, t0, r=13, col=RED):
    """map pin that drops in at t0 and sends out one pulse ring"""
    k = ramp(t, t0, 0.35)
    if k <= 0:
        return
    a = int(255 * k)
    yy = y - (1 - k) * 40 * SS
    pulse(d, x, y, t, t0, r, col)
    rr = r * SS
    d.ellipse([x - rr - 3 * SS, yy - rr - 3 * SS, x + rr + 3 * SS, yy + rr + 3 * SS], fill=PAPER + (a,))
    d.ellipse([x - rr, yy - rr, x + rr, yy + rr], fill=col + (a,))
    d.ellipse([x - rr * 0.35, yy - rr * 0.35, x + rr * 0.35, yy + rr * 0.35], fill=PAPER + (a,))


def dot(d, x, y, alpha, r=6):
    a = int(255 * alpha)
    if a > 2:
        d.ellipse([x - r * SS, y - r * SS, x + r * SS, y + r * SS], fill=INK + (a,), outline=PAPER + (a,),
                  width=int(1.5 * SS))


# ---------------------------------------------------------------- camera
class Cam:
    def __init__(self, keys):
        self.keys = keys  # [(t, lon, lat, width in degrees)]

    def at(self, t):
        k = self.keys
        if t <= k[0][0] or len(k) == 1:
            a = b = k[0]; e = 0
        elif t >= k[-1][0]:
            a = b = k[-1]; e = 0
        else:
            i = max(j for j in range(len(k)) if k[j][0] <= t)
            a, b = k[i], k[i + 1]
            e = ease((t - a[0]) / (b[0] - a[0]))
        (ax, ay), (bx, by) = world(a[1], a[2]), world(b[1], b[2])
        wa, wb = a[3] / 360 * WORLD, b[3] / 360 * WORLD
        cw = math.exp(math.log(wa) + (math.log(wb) - math.log(wa)) * e)
        return ax + (bx - ax) * e, ay + (by - ay) * e, cw


# ---------------------------------------------------------------- scenes
HARZHORN = (10.08, 51.80)
KALKRIESE = (8.13, 52.41)


def scene(mid, V):
    """-> dict(dur, cam, roman(t), draw(t, lay, d, P))"""
    if mid == "M1_01":
        def draw(t, lay, d, P):
            ns = V.states["Niedersachsen"]
            for ln in V.germany:
                d.line([P(*c) for c in ln], fill=INK + (170,), width=int(2.4 * SS), joint="curve")
            for g in V.states.values():
                for ln in lines(g):
                    d.line([P(*c) for c in ln], fill=INK + (55,), width=int(1 * SS))
            k = ramp(t, 0.0, 0.5) * (1 - 0.6 * ramp(t, 1.8, 1.0))
            fill = Image.new("RGBA", lay.size, (0, 0, 0, 0))
            fd = ImageDraw.Draw(fill)
            for p in polys(ns):
                fd.polygon([P(*c) for c in p.exterior.coords], fill=GOLD + (int(64 * k),))
            lay.alpha_composite(fill)
            for p in polys(ns):
                d.line([P(*c) for c in p.exterior.coords], fill=GOLD + (int(235 * k),), width=int(3 * SS), joint="curve")
            x, y = P(9.2, 52.75)
            put(lay, label("NIEDERSACHSEN", 34), x, y, ramp(t, 0.1, 0.45) * (1 - ramp(t, 1.2, 0.5)))
            for name, lon, lat in [("Hannover", 9.73, 52.375), ("Göttingen", 9.93, 51.54), ("Braunschweig", 10.52, 52.27)]:
                x, y = P(lon, lat)
                al = ramp(t, 1.9, 0.5)
                dot(d, x, y, al)
                put(lay, label(name, 26, tracking=0.03), x + 14 * SS, y, al, "lm")
            x, y = P(10.62, 51.74)
            put(lay, label("HARZ", 30, (88, 64, 40), F_ITAL, 0.5), x, y, ramp(t, 2.1, 0.5))
            x, y = P(*HARZHORN)
            pin(d, x, y, t, 2.7)
            put(lay, label("HARZHORN", 40), x - 22 * SS, y - 34 * SS, ramp(t, 2.85, 0.4), "rb")
            put(lay, label("bei Kalefeld", 24, (90, 60, 40), F_ITAL, 0.02), x - 22 * SS, y - 30 * SS, ramp(t, 3.05, 0.4), "rt")
        return dict(dur=5.05, roman=lambda t: 0.0, draw=draw,
                    cam=Cam([(0.0, 9.6, 52.25, 9.0), (0.5, 9.6, 52.25, 8.6), (2.7, 10.02, 51.83, 2.9), (5.05, 10.06, 51.81, 2.65)]))

    if mid in ("M1_02", "M1_03"):
        rhine, nederrijn, limes, danube = frontier()
        m2 = mid == "M1_02"
        t_rom = 0.25 if m2 else -5

        def draw(t, lay, d, P):
            pr = ramp(t, t_rom, 1.6)
            if pr > 0:
                for part in (rhine, nederrijn, LOWER_RHINE_NL, danube):
                    d.line([P(*c) for c in part], fill=ROMAN + (int(170 * pr),), width=int(3.4 * SS), joint="curve")
                pts = path_upto([P(*c) for c in limes], pr)
                d.line(pts, fill=PAPER + (210,), width=int(8 * SS), joint="curve")
                d.line(pts, fill=ROMAN + (255,), width=int(4.4 * SS), joint="curve")
            x, y = P(5.9, 49.75)
            put(lay, label("RÖMISCHES REICH", 40, (118, 22, 16)), x, y, ramp(t, t_rom + 0.7, 0.6))
            x, y = P(10.45, 49.4)
            put(lay, label("LIMES", 28, ROMAN, F_ITAL, 0.3), x, y, ramp(t, t_rom + 1.3, 0.5))
            rl = [("Rhein", 7.2, 51.3), ("Donau", 13.2, 48.62), ("Main", 10.7, 50.12)]
            rl += [("Elbe", 12.65, 51.62)] if not m2 else [("Elbe", 11.9, 52.75), ("Weser", 9.35, 52.75)]
            for name, lon, lat in rl:
                x, y = P(lon, lat)
                put(lay, label(name, 24, RIVER_TXT, F_ITAL, 0.08), x, y, 0.95)
            if not m2:
                x, y = P(12.6, 52.42)
                put(lay, label("GERMANIEN", 46, INK, F_CAPS, 0.3), x, y, ramp(t, 1.9, 0.7))
                kx, ky = P(*KALKRIESE)
                sa = ramp(t, 0.2, 0.4)
                swords(d, kx, ky, 28 * SS, sa)
                put(lay, label("VARUSSCHLACHT", 30), kx, ky - 36 * SS, sa, "mb")
                put(lay, label("9 n. Chr.", 30, RED, F_ITAL, 0.04), kx + 36 * SS, ky, ramp(t, 0.45, 0.4), "lm")
                route = [(7.85, 52.2), (7.35, 51.92), (6.95, 51.74), (6.72, 51.64)]
                arrow(d, [P(*c) for c in route], ramp(t, 0.6, 1.3), ROMAN, 15 * SS)
            x, y = P(*HARZHORN)
            pin(d, x, y, t, 0.0 if m2 else -2)
            if not m2:
                pulse(d, x, y, t, 2.85)
            put(lay, label("HARZHORN", 32), x + 22 * SS, y - 16 * SS, 1.0, "lb")
            if m2:
                put(lay, label("?", 84, RED, F_BOLD, 0), x + 24 * SS, y + 2 * SS, ramp(t, 3.2, 0.3), "lt")
        if m2:
            return dict(dur=5.17, roman=lambda t: ramp(t, t_rom, 1.0), draw=draw,
                        cam=Cam([(0.0, 9.3, 50.6, 12.6), (5.17, 9.25, 50.58, 11.9)]))
        return dict(dur=5.7, roman=lambda t: 1.0, draw=draw,
                    cam=Cam([(0.0, 9.25, 50.58, 12.0), (5.7, 9.2, 50.9, 11.4)]))

    raise SystemExit(f"unknown map {mid}")


# ---------------------------------------------------------------- render
def paper_texture():
    """fixed screen-space paper: soft blotches, fibres, darker edges (multiplier around 1.0)"""
    rng = np.random.default_rng(5)
    from scipy.ndimage import gaussian_filter
    blot = gaussian_filter(rng.random((H // 6, W // 6)), 6)
    blot = np.asarray(Image.fromarray(((blot - blot.min()) / (np.ptp(blot) + 1e-9) * 255).astype(np.uint8))
                      .resize((W, H), Image.BICUBIC), np.float32) / 255
    fib = gaussian_filter(rng.normal(0, 1, (H, W)), (0.6, 2.5))
    yy, xx = np.mgrid[0:H, 0:W]
    edge = 1 - 0.10 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 2
    tex = (0.965 + 0.06 * blot + 0.035 * fib / (fib.std() + 1e-9) * 0.4) * edge
    return tex[..., None].astype(np.float32)


class Renderer:
    def __init__(self):
        os.makedirs(BUILD, exist_ok=True)
        self.z9 = Layer("z9", roman=True)
        self.z10 = Layer("z10", roman=False)
        self.vec = Vec()
        self.tex = paper_texture()

    def frame(self, sc_, t):
        cx, cy, cw = sc_["cam"].at(t)
        ch = cw * H / W
        wb = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
        rk = sc_["roman"](t)
        img = self.z9.view(wb, rk)
        # sharper relief when close in and inside the z10 layer
        b10 = self.z10.wbox()
        inside = wb[0] >= b10[0] and wb[1] >= b10[1] and wb[2] <= b10[2] and wb[3] <= b10[3]
        k10 = ease((2300 - cw) / 700) if inside else 0
        if k10 > 0:
            img = Image.blend(img, self.z10.view(wb, 0), k10)
        a = np.asarray(img, np.float32) * self.tex
        img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        s = W * SS / cw

        def P(lon, lat):
            x, y = world(lon, lat)
            return (x - wb[0]) * s, (y - wb[1]) * s

        lay = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        for ln in self.vec.coast:
            d.line([P(*c) for c in ln], fill=(88, 70, 50, 200), width=int(1.8 * SS), joint="curve")
        for ln in self.vec.lakes:
            d.line([P(*c) for c in ln], fill=(88, 90, 82, 160), width=int(1.2 * SS))
        for ln, wd in self.vec.rivers:
            d.line([P(*c) for c in ln], fill=RIVER + (235,), width=int(wd * SS), joint="curve")
        sc_["draw"](t, lay, d, P)
        lay = lay.resize((W, H), Image.LANCZOS)
        return Image.alpha_composite(img.convert("RGBA"), lay).convert("RGB")

    def render(self, mid):
        sc_ = scene(mid, self.vec)
        os.makedirs(os.path.join(ROOT, "maps"), exist_ok=True)
        out = os.path.join(ROOT, "maps", f"{mid}.mp4")
        proc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                                 "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "16",
                                 "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for fr in range(int(round(sc_["dur"] * FPS))):
            proc.stdin.write(self.frame(sc_, fr / FPS).tobytes())
        proc.stdin.close()
        proc.wait()
        print("wrote", out, flush=True)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    R = Renderer()
    if "--still" in sys.argv:
        mid, t, out = args[0], float(args[1]), args[2]
        R.frame(scene(mid, R.vec), t).save(out)
    else:
        for mid in args:
            R.render(mid)
