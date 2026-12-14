#!/usr/bin/env python3
"""Animated parchment relief maps for the Alaska video (same look as the Harzhorn/Mauer maps).

  python3 tools/map_alaska.py M1_01 M1_02 ...      -> maps/<id>.mp4 (1920x1080, 30 fps)
  python3 tools/map_alaska.py M1_01 --still 2.5    -> build/<id>_still.png (one frame, for checking)

Relief: AWS Terrain Tiles (terrarium), cached in geo/tiles/. Coasts and borders: Natural Earth (geo/*.geojson).
Every view uses an equal-area projection (Lambert azimuthal), so size comparisons are true.
"""
import io, json, warnings
warnings.filterwarnings('ignore')
import io as _io, math, os, subprocess, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from pyproj import Transformer
from shapely.geometry import shape, Polygon, MultiPolygon, box
from shapely.ops import transform as stransform, unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BUILD = os.path.join(ROOT, "build")
TILES = os.path.join(ROOT, "geo", "tiles")
W, H, FPS = 1920, 1080, 30
Image.MAX_IMAGE_PIXELS = None

FONT_DIR = "/usr/share/fonts/opentype"
F_CAPS = f"{FONT_DIR}/linux-libertine/LinLibertine_RZ.otf"
F_BOLD = f"{FONT_DIR}/linux-libertine/LinLibertine_RB.otf"
F_ITAL = f"{FONT_DIR}/ebgaramond/EBGaramond12-Italic.otf"
INK = (52, 36, 22)
RED = (150, 30, 24)
RUS = (168, 40, 30)      # Russian America
USA = (40, 70, 128)      # United States
GOLD = (186, 136, 38)
SEA = (140, 160, 158)
PAPER = (240, 228, 196)
SEA_TXT = (70, 96, 104)


# ---------------------------------------------------------------- data
def load(name):
    return json.load(open(os.path.join(ROOT, "geo", f"{name}.geojson"), encoding="utf-8"))["features"]


_C = {}


def countries(res="50m"):
    if res not in _C:
        _C[res] = {f["properties"]["ADM0_A3"]: shape(f["geometry"]) for f in load(f"ne_{res}_admin_0_countries")}
    return _C[res]


def state(name):
    for f in load("ne_50m_admin_1_states_provinces"):
        if f["properties"]["name"] == name:
            return shape(f["geometry"])
    raise KeyError(name)


def polys(g):
    if g.is_empty:
        return []
    return [g] if g.geom_type == "Polygon" else [p for p in getattr(g, "geoms", []) if p.geom_type == "Polygon"]


# ---------------------------------------------------------------- elevation tiles
def tile(z, x, y):
    x %= 2 ** z
    p = os.path.join(TILES, str(z), str(x), f"{y}.png")
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        url = f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png"
        for k in range(4):
            try:
                data = urllib.request.urlopen(url, timeout=30).read()
                break
            except Exception:
                if k == 3:
                    raise
        open(p, "wb").write(data)
    a = np.asarray(Image.open(p).convert("RGB"), np.float32)
    return a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768


def dem_sample(lon, lat, z):
    """bilinear elevation (m) at lon/lat arrays from zoom-z terrarium tiles"""
    n = 2 ** z
    lat = np.clip(lat, -85, 85)
    fx = (lon + 180) / 360 * n * 256
    r = np.radians(lat)
    fy = (1 - np.log(np.tan(r) + 1 / np.cos(r)) / math.pi) / 2 * n * 256
    tx, ty = np.floor(fx / 256).astype(int) % n, np.floor(fy / 256).astype(int)
    need = sorted(set(zip(tx.ravel().tolist(), ty.ravel().tolist())))
    with ThreadPoolExecutor(16) as ex:
        tiles = dict(zip(need, ex.map(lambda t: tile(z, *t), need)))
    out = np.zeros(lon.shape, np.float32)
    px, py = fx - np.floor(fx / 256) * 256, fy - ty * 256
    for (x, y), a in tiles.items():
        m = (tx == x) & (ty == y)
        ax = np.pad(a, ((0, 1), (0, 1)), mode="edge")
        u, v = px[m], py[m]
        i, j = np.clip(u.astype(int), 0, 255), np.clip(v.astype(int), 0, 255)
        du, dv = u - i, v - j
        out[m] = (ax[j, i] * (1 - du) * (1 - dv) + ax[j, i + 1] * du * (1 - dv)
                  + ax[j + 1, i] * (1 - du) * dv + ax[j + 1, i + 1] * du * dv)
    return out


