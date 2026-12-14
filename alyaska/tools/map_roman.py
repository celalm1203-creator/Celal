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
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
from shapely.geometry import LineString, Point, Polygon, box as sbox, shape
import warnings
from shapely.ops import linemerge, substring, transform, unary_union
warnings.filterwarnings("ignore", category=DeprecationWarning)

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


DANUBE_UP = [(9.0, 47.75), (9.0, 48.0), (9.22, 48.09), (9.6, 48.25), (9.99, 48.40), (10.4, 48.55), (10.78, 48.72),
             (11.1, 48.74), (11.42, 48.76)]


def ring_9ad():
    """Roman land about AD 9: west of the Rhine, south of the Danube (no Limes yet)"""
    _, nederrijn, _, danube = frontier()
    rhine = river_part({"Rhine", "Rhein", "Rhin"}, (6.06, 51.86), (8.86, 47.66))
    ring = LOWER_RHINE_NL[::-1] + nederrijn + rhine + DANUBE_UP + danube
    return ring + [(18.5, 48.0), (18.5, 44.0), (0.5, 44.0), (0.5, 52.6), (4.2, 52.6)]


RINGS = {"235": roman_ring, "9": ring_9ad}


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
        if "--rebuild" in sys.argv or not os.path.exists(p):
            print(f"building relief {name} ...", flush=True)
            self.build(d["dem"].astype(np.float32), p)
        self.img = Image.open(p).convert("RGB")
        self.rom = {}
        for key, ring in (RINGS.items() if roman else []):
            pr = os.path.join(BUILD, f"relief_{name}_roman{'' if key == '235' else key}.jpg")
            if "--rebuild" in sys.argv or not os.path.exists(pr):
                print(f"building Roman colouring {key} for {name} ...", flush=True)
                self.build_roman(ring(), pr)
            self.rom[key] = Image.open(pr).convert("RGB")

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

    def landf(self):
        from scipy.ndimage import gaussian_filter
        landf = self.raster(feats("country") + feats("state")) * (1 - self.raster(feats("lake")))
        return gaussian_filter(landf, 0.6 * self.s)

    def build(self, dem, out):
        from scipy.ndimage import gaussian_filter
        cell = 190.0 / self.s
        landf = self.landf()
        sig, ex = (1.0 * self.s, 3.0) if self.z <= 10 else (1.2, 2.4)  # local layers keep small hills
        z = gaussian_filter(np.maximum(dem, 0), sig) * ex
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

    def build_roman(self, ring, out):
        """the relief with Roman land tinted and a darker band along its frontier"""
        from scipy.ndimage import gaussian_filter
        img = np.asarray(self.img if hasattr(self, "img") else Image.open(out.replace("_roman", "")), np.float32)
        landf = self.landf()
        rm = Image.new("L", (self.w, self.h), 0)
        ImageDraw.Draw(rm).polygon([self.lp(*c) for c in ring], fill=255)
        rmf = np.asarray(rm, np.float32) / 255
        band = np.clip((rmf - gaussian_filter(rmf, 16 * self.s)) * 2.4, 0, 1)
        a = (0.16 * gaussian_filter(rmf, 1.5) + 0.42 * band) * landf
        rom = img * (1 - a[..., None]) + np.array(ROMAN, np.float32) * a[..., None]
        Image.fromarray(np.clip(rom, 0, 255).astype(np.uint8)).save(out, quality=94)

    def view(self, wb, roman_ks):
        """render the world-pixel box wb at W x H; roman_ks: {ring key: blend amount}"""
        b = tuple(v * self.s - o for v, o in zip(wb, (self.ox, self.oy, self.ox, self.oy)))
        im = self.img.resize((W, H), Image.LANCZOS, box=b)
        for key, k in roman_ks.items():
            if k > 0 and key in self.rom:
                im = Image.blend(im, self.rom[key].resize((W, H), Image.LANCZOS, box=b), k)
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
        self.land = land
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



def dashed(d, pts, color, width, dash=14, gap=10):
    """dashed polyline in screen points (dash lengths in output pixels)"""
    dash, gap = dash * SS, gap * SS
    on, left = True, dash
    for a, b in zip(pts, pts[1:]):
        seg = math.dist(a, b)
        pos = 0.0
        while pos < seg:
            step = min(left, seg - pos)
            if on:
                k0, k1 = pos / seg, (pos + step) / seg
                d.line([(a[0] + (b[0] - a[0]) * k0, a[1] + (b[1] - a[1]) * k0),
                        (a[0] + (b[0] - a[0]) * k1, a[1] + (b[1] - a[1]) * k1)], fill=color, width=width)
            pos += step
            left -= step
            if left <= 1e-6:
                on = not on
                left = dash if on else gap


def fill_geom(lay, P, geom, color, alpha, hatch=0):
    """translucent fill of a lon/lat geometry (optionally with diagonal hatching), composited onto lay"""
    if alpha <= 0.01 or geom.is_empty:
        return
    m = Image.new("L", lay.size, 0)
    dm = ImageDraw.Draw(m)
    for p in polys(geom):
        dm.polygon([P(*c) for c in p.exterior.coords], fill=255)
        for i in p.interiors:
            dm.polygon([P(*c) for c in i.coords], fill=0)
    f = Image.new("RGBA", lay.size, color + (0,))
    a = m.point(lambda v: int(v * alpha))
    if hatch:
        hm = Image.new("L", lay.size, 0)
        dh = ImageDraw.Draw(hm)
        step = int(hatch * SS)
        for x0 in range(-lay.size[1], lay.size[0], step):
            dh.line([(x0, lay.size[1]), (x0 + lay.size[1], 0)], fill=int(255 * min(1, alpha * 3)), width=int(1.6 * SS))
        a = ImageChops.lighter(a, ImageChops.multiply(hm, m))
    f.putalpha(a)
    lay.alpha_composite(f)


def outline_geom(d, P, geom, color, width, dash=False):
    if geom.is_empty:
        return
    for p in polys(geom):
        pts = [P(*c) for c in p.exterior.coords]
        if len(pts) < 2:
            continue
        if dash:
            dashed(d, pts, color, width)
        else:
            d.line(pts, fill=color, width=width, joint="curve")


def cartouche(lay, text, alpha):
    """the year, top left in screen space"""
    put(lay, label(text, 40, INK, F_ITAL, 0.04), 80 * SS, 64 * SS, alpha, "lt")


# reach zones beyond the frontier, measured in Roman miles (1 mile = 1.4786 km)
_COS = math.cos(math.radians(51))
MILE = 1.4786


def _proj(x, y, z=None):
    return (x - 10) * 111.32 * _COS, (y - 51) * 111.2


def _unproj(x, y, z=None):
    return x / (111.32 * _COS) + 10, y / 111.2 + 51


_ZONE = {}


def zone(V, miles):
    """land beyond the AD 235 frontier within `miles` of it (lon/lat geometry, cached per mile)"""
    key = int(round(miles))
    if key <= 0:
        return Polygon()
    if "germania" not in _ZONE:
        rhine, nederrijn, limes, danube = frontier()
        line = LineString(LOWER_RHINE_NL[::-1] + nederrijn + rhine + limes[1:] + danube[1:])
        germ = V.land.difference(Polygon(roman_ring())).simplify(0.01)
        _ZONE["line"] = transform(_proj, line).simplify(1.0)
        _ZONE["germania"] = transform(_proj, germ).buffer(0)
    if key not in _ZONE:
        z = _ZONE["line"].buffer(key * MILE, resolution=24).intersection(_ZONE["germania"])
        _ZONE[key] = transform(_unproj, z)
    return _ZONE[key]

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
HARZHORN = (10.10, 51.832)   # the find area on the ridge between Vogelberg and Harzhorn summit
# hills and find areas georeferenced from "Harzhorn Lage der Fundbereiche.jpg" (Hartmann Linge, CC0) + relief
VOGELBERG, HARZHORN_TOP, KAHLBERG = (10.0846, 51.8310), (10.1073, 51.8327), (10.0569, 51.8117)
FIND_AREAS = [((10.0894, 51.8329), 1.75, 0.42), ((10.0816, 51.8145), 0.78, 0.45)]  # centre, half axes in km
# Teil 3 map timings (seconds from the start of the shot); re-timed when the narration changes
M3_01_T = dict(zoom=1.7, areas=1.0, km=1.3, hundreds=2.4, thousand=4.2, dur=8.3)
M3_02_T = dict(years=1.3, varus=3.4, heer=4.1, mitten=6.8, limes=9.3, dur=12.2)
KALKRIESE = (8.13, 52.41)
MAINZ = (8.27, 50.0)  # Mogontiacum, legion camp and seat of the governor of Upper Germany
# Teil 4 map timings (seconds from the start of the shot)
M4_01_T = dict(limes=0.25, raids=0.9, fires=3.6, dur=7.5)
M4_02_T = dict(name=0.6, march=1.8, rhein=4.3, dur=6.1)
# Teil 5: the campaign of 235 (route north from Mainz is a reconstruction, drawn as "vermutet")
M5_01_T = dict(name=0.3, march=0.6, weiter=3.9, dur=6.5)
M5_02_T = dict(pin=0.4, dist=1.3, grenze=4.3, dur=6.3)
M5_03_T = dict(back=0.3, forscher=3.0, zoom=3.7, pass_=5.3, harzhorn=8.0, dur=11.0)
ROUTE_N = [MAINZ, (8.55, 50.45), (8.95, 50.85), (9.35, 51.3), (9.62, 51.75), (9.82, 52.15), (9.98, 52.45)]
ROUTE_S = [(9.98, 52.45), (10.13, 52.25), (10.15, 52.05), (10.1, 51.92), (10.078, 51.858), (10.072, 51.836),
           (10.0705, 51.821), (10.074, 51.806), (10.079, 51.796)]  # through the gap between Vogelberg and Kahlberg
