"""Thumbnail 'Deutschland nach 1945': four occupation zones on relief map + Trümmerfrau cut-out.
python3 tools/thumb45.py   ->  assets/thumb45/thumb45_A/B/C.jpg"""
import json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
from shapely.geometry import shape, Polygon, MultiPolygon, LineString, box
from shapely.ops import unary_union

W, H = 1280, 720
A = 'assets/thumb45/'
ANTON = 'assets/fonts/Anton-Regular.ttf'
GEO = json.load(open('geo/ne_subset.geojson', encoding='utf-8'))
DEM = np.load('../harzhorn/geo/dem_z9.npz')
WORLD = 256 * 2 ** 9

def merc(lon, lat):
    s = math.sin(math.radians(lat))
    return (lon + 180) / 360 * WORLD, (0.5 - math.log((1 + s) / (1 - s)) / (4 * math.pi)) * WORLD

ZONES = {
    'USA':   ((52, 118, 222), ['Bayern', 'Hessen', 'Bremen']),
    'GB':    ((46, 160, 80),  ['Schleswig-Holstein', 'Hamburg', 'Niedersachsen', 'Nordrhein-Westfalen']),
    'FR':    ((240, 160, 30), ['Rheinland-Pfalz', 'Saarland']),
    'UdSSR': ((205, 30, 30),  ['Mecklenburg-Vorpommern', 'Brandenburg', 'Berlin', 'Sachsen', 'Sachsen-Anhalt', 'Thüringen']),
}
LAND = (222, 206, 168); SEA = (64, 142, 205)

def feats(layer):
    return {f['properties']['name']: shape(f['geometry']) for f in GEO['features'] if f['properties'].get('layer') == layer}

def zone_geoms():
    st = feats('state')
    z = {k: unary_union([st[n] for n in names]) for k, (_, names) in ZONES.items()}
    bw = st['Baden-Württemberg']
    # French zone = south Baden + Württemberg-Hohenzollern (line ~ Karlsruhe–Stuttgart–Ulm autobahn)
    cut = Polygon([(7.3, 49.02), (8.45, 49.02), (8.75, 48.88), (9.2, 48.68), (9.65, 48.52), (10.6, 48.45), (10.6, 47.0), (7.3, 47.0)])
    z['FR'] = unary_union([z['FR'], bw.intersection(cut)])
    z['USA'] = unary_union([z['USA'], bw.difference(cut)])
    return z

class View:
    def __init__(self, clon, clat, cx, cy, s):
        self.X, self.Y = merc(clon, clat); self.cx, self.cy, self.s = cx, cy, s
    def p(self, lon, lat):
        x, y = merc(lon, lat)
        return (self.cx + (x - self.X) * self.s, self.cy + (y - self.Y) * self.s)
    def poly(self, g):
        gs = g.geoms if hasattr(g, 'geoms') else [g]
        out = []
        for q in gs:
            if isinstance(q, Polygon):
                out.append(([self.p(*c) for c in q.exterior.coords], [[self.p(*c) for c in r.coords] for r in q.interiors]))
        return out
    def line(self, g):
        gs = g.geoms if hasattr(g, 'geoms') else [g]
        return [[self.p(*c) for c in q.coords] for q in gs if isinstance(q, LineString)]

def fill(img, v, g, col, ss=1):
    d = ImageDraw.Draw(img)
    for ext, holes in v.poly(g):
        d.polygon([(x*ss, y*ss) for x, y in ext], fill=col)
        for h in holes:
            d.polygon([(x*ss, y*ss) for x, y in h], fill=SEA)

