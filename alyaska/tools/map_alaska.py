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
        dem[lat > 84.5] = np.minimum(dem[lat > 84.5], -3000)  # no tile data at the pole: plain deep sea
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
LABEL_SCALE = 1.22   # larger, crisper labels (readable on phones)


def label(text, size, color=INK, font=F_CAPS, tracking=0.14, halo=PAPER):
    key = (text, size, color, font, tracking, halo)
    if key in _lab:
        return _lab[key]
    size = int(round(size * LABEL_SCALE))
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
        im.paste(Image.new("RGBA", im.size, halo + (235,)), (0, 0), hm)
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
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "10",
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
    elif key == "eurasia":  # St Petersburg .. Siberia .. Bering Strait (Teil 2)
        b = Base("eurasia", 120, 66, -4.0e6, 3.9e6, -3.0e6, 3.3e6, 5600, 5)
    elif key == "kambering":  # Kamchatka .. Bering Strait .. western Alaska
        b = Base("kambering", -178, 61, -1.9e6, 1.9e6, -1.0e6, 1.3e6, 4800, 6)
    elif key == "strait":  # Bering Strait, close (Bering's turn in 1728)
        b = Base("strait", -169, 66.4, -3.4e5, 3.4e5, -2.3e5, 2.1e5, 3840, 8, res="10m")
    elif key == "commander":  # Kamchatka east coast .. Commander Islands (Teil 4)
        b = Base("commander", 163.5, 54.2, -4.4e5, 3.6e5, -2.5e5, 2.0e5, 3840, 8, res="10m")
    elif key == "germany":
        b = Base("germany", 10.4, 51.1, -7.0e5, 7.0e5, -4.6e5, 4.6e5, 3840, 7, res="10m")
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
        x_, y_ = fpt(B, b, -166.3, 65.05)
        put(lay, L_US, min(x_, W - 40 - L_US.width / 2), y_, ramp(t, 0.5, 0.5))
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


# ---------------------------------------------------------------- Teil 2 helpers
from pyproj import Geod
_G = Geod(ellps="WGS84")


def geoline(pts, n=40):
    """lon/lat polyline densified along great circles"""
    out = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        mid = _G.npts(a[0], a[1], b[0], b[1], n)
        out += [((x + 540) % 360 - 180, y) for x, y in mid] + [b]
    return out


def partial(line, k):
    """first fraction k (0..1) of a pixel polyline, by length"""
    if k <= 0:
        return []
    seg = [math.dist(a, b) for a, b in zip(line, line[1:])]
    tot, goal, acc, out = sum(seg), sum(seg) * min(1, k), 0.0, [line[0]]
    for (a, b), l in zip(zip(line, line[1:]), seg):
        if acc + l >= goal:
            f = (goal - acc) / l if l else 0
            out.append((lerp(a[0], b[0], f), lerp(a[1], b[1], f)))
            return out
        out.append(b)
        acc += l
    return out


def dashed(d, line, col, width, dash=22, gap=14):
    pos, on = 0.0, True
    for a, b in zip(line, line[1:]):
        l = math.dist(a, b)
        t = 0.0
        while t < l:
            step = min((dash if on else gap) - pos, l - t)
            if on:
                p = (lerp(a[0], b[0], t / l), lerp(a[1], b[1], t / l))
                q = (lerp(a[0], b[0], (t + step) / l), lerp(a[1], b[1], (t + step) / l))
                d.line([p, q], fill=col, width=width)
            t += step
            pos += step
            if pos >= (dash if on else gap) - 1e-6:
                pos, on = 0.0, not on


def fog(lay, pts_px, alpha, blur=40, col=(226, 222, 212)):
    """soft fog/unknown-land wash over a pixel polygon"""
    if alpha <= 0:
        return
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon(pts_px, fill=int(255 * alpha))
    m = m.filter(ImageFilter.GaussianBlur(blur))
    ov = Image.new("RGBA", (W, H), col + (0,))
    ov.putalpha(m)
    lay.alpha_composite(ov)


def arrowhead(d, a, b, col, size=26):
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    pts = [b, (b[0] - size * math.cos(ang - 0.45), b[1] - size * math.sin(ang - 0.45)),
           (b[0] - size * math.cos(ang + 0.45), b[1] - size * math.sin(ang + 0.45))]
    d.polygon(pts, fill=col)


AMERICA_FOG = [(-169.6, 65.3), (-168.0, 68.6), (-166, 71.5), (-150, 72.5), (-125, 72), (-125, 48), (-160, 52),
               (-166, 53.5), (-168.5, 60), (-170.5, 63.8)]