# Teil 6: the battle on the close relief (positions simplified; the find areas show where the fighting was)
M6_01_T = dict(col=0.3, pass_=3.2, germ=5.5, sperre=8.1, dur=10.7)
M6_02_T = dict(fire=0.0, arch=1.0, attack=2.8, dur=6.6)
M6_03_T = dict(brk=1.1, south=2.6, frei=3.3, dur=5.0)
ROMAN_STOP = [(10.079, 51.862), (10.077, 51.852), (10.074, 51.8425)]
PASS_THROUGH = [(10.074, 51.8425), (10.072, 51.836), (10.0705, 51.821), (10.074, 51.806), (10.079, 51.796), (10.083, 51.785)]
SPERRE = [(10.0635, 51.8232), (10.0785, 51.8245)]
GUNS = [(10.084, 51.8418), (10.094, 51.8422), (10.104, 51.8415)]
ARCHERS = [(10.079, 51.8432), (10.089, 51.8438), (10.099, 51.8436)]
RIDGE_T = [(10.077, 51.8318), (10.084, 51.8326), (10.089, 51.8332), (10.095, 51.8334), (10.101, 51.8333), (10.106, 51.8328)]
# Teil 7: what the bolts in the ground show (find spots simplified; directions after Geschwinde's trajectory plan)
M7_01_T = dict(spuren=1.3, flug=2.8, germ=6.0, dur=9.05)
ROUTE_S_ON = [(10.055, 51.785), (9.85, 51.55), (9.6, 51.1), (9.1, 50.6), (8.5, 50.1)]