def hillshade(v):
    """relief sampled from the z9 DEM into frame pixels (fades where DEM ends)"""
    dem = DEM['dem'].astype(np.float32); x0, y0 = int(DEM['x0']) * 256, int(DEM['y0']) * 256
    gy, gx = np.mgrid[0:H, 0:W].astype(np.float32)
    mx = v.X + (gx - v.cx) / v.s - x0; my = v.Y + (gy - v.cy) / v.s - y0
    inside = (mx >= 1) & (my >= 1) & (mx < dem.shape[1] - 2) & (my < dem.shape[0] - 2)
    ix = np.clip(mx, 1, dem.shape[1] - 2).astype(int); iy = np.clip(my, 1, dem.shape[0] - 2).astype(int)
    k = max(1, int(round(1 / v.s)))
    dx = (dem[iy, np.clip(ix + k, 0, dem.shape[1]-1)] - dem[iy, np.clip(ix - k, 0, dem.shape[1]-1)])
    dy = (dem[np.clip(iy + k, 0, dem.shape[0]-1), ix] - dem[np.clip(iy - k, 0, dem.shape[0]-1), ix])
    sh = np.clip(1.0 - (dx * 0.7 + dy * 0.7) / (k * 90.0), 0.55, 1.35)
    sh = np.where(inside, sh, 1.0)
    return Image.fromarray(((sh - 0.55) / 0.8 * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)), sh

def base(v):
    ss = 2
    img = Image.new('RGB', (W*ss, H*ss), SEA)
    for n, g in feats('country').items():
        if n != 'Germany':
            fill(img, v, g, LAND, ss)
    ImageDraw.Draw(img).polygon([(x*ss, y*ss) for x, y in [v.p(24, 60), v.p(45, 60), v.p(45, 44), v.p(24, 44)]], fill=LAND)
    z = zone_geoms()
    for k, (col, _) in ZONES.items():
        fill(img, v, z[k], col, ss)
    img = img.resize((W, H), Image.LANCZOS)
    _, sh = hillshade(v)
    a = np.asarray(img).astype(np.float32) * sh[..., None]
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    img = ImageEnhance.Color(img).enhance(1.15)
    # borders: state outlines faint, zone outlines white
    lay = Image.new('RGBA', (W*ss, H*ss)); d = ImageDraw.Draw(lay)
    for n, g in feats('country').items():
        for ext, _ in v.poly(g):
            d.line([(x*ss, y*ss) for x, y in ext], fill=(90, 70, 50, 150), width=3)
    for k in ZONES:
        for ext, _ in v.poly(z[k]):
            d.line([(x*ss, y*ss) for x, y in ext], fill=(255, 255, 255, 235), width=6)
    img = img.convert('RGBA'); img.alpha_composite(lay.resize((W, H), Image.LANCZOS))
    return img, z