def view_lonlat(B, lon, lat, frac):
    return B.view(*B.px(lon, lat), B.w * frac)


def view_m(B, X, Y, frac):
    """view centred on projected metres (X, Y)"""
    return B.view((X - B.x0) / B.mpp, (B.y1 - Y) / B.mpp, B.w * frac)


def m2_01(dur):
    """1725: Siberia to its eastern end -- are Asia and America joined? (America still unknown)"""
    E = base("eurasia")
    L_SPB, L_SIB = label("Sankt Petersburg", 46, INK, F_BOLD, 0.04), label("SIBIRIEN", 78, INK, F_CAPS, 0.3)
    L_AM, L_AS = label("AMERIKA ?", 60, (120, 110, 96), F_CAPS, 0.16, None), label("ASIEN", 60)
    Q = label("?", 150, RED, F_BOLD, 0, PAPER)
    bridge = [(-173.5, 64.6), (-171.5, 66.8), (-168, 66.4), (-164.5, 66.8), (-163.6, 64.9), (-167.5, 64.2)]

    def frame(t):
        k = ease((t - 0.6) / 2.6)
        X0, Y0 = E.fwd.transform(62, 60)
        X1, Y1 = E.fwd.transform(-170.5, 65.6)
        im, b = view_m(E, lerp(X0, X1, k), lerp(Y0, Y1, k), math.exp(lerp(math.log(0.62), math.log(0.16), k)))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        fog(lay, [fpt(E, b, *p) for p in geoline(AMERICA_FOG, 6)], 0.82, 60)
        x, y = fpt(E, b, 30.3, 59.9)
        pin(d, x, y, t, 0.1, 12)
        put(lay, L_SPB, x + 22, y - 30, ramp(t, 0.3, 0.4) * (1 - ramp(t, 1.4, 0.5)), "lm")
        put(lay, L_SIB, *fpt(E, b, 105, 63), ramp(t, 0.6, 0.5) * (1 - ramp(t, 2.2, 0.6)))
        put(lay, L_AS, *fpt(E, b, 172, 66.5), ramp(t, 2.6, 0.5))
        put(lay, L_AM, *fpt(E, b, -156, 65.5), ramp(t, 2.9, 0.5))
        kb = ramp(t, 3.2, 0.6) * (1 - ramp(t, 5.9, 0.6))   # "Hängen sie zusammen?"
        if kb > 0:  # a hypothetical land bridge, drawn as a thick hatched band
            br = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            db = ImageDraw.Draw(br)
            pts = [fpt(E, b, *p) for p in geoline([(-169.9, 66.05), (-168.1, 65.62)], 6)]
            db.line(pts, fill=(196, 168, 120, int(235 * kb)), width=70, joint="curve")
            for p_ in (pts[0], pts[-1]):
                db.ellipse([p_[0] - 35, p_[1] - 35, p_[0] + 35, p_[1] + 35], fill=(196, 168, 120, int(235 * kb)))
            lay.alpha_composite(br)
            dashed(d, pts, (110, 80, 50, int(255 * kb)), 4)
        put(lay, Q, *fpt(E, b, -168.8, 65.6), ramp(t, 6.2, 0.4))   # "Oder liegt Meer dazwischen?"
        return lay
    return frame


ROUTE1 = [(30.3, 59.9), (49.7, 58.6), (68.25, 58.2), (92.1, 58.4), (103.7, 56.8), (129.7, 62.0), (143.2, 59.4),
          (156.1, 52.9), (162.4, 56.3)]


def m2_02(dur):
    """Bering's journey across Siberia: St Petersburg -> Yakutsk -> Okhotsk -> Kamchatka"""
    E = base("eurasia")
    line = geoline(ROUTE1, 30)
    labs = [(30.3, 59.9, "Sankt Petersburg", "lm", (20, -32)), (129.7, 62.0, "Jakutsk", "lm", (18, -30)),
            (143.2, 59.4, "Ochotsk", "lm", (16, -26)), (159, 54.5, "Kamtschatka", "rm", (-60, 80))]
    L = [label(t, 40, INK, F_BOLD, 0.04) for *_, t, _, _ in labs]
    stops = [0.0, 0.62, 0.74, 0.9]

    def frame(t):
        im, b = view_m(E, -0.35e6, 1.0e6, lerp(0.99, 0.95, ease(t / dur)))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        k = ease((t - 0.3) / (dur - 0.9))
        px = [fpt(E, b, *p) for p in line]
        pl = partial(px, k)
        if len(pl) > 1:
            dashed(d, pl, RED + (255,), 6)
            hx, hy = pl[-1]
            d.ellipse([hx - 9, hy - 9, hx + 9, hy + 9], fill=RED + (255,))
        for (lon, lat, txt, anc, off), im_l, s0 in zip(labs, L, stops):
            if k >= s0 - 1e-3:
                x, y = fpt(E, b, lon, lat)
                d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=INK + (255,))
                put(lay, im_l, x + off[0], y + off[1], ramp(k, s0, 0.08) if s0 else ramp(t, 0.1, 0.4), anc)
        return lay
    return frame