def flame(lay, x, y, s, alpha, t, seed=0):
    """small burning-village sign: a flickering flame with a warm glow (x, y = base, supersampled px)"""
    if alpha <= 0.01:
        return
    fl = 1 + 0.12 * math.sin(t * 13 + seed * 1.7) + 0.06 * math.sin(t * 29 + seed)
    g = Image.new("RGBA", (int(s * 6), int(s * 6)), (0, 0, 0, 0))
    gd = ImageDraw.Draw(g)
    c = s * 3
    gd.ellipse([c - s * 2.2, c - s * 2.6, c + s * 2.2, c + s * 1.4], fill=(240, 120, 40, int(120 * alpha)))
    g = g.filter(ImageFilter.GaussianBlur(s * 0.7))
    lay.alpha_composite(g, (int(x - c), int(y - c - s * 0.6)))
    d = ImageDraw.Draw(lay)
    h = s * 2.1 * fl
    for col, k in (((150, 30, 20), 1.0), ((232, 108, 32), 0.72), ((250, 200, 90), 0.42)):
        w = s * 0.85 * k
        hh = h * k
        pts = [(x - w, y), (x - w * 0.9, y - hh * 0.45), (x - w * 0.2, y - hh * 0.8), (x + w * 0.1 * math.sin(t * 7 + seed), y - hh),
               (x + w * 0.5, y - hh * 0.62), (x + w, y - hh * 0.3), (x + w * 0.8, y)]
        d.polygon(pts, fill=col + (int(255 * alpha),))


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


    if mid == "M2_01":  # AD 9: Rome wants the land between Rhine and Elbe
        _, nederrijn, _, _ = frontier()
        rhine = river_part({"Rhine", "Rhein", "Rhin"}, (8.27, 49.99), (6.06, 51.86))
        elbe = river_part({"Elbe"}, (10.0, 53.5), (11.88, 51.97))
        saale = [(11.88, 51.96), (11.74, 51.79), (11.93, 51.55), (11.97, 51.48), (11.97, 51.2), (11.81, 51.15),
                 (11.59, 50.93)]  # not in the river data: by hand
        main = river_part({"Main"}, (10.25, 50.05), (8.27, 50.0))
        area = Polygon(rhine + [(6.12, 52.15), (6.1, 52.5), (5.9, 52.6), (5.4, 53.2), (5.0, 53.8), (8.9, 54.25),
                                (9.9, 53.75)] + elbe + saale + [(11.25, 50.62), (10.7, 50.3)] + main)
        area = area.buffer(0).intersection(V.land).difference(Polygon(ring_9ad())).simplify(0.003)

        def draw(t, lay, d, P):
            k = ramp(t, 3.2, 0.8)
            fill_geom(lay, P, area, GOLD, 0.20 * k, hatch=16)
            outline_geom(d, P, area, GOLD + (int(220 * k),), int(2.6 * SS), dash=True)
            x, y = P(5.0, 49.9)
            put(lay, label("RÖMISCHES REICH", 40, (118, 22, 16)), x, y, ramp(t, 0.4, 0.6))
            for pts, t0, name, lx, ly in ((rhine, 1.75, "RHEIN", 7.95, 50.82), (elbe, 2.4, "ELBE", 12.3, 52.75)):
                kk = ramp(t, t0, 0.5)
                if kk > 0:
                    sp = [P(*c) for c in pts]
                    d.line(sp, fill=(150, 205, 225, int(110 * kk)), width=int(11 * SS), joint="curve")
                    d.line(sp, fill=(40, 92, 118, int(255 * kk)), width=int(4.2 * SS), joint="curve")
                x, y = P(lx, ly)
                put(lay, label(name, 34, RIVER_TXT, F_CAPS, 0.3), x, y, kk)
            x, y = P(9.35, 52.25)
            put(lay, label("GERMANIA", 46, (120, 84, 20), F_CAPS, 0.3), x, y, ramp(t, 3.55, 0.6))
            put(lay, label("geplante Provinz", 30, (110, 76, 24), F_ITAL, 0.03), x, y + 44 * SS, ramp(t, 3.8, 0.6))
        return dict(dur=5.6, roman=lambda t: 0.0, roman9=lambda t: 1.0, draw=draw,
                    cam=Cam([(0.0, 9.05, 51.45, 13.4), (5.6, 9.1, 51.5, 12.7)]))

    if mid == "M2_02":  # AD 14-16: Germanicus' campaigns across the Rhine
        routes = [
            [(6.45, 51.66), (7.2, 51.68), (7.9, 51.73), (8.55, 51.85), (8.95, 52.05)],
            [(8.27, 50.0), (8.55, 50.35), (8.85, 50.72), (9.2, 51.08)],
            [(6.02, 51.93), (6.1, 52.45), (6.55, 53.18), (7.12, 53.3), (7.32, 52.92), (7.95, 52.55), (8.8, 52.33)],
        ]

        def draw(t, lay, d, P):
            cartouche(lay, "14–16 n. Chr.", ramp(t, 0.9, 0.5))
            kx, ky = P(*KALKRIESE)
            swords(d, kx, ky, 24 * SS, 0.55)
            for i, r in enumerate(routes):
                arrow(d, [P(*c) for c in r], ramp(t, 1.0 + 0.45 * i, 1.6), ROMAN, 15 * SS)
            x, y = P(5.25, 50.4)
            put(lay, label("RÖMISCHES REICH", 40, (118, 22, 16)), x, y, 1.0)
            for name, lon, lat in [("Rhein", 7.25, 50.95), ("Elbe", 12.4, 52.75), ("Weser", 9.55, 52.75)]:
                x, y = P(lon, lat)
                put(lay, label(name, 24, RIVER_TXT, F_ITAL, 0.08), x, y, 0.95)
            x, y = P(10.35, 51.45)
            put(lay, label("Feldzüge des Germanicus", 32, (118, 22, 16), F_ITAL, 0.03), x, y, ramp(t, 2.6, 0.6), "lm")
        return dict(dur=5.7, roman=lambda t: 0.0, roman9=lambda t: 1.0, draw=draw,
                    cam=Cam([(0.0, 8.6, 51.85, 11.8), (5.7, 8.65, 51.85, 11.2)]))

    if mid == "M2_03":  # the frontier on Rhine and Danube, later the Limes
        rhine, nederrijn, limes, danube = frontier()
        rhine_s = river_part({"Rhine", "Rhein", "Rhin"}, RHEINBROHL, (8.86, 47.66))

        def draw(t, lay, d, P):
            for parts, t0, keep in (((LOWER_RHINE_NL, nederrijn, rhine), 1.8, 0.7), ((rhine_s,), 1.8, 0.0),
                                    ((danube,), 2.5, 0.7), ((DANUBE_UP[2:] + danube[:1],), 2.5, 0.0)):
                kk = ramp(t, t0, 0.6) * (1 - (1 - keep) * ramp(t, 3.6, 1.4))
                for part in parts:
                    sp = [P(*c) for c in part]
                    d.line(sp, fill=ROMAN + (int(80 * kk),), width=int(12 * SS), joint="curve")
                    d.line(sp, fill=ROMAN + (int(235 * kk),), width=int(4 * SS), joint="curve")
            lp = ramp(t, 3.4, 2.3)
            if lp > 0:
                pts = path_upto([P(*c) for c in limes], lp)
                d.line(pts, fill=PAPER + (210,), width=int(8 * SS), joint="curve")
                d.line(pts, fill=ROMAN + (255,), width=int(4.4 * SS), joint="curve")
            x, y = P(5.5, 49.6)
            put(lay, label("RÖMISCHES REICH", 40, (118, 22, 16)), x, y, 1.0)
            for name, lon, lat, t0 in [("Rhein", 7.2, 51.3, 1.8), ("Donau", 12.9, 49.2, 2.5)]:
                x, y = P(lon, lat)
                put(lay, label(name, 30, ROMAN, F_ITAL, 0.08), x, y, ramp(t, t0, 0.5))
            x, y = P(10.45, 49.4)
            put(lay, label("LIMES", 36, ROMAN, F_ITAL, 0.3), x, y, ramp(t, 6.9, 0.5))
            cartouche(lay, "9 n. Chr.", 1 - ramp(t, 3.3, 0.5))
            cartouche(lay, "2. Jh. n. Chr.", ramp(t, 3.6, 0.5))
        return dict(dur=8.6, roman=lambda t: ramp(t, 3.4, 2.0), roman9=lambda t: 1 - ramp(t, 3.4, 2.0), draw=draw,
                    cam=Cam([(0.0, 9.5, 50.35, 13.0), (8.6, 9.45, 50.35, 12.3)]))

    if mid in ("M2_04", "M2_05"):  # "300 to 400 miles deep" ... "30 to 40 miles"
        rhine, nederrijn, limes, danube = frontier()
        first = mid == "M2_04"

        def radii(t):
            if first:
                r_in = 300 * ramp(t, 0.12, 0.75)
                r_out = r_in + 100 * ramp(t, 1.05, 0.55)
            else:
                k = ramp(t, 2.9, 1.0)
                r_in, r_out = 300 - 270 * k, 400 - 360 * k
            return r_in, r_out

        def draw(t, lay, d, P):
            r_in, r_out = radii(t)
            zo, zi = zone(V, r_out), zone(V, r_in)
            fill_geom(lay, P, zo, ROMAN, 0.16)
            fill_geom(lay, P, zi, ROMAN, 0.18)
            outline_geom(d, P, zo, ROMAN + (200,), int(2.4 * SS), dash=True)
            outline_geom(d, P, zi, ROMAN + (230,), int(2.6 * SS))
            for part in (rhine, nederrijn, LOWER_RHINE_NL, danube):
                d.line([P(*c) for c in part], fill=ROMAN + (170,), width=int(3.4 * SS), joint="curve")
            pts = [P(*c) for c in limes]
            d.line(pts, fill=PAPER + (210,), width=int(8 * SS), joint="curve")
            d.line(pts, fill=ROMAN + (255,), width=int(4.4 * SS), joint="curve")
            kz = 0.0 if first else ramp(t, 3.2, 1.0)
            for (lon, lat), al in (((5.4, 49.75), 1 - kz), ((6.95, 50.02), kz)):
                x, y = P(lon, lat)
                put(lay, label("RÖMISCHES REICH", 40, (118, 22, 16)), x, y, al)
            if first:
                a_big = ramp(t, 1.85, 0.5)
            else:
                a_big = 1 - ramp(t, 3.0, 0.4)
            x, y = P(11.9, 52.9)
            put(lay, label("300–400 Meilen", 50, (118, 22, 16), F_ITAL, 0.02), x, y, a_big)
            put(lay, label("etwa 450–600 km", 30, (118, 22, 16), F_ITAL, 0.02), x, y + 50 * SS, a_big * ramp(t, 2.2, 0.5))
            if not first:
                a_small = ramp(t, 3.5, 0.5)
                x, y = P(7.35, 51.35)
                put(lay, label("30–40 Meilen", 44, (118, 22, 16), F_ITAL, 0.02), x, y, a_small)
                put(lay, label("etwa 45–60 km", 28, (118, 22, 16), F_ITAL, 0.02), x, y + 44 * SS, a_small)
                hx, hy = P(*HARZHORN)
                pin(d, hx, hy, t, 5.72)
                pulse(d, hx, hy, t, 7.0)
                pulse(d, hx, hy, t, 8.3)
                put(lay, label("HARZHORN", 40), hx + 24 * SS, hy - 18 * SS, ramp(t, 5.95, 0.4), "lb")
        if first:
            cam = Cam([(0.0, 9.6, 51.7, 14.4), (5.4, 9.6, 51.75, 13.8)])
        else:
            cam = Cam([(0.0, 9.6, 51.75, 13.8), (2.9, 9.6, 51.72, 13.5), (4.6, 9.45, 50.95, 7.8), (10.4, 9.5, 51.0, 7.3)])
        return dict(dur=5.4 if first else 10.4, roman=lambda t: 1.0, draw=draw, cam=cam)

    if mid == "M3_02":  # "more than 200 years after the Varus battle ... far behind the Limes"
        rhine, nederrijn, limes, danube = frontier()
        T = M3_02_T
        LB = (8.89, 50.46)  # nearest point of the Limes to the Harzhorn (about 170 km)

        def draw(t, lay, d, P):
            for part in (rhine, nederrijn, LOWER_RHINE_NL, danube):
                d.line([P(*c) for c in part], fill=ROMAN + (150,), width=int(3.2 * SS), joint="curve")
            pts = [P(*c) for c in limes]
            g = ramp(t, T["limes"], 0.5) * (0.75 + 0.25 * math.sin((t - T["limes"]) * 5.0))
            if g > 0:
                d.line(pts, fill=(235, 120, 90, int(90 * g)), width=int(20 * SS), joint="curve")
            d.line(pts, fill=PAPER + (210,), width=int(8 * SS), joint="curve")
            d.line(pts, fill=ROMAN + (255,), width=int(4.4 * SS), joint="curve")
            x, y = P(6.35, 49.95)
            put(lay, label("RÖMISCHES REICH", 40, (118, 22, 16)), x, y, 1.0)
            # timeline, top centre: 9 ... 235
            k = ramp(t, T["years"], 1.3)
            ta = ramp(t, T["years"] - 0.4, 0.4) * (1 - 0.55 * ramp(t, T["mitten"], 0.8))
            if ta > 0:
                x0, x1, yy = 1180 * SS, 1700 * SS, 962 * SS
                band = Image.new("RGBA", lay.size, (0, 0, 0, 0))
                ImageDraw.Draw(band).rounded_rectangle([x0 - 150 * SS, yy - 62 * SS, x1 + 150 * SS, yy + 52 * SS],
                                                       radius=18 * SS, fill=PAPER + (int(150 * ta),))
                lay.alpha_composite(band.filter(ImageFilter.GaussianBlur(10 * SS)))
                a = int(255 * ta)
                d.line([(x0, yy), (x0 + (x1 - x0) * k, yy)], fill=ROMAN + (a,), width=int(4 * SS))
                for xx, on in ((x0, 1.0), (x1, ramp(t, T["years"] + 1.1, 0.3))):
                    r = 7 * SS
                    if on > 0:
                        d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=ROMAN + (int(a * on),), outline=PAPER + (a,),
                                  width=int(2 * SS))
                put(lay, label("9 n. Chr.", 30, INK, F_ITAL, 0.03), x0, yy + 16 * SS, ta, "mt")
                put(lay, label("235 n. Chr.", 30, INK, F_ITAL, 0.03), x1, yy + 16 * SS,
                    ta * ramp(t, T["years"] + 1.1, 0.4), "mt")
                put(lay, label("mehr als 200 Jahre", 32, (118, 22, 16), F_ITAL, 0.02), (x0 + x1) / 2, yy - 14 * SS,
                    ta * ramp(t, T["years"] + 0.6, 0.5), "mb")
            # AD 9
            kx, ky = P(*KALKRIESE)
            sa = ramp(t, T["varus"], 0.4)
            swords(d, kx, ky, 26 * SS, sa)
            put(lay, label("VARUSSCHLACHT", 28), kx, ky - 34 * SS, sa, "mb")
            put(lay, label("9 n. Chr.", 28, RED, F_ITAL, 0.04), kx + 34 * SS, ky, ramp(t, T["varus"] + 0.25, 0.4), "lm")
            # AD 235
            hx, hy = P(*HARZHORN)
            pin(d, hx, hy, t, T["heer"])
            pulse(d, hx, hy, t, T["mitten"] + 0.3)
            put(lay, label("HARZHORN", 36), hx + 24 * SS, hy - 16 * SS, ramp(t, T["heer"] + 0.2, 0.4), "lb")
            put(lay, label("235 n. Chr.", 30, RED, F_ITAL, 0.04), hx + 26 * SS, hy + 10 * SS,
                ramp(t, T["heer"] + 0.45, 0.4), "lt")
            put(lay, label("ein großes römisches Heer", 28, (118, 22, 16), F_ITAL, 0.02), hx + 26 * SS, hy + 50 * SS,
                ramp(t, T["heer"] + 1.0, 0.5), "lt")
            x, y = P(12.2, 52.45)
            put(lay, label("GERMANIEN", 50, INK, F_CAPS, 0.3), x, y, ramp(t, T["mitten"], 0.7))
            # far behind the Limes
            kd = ramp(t, T["limes"] + 0.2, 0.9)
            if kd > 0:
                a0, a1 = P(*LB), P(*HARZHORN)
                end = (a0[0] + (a1[0] - a0[0]) * kd, a0[1] + (a1[1] - a0[1]) * kd)
                dashed(d, [a0, end], INK + (230,), int(3 * SS), dash=12, gap=8)
                r = 6 * SS
                d.ellipse([a0[0] - r, a0[1] - r, a0[0] + r, a0[1] + r], fill=INK + (230,))
            mx, my = P((LB[0] + HARZHORN[0]) / 2, (LB[1] + HARZHORN[1]) / 2)
            put(lay, label("rund 170 km", 32, INK, F_ITAL, 0.02), mx - 18 * SS, my, ramp(t, T["limes"] + 0.8, 0.5), "rm")
            x, y = P(8.0, 50.05)
            put(lay, label("LIMES", 34, ROMAN, F_ITAL, 0.3), x, y, ramp(t, T["limes"], 0.5))
        return dict(dur=T["dur"], roman=lambda t: 1.0, draw=draw,
                    cam=Cam([(0.0, 9.3, 51.4, 10.4), (T["mitten"], 9.3, 51.35, 9.7), (T["dur"], 9.2, 51.2, 8.7)]))

    if mid == "M3_01":  # "over several kilometres hundreds, later well over a thousand finds"
        T = M3_01_T
        rng = np.random.default_rng(7)
        kx = 1 / (111.32 * math.cos(math.radians(51.83)))
        ky = 1 / 111.2
        finds = []
        for (c, ax, ay), n in zip(FIND_AREAS, (820, 300)):
            while n > 0:
                u, v = rng.normal(0, 0.45, 2)
                if u * u + v * v > 1:
                    continue
                finds.append((c[0] + u * ax * kx, c[1] + v * ay * ky))
                n -= 1
        for _ in range(60):  # a thin scatter between the two areas
            f = rng.random()
            finds.append((10.078 + f * 0.012 + rng.normal(0, 0.003), 51.818 + f * 0.012 + rng.normal(0, 0.0012)))
        order = rng.permutation(len(finds))
        finds = [finds[i] for i in order]
        N = len(finds)

        def shown(t):  # number of finds on the map at time t
            return int(350 * ramp(t, T["hundreds"] - 0.5, 1.2) + (N - 350) * ramp(t, T["thousand"] - 0.9, 1.5))

        def ellipse_pts(c, ax, ay):
            return [(c[0] + ax * kx * math.cos(a), c[1] + ay * ky * math.sin(a))
                    for a in np.linspace(0, 2 * math.pi, 90)]

        def draw(t, lay, d, P):
            zk = ramp(t, 0.7, 0.8)
            hx, hy = P(*HARZHORN)
            put(lay, label("HARZHORN", 40), hx, hy - 30 * SS, 1 - zk, "mb")
            pin(d, hx, hy, t + 5, 0) if zk < 0.5 else None
            ka = ramp(t, T["areas"], 0.8)
            for c, ax, ay in FIND_AREAS:
                pts = [P(*q) for q in ellipse_pts(c, ax, ay)]
                if ka > 0:
                    dashed(d, path_upto(pts, ka), (118, 22, 16, 210), int(2.4 * SS), dash=10, gap=7)
            n = shown(t)
            for i in range(n):
                fx, fy = P(*finds[i])
                r = 2.6 * SS
                d.ellipse([fx - r, fy - r, fx + r, fy + r], fill=(130, 28, 20, 225))
            top = FIND_AREAS[0][0][1] + FIND_AREAS[0][2] * ky
            for name, (lon, lat), lab in (("Vogelberg", VOGELBERG, (VOGELBERG[0] - 0.004, top + 0.0012)),
                                          ("Harzhorn", HARZHORN_TOP, (HARZHORN_TOP[0] + 0.003, top + 0.0012)),
                                          ("Kahlberg", KAHLBERG, (KAHLBERG[0], KAHLBERG[1] - 0.0016))):
                x, y = P(*lab)
                put(lay, label(name, 32, INK, F_ITAL, 0.03), x, y, ramp(t, T["areas"] + 0.3, 0.5),
                    "mb" if name != "Kahlberg" else "mt")
                x, y = P(lon, lat)
                tri = 7 * SS
                a = int(220 * ramp(t, T["areas"] + 0.3, 0.5))
                d.polygon([(x, y - tri), (x - tri, y + tri * 0.7), (x + tri, y + tri * 0.7)], fill=INK + (a,))
            # scale bar, bottom left
            sa = ramp(t, T["km"], 0.5)
            if sa > 0:
                a0, a1 = P(10.0, 51.8), P(10.0 + kx, 51.8)
                L = a1[0] - a0[0]
                bx, by = 110 * SS, 990 * SS
                a = int(240 * sa)
                d.line([(bx, by), (bx + L, by)], fill=INK + (a,), width=int(4 * SS))
                for xx in (bx, bx + L):
                    d.line([(xx, by - 9 * SS), (xx, by + 9 * SS)], fill=INK + (a,), width=int(3 * SS))
                put(lay, label("1 km", 28, INK, F_ITAL, 0.03), bx + L / 2, by - 12 * SS, sa, "mb")
            put(lay, label("Fundbereiche (vereinfacht)", 24, (118, 22, 16), F_ITAL, 0.02), 110 * SS, 1030 * SS,
                ramp(t, T["areas"] + 0.5, 0.5), "lm")
            # counter, top right
            ca = ramp(t, T["hundreds"] - 0.6, 0.4)
            if ca > 0:
                cnt = int(round(1000 * min(1.0, n / (N - 30)), -1)) if n else 0
                txt = "über 1000" if t >= T["thousand"] + 0.6 else f"{cnt}"
                band = Image.new("RGBA", lay.size, (0, 0, 0, 0))
                ImageDraw.Draw(band).rounded_rectangle([1420 * SS, 60 * SS, 1840 * SS, 220 * SS], radius=18 * SS,
                                                       fill=PAPER + (int(160 * ca),))
                lay.alpha_composite(band.filter(ImageFilter.GaussianBlur(10 * SS)))
                put(lay, label(txt, 64, (118, 22, 16), F_BOLD, 0.02), 1630 * SS, 132 * SS, ca)
                put(lay, label("Fundstücke", 32, INK, F_ITAL, 0.03), 1630 * SS, 190 * SS, ca)
        return dict(dur=T["dur"], roman=lambda t: 0.0, draw=draw,
                    cam=Cam([(0.0, 10.07, 51.818, 0.24), (T["zoom"], 10.085, 51.824, 0.135),
                             (T["dur"], 10.086, 51.824, 0.126)]))

    if mid == "M4_01":  # "Germanic warriors crossed the Limes again and again, plundered villages and farms"
        rhine, nederrijn, limes, danube = frontier()
        T = M4_01_T
        raids = [[(8.7, 50.95), (8.5, 50.55), (8.25, 50.2), (8.1, 49.9)],
                 [(10.05, 50.35), (9.7, 49.95), (9.4, 49.5), (9.15, 49.2)],
                 [(11.05, 49.7), (10.65, 49.3), (10.35, 48.95), (10.05, 48.62)],
                 [(7.9, 51.2), (7.45, 50.85), (7.05, 50.55), (6.8, 50.2)],
                 [(12.3, 49.4), (12.0, 49.0), (11.7, 48.62), (11.45, 48.38)]]
        fires = [(8.05, 49.62), (8.62, 49.45), (9.05, 48.95), (9.55, 48.62), (10.15, 48.38), (6.75, 49.85),
                 (8.25, 49.2), (10.9, 48.55), (11.5, 48.15), (7.55, 49.55)]

        def draw(t, lay, d, P):
            for part in (rhine, nederrijn, LOWER_RHINE_NL, danube):
                d.line([P(*c) for c in part], fill=ROMAN + (170,), width=int(3.4 * SS), joint="curve")
            pts = [P(*c) for c in limes]
            g = ramp(t, T["limes"], 0.5)
            if g > 0:
                d.line(pts, fill=(235, 120, 90, int(80 * g)), width=int(20 * SS), joint="curve")
            d.line(pts, fill=PAPER + (210,), width=int(8 * SS), joint="curve")
            d.line(pts, fill=ROMAN + (255,), width=int(4.4 * SS), joint="curve")
            x, y = P(6.95, 48.7)
            put(lay, label("RÖMISCHES REICH", 40, (118, 22, 16)), x, y, 1.0)
            x, y = P(10.6, 51.0)
            put(lay, label("GERMANEN", 46, INK, F_CAPS, 0.3), x, y, ramp(t, T["limes"] + 0.2, 0.6))
            x, y = P(8.62, 50.62)
            put(lay, label("LIMES", 32, ROMAN, F_ITAL, 0.3), x, y, ramp(t, T["limes"] + 0.3, 0.5), "lm")
            for name, lon, lat in [("Rhein", 7.55, 50.25), ("Donau", 12.75, 48.62), ("Main", 10.45, 49.98)]:
                x, y = P(lon, lat)
                put(lay, label(name, 24, RIVER_TXT, F_ITAL, 0.08), x, y, 0.95)
            for i, r in enumerate(raids):
                arrow(d, [P(*c) for c in r], ramp(t, T["raids"] + 0.42 * i, 1.5), (96, 62, 30), 14 * SS)
            for i, (lon, lat) in enumerate(fires):
                x, y = P(lon, lat)
                flame(lay, x, y, 15 * SS, ramp(t, T["fires"] + 0.2 * i, 0.35), t, i)
        return dict(dur=T["dur"], roman=lambda t: 1.0, draw=draw,
                    cam=Cam([(0.0, 9.35, 50.0, 8.6), (T["dur"], 9.3, 49.9, 7.9)]))

    if mid == "M4_02":  # "Emperor Severus Alexander marched with his army to the Rhine"
        rhine, nederrijn, limes, danube = frontier()
        T = M4_02_T
        route = [(10.4, 46.05), (10.2, 46.35), (9.75, 46.7), (9.55, 47.45), (9.0, 47.75), (8.5, 48.35),
                 (8.3, 49.0), (8.33, 49.6), (MAINZ[0] + 0.03, MAINZ[1] - 0.07)]
        rhine_s = river_part({"Rhine", "Rhein", "Rhin"}, MAINZ, (8.86, 47.66))

        def draw(t, lay, d, P):
            kr = ramp(t, T["rhein"], 0.6)
            for part in (rhine, nederrijn, danube):
                d.line([P(*c) for c in part], fill=ROMAN + (150,), width=int(3.2 * SS), joint="curve")
            if kr > 0:
                for part in (rhine_s, rhine):
                    sp = [P(*c) for c in part]
                    d.line(sp, fill=(150, 205, 225, int(110 * kr)), width=int(11 * SS), joint="curve")
                    d.line(sp, fill=(40, 92, 118, int(255 * kr)), width=int(4.2 * SS), joint="curve")
            pts = [P(*c) for c in limes]
            d.line(pts, fill=PAPER + (210,), width=int(8 * SS), joint="curve")
            d.line(pts, fill=ROMAN + (255,), width=int(4.4 * SS), joint="curve")
            x, y = P(6.0, 47.2)
            put(lay, label("RÖMISCHES REICH", 40, (118, 22, 16)), x, y, 1.0)
            x, y = P(10.05, 49.5)
            put(lay, label("LIMES", 30, ROMAN, F_ITAL, 0.3), x, y, 1.0, "lm")
            x, y = P(11.6, 49.95)
            put(lay, label("GERMANEN", 42, INK, F_CAPS, 0.3), x, y, 1.0)
            x, y = P(8.0, 49.0)
            put(lay, label("RHEIN", 32, RIVER_TXT, F_CAPS, 0.3), x, y, kr, "rm")
            x, y = P(12.2, 48.35)
            put(lay, label("Donau", 24, RIVER_TXT, F_ITAL, 0.08), x, y, 0.95)
            sx, sy = P(*route[0])
            put(lay, label("aus Italien", 28, (118, 22, 16), F_ITAL, 0.02), sx + 22 * SS, sy - 20 * SS,
                ramp(t, T["march"] - 0.2, 0.5), "lb")
            arrow(d, [P(*c) for c in route], ramp(t, T["march"], 2.4), ROMAN, 17 * SS)
            x, y = P(9.15, 47.25)
            put(lay, label("Severus Alexander", 36, (118, 22, 16), F_ITAL, 0.02), x, y, ramp(t, T["name"], 0.6) * (1 - ramp(t, T["rhein"], 0.6)), "rm")
            put(lay, label("mit seinem Heer", 28, (118, 22, 16), F_ITAL, 0.02), x, y + 40 * SS, ramp(t, T["name"] + 0.4, 0.6) * (1 - ramp(t, T["rhein"], 0.6)), "rm")
            mx, my = P(*MAINZ)
            pin(d, mx, my, t, T["rhein"] - 0.2)
            put(lay, label("MOGONTIACUM", 32), mx + 24 * SS, my - 4 * SS, ramp(t, T["rhein"], 0.4), "lb")
            put(lay, label("heute Mainz", 26, (90, 60, 40), F_ITAL, 0.02), mx + 24 * SS, my + 2 * SS,
                ramp(t, T["rhein"] + 0.2, 0.4), "lt")
        return dict(dur=T["dur"], roman=lambda t: 1.0, draw=draw,
                    cam=Cam([(0.0, 9.35, 47.85, 10.4), (T["dur"], 8.95, 48.7, 9.2)]))

    if mid in ("M5_01", "M5_02"):  # the march north, then "the Harzhorn lies far behind the frontier"
        rhine, nederrijn, limes, danube = frontier()
        first = mid == "M5_01"
        T = M5_01_T if first else M5_02_T
        LB = (8.89, 50.46)

        def draw(t, lay, d, P):
            for part in (rhine, nederrijn, LOWER_RHINE_NL, danube):
                d.line([P(*c) for c in part], fill=ROMAN + (150,), width=int(3.2 * SS), joint="curve")
            pts = [P(*c) for c in limes]
            if not first:
                g = ramp(t, T["grenze"], 0.5) * (0.75 + 0.25 * math.sin((t - T["grenze"]) * 5.0))
                if g > 0:
                    d.line(pts, fill=(235, 120, 90, int(90 * g)), width=int(20 * SS), joint="curve")
            d.line(pts, fill=PAPER + (210,), width=int(8 * SS), joint="curve")
            d.line(pts, fill=ROMAN + (255,), width=int(4.4 * SS), joint="curve")
            x, y = P(6.4, 50.5)
            put(lay, label("RÖMISCHES REICH", 38, (118, 22, 16)), x, y, 1.0)
            x, y = P(8.0, 50.55)
            put(lay, label("LIMES", 30, ROMAN, F_ITAL, 0.3), x, y, 1.0)
            x, y = P(11.4, 51.25)
            put(lay, label("GERMANIEN", 48, INK, F_CAPS, 0.3), x, y, 1.0)
            for name, lon, lat in [("Rhein", 7.25, 51.05), ("Weser", 9.32, 52.62), ("Elbe", 12.0, 52.62), ("Main", 9.6, 50.15)]:
                x, y = P(lon, lat)
                put(lay, label(name, 24, RIVER_TXT, F_ITAL, 0.08), x, y, 0.9)
            mx, my = P(*MAINZ)
            dot(d, mx, my, 1.0, 7)
            put(lay, label("Mainz", 28, INK, F_ITAL, 0.03), mx - 14 * SS, my + 4 * SS, 1.0, "rt")
            if first:
                prog = 0.62 * ramp(t, T["march"], 2.4) + 0.38 * ramp(t, T["weiter"], 2.2)
                arrow(d, [P(*c) for c in ROUTE_N], prog, ROMAN, 18 * SS)
                put(lay, label("Maximinus", 36, (118, 22, 16), F_ITAL, 0.02), mx + 26 * SS, my - 30 * SS,
                    ramp(t, T["name"], 0.5), "lb")
                put(lay, label("235 n. Chr.", 28, (118, 22, 16), F_ITAL, 0.02), mx + 26 * SS, my - 26 * SS,
                    ramp(t, T["name"] + 0.3, 0.5), "lt")
                x, y = P(9.5, 51.55)
                put(lay, label("vermutete Route", 32, (118, 22, 16), F_ITAL, 0.02), x, y, ramp(t, T["march"] + 1.6, 0.6), "rm")
            else:
                arrow(d, [P(*c) for c in ROUTE_N], 1.0, ROMAN, 18 * SS)
                hx, hy = P(*HARZHORN)
                pin(d, hx, hy, t, T["pin"])
                put(lay, label("HARZHORN", 36), hx + 24 * SS, hy - 16 * SS, ramp(t, T["pin"] + 0.2, 0.4), "lb")
                kd = ramp(t, T["dist"], 0.9)
                if kd > 0:
                    a0, a1 = P(*LB), P(*HARZHORN)
                    end = (a0[0] + (a1[0] - a0[0]) * kd, a0[1] + (a1[1] - a0[1]) * kd)
                    dashed(d, [a0, end], INK + (230,), int(3 * SS), dash=12, gap=8)
                    r = 6 * SS
                    d.ellipse([a0[0] - r, a0[1] - r, a0[0] + r, a0[1] + r], fill=INK + (230,))
                mx2, my2 = P((LB[0] + HARZHORN[0]) / 2 + 0.42, (LB[1] + HARZHORN[1]) / 2 - 0.05)
                put(lay, label("rund 170 km", 34, INK, F_ITAL, 0.02), mx2, my2, ramp(t, T["dist"] + 0.8, 0.5), "lm")
        cam = (Cam([(0.0, 8.95, 50.75, 7.0), (T["dur"], 9.2, 51.05, 7.9)]) if first else
               Cam([(0.0, 9.3, 51.2, 7.9), (T["dur"], 9.4, 51.2, 7.3)]))
        return dict(dur=T["dur"], roman=lambda t: 1.0, draw=draw, cam=cam)

    if mid == "M5_03":  # the way back south, through a narrow pass between the hills, at the Harzhorn
        rhine, nederrijn, limes, danube = frontier()
        T = M5_03_T

        def draw(t, lay, d, P):
            zk = ramp(t, T["zoom"], 2.2)  # 0 wide, 1 close
            wa = 1 - zk
            if wa > 0.02:
                for part in (rhine, nederrijn, LOWER_RHINE_NL, danube):
                    d.line([P(*c) for c in part], fill=ROMAN + (int(150 * wa),), width=int(3.2 * SS), joint="curve")
                pts = [P(*c) for c in limes]
                d.line(pts, fill=PAPER + (int(210 * wa),), width=int(8 * SS), joint="curve")
                d.line(pts, fill=ROMAN + (int(255 * wa),), width=int(4.4 * SS), joint="curve")
                arrow(d, [P(*c) for c in ROUTE_N], 1.0, (150, 110, 90), 14 * SS) if wa > 0.5 else None
                x, y = P(11.4, 51.25)
                put(lay, label("GERMANIEN", 48, INK, F_CAPS, 0.3), x, y, wa)
                x, y = P(10.25, 52.2)
                put(lay, label("Rückmarsch", 38, (118, 22, 16), F_ITAL, 0.02), x + 20 * SS, y, wa * ramp(t, T["back"] + 0.6, 0.5), "lm")
                put(lay, label("(vermutet)", 30, (118, 22, 16), F_ITAL, 0.02), x + 20 * SS, y + 42 * SS,
                    wa * ramp(t, T["forscher"], 0.5), "lm")
                dashed(d, [P(*c) for c in ROUTE_S_ON], ROMAN + (int(150 * wa * ramp(t, T["forscher"], 0.6)),),
                       int(3 * SS), dash=12, gap=9)
            prog = 0.72 * ramp(t, T["back"], 3.0) + 0.28 * ramp(t, T["pass_"] - 1.4, 2.0)
            arrow(d, [P(*c) for c in ROUTE_S], prog, ROMAN, (17 + 6 * zk) * SS)
            hx, hy = P(*HARZHORN)
            if wa > 0.02:
                pin(d, hx, hy, t, T["back"] + 1.8)
                put(lay, label("HARZHORN", 36), hx + 24 * SS, hy - 16 * SS, wa * ramp(t, T["back"] + 2.0, 0.4), "lb")
            if zk > 0.02:
                for name, (lon, lat), anc, dy in (("Vogelberg", VOGELBERG, "mb", -14), ("Harzhorn", HARZHORN_TOP, "mb", -14),
                                                  ("Kahlberg", KAHLBERG, "mt", 14)):
                    x, y = P(lon, lat)
                    a = zk * ramp(t, T["zoom"] + 1.6, 0.5)
                    tri = 8 * SS
                    d.polygon([(x, y - tri), (x - tri, y + tri * 0.7), (x + tri, y + tri * 0.7)], fill=INK + (int(220 * a),))
                    big = name == "Harzhorn"
                    put(lay, label(name, 40 if big else 32, INK, F_CAPS if big else F_ITAL, 0.08 if big else 0.03),
                        x, y + dy * SS, a * (ramp(t, T["harzhorn"], 0.4) if big else 1.0), anc)
                if t >= T["harzhorn"]:
                    pulse(d, *P(*HARZHORN_TOP), t, T["harzhorn"], 16)
                x, y = P(10.0745, 51.8205)
                put(lay, label("Engpass", 40, (118, 22, 16), F_ITAL, 0.03), x, y, zk * ramp(t, T["pass_"], 0.5), "lm")
        return dict(dur=T["dur"], roman=lambda t: 1.0 - ramp(t, T["zoom"], 1.2), draw=draw,
                    cam=Cam([(0.0, 9.55, 51.6, 6.6), (T["zoom"], 9.95, 51.95, 4.2), (T["zoom"] + 3.0, 10.084, 51.824, 0.15),
                             (T["dur"], 10.084, 51.823, 0.14)]))

    if mid in ("M6_01", "M6_02", "M6_03"):  # blockade at the Harzhorn, artillery and assault, breakthrough
        kx = 1 / (111.32 * math.cos(math.radians(51.83)))
        ky = 1 / 111.2
        T = {"M6_01": M6_01_T, "M6_02": M6_02_T, "M6_03": M6_03_T}[mid]
        GERM = (70, 52, 30)

        def bez(p0, p1, lift, s):
            mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2 - lift
            u = 1 - s
            return (u * u * p0[0] + 2 * u * s * mx + s * s * p1[0], u * u * p0[1] + 2 * u * s * my + s * s * p1[1])

        def draw(t, lay, d, P):
            first, second, third = mid == "M6_01", mid == "M6_02", mid == "M6_03"
            # hills
            for name, (lon, lat), anc, dy in (("Vogelberg", VOGELBERG, "mb", -14), ("Harzhorn", HARZHORN_TOP, "mb", -14),
                                              ("Kahlberg", KAHLBERG, "mt", 14)):
                x, y = P(lon, lat)
                tri = 8 * SS
                d.polygon([(x, y - tri), (x - tri, y + tri * 0.7), (x + tri, y + tri * 0.7)], fill=INK + (220,))
                put(lay, label(name, 34, INK, F_ITAL, 0.03), x, y + dy * SS, 1.0, anc)
            # Germanic positions on the ridge
            ga = ramp(t, T["germ"], 0.8) if first else (1.0 - 0.55 * ramp(t, T["brk"], 1.0) if third else 1.0)
            if ga > 0:
                band = Image.new("RGBA", lay.size, (0, 0, 0, 0))
                bd = ImageDraw.Draw(band)
                c, ax, ay = FIND_AREAS[0]
                pts = [P(c[0] + ax * 0.95 * kx * math.cos(q), c[1] + ay * 1.1 * ky * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 80)]
                bd.polygon(pts, fill=GERM + (int(105 * ga),))
                lay.alpha_composite(band.filter(ImageFilter.GaussianBlur(6 * SS)))
                for i, q in enumerate(RIDGE_T):  # small spear marks for warriors
                    x, y = P(*q)
                    for k in (-1, 0, 1):
                        xx = x + k * 13 * SS
                        d.line([(xx, y + 9 * SS), (xx, y - 9 * SS)], fill=GERM + (int(235 * ga),), width=int(3 * SS))
                        d.polygon([(xx, y - 15 * SS), (xx - 4 * SS, y - 7 * SS), (xx + 4 * SS, y - 7 * SS)], fill=GERM + (int(235 * ga),))
                x, y = P(10.0915, 51.8268)
                put(lay, label("GERMANEN", 40, GERM, F_CAPS, 0.2), x, y, ga, "mm")
            # the blockade across the pass
            sa = ramp(t, T["sperre"], 0.6) if first else 1.0
            if sa > 0:
                (x0, y0), (x1, y1) = P(*SPERRE[0]), P(*SPERRE[1])
                gap = 46 * SS * ramp(t, T["brk"], 0.8) if third else 0
                mx, my = (x0 + x1) / 2, (y0 + y1) / 2
                ux, uy = (x1 - x0), (y1 - y0)
                ln = math.hypot(ux, uy)
                ux, uy = ux / ln, uy / ln
                al = int(240 * sa * (1 - 0.6 * ramp(t, T["brk"] + 0.6, 1.0) if third else sa))
                for sx, ex in (((x0, y0), (mx - ux * gap, my - uy * gap)), ((mx + ux * gap, my + uy * gap), (x1, y1))):
                    d.line([sx, ex], fill=GERM + (al,), width=int(11 * SS))
                    for k in np.linspace(0, 1, 7):  # stakes
                        px, py = sx[0] + (ex[0] - sx[0]) * k, sx[1] + (ex[1] - sx[1]) * k
                        d.line([(px - 7 * SS, py + 9 * SS), (px + 7 * SS, py - 9 * SS)], fill=GERM + (al,), width=int(3 * SS))
                put(lay, label("Sperre", 36, GERM, F_ITAL, 0.03), x0 - 16 * SS, y0, sa * (1 - ramp(t, T["brk"], 0.6) if third else 1), "rm")
            # the Roman column, stopped before the pass
            prog = ramp(t, T["col"], 2.8) if first else 1.0
            if not third:
                arrow(d, [P(*q) for q in ROMAN_STOP], prog, ROMAN, 30 * SS)
            x, y = P(10.0755, 51.8465)
            put(lay, label("RÖMER", 40, (118, 22, 16), F_CAPS, 0.2), x + 34 * SS, y, ramp(t, T["col"] + 1.5, 0.5) if first else 1.0, "lm")
            if first:
                x, y = P(10.0715, 51.8275)
                put(lay, label("Pass", 38, (118, 22, 16), F_ITAL, 0.03), x + 26 * SS, y, ramp(t, T["pass_"], 0.5), "lm")
                pulse(d, x, y, t, T["pass_"], 20)
            if second:
                # artillery and archers firing onto the ridge, then the assault up the slope
                for gi, g in enumerate(GUNS):
                    x, y = P(*g)
                    r = 9 * SS
                    d.rectangle([x - r, y - r * 0.7, x + r, y + r * 0.7], fill=ROMAN + (240,), outline=PAPER + (230,), width=int(2 * SS))
                    for j in range(3):
                        tgt = RIDGE_T[(gi * 2 + j) % len(RIDGE_T)]
                        sp = ((t - T["fire"]) * 0.9 + j / 3 + gi * 0.21) % 1.0
                        a0, a1 = P(*g), P(*tgt)
                        pts = [bez(a0, a1, 70 * SS, max(0, sp - 0.12) + k * 0.02) for k in range(7) if max(0, sp - 0.12) + k * 0.02 <= sp]
                        if len(pts) > 1:
                            d.line(pts, fill=INK + (230,), width=int(4 * SS))
                        if sp > 0.92:
                            x2, y2 = a1
                            rr = (sp - 0.92) * 300 * SS
                            d.ellipse([x2 - rr, y2 - rr, x2 + rr, y2 + rr], outline=INK + (int(200 * (1 - (sp - 0.92) / 0.08)),), width=int(2 * SS))
                aa = ramp(t, T["arch"], 0.4)
                for ai, g in enumerate(ARCHERS):
                    x, y = P(*g)
                    d.ellipse([x - 6 * SS, y - 6 * SS, x + 6 * SS, y + 6 * SS], fill=(150, 60, 30, int(240 * aa)))
                    if aa > 0.5:
                        for j in range(4):
                            tgt = RIDGE_T[(ai * 2 + j + 1) % len(RIDGE_T)]
                            sp = ((t - T["arch"]) * 1.3 + j / 4 + ai * 0.13) % 1.0
                            a0, a1 = P(*g), P(*tgt)
                            pts = [bez(a0, a1, 110 * SS, max(0, sp - 0.08) + k * 0.016) for k in range(6) if max(0, sp - 0.08) + k * 0.016 <= sp]
                            if len(pts) > 1:
                                d.line(pts, fill=(150, 60, 30, 210), width=int(2 * SS))
                x, y = P(*GUNS[2])
                put(lay, label("Geschütze", 32, (118, 22, 16), F_ITAL, 0.03), x + 20 * SS, y, 1.0, "lm")
                x, y = P(*ARCHERS[0])
                x, y = P(*ARCHERS[1])
                put(lay, label("Bogenschützen", 30, (150, 60, 30), F_ITAL, 0.03), x, y - 14 * SS, aa, "mb")
                ka = ramp(t, T["attack"], 2.6)
                for st, en in (((10.086, 51.8405), (10.088, 51.8337)), ((10.096, 51.841), (10.096, 51.8339)),
                               ((10.106, 51.8402), (10.104, 51.8334))):
                    arrow(d, [P(*st), P((st[0] + en[0]) / 2 + 0.0008, (st[1] + en[1]) / 2), P(*en)], ka, ROMAN, 20 * SS)
                x, y = P(10.111, 51.8372)
                put(lay, label("Angriff", 40, (118, 22, 16), F_ITAL, 0.03), x, y, ramp(t, T["attack"] + 0.4, 0.5), "lm")
            if third:
                kp = ramp(t, T["brk"], 2.4)
                arrow(d, [P(*q) for q in ROMAN_STOP + PASS_THROUGH[1:]], 0.28 + 0.72 * kp, ROMAN, 30 * SS)
                x, y = P(10.079, 51.802)
                put(lay, label("Weg nach Süden frei", 38, (118, 22, 16), F_ITAL, 0.03), x + 30 * SS, y, ramp(t, T["frei"], 0.5), "lm")
        cams = {"M6_01": [(0.0, 10.082, 51.829, 0.145), (T["dur"], 10.081, 51.828, 0.13)],
                "M6_02": [(0.0, 10.09, 51.835, 0.105), (T["dur"], 10.091, 51.836, 0.095)],
                "M6_03": [(0.0, 10.082, 51.826, 0.13), (T["dur"], 10.080, 51.822, 0.135)]}[mid]
        return dict(dur=T["dur"], roman=lambda t: 0.0, draw=draw, cam=Cam(cams))

    if mid == "M7_02":  # the Harzhorn far behind the frontier again (M5_02, longer)
        sc = scene("M5_02", V)
        sc["dur"] = 7.1
        return sc

    if mid == "M7_01":  # bolt finds stuck in the ground -> where they came from and where they went
        kx = 1 / (111.32 * math.cos(math.radians(51.83)))
        ky = 1 / 111.2
        T = M7_01_T
        GERM = (70, 52, 30)
        rng = np.random.default_rng(11)
        c, ax, ay = FIND_AREAS[0]
        bolts = []
        while len(bolts) < 70:
            u, v = rng.normal(0, 0.5, 2)
            if u * u + v * v > 1:
                continue
            q = (c[0] + u * ax * kx, c[1] + v * ay * ky * 0.9)
            g = GUNS[int(np.argmin([abs(q[0] - gg[0]) for gg in GUNS]))]
            bolts.append((q, g, rng.random()))

        def draw(t, lay, d, P):
            for name, (lon, lat), anc, dy in (("Vogelberg", VOGELBERG, "mt", 12), ("Harzhorn", HARZHORN_TOP, "mt", 12)):
                x, y = P(lon, lat)
                tri = 8 * SS
                d.polygon([(x, y - tri), (x - tri, y + tri * 0.7), (x + tri, y + tri * 0.7)], fill=INK + (220,))
                put(lay, label(name, 32, INK, F_ITAL, 0.03), x, y + dy * SS, 1.0, anc)
            ga = 0.55 + 0.45 * ramp(t, T["germ"], 0.5)
            band = Image.new("RGBA", lay.size, (0, 0, 0, 0))
            bd = ImageDraw.Draw(band)
            pts = [P(c[0] + ax * 0.95 * kx * math.cos(q), c[1] + ay * 1.1 * ky * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 80)]
            bd.polygon(pts, fill=GERM + (int(110 * ga),))
            lay.alpha_composite(band.filter(ImageFilter.GaussianBlur(6 * SS)))
            x, y = P(10.0915, 51.8282)
            put(lay, label("Stellungen der Germanen", 34, GERM, F_ITAL, 0.03), x, y, 1.0, "mm")
            if t >= T["germ"]:
                pulse(d, *P(*c), t, T["germ"], 40, GERM)
            # bolts as found: short marks pointing in their flight direction
            for i, (q, g, ph) in enumerate(bolts):
                a = ramp(t, 0.05 + ph * 0.9, 0.3)
                if a <= 0:
                    continue
                x1, y1 = P(*q)
                x0, y0 = P(*g)
                ln = math.hypot(x1 - x0, y1 - y0) or 1
                ux, uy = (x1 - x0) / ln, (y1 - y0) / ln
                L = 16 * SS
                d.line([(x1 - ux * L, y1 - uy * L), (x1, y1)], fill=INK + (int(240 * a),), width=int(3 * SS))
                d.polygon([(x1 + ux * 5 * SS, y1 + uy * 5 * SS), (x1 - uy * 4 * SS, y1 + ux * 4 * SS), (x1 + uy * 4 * SS, y1 - ux * 4 * SS)],
                          fill=INK + (int(240 * a),))
                # read back along the line to where it was shot from
                k = ramp(t, T["spuren"] + ph * 0.6, 0.9)
                if k > 0 and i % 3 == 0:
                    ex, ey = x1 - (x1 - x0) * k, y1 - (y1 - y0) * k
                    dashed(d, [(x1, y1), (ex, ey)], (118, 22, 16, 150), int(1.6 * SS), dash=7, gap=6)
            ka = ramp(t, T["spuren"] + 1.0, 0.5)
            for g in GUNS:
                x, y = P(*g)
                r = 10 * SS
                d.rectangle([x - r, y - r * 0.7, x + r, y + r * 0.7], fill=ROMAN + (int(240 * ka),), outline=PAPER + (int(230 * ka),), width=int(2 * SS))
            x, y = P(*GUNS[2])
            put(lay, label("römische Geschütze", 32, (118, 22, 16), F_ITAL, 0.03), x + 22 * SS, y, ka, "lm")
            fa = ramp(t, T["flug"], 0.4)
            if fa > 0:
                for j, (q, g, ph) in enumerate(bolts[::5]):
                    sp = ((t - T["flug"]) * 0.8 + ph) % 1.0
                    a0, a1 = P(*g), P(*q)
                    pts = []
                    for k in range(6):
                        s_ = max(0.0, sp - 0.1) + k * 0.02
                        if s_ > sp:
                            break
                        mx, my = (a0[0] + a1[0]) / 2, (a0[1] + a1[1]) / 2 - 60 * SS
                        u = 1 - s_
                        pts.append((u * u * a0[0] + 2 * u * s_ * mx + s_ * s_ * a1[0], u * u * a0[1] + 2 * u * s_ * my + s_ * s_ * a1[1]))
                    if len(pts) > 1:
                        d.line(pts, fill=(118, 22, 16, int(230 * fa)), width=int(3 * SS))
                x, y = P(10.112, 51.8375)
                put(lay, label("von unten den Hang hinauf", 36, (118, 22, 16), F_ITAL, 0.03), x, y, fa, "lm")
        return dict(dur=T["dur"], roman=lambda t: 0.0, draw=draw,
                    cam=Cam([(0.0, 10.093, 51.8355, 0.10), (T["dur"], 10.094, 51.836, 0.092)]))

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
        # optional close-up layers around the battlefield, used when the camera is narrower than the given
        # width in world pixels (fetch_dem.py ... 13 9.90 10.25 51.70 51.90 / 15 10.00 10.17 51.785 51.865)
        self.local = [(Layer(n, roman=False), full, soft) for n, full, soft in (("z13_harz", 140, 50), ("z15_harz", 55, 20))
                      if os.path.exists(os.path.join(ROOT, "geo", f"dem_{n}.npz"))]
        self.vec = Vec()
        self.tex = paper_texture()

    def frame(self, sc_, t):
        cx, cy, cw = sc_["cam"].at(t)
        ch = cw * H / W
        wb = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
        rks = {"9": sc_.get("roman9", lambda t: 0.0)(t), "235": sc_["roman"](t)}
        img = self.z9.view(wb, rks)
        # sharper relief when close in and inside the z10 layer
        b10 = self.z10.wbox()
        inside = wb[0] >= b10[0] and wb[1] >= b10[1] and wb[2] <= b10[2] and wb[3] <= b10[3]
        k10 = ease((2300 - cw) / 700) if inside else 0
        if k10 > 0:
            img = Image.blend(img, self.z10.view(wb, {}), k10)
        for lyr, full, soft in self.local:
            b = lyr.wbox()
            inside = wb[0] >= b[0] and wb[1] >= b[1] and wb[2] <= b[2] and wb[3] <= b[3]
            k = ease((full + soft - cw) / soft) if inside else 0
            if k > 0:
                img = Image.blend(img, lyr.view(wb, {}), k)
        a = np.asarray(img, np.float32) * self.tex
        img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        s = W * SS / cw

        def P(lon, lat):
            x, y = world(lon, lat)
            return (x - wb[0]) * s, (y - wb[1]) * s

        lay = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        rk = ease((cw - 80) / 100)  # Natural Earth lines are too coarse for close-ups: fade them out
        if rk > 0:
            for ln in self.vec.coast:
                d.line([P(*c) for c in ln], fill=(88, 70, 50, int(200 * rk)), width=int(1.8 * SS), joint="curve")
            for ln in self.vec.lakes:
                d.line([P(*c) for c in ln], fill=(88, 90, 82, int(160 * rk)), width=int(1.2 * SS))
            for ln, wd in self.vec.rivers:
                d.line([P(*c) for c in ln], fill=RIVER + (int(235 * rk),), width=int(wd * SS), joint="curve")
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