def barbed(img, v, z):
    west = unary_union([z['USA'], z['GB'], z['FR']])
    border = z['UdSSR'].boundary.intersection(west.buffer(0.03))
    lines = [l for l in v.line(border) if len(l) > 3]
    lay = Image.new('RGBA', img.size); d = ImageDraw.Draw(lay)
    for l in lines:
        d.line(l, fill=(15, 15, 15, 255), width=9, joint='curve')
        d.line(l, fill=(200, 200, 205, 255), width=3, joint='curve')
        acc = 0
        for (x1, y1), (x2, y2) in zip(l, l[1:]):
            seg = math.hypot(x2-x1, y2-y1); t = 0
            while acc + seg - t >= 12:
                t += 12 - acc; acc = 0
                f = t / seg; px, py = x1 + (x2-x1)*f, y1 + (y2-y1)*f
                d.line([(px-5, py-5), (px+5, py+5)], fill=(15, 15, 15, 255), width=3)
                d.line([(px-5, py+5), (px+5, py-5)], fill=(15, 15, 15, 255), width=3)
            acc += seg - t
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); sh.putalpha(lay.split()[3].filter(ImageFilter.GaussianBlur(5)).point(lambda a: a // 2))
    img.alpha_composite(sh, (3, 4)); img.alpha_composite(lay)

def outlined(img, xy, s, size, fill, anchor='mm', stroke=None, shadow=True):
    f = ImageFont.truetype(ANTON, size); stroke = stroke or max(3, size // 12)
    if shadow:
        sh = Image.new('RGBA', img.size); ImageDraw.Draw(sh).text((xy[0]+4, xy[1]+6), s, font=f, anchor=anchor, fill=(0, 0, 0, 190), stroke_width=stroke+2, stroke_fill=(0, 0, 0, 190))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
    ImageDraw.Draw(img).text(xy, s, font=f, anchor=anchor, fill=fill, stroke_width=stroke, stroke_fill=(10, 10, 10))

def berlin_inset(img, v, c, r):
    g = json.load(open('geo/berlin_west_ost.geojson', encoding='utf-8'))
    parts = {f['properties']['name']: shape(f['geometry']) for f in g['features']}
    allb = unary_union(list(parts.values())); b = allb.bounds
    cx, cy = (b[0]+b[2])/2, (b[1]+b[3])/2
    ss = 3; R = r * ss
    lay = Image.new('RGBA', (2*R, 2*R), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.ellipse([0, 0, 2*R-1, 2*R-1], fill=LAND + (255,))
    sc = 1.7 * R / max((b[2]-b[0]) * math.cos(math.radians(cy)), (b[3]-b[1]))
    P = lambda lon, lat: (R + (lon-cx) * math.cos(math.radians(cy)) * sc, R - (lat-cy) * sc)
    cols = {'West-Berlin': (52, 118, 222), 'Ost-Berlin': (205, 30, 30)}
    for n, gg in parts.items():
        for q in (gg.geoms if hasattr(gg, 'geoms') else [gg]):
            d.polygon([P(*p) for p in q.exterior.coords], fill=cols[n] + (255,), outline=(255, 255, 255, 255), width=2*ss)
    wall = parts['West-Berlin'].boundary.intersection(parts['Ost-Berlin'].buffer(0.003))
    for l in (wall.geoms if hasattr(wall, 'geoms') else [wall]):
        if isinstance(l, LineString):
            d.line([P(*p) for p in l.coords], fill=(15, 15, 15, 255), width=4*ss)
    m = Image.new('L', (2*R, 2*R), 0); ImageDraw.Draw(m).ellipse([0, 0, 2*R-1, 2*R-1], fill=255)
    lay.putalpha(Image.fromarray(np.minimum(np.asarray(lay.split()[3]), np.asarray(m))))
    lay = lay.resize((2*r, 2*r), Image.LANCZOS)
    # connector from real Berlin to inset
    bx, by = v.p(13.4, 52.52)
    d2 = ImageDraw.Draw(img)
    d2.line([(bx, by), (c[0], c[1])], fill=(255, 255, 255, 255), width=5)
    d2.ellipse([bx-7, by-7, bx+7, by+7], fill=(255, 255, 255), outline=(10, 10, 10), width=2)
    sh = Image.new('RGBA', img.size); ImageDraw.Draw(sh).ellipse([c[0]-r-4, c[1]-r+2, c[0]+r+8, c[1]+r+12], fill=(0, 0, 0, 140))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)))
    ImageDraw.Draw(img).ellipse([c[0]-r-6, c[1]-r-6, c[0]+r+6, c[1]+r+6], fill=(255, 255, 255))
    img.alpha_composite(lay, (int(c[0]-r), int(c[1]-r)))
    outlined(img, (c[0], c[1]+r+26), 'BERLIN', 34, (255, 255, 255))

def woman(img, h, xr):
    p = Image.open(A + 'truemmerfrau_cut.png').convert('RGBA'); p = p.crop(p.getbbox())
    s = h / p.height; p = p.resize((int(p.width*s), int(p.height*s)), Image.LANCZOS)
    p = ImageEnhance.Contrast(p).enhance(1.08)
    p = ImageEnhance.Brightness(p).enhance(1.06)
    a = p.split()[3]
    glow = Image.new('RGBA', p.size, (0, 0, 0, 0)); glow.putalpha(a.filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.GaussianBlur(16)).point(lambda q: int(q*0.9)))
    x, y = xr - p.width, H - p.height
    img.alpha_composite(glow, (x, y)); img.alpha_composite(p, (x, y))