# ---------------------------------------------------------------- base maps
class Base:
    """a relief map in a Lambert azimuthal equal-area projection centred on (lon0, lat0)
    covering x0..x1 / y0..y1 metres, rendered at `width` pixels"""

    def __init__(self, name, lon0, lat0, x0, x1, y0, y1, width, z, res="50m"):
        self.name, self.x0, self.x1, self.y0, self.y1 = name, x0, x1, y0, y1
        self.w = width
        self.h = int(round(width * (y1 - y0) / (x1 - x0)))
        self.mpp = (x1 - x0) / width
        crs = f"+proj=laea +lat_0={lat0} +lon_0={lon0} +datum=WGS84 +units=m"
        self.fwd = Transformer.from_crs("EPSG:4326", crs, always_xy=True)
        self.inv = Transformer.from_crs(crs, "EPSG:4326", always_xy=True)
        self.res, self.z = res, z
        p = os.path.join(BUILD, f"base_{name}.png")
        if "--rebuild" in sys.argv or not os.path.exists(p):
            print(f"building base {name} {self.w}x{self.h} ...", flush=True)
            os.makedirs(BUILD, exist_ok=True)
            self.build(p)
        self.img = Image.open(p).convert("RGB")

    def px(self, lon, lat):
        x, y = self.fwd.transform(lon, lat)
        return (x - self.x0) / self.mpp, (self.y1 - y) / self.mpp

    def geom_px(self, g):
        return stransform(lambda x, y, z=None: self.px(np.asarray(x), np.asarray(y)), g)

    def land_polys(self):
        """all land polygons near the view (clipped in lon/lat, so the far side of the globe is never projected)"""
        if hasattr(self, "_lp"):
            return self._lp
        lon0, lat0 = self.inv.transform((self.x0 + self.x1) / 2, (self.y0 + self.y1) / 2)
        half = math.degrees(max(self.x1 - self.x0, self.y1 - self.y0) / 6.37e6) * 0.9 + 8
        dlon = min(170, half / max(0.15, math.cos(math.radians(min(85, lat0 + half / 2)))))
        la0, la1 = max(-89, lat0 - half), min(89, lat0 + half)
        boxes = []
        for sh in (-360, 0, 360):
            lo, hi = lon0 - dlon + sh, lon0 + dlon + sh
            lo, hi = max(lo, -180), min(hi, 180)
            if lo < hi:
                boxes.append(box(lo, la0, hi, la1))
        clip = unary_union(boxes)
        out = []
        for g in countries(self.res).values():
            if not g.intersects(clip):
                continue
            for p in polys(g.intersection(clip).buffer(0)):
                q = self.geom_px(p)
                if q.is_valid and not q.is_empty:
                    out.append(q)
        self._lp = out
        return out

    def raster(self, pgeoms, scale=1):
        m = Image.new("L", (self.w * scale, self.h * scale), 0)
        d = ImageDraw.Draw(m)
        for g in pgeoms:
            for p in polys(g):
                d.polygon([(x * scale, y * scale) for x, y in p.exterior.coords], fill=255)
                for i in p.interiors:
                    d.polygon([(x * scale, y * scale) for x, y in i.coords], fill=0)
        if scale > 1:
            m = m.resize((self.w, self.h), Image.LANCZOS)
        return np.asarray(m, np.float32) / 255

    def build(self, out):
        from scipy.ndimage import gaussian_filter
        xs = self.x0 + (np.arange(self.w) + 0.5) * self.mpp
        ys = self.y1 - (np.arange(self.h) + 0.5) * self.mpp
        X, Y = np.meshgrid(xs, ys)
        lon, lat = self.inv.transform(X, Y)
        dem = np.zeros((self.h, self.w), np.float32)
        step = 512
        for r in range(0, self.h, step):  # in strips, so memory stays small
            dem[r:r + step] = dem_sample(lon[r:r + step], lat[r:r + step], self.z)
        landf = gaussian_filter(self.raster(self.land_polys(), 2), 0.7)
        cell = self.mpp
        sig = max(0.8, 1.6 * 2000 / cell) if cell < 2000 else 1.0
        ex = float(np.clip(cell / 120, 3, 40))
        zz = gaussian_filter(np.maximum(dem, 0), sig) * ex
        gy, gx = np.gradient(zz, cell)
        slope = np.arctan(np.hypot(gx, gy))
        aspect = np.arctan2(-gx, gy)
        az, alt = math.radians(360 - 315 + 90), math.radians(42)
        hs = np.clip(math.sin(alt) * np.cos(slope) + math.cos(alt) * np.sin(slope) * np.cos(az - aspect), 0, 1)
        shade = 1 + (hs - math.sin(alt)) * 0.95
        stops = [(0, (229, 216, 178)), (150, (224, 208, 166)), (400, (211, 190, 147)), (800, (194, 170, 128)),
                 (1500, (176, 154, 118)), (2500, (196, 186, 170)), (4500, (238, 236, 230))]
        e = np.clip(dem, 0, 4500)
        col = np.stack([np.interp(e, [s[0] for s in stops], [s[1][k] for s in stops]) for k in range(3)], -1)
        col = col * shade[..., None]
        depth = np.clip(-dem / 4000, 0, 1)
        near = gaussian_filter(landf, max(2, 60000 / cell))
        sea = np.array(SEA, np.float32)[None, None, :] * (1.06 - 0.16 * depth[..., None]) \
            * (1 + 0.08 * np.clip(near * 3, 0, 1))[..., None]
        img = col * landf[..., None] + sea * (1 - landf[..., None])
        rng = np.random.default_rng(3)  # paper grain
        img *= (1 + gaussian_filter(rng.normal(0, 1, (self.h, self.w)), 1.2)[..., None] * 0.035)
        im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
        # coastline in ink
        d = ImageDraw.Draw(im)
        lw = max(1, int(round(self.w / 2600)))
        land = unary_union([g.buffer(0.8) for g in self.land_polys()]).buffer(-0.8)
        frame = box(-2, -2, self.w + 2, self.h + 2)
        for p in polys(land):
            if p.area < (3 * lw) ** 2:
                continue
            for ring in [p.exterior] + list(p.interiors):
                ln = ring.intersection(frame)
                for part in getattr(ln, "geoms", [ln]):
                    if part.geom_type == "LineString" and len(part.coords) > 1:
                        d.line(list(part.coords), fill=(92, 72, 50), width=lw, joint="curve")
        im.save(out)

    def view(self, cx, cy, span):
        """frame centred on base pixel (cx, cy), `span` base pixels wide"""
        span = min(span, self.w, self.h * W / H)
        hh = span * H / W
        cx = min(max(cx, span / 2), self.w - span / 2)
        cy = min(max(cy, hh / 2), self.h - hh / 2)
        b = (cx - span / 2, cy - hh / 2, cx + span / 2, cy + hh / 2)
        return self.img.resize((W, H), Image.LANCZOS, box=b), b