VOYAGE = [(162.4, 56.3), (164.5, 57.8), (168.5, 59.9), (173.5, 61.3), (179.0, 62.0), (-176.5, 62.9),
          (-172.8, 63.7), (-171.8, 64.9), (-170.2, 65.7), (-169.2, 66.4), (-168.2, 67.3)]


def m2_03(dur):
    """summer 1728: Bering sails north round the eastern tip of Asia; America hidden in fog"""
    K = base("kambering")
    line = geoline(VOYAGE, 12)
    L_K, L_T = label("KAMTSCHATKA", 50), label("TSCHUKOTKA", 50)
    L_AM = label("AMERIKA ?", 56, (120, 110, 96), F_CAPS, 0.16, None)
    L_SH = label("1728", 56, INK, F_BOLD, 0.06)

    def frame(t):
        k = ease(t / dur)
        im, b = view_lonlat(K, lerp(-176, -172, k), lerp(61.5, 63.5, k), lerp(0.9, 0.62, k))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        fog(lay, [fpt(K, b, *p) for p in geoline(AMERICA_FOG, 6)], 0.86, 28)
        put(lay, L_K, *fpt(K, b, 160.5, 57.5), ramp(t, 0.1, 0.5))
        put(lay, L_T, *fpt(K, b, 174, 66.2), ramp(t, 0.6, 0.5))
        put(lay, L_AM, *fpt(K, b, -159, 64.5), ramp(t, 1.0, 0.6))
        px = [fpt(K, b, *p) for p in line]
        pl = partial(px, ease((t - 0.2) / (dur * 0.88)))
        if len(pl) > 1:
            dashed(d, pl, RED + (255,), 6)
            hx, hy = pl[-1]
            d.ellipse([hx - 10, hy - 10, hx + 10, hy + 10], fill=RED + (255,), outline=(250, 240, 220, 255), width=3)
            put(lay, L_SH, hx - 30, hy + 50, ramp(t, 0.4, 0.5), "rm")
        return lay
    return frame