def headline(img, lines, x, ybot):
    y = ybot
    for t, size, col in reversed(lines):
        f = ImageFont.truetype(ANTON, size)
        bb = ImageDraw.Draw(img).textbbox((0, 0), t, font=f)
        y -= bb[3] - bb[1] + 14
        outlined(img, (x - bb[0], y - bb[1]), t, size, col, anchor='la', stroke=8)

def badge(img, t, x, y, size=44, bg=(205, 30, 30)):
    d = ImageDraw.Draw(img); f = ImageFont.truetype(ANTON, size); bb = d.textbbox((0, 0), t, font=f); pad = 14
    d.rounded_rectangle([x, y, x + bb[2]-bb[0] + 2*pad, y + bb[3]-bb[1] + 2*pad], radius=10, fill=bg, outline=(255, 255, 255), width=4)
    d.text((x + pad - bb[0], y + pad - bb[1]), t, font=f, fill=(255, 255, 255))

def rise_arrow(img, pts, w=32, col=(255, 214, 0, 255)):
    lay = Image.new('RGBA', img.size); d = ImageDraw.Draw(lay)
    (bx, by), (ex, ey) = pts[-2], pts[-1]
    L = math.hypot(ex-bx, ey-by); ux, uy = (ex-bx)/L, (ey-by)/L; hl = w*1.9
    tip = (ex + ux*hl*0.5, ey + uy*hl*0.5)
    def head(e):
        return [(tip[0]+ux*e, tip[1]+uy*e), (ex - ux*hl*0.5 - uy*(hl+e), ey - uy*hl*0.5 + ux*(hl+e)), (ex - ux*hl*0.5 + uy*(hl+e), ey - uy*hl*0.5 - ux*(hl+e))]
    for wd, c, e in ((w+14, (10, 10, 10, 255), 9), (w, col, 0)):
        d.line(pts[:-1] + [(ex - ux*hl*0.4, ey - uy*hl*0.4)], fill=c, width=wd, joint='curve')
        d.polygon(head(e), fill=c)
    sh = Image.new('RGBA', img.size); sh.putalpha(lay.split()[3].filter(ImageFilter.GaussianBlur(7)).point(lambda a: a*2//3))
    img.alpha_composite(sh, (6, 8)); img.alpha_composite(lay)

def make(out, lines, tag='1945', arrow=False):
    v = View(10.4, 51.2, 290, 285, 0.105)
    img, z = base(v)
    barbed(img, v, z)
    for k, (lon, lat, sz) in {'GB': (8.6, 52.4, 34), 'USA': (10.9, 49.3, 38), 'FR': (7.45, 49.0, 28), 'UdSSR': (12.55, 51.75, 34)}.items():
        outlined(img, v.p(lon, lat), k, sz, (255, 255, 255))
    berlin_inset(img, v, (545, 135), 72)
    # darken the bottom-left for the headline
    g = Image.new('L', (W, H), 0); ImageDraw.Draw(g).rectangle([0, int(H*0.6), int(W*0.7), H], fill=175)
    dark = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dark.putalpha(g.filter(ImageFilter.GaussianBlur(70))); img.alpha_composite(dark)
    woman(img, H, W + 150)
    if arrow:
        rise_arrow(img, arrow)
    badge(img, tag, 30, 28)
    headline(img, lines, 34, H - 24)
    img.convert('RGB').save(out, quality=95); print(out)

if __name__ == '__main__':
    WHITE, YEL = (255, 255, 255), (255, 214, 0)
    up = [(395, 500), (455, 415), (500, 450), (570, 300)]
    make(A + 'thumb45_A.jpg', [('EIN LAND', 104, WHITE), ('ZWEI WELTEN', 128, YEL)])
    make(A + 'thumb45_B.jpg', [('AUS RUINEN', 100, WHITE), ('ZUR WELTMACHT', 116, YEL)])
    make(A + 'thumb45_C.jpg', [('DEUTSCHLAND', 104, WHITE), ('NACH 1945', 128, YEL)], tag='STUNDE NULL')
    make(A + 'thumb45_D.jpg', [('AUS RUINEN', 104, WHITE), ('ZUM WUNDER', 128, YEL)], arrow=up)