# ---------------------------------------------------------------- drawing helpers
def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def ramp(t, t0, d=0.5):
    return ease((t - t0) / d) if d > 0 else float(t >= t0)


_lab = {}


def label(text, size, color=INK, font=F_CAPS, tracking=0.14, halo=PAPER):
    key = (text, size, color, font, tracking, halo)
    if key in _lab:
        return _lab[key]
    f = ImageFont.truetype(font, size)
    probe = ImageDraw.Draw(Image.new("L", (8, 8)))
    widths = [probe.textlength(c, font=f) for c in text]
    tw = int(sum(widths) + tracking * size * (len(text) - 1)) + size
    im = Image.new("RGBA", (tw, int(size * 1.6)), (0, 0, 0, 0))
    m = Image.new("L", im.size, 0)
    dm = ImageDraw.Draw(m)
    x = size / 2
    for c, w in zip(text, widths):
        dm.text((x, size * 0.25), c, font=f, fill=255)
        x += w + tracking * size
    if halo:
        hm = m.filter(ImageFilter.MaxFilter(max(3, size // 8 * 2 + 1))).filter(ImageFilter.GaussianBlur(size / 10))
        im.paste(Image.new("RGBA", im.size, halo + (200,)), (0, 0), hm)
    im.paste(Image.new("RGBA", im.size, color + (255,)), (0, 0), m)
    _lab[key] = im
    return im


def put(lay, im, x, y, alpha, anchor="mm"):
    if alpha <= 0:
        return
    if alpha < 1:
        im = im.copy()
        im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    ox = {"l": 0, "m": im.width / 2, "r": im.width}[anchor[0]]
    oy = {"t": 0, "m": im.height / 2, "b": im.height}[anchor[1]]
    lay.alpha_composite(im, (int(x - ox), int(y - oy)))


def pin(d, x, y, t, t0, r=14, col=RED):
    a = ramp(t, t0, 0.35)
    if a <= 0:
        return
    k = 1 + 0.6 * (1 - ease((t - t0) / 0.35))
    rr = r * k
    d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=col + (int(235 * a),), outline=(250, 240, 220, int(255 * a)), width=4)
    if t > t0 + 0.35:  # gentle pulse ring
        ph = ((t - t0 - 0.35) % 1.6) / 1.6
        R = r + 40 * ph
        d.ellipse([x - R, y - R, x + R, y + R], outline=col + (int(170 * (1 - ph) * a),), width=3)


def fill_geom(lay, geom, color, alpha, outline=None, width=4):
    if alpha <= 0:
        return
    m = Image.new("L", (W, H), 0)
    dm = ImageDraw.Draw(m)
    for p in polys(geom):
        dm.polygon(list(p.exterior.coords), fill=255)
        for i in p.interiors:
            dm.polygon(list(i.coords), fill=0)
    ov = Image.new("RGBA", (W, H), color + (0,))
    ov.putalpha(m.point(lambda v: int(v * alpha)))
    if outline:
        d = ImageDraw.Draw(ov)
        for p in polys(geom):
            d.line(list(p.exterior.coords), fill=outline + (int(255 * min(1, alpha * 2)),), width=width, joint="curve")
    lay.alpha_composite(ov)


def to_frame(g, b):
    """base-pixel geometry -> frame pixels for the view box b"""
    sx, sy = W / (b[2] - b[0]), H / (b[3] - b[1])
    return stransform(lambda x, y, z=None: ((np.asarray(x) - b[0]) * sx, (np.asarray(y) - b[1]) * sy), g)


def fpt(base, b, lon, lat):
    x, y = base.px(lon, lat)
    return (x - b[0]) * W / (b[2] - b[0]), (y - b[1]) * H / (b[3] - b[1])


def write(frames_fn, dur, out):
    os.makedirs(os.path.dirname(out), exist_ok=True)
    n = int(round(dur * FPS))
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "16",
                          "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frames_fn(i / FPS).convert("RGB").tobytes())
    p.stdin.close()
    p.wait()
    print("wrote", out, f"{dur:.2f}s", flush=True)


def lerp(a, b, k):
    return a + (b - a) * k


# ---------------------------------------------------------------- bases
_B = {}


def base(key):
    if key in _B:
        return _B[key]
    if key == "pacific":   # North Pacific: Asia, Alaska, North America
        b = Base("pacific", -150, 58, -4.4e6, 4.4e6, -2.7e6, 2.55e6, 5600, 5)
    elif key == "alaska_p":  # Alaska, same projection as "pacific" (for the zoom in M1_01)
        b = Base("alaska_p", -150, 58, -1.6e6, 1.7e6, -0.9e6, 1.35e6, 4800, 6)
    elif key == "sitka_p":   # south-east Alaska, same projection as "pacific"
        X, Y = Transformer.from_crs("EPSG:4326", "+proj=laea +lat_0=58 +lon_0=-150 +datum=WGS84 +units=m",
                                    always_xy=True).transform(-135.6, 57.3)
        b = Base("sitka_p", -150, 58, X - 4.2e5, X + 4.2e5, Y - 2.4e5, Y + 2.4e5, 3840, 8, res="10m")
    elif key == "alaska":  # Alaska with Yukon / British Columbia
        b = Base("alaska", -152, 62, -1.75e6, 1.95e6, -1.25e6, 1.0e6, 4800, 6)
    elif key == "sitka":   # south-east Alaska, Sitka
        b = Base("sitka", -136, 57.5, -3.2e5, 3.2e5, -1.9e5, 1.7e5, 3840, 8, res="10m")
    elif key == "bering":  # Bering Strait
        b = Base("bering", -169.5, 65.8, -2.3e5, 2.3e5, -1.4e5, 1.2e5, 3840, 8, res="10m")
    else:
        raise KeyError(key)
    _B[key] = b
    return b


def alaska_geom():
    return state("Alaska")


# ---------------------------------------------------------------- the maps
def layered(layers, mb):
    """render the metre box mb=(x0, y0, x1, y1) (y up) from same-projection layers, coarse -> fine,
    fading in each finer layer once the box sits well inside it"""
    im = None
    for L in layers:
        if mb[0] < L.x0 or mb[2] > L.x1 or mb[1] < L.y0 or mb[3] > L.y1:
            continue
        cover = min((L.x1 - L.x0) / (mb[2] - mb[0]), (L.y1 - L.y0) / (mb[3] - mb[1]))
        a = 1.0 if im is None else max(0.0, min(1.0, (cover - 1.15) / 0.5))
        if a <= 0:
            continue
        b = ((mb[0] - L.x0) / L.mpp, (L.y1 - mb[3]) / L.mpp, (mb[2] - L.x0) / L.mpp, (L.y1 - mb[1]) / L.mpp)
        img = L.img.resize((W, H), Image.LANCZOS, box=b)
        im = img if im is None or a >= 1 else Image.blend(im, img, a)
    return im


def m1_01(dur):
    """North Pacific -> zoom to Alaska -> Sitka pin (all layers in one projection)"""
    P, A, S = base("pacific"), base("alaska_p"), base("sitka_p")
    fwd = P.fwd
    sx, sy = fwd.transform(-135.33, 57.05)
    ax, ay = fwd.transform(-150, 63)
    c0 = ((P.x0 + P.x1) / 2, (P.y0 + P.y1) / 2)
    w0, w1 = (P.x1 - P.x0) * 0.97, 5.6e5
    L_RU, L_AK, L_PAC = label("RUSSLAND", 58), label("ALASKA", 64), label("PAZIFISCHER OZEAN", 48, SEA_TXT, F_ITAL, 0.08)
    L_CA = label("KANADA", 50)
    L_SITKA = label("Sitka", 70, INK, F_BOLD, 0.04)

    def frame(t):
        k = ease(t / (dur * 0.74))
        wm = math.exp(lerp(math.log(w0), math.log(w1), k))
        kc = ease(min(1, k * 1.25))
        cx = lerp(c0[0], lerp(ax, sx, 0.8), kc) if k < 1 else sx
        cy = lerp(c0[1], lerp(ay, sy, 0.8), kc)
        cx, cy = lerp(cx, sx, k ** 3), lerp(cy, sy + 0.04e6, k ** 3)
        hm = wm * H / W
        mb = (cx - wm / 2, cy - hm / 2, cx + wm / 2, cy + hm / 2)
        im = layered([P, A, S], mb)
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)

        def fp(lon, lat):
            X, Y = fwd.transform(lon, lat)
            return (X - mb[0]) / wm * W, (mb[3] - Y) / hm * H
        a0 = 1 - ramp(t, dur * 0.3, 0.6)
        put(lay, L_PAC, *fp(-160, 47), a0)
        put(lay, L_RU, *fp(160, 64), a0)
        put(lay, L_CA, *fp(-118, 58), a0)
        put(lay, L_AK, *fp(-152, 64.5), ramp(t, 0.4, 0.6) * (1 - ramp(t, dur * 0.55, 0.5)))
        x, y = fp(-135.33, 57.05)
        pin(d, x, y, t, dur * 0.74, 16)
        put(lay, L_SITKA, x - 34, y, ramp(t, dur * 0.78, 0.5), "rm")
        return lay
    return frame


def m1_02(dur):
    """Alaska: Russian -> sold to the USA"""
    A = base("alaska")
    ak = A.geom_px(alaska_geom())
    L1, L2 = label("RUSSISCH-AMERIKA", 66, (250, 238, 214), F_CAPS, 0.12, None), label("USA", 80, (250, 238, 214), F_CAPS, 0.2, None)
    L3 = label("1867", 60, INK, F_BOLD, 0.06)
    cx, cy = A.px(-152, 63.5)

    def frame(t):
        im, b = A.view(*A.px(-150, 62), A.w * lerp(0.98, 0.9, ease(t / dur)))
        lay = im.convert("RGBA")
        g = to_frame(ak, b)
        k = ramp(t, dur * 0.42, 0.5)
        fill_geom(lay, g, RUS, 0.5 * (1 - k), RUS, 4)
        fill_geom(lay, g, USA, 0.5 * k, USA, 4)
        x, y = fpt(A, b, -153, 64.5)
        put(lay, L1, x, y, 1 - k)
        put(lay, L2, x, y, k)
        put(lay, L3, *fpt(A, b, -152.8, 62.9), k)
        return lay
    return frame


def m1_03(dur, count_at=(0.35, 0.85, 1.35, 1.85, 2.35)):
    """five Germanys fit into Alaska (equal-area projection, so the sizes are true)"""
    A = base("alaska")
    ak = A.geom_px(alaska_geom())
    de = countries("50m")["DEU"]
    c = de.centroid
    # Germany projected around its own centre, then moved to target positions inside Alaska
    tr = Transformer.from_crs("EPSG:4326", f"+proj=laea +lat_0={c.y} +lon_0={c.x} +datum=WGS84 +units=m", always_xy=True)
    de_m = stransform(lambda x, y, z=None: tr.transform(x, y), de)
    targets = [(-159.8, 68.1), (-147.8, 67.0), (-160.5, 61.4), (-151.2, 60.3), (-140.1, 62.6)]
    shapes = []
    for lon, lat in targets:
        X, Y = A.fwd.transform(lon, lat)
        shapes.append(stransform(lambda x, y, z=None: ((np.asarray(x) + X - A.x0) / A.mpp, (A.y1 - (np.asarray(y) + Y)) / A.mpp), de_m))
    L_DE = label("DEUTSCHLAND", 24, (250, 238, 214), F_CAPS, 0.1, None)
    font = ImageFont.truetype(F_BOLD, 150)

    def frame(t):
        im, b = A.view(*A.px(-151, 62.5), A.w * 0.86)
        lay = im.convert("RGBA")
        fill_geom(lay, to_frame(ak, b), USA, 0.18, USA, 4)
        n = 0
        for i, s in enumerate(shapes):
            a = ramp(t, count_at[i], 0.3)
            if a > 0:
                n = i + 1
                g = to_frame(s, b)
                fill_geom(lay, g, (190, 60, 40), 0.42 * a, (120, 30, 20), 3)
                cc = g.centroid
                put(lay, L_DE, cc.x, cc.y, a)
        if n:
            d = ImageDraw.Draw(lay)
            txt = f"× {n}"
            d.text((W - 140, 150), txt, font=font, fill=INK + (255,), anchor="ra",
                   stroke_width=6, stroke_fill=PAPER + (220,))
        return lay
    return frame


def m1_04(dur):
    """Bering Strait: Russia and Alaska only a few kilometres apart"""
    B = base("bering")
    L_RU, L_US = label("RUSSLAND", 64), label("ALASKA (USA)", 64)
    L_STR = label("Beringstraße", 52, SEA_TXT, F_ITAL, 0.06)
    L_KM = label("rund 82 km", 58, RED, F_BOLD, 0.04)
    L_DIO = label("Diomedes-Inseln", 40, INK, F_ITAL, 0.04)
    a_pt, b_pt = (-169.70, 66.08), (-168.09, 65.64)   # Cape Dezhnev .. Cape Prince of Wales

    def frame(t):
        im, b = B.view(*B.px(-169.3, 65.85), B.w * lerp(0.96, 0.84, ease(t / dur)))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        put(lay, L_RU, *fpt(B, b, -172.4, 66.45), ramp(t, 0.2, 0.5))
        put(lay, L_US, *fpt(B, b, -166.3, 65.05), ramp(t, 0.5, 0.5))
        put(lay, L_STR, *fpt(B, b, -169.9, 65.25), ramp(t, 0.8, 0.5))
        p, q = fpt(B, b, *a_pt), fpt(B, b, *b_pt)
        k = ramp(t, 1.4, 1.0)
        if k > 0:
            e = (lerp(p[0], q[0], k), lerp(p[1], q[1], k))
            for dx in range(0, 1):
                d.line([p, e], fill=RED + (255,), width=6)
            for pt in (p,) + ((q,) if k >= 1 else ()):
                d.ellipse([pt[0] - 9, pt[1] - 9, pt[0] + 9, pt[1] + 9], fill=RED + (255,))
        put(lay, L_KM, (p[0] + q[0]) / 2, (p[1] + q[1]) / 2 - 60, ramp(t, 2.3, 0.5))
        put(lay, L_DIO, *fpt(B, b, -169.12, 65.77), ramp(t, 2.8, 0.5), "rm")
        return lay
    return frame


MAPS = {"M1_01": (m1_01, 5.6), "M1_02": (m1_02, 3.3), "M1_03": (m1_03, 3.8), "M1_04": (m1_04, 6.0)}

if __name__ == "__main__":
    ids = [a for a in sys.argv[1:] if a.startswith("M")]
    still = float(sys.argv[sys.argv.index("--still") + 1]) if "--still" in sys.argv else None
    for mid in ids:
        fn, dur = MAPS[mid]
        f = fn(dur)
        if still is not None:
            p = os.path.join(BUILD, f"{mid}_still.png")
            f(still).convert("RGB").save(p)
            print("wrote", p)
        else:
            write(f, dur, os.path.join(ROOT, "maps", f"{mid}.mp4"))