def m2_04(dur):
    """the turn: Bering heads back south in fog -- America only a few dozen km away"""
    S = base("strait")
    up = geoline([(-171.8, 64.9), (-170.2, 65.7), (-169.2, 66.4), (-168.2, 67.3)], 10)
    back = geoline([(-168.2, 67.3), (-169.6, 66.5), (-170.6, 65.6)], 10)
    L_AM = label("AMERIKA", 60, (110, 100, 86), F_CAPS, 0.2, None)
    L_KM = label("≈ 40 km", 54, RED, F_BOLD, 0.04)
    L_NEB = label("Nebel", 48, (110, 104, 96), F_ITAL, 0.06, None)

    def frame(t):
        im, b = view_lonlat(S, -168.6, 66.2, lerp(0.97, 0.88, ease(t / dur)))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        drift = 30 * math.sin(t * 0.8)
        fog(lay, [(x + drift, y) for x, y in (fpt(S, b, *p) for p in geoline(AMERICA_FOG, 8))], 0.88, 45)
        put(lay, L_AM, *fpt(S, b, -165.6, 66.0), 0.9)
        put(lay, L_NEB, *fpt(S, b, -166.3, 65.3), 0.9)
        u = [fpt(S, b, *p) for p in up]
        dashed(d, u, RED + (230,), 6)
        bk = partial([fpt(S, b, *p) for p in back], ease((t - 0.6) / 2.6))
        if len(bk) > 1:
            dashed(d, bk, RED + (255,), 6)
        hx, hy = (bk or u)[-1]
        d.ellipse([hx - 10, hy - 10, hx + 10, hy + 10], fill=RED + (255,), outline=(250, 240, 220, 255), width=3)
        kk = ramp(t, 2.2, 0.7)   # distance to the hidden coast
        if kk > 0:
            p, q = fpt(S, b, -169.25, 66.0), fpt(S, b, -168.1, 65.7)
            e = (lerp(p[0], q[0], kk), lerp(p[1], q[1], kk))
            d.line([p, e], fill=RED + (255,), width=4)
            put(lay, L_KM, (p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + 52, ramp(t, 2.8, 0.4))
        return lay
    return frame


def m2_05(dur):
    """the strait named after him"""
    S = base("strait")
    L_ST = label("BERINGSTRASSE", 80, SEA_TXT, F_CAPS, 0.22, PAPER)
    L_RU, L_US = label("ASIEN", 58), label("AMERIKA", 58)

    def frame(t):
        im, b = view_lonlat(S, -168.9, 66.1, lerp(0.9, 0.8, ease(t / dur)))
        lay = im.convert("RGBA")
        put(lay, L_RU, *fpt(S, b, -172.3, 66.9), ramp(t, 0.1, 0.5))
        put(lay, L_US, *fpt(S, b, -165.2, 65.4), ramp(t, 0.3, 0.5))
        x, y = fpt(S, b, -168.95, 65.95)
        put(lay, L_ST, x, y - 14 * (1 - ramp(t, 0.9, 0.8)), ramp(t, 0.9, 0.8))
        return lay
    return frame


def m2_06(dur):
    """Great Northern Expedition: map all of Siberia's coast, find the way to Japan and America"""
    E = base("eurasia")
    ru = max(polys(countries("50m")["RUS"]), key=lambda g: g.area)
    ring = list(ru.exterior.coords)
    best, cur = [], []
    for lon_, lat_ in ring + ring:   # longest run of the ring along the Arctic coast
        if lat_ >= 66.0 and 40 <= lon_ <= 180:
            cur.append((lon_, lat_))
            if len(cur) > len(best):
                best = list(cur)
        else:
            cur = []
    coast = best[: len(ring)]
    if coast and coast[0][0] > coast[-1][0]:
        coast = coast[::-1]
    to_jp = geoline([(143.2, 59.4), (147, 52), (143, 44.5)], 15)
    to_am = geoline([(158.7, 53.0), (164, 55.0), (169, 58.2)], 15)
    L_JP, L_AM = label("JAPAN", 54, INK, F_CAPS, 0.2), label("AMERIKA", 54, INK, F_CAPS, 0.2)

    def frame(t):
        im, b = view_m(E, 0.0, -0.55e6, lerp(1.0, 0.96, ease(t / dur)))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        pc = partial([fpt(E, b, *p) for p in coast], ease((t - 0.1) / 2.5))
        if len(pc) > 1:
            d.line(pc, fill=GOLD + (255,), width=7, joint="curve")
        pl = partial([fpt(E, b, *p) for p in to_jp], ease((t - 2.9) / 1.0))
        if len(pl) > 2:
            dashed(d, pl, RED + (255,), 7)
            arrowhead(d, pl[-3], pl[-1], RED + (255,), 30)
        put(lay, L_JP, *fpt(E, b, 141, 42.5), ramp(t, 3.6, 0.4))
        # America lies beyond the right edge (east): arrow from Kamchatka towards it
        P = fpt(E, b, 159.6, 54.0)
        Q = (W - 70, P[1] - 240)
        k = ease((t - 4.1) / 1.0)
        if k > 0.05:
            pts = [(lerp(P[0], Q[0], u * k), lerp(P[1], Q[1], u * k) - 90 * math.sin(math.pi * u * k)) for u in
                   np.linspace(0, 1, 30)]
            dashed(d, pts, RED + (255,), 7)
            arrowhead(d, pts[-3], pts[-1], RED + (255,), 30)
        put(lay, L_AM, W - 60, Q[1] - 75, ramp(t, 4.8, 0.4), "rm")
        return lay
    return frame


def m2_07(dur):
    """Steller comes from Windsheim in Franconia"""
    G = base("germany")
    de = G.geom_px(countries("10m")["DEU"])
    L_FR = label("FRANKEN", 64, INK, F_CAPS, 0.24)
    L_WI = label("Windsheim", 60, INK, F_BOLD, 0.04)
    L_SPB = label("1709", 46, RED, F_BOLD, 0.06)

    def frame(t):
        k = ease(t / dur)
        im, b = view_lonlat(G, lerp(10.4, 10.3, k), lerp(51.1, 50.0, k), lerp(0.95, 0.5, k))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        fill_geom(lay, to_frame(de, b), (190, 150, 90), 0.16, (110, 80, 50), 4)
        put(lay, L_FR, *fpt(G, b, 10.6, 49.95), ramp(t, 2.3, 0.6) * (1 - ramp(t, 4.0, 0.5)))
        x, y = fpt(G, b, 10.42, 49.50)
        pin(d, x, y, t, 3.7, 15)
        put(lay, L_WI, x + 30, y, ramp(t, 3.9, 0.5), "lm")
        return lay
    return frame


MAPS2 = {"M2_01": (m2_01, 8.3), "M2_02": (m2_02, 4.4), "M2_03": (m2_03, 5.6), "M2_04": (m2_04, 4.6),
         "M2_05": (m2_05, 5.8), "M2_06": (m2_06, 6.4), "M2_07": (m2_07, 5.4)}


# ---------------------------------------------------------------- Teil 3: 1741
PETRO = (158.65, 53.0)
SEP = (-178.5, 48.6)
PETER_A = [PETRO, (163.5, 50.0), (170.0, 47.6), (176.5, 47.0), SEP]
PETER_B = [SEP, (-168.0, 51.0), (-158.5, 53.8), (-151.0, 56.8), (-146.5, 59.0), (-144.4, 59.8)]
PAUL_B = [SEP, (-166.0, 50.2), (-153.0, 52.6), (-142.0, 54.4), (-135.0, 55.3), (-135.4, 56.6), (-136.4, 57.8)]
BLUE = (34, 62, 112)


def chaikin(pts, it=3):
    for _ in range(it):
        out = [pts[0]]
        for a, c in zip(pts, pts[1:]):
            out += [(0.75 * a[0] + 0.25 * c[0], 0.75 * a[1] + 0.25 * c[1]), (0.25 * a[0] + 0.75 * c[0], 0.25 * a[1] + 0.75 * c[1])]
        pts = out + [pts[-1]]
    return pts


def _px3(B, b, pts):
    return chaikin([fpt(B, b, *p) for p in geoline(pts, 6)])


def _route(d, B, b, pts, col, k, w=6, head=True):
    pl = partial(_px3(B, b, pts), k)
    if len(pl) > 1:
        dashed(d, pl, col + (255,), w)
        if head:
            hx, hy = pl[-1]
            d.ellipse([hx - 11, hy - 11, hx + 11, hy + 11], fill=col + (255,), outline=(250, 240, 220, 255), width=3)
    return pl[-1] if pl else None


def _v3(B, t, dur, z0, z1):
    X0, Y0 = B.fwd.transform(-160.0, 55.0)
    return view_m(B, X0, Y0, lerp(z0, z1, ease(t / dur)))


def m3_01(dur):
    """June 1741: St Peter and St Paul leave Kamchatka together -- and lose each other in fog"""
    B = base("pacific")
    L_K = label("KAMTSCHATKA", 52)
    L_P = label("Petropawlowsk", 40, INK, F_BOLD, 0.04)
    L_Y = label("1741", 64, INK, F_BOLD, 0.06)
    L_SP, L_SA = label("ST. PETER", 40, RED, F_CAPS, 0.14), label("ST. PAUL", 40, BLUE, F_CAPS, 0.14)
    L_N = label("Nebel", 50, (104, 98, 90), F_ITAL, 0.06, None)

    def frame(t):
        X0, Y0 = B.fwd.transform(175.0, 52.5)
        im, b = view_m(B, X0, Y0, lerp(0.40, 0.45, ease(t / dur)))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        put(lay, L_K, *fpt(B, b, 160.5, 57.3), ramp(t, 0.1, 0.5))
        x, y = fpt(B, b, *PETRO)
        pin(d, x, y, t, 0.1, 12)
        put(lay, L_P, x - 24, y + 34, ramp(t, 0.3, 0.4), "rm")
        put(lay, L_Y, *fpt(B, b, 165.0, 55.2), ramp(t, 0.4, 0.5))
        k = ease((t - 0.7) / 2.9)
        pts = _px3(B, b, PETER_A)
        pa, pb = partial(pts, k), partial([(x_ + 0, y_ + 26) for x_, y_ in pts], k)
        for pl, col, L, dy in ((pa, RED, L_SP, -40), (pb, BLUE, L_SA, 44)):
            if len(pl) > 1:
                dashed(d, pl, col + (255,), 6)
                hx, hy = pl[-1]
                d.ellipse([hx - 10, hy - 10, hx + 10, hy + 10], fill=col + (255,), outline=(250, 240, 220, 255), width=3)
                put(lay, L, hx, hy + dy, ramp(t, 1.0, 0.4) * (1 - ramp(t, 3.4, 0.4)), "mm")
        sx, sy = fpt(B, b, *SEP)
        a = ramp(t, 3.0, 0.9)
        fog(lay, [(sx + 300 * math.cos(q) * (1 + 0.25 * math.sin(3 * q)), sy + 170 * math.sin(q) * (1 + 0.2 * math.cos(2 * q)))
                  for q in np.linspace(0, 2 * math.pi, 40)], 0.92 * a, 60)
        put(lay, L_N, sx, sy - 10, ramp(t, 3.5, 0.5))
        return lay
    return frame


def m3_02(dur):
    """15 July 1741: Chirikov's St Paul reaches the American coast first"""
    B = base("pacific")
    L_AM = label("AMERIKA", 60, INK, F_CAPS, 0.2)
    L_SA = label("ST. PAUL", 42, BLUE, F_CAPS, 0.14)
    L_D = label("15. JULI", 50, BLUE, F_BOLD, 0.06)

    def frame(t):
        im, b = _v3(B, t, dur, 0.74, 0.70)
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        _route(d, B, b, PETER_A, RED, 1, head=False)
        put(lay, L_AM, *fpt(B, b, -153, 65.0), ramp(t, 0.0, 0.4))
        h = _route(d, B, b, PAUL_B, BLUE, ease((t - 0.1) / 2.0))
        if h:
            put(lay, L_SA, h[0] - 30, h[1] + 44, ramp(t, 0.2, 0.3), "rm")
        x, y = fpt(B, b, -136.4, 57.8)
        put(lay, L_D, x + 26, y - 40, ramp(t, 2.0, 0.35), "lm")
        return lay
    return frame


def m3_03(dur):
    """16 July 1741: Bering's St Peter sights Mount St Elias"""
    B = base("pacific")
    L_AM = label("AMERIKA", 60, INK, F_CAPS, 0.2)
    L_SP = label("ST. PETER", 42, RED, F_CAPS, 0.14)
    L_D = label("16. JULI", 50, RED, F_BOLD, 0.06)
    L_E = label("Mount Saint Elias", 38, INK, F_ITAL, 0.03)

    def frame(t):
        im, b = _v3(B, t, dur, 0.70, 0.66)
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        _route(d, B, b, PETER_A, RED, 1, head=False)
        pl = _px3(B, b, PAUL_B)
        dashed(d, pl, BLUE + (150,), 5)
        put(lay, L_AM, *fpt(B, b, -153, 65.0), 1)
        h = _route(d, B, b, PETER_B, RED, ease((t - 0.1) / 2.2))
        if h:
            put(lay, L_SP, h[0] - 40, h[1] + 60, ramp(t, 0.2, 0.3), "rm")
        x, y = fpt(B, b, -140.93, 60.29)
        a = ramp(t, 2.1, 0.35)
        if a > 0:
            d.polygon([(x, y - 26), (x - 22, y + 14), (x + 22, y + 14)], fill=INK + (int(255 * a),),
                      outline=(250, 240, 220, int(255 * a)))
        put(lay, L_E, x + 30, y - 4, a, "lm")
        put(lay, L_D, x + 30, y + 46, ramp(t, 2.3, 0.35), "lm")
        return lay
    return frame


MAPS3 = {"M3_01": (m3_01, 5.2), "M3_02": (m3_02, 3.35), "M3_03": (m3_03, 3.8)}

# ---------------------------------------------------------------- Teil 4: shipwreck 1741/42
BERING_I = (166.05, 55.15)
RETURN = [(-144.4, 59.8), (-149.5, 57.2), (-156.0, 55.2), (-160.5, 54.6), (-166.0, 52.8), (-172.0, 51.6),
          (-178.5, 51.2), (175.0, 52.2), (169.5, 53.6), (166.4, 55.1)]


def _cross(d, x, y, col, s=22, w=7):
    d.line([(x - s, y - s), (x + s, y + s)], fill=col, width=w)
    d.line([(x - s, y + s), (x + s, y - s)], fill=col, width=w)


def m4_01(dur):
    """Nov 1741: the St Peter limps back along the Aleutians and runs aground on an unknown island"""
    B = base("pacific")
    L_N = label("NOVEMBER 1741", 50, RED, F_BOLD, 0.06)
    L_I = label("unbekannte Insel", 44, INK, F_ITAL, 0.03)
    L_K = label("KAMTSCHATKA", 50)

    def frame(t):
        X0, Y0 = B.fwd.transform(-176.0, 54.5)
        im, b = view_m(B, X0, Y0, lerp(0.70, 0.64, ease(t / dur)))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        put(lay, L_K, *fpt(B, b, 159.5, 57.8), ramp(t, 0.0, 0.4))
        h = _route(d, B, b, RETURN, RED, ease((t - 0.1) / 2.4))
        x, y = fpt(B, b, *BERING_I)
        a = ramp(t, 2.5, 0.3)
        if a > 0:
            _cross(d, x, y, RED + (int(255 * a),))
        put(lay, L_I, x - 30, y + 50, ramp(t, 2.6, 0.35), "rm")
        put(lay, L_N, x + 40, y - 56, ramp(t, 2.7, 0.35), "lm")
        return lay
    return frame


def m4_02(dur):
    """the island is named after him: Bering Island"""
    C = base("commander")
    L_B = label("BERINGINSEL", 72, INK, F_CAPS, 0.2)
    L_K = label("KAMTSCHATKA", 50)
    L_G = label("† Vitus Bering, Dezember 1741", 40, INK, F_ITAL, 0.03)

    def frame(t):
        X, Y = C.fwd.transform(165.2, 54.9)
        im, b = view_m(C, X, Y, lerp(0.95, 0.72, ease(t / dur)))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        put(lay, L_K, 50, H * 0.42, ramp(t, 0.0, 0.4), "lm")
        x, y = fpt(C, b, 166.25, 55.12)   # Commander Bay, wintering site
        a = ramp(t, 0.5, 0.35)
        if a > 0:
            d.line([(x, y - 22), (x, y + 22)], fill=INK + (int(255 * a),), width=6)
            d.line([(x - 14, y - 9), (x + 14, y - 9)], fill=INK + (int(255 * a),), width=6)
        put(lay, L_G, x - 30, y + 48, ramp(t, 0.9, 0.4), "rm")
        put(lay, L_B, *fpt(C, b, 166.4, 55.75), ramp(t, 1.4, 0.5))
        return lay
    return frame


def m4_03(dur):
    """Aug 1742: the survivors sail their small boat back to Petropavlovsk"""
    C = base("commander")
    L_B = label("BERINGINSEL", 54, INK, F_CAPS, 0.18)
    L_P = label("Petropawlowsk", 46, INK, F_BOLD, 0.04)
    L_D = label("AUGUST 1742", 56, RED, F_BOLD, 0.06)
    route = [(166.2, 55.05), (164.6, 54.4), (162.6, 53.6), (160.3, 52.9), (158.9, 52.95)]

    def frame(t):
        X, Y = C.fwd.transform(162.0, 54.1)
        im, b = view_m(C, X, Y, lerp(1.0, 0.92, ease(t / dur)))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        put(lay, L_B, *fpt(C, b, 166.4, 55.75), ramp(t, 0.0, 0.3))
        x, y = fpt(C, b, 158.65, 53.02)
        pin(d, x, y, t, 0.2, 13)
        put(lay, L_P, x + 10, y - 52, ramp(t, 0.3, 0.4), "lm")
        _route(d, C, b, route, RED, ease((t - 0.3) / (dur - 1.2)))
        put(lay, L_D, *fpt(C, b, 162.6, 53.0), ramp(t, 0.6, 0.4))
        return lay
    return frame


MAPS4 = {"M4_01": (m4_01, 3.85), "M4_02": (m4_02, 3.6), "M4_03": (m4_03, 4.95)}


# ---------------------------------------------------------------- Teil 5
HOPS = [(160.0, 56.2), (166.2, 55.1), (173.3, 52.9), (178.6, 51.9), (-176.6, 51.9), (-170.0, 52.8),
        (-166.5, 53.9), (-162.0, 55.3), (-155.0, 57.4)]


def m5_01(dur):
    """fur hunters hop from island to island along the Aleutians towards America"""
    B = base("pacific")
    L_K, L_A = label("KAMTSCHATKA", 50), label("ALASKA", 64, INK, F_CAPS, 0.2)
    L_AL = label("ALEUTEN", 56, SEA_TXT, F_CAPS, 0.3)
    L_S = label("von Insel zu Insel", 44, INK, F_ITAL, 0.03)
    n = len(HOPS) - 1

    def frame(t):
        X0, Y0 = B.fwd.transform(-174.0, 57.3)
        im, b = view_m(B, X0, Y0, lerp(0.60, 0.56, ease(t / dur)))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        put(lay, L_K, *fpt(B, b, 159.5, 58.6), ramp(t, 0.0, 0.4))
        put(lay, L_A, *fpt(B, b, -156.0, 62.6), ramp(t, 0.0, 0.4))
        put(lay, L_AL, *fpt(B, b, -178.0, 49.6), ramp(t, 0.4, 0.5))
        step = (dur - 1.0) / n
        for i in range(n):
            a_, c_ = HOPS[i], HOPS[i + 1]
            lo = (a_[0] + c_[0] + (360 if a_[0] * c_[0] < 0 and a_[0] > 90 else 0)) / 2
            lo = lo - 360 if lo > 180 else lo
            mid = (lo, (a_[1] + c_[1]) / 2 + 1.6)
            k = ease((t - 0.2 - i * step) / (step * 0.9))
            if k > 0:
                pl = partial(chaikin([fpt(B, b, *a_), fpt(B, b, *mid), fpt(B, b, *c_)], 4), k)
                if len(pl) > 1:
                    d.line(pl, fill=RED + (255,), width=6, joint="curve")
                    if k >= 1:
                        arrowhead(d, pl[-3], pl[-1], RED + (255,), 22)
            if t > 0.2 + i * step:
                x, y = fpt(B, b, *a_)
                d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=RED + (255,), outline=(250, 240, 220, 255), width=3)
        put(lay, L_S, *fpt(B, b, -170.0, 57.6), ramp(t, 1.2, 0.5))
        return lay
    return frame


def m5_02(dur):
    """1784: Shelikhov founds the first permanent Russian settlement on Kodiak"""
    A = base("alaska")
    L_K = label("KODIAK", 60, INK, F_CAPS, 0.2)
    L_Y = label("1784", 66, RED, F_BOLD, 0.06)
    L_S = label("erste feste russische Siedlung", 42, INK, F_ITAL, 0.03)
    L_A = label("ALASKA", 64, INK, F_CAPS, 0.2)

    def frame(t):
        X, Y = A.fwd.transform(-152.5, 59.0)
        im, b = view_m(A, X, Y, lerp(0.62, 0.48, ease(t / dur)))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        put(lay, L_A, *fpt(A, b, -151.0, 62.6), ramp(t, 0.0, 0.4))
        x, y = fpt(A, b, -153.5, 57.13)
        put(lay, L_K, x + 40, y - 44, ramp(t, 0.2, 0.4), "lm")
        pin(d, x, y, t, 0.4, 14)
        put(lay, L_Y, x + 40, y + 34, ramp(t, 0.6, 0.4), "lm")
        put(lay, L_S, x + 40, y + 98, ramp(t, 1.0, 0.4), "lm")
        return lay
    return frame


TLINGIT = [(-140.5, 60.0), (-137.5, 59.6), (-135.2, 59.9), (-133.0, 58.6), (-131.2, 56.6), (-130.1, 55.0),
           (-132.5, 54.6), (-134.4, 55.6), (-136.0, 57.0), (-137.2, 58.0), (-139.6, 59.3)]


def m5_03(dur):
    """Baranov builds a new fort in the south, in the land of the Tlingit"""
    A = base("alaska")
    L_T = label("LAND DER TLINGIT", 54, (120, 30, 22), F_CAPS, 0.16)
    L_K = label("Kodiak", 44, INK, F_BOLD, 0.04)
    L_F = label("neue Festung", 44, INK, F_BOLD, 0.04)
    L_A = label("ALASKA", 64, INK, F_CAPS, 0.2)
    route = [(-152.4, 57.6), (-148.0, 58.2), (-143.0, 58.6), (-139.0, 58.0), (-136.0, 57.2), (-135.4, 57.06)]

    def frame(t):
        X, Y = A.fwd.transform(-144.5, 59.2)
        im, b = view_m(A, X, Y, lerp(0.56, 0.52, ease(t / dur)))
        lay = im.convert("RGBA")
        a = ramp(t, 1.6, 0.6)
        if a > 0:
            sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(sh).polygon(chaikin([fpt(A, b, *p) for p in TLINGIT + TLINGIT[:1]], 3),
                                       fill=(170, 50, 36, int(95 * a)))
            lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
        d = ImageDraw.Draw(lay)
        put(lay, L_A, *fpt(A, b, -150.0, 63.0), ramp(t, 0.0, 0.4))
        xk, yk = fpt(A, b, -152.4, 57.6)
        d.ellipse([xk - 10, yk - 10, xk + 10, yk + 10], fill=INK + (255,), outline=(250, 240, 220, 255), width=3)
        put(lay, L_K, xk - 18, yk + 40, ramp(t, 0.0, 0.4), "rm")
        _route(d, A, b, route, RED, ease((t - 0.2) / 1.6))
        x, y = fpt(A, b, -135.34, 57.05)
        pin(d, x, y, t, 1.8, 14)
        put(lay, L_F, x - 24, y + 44, ramp(t, 2.0, 0.4), "rm")
        put(lay, L_T, *fpt(A, b, -137.0, 61.2), ramp(t, 1.9, 0.5))
        return lay
    return frame


MAPS5 = {"M5_01": (m5_01, 4.95), "M5_02": (m5_02, 3.2), "M5_03": (m5_03, 4.4)}

MAPS = {"M1_01": (m1_01, 5.6), "M1_02": (m1_02, 3.3), "M1_03": (m1_03, 3.8), "M1_04": (m1_04, 6.0), **MAPS2, **MAPS3, **MAPS4, **MAPS5}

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
