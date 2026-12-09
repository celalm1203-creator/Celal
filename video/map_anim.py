#!/usr/bin/env python3
"""Animated campaign map (old parchment style) -> MP4 clip without audio.

Usage: python3 map_anim.py <route.json> <out.mp4>
route.json: {"duration": 14, "title": "...", "segments": [...]}  (see build_route)
"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1920, 1080, 30
BW, BH = 3840, 2160
HERE = os.path.dirname(os.path.abspath(__file__))
BASE_PNG = os.path.join(HERE, "assets", "map_base.png")
LON0, LON1, LATC = 15.0, 44.0, 55.6
FONT_DIR = "/usr/share/fonts/opentype"
F_TITLE = f"{FONT_DIR}/linux-libertine/LinLibertine_RZ.otf"
F_ITAL = f"{FONT_DIR}/ebgaramond/EBGaramond12-Italic.otf"
INK = (58, 40, 24)
RED = (150, 28, 24)
BLACK = (25, 20, 18)


def merc_y(lat):
    return math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))


def lat_bounds():
    span = math.radians(LON1 - LON0) * BH / BW
    yc = merc_y(LATC)
    inv = lambda y: math.degrees(2 * math.atan(math.exp(y)) - math.pi / 2)
    return inv(yc - span / 2), inv(yc + span / 2)


LAT0, LAT1 = lat_bounds()


def to_px(lon, lat):
    """lon/lat -> pixel on the 4K base map."""
    x = (lon - LON0) / (LON1 - LON0) * BW
    y = (merc_y(LAT1) - merc_y(lat)) / (merc_y(LAT1) - merc_y(LAT0)) * BH
    return x, y


# ---------------------------------------------------------------- base map
def build_base():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.basemap import Basemap
    fig = plt.figure(figsize=(BW / 100, BH / 100), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    m = Basemap(projection="merc", llcrnrlon=LON0, urcrnrlon=LON1, llcrnrlat=LAT0, urcrnrlat=LAT1,
                resolution="i", ax=ax)
    sea, land = "#9aa89f", "#e3d3ae"
    m.drawmapboundary(fill_color=sea, linewidth=0)
    m.fillcontinents(color=land, lake_color=sea)
    m.drawcoastlines(color="#5a4630", linewidth=2.2)
    m.drawrivers(color="#6f8a8f", linewidth=1.6)
    m.drawparallels(range(48, 64, 2), color="#8a7656", linewidth=0.8, dashes=[6, 6])
    m.drawmeridians(range(14, 46, 4), color="#8a7656", linewidth=0.8, dashes=[6, 6])
    fig.savefig("/tmp/claude-0/s/405881455318/scratchpad/map_raw.png", dpi=100)
    plt.close(fig)
    img = Image.open("/tmp/claude-0/s/405881455318/scratchpad/map_raw.png").convert("RGB").resize((BW, BH))
    # parchment texture: blotches + fine grain + vignette
    rng = np.random.default_rng(7)
    a = np.asarray(img).astype(np.float32)
    blot = Image.fromarray((rng.random((BH // 64, BW // 64)) * 255).astype(np.uint8)).resize(
        (BW, BH), Image.BICUBIC).filter(ImageFilter.GaussianBlur(40))
    blot = np.asarray(blot).astype(np.float32)[..., None] / 255.0
    grain = rng.normal(0, 7, (BH, BW, 1)).astype(np.float32)
    yy, xx = np.mgrid[0:BH, 0:BW]
    vig = 1 - 0.30 * (((xx - BW / 2) / (BW / 2)) ** 2 + ((yy - BH / 2) / (BH / 2)) ** 2) ** 1.6
    vig = np.clip(vig, 0.45, 1)[..., None]
    tint = np.array([1.0, 0.94, 0.82], dtype=np.float32)
    a = (a * (0.86 + 0.18 * blot) + grain) * tint * vig
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    # river and sea names
    fi = ImageFont.truetype(F_ITAL, 52)
    for name, lon, lat in [("Ostsee", 18.6, 57.0), ("Memel", 21.3, 55.55), ("Düna", 26.6, 56.15),
                           ("Dnjepr", 30.6, 53.5), ("Beresina", 28.95, 53.9), ("Moskwa", 38.45, 55.5)]:
        x, y = to_px(lon, lat)
        d.text((x, y), name, font=fi, fill=(70, 85, 90))
    # frame border
    d.rectangle([30, 30, BW - 31, BH - 31], outline=INK, width=6)
    d.rectangle([48, 48, BW - 49, BH - 49], outline=INK, width=2)
    img.save(BASE_PNG)


# ---------------------------------------------------------------- animation
def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def densify(points):
    """points: [(lon,lat,size)] -> dense list of (x,y,size,cum_len) in base pixels."""
    out, cum = [], 0.0
    for (a, b) in zip(points, points[1:]):
        (x0, y0), (x1, y1) = to_px(a[0], a[1]), to_px(b[0], b[1])
        L = math.hypot(x1 - x0, y1 - y0)
        n = max(2, int(L / 6))
        for i in range(n):
            f = i / n
            if out:
                cum += L / n if i else 0
            out.append((x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, a[2] + (b[2] - a[2]) * f, cum))
        cum += L / n
    last = points[-1]
    x, y = to_px(last[0], last[1])
    out.append((x, y, last[2], cum))
    return out


def spaced(d, xy, text, font, fill, sp):
    x, y = xy
    for c in text:
        d.text((x, y), c, font=font, fill=fill)
        x += d.textlength(c, font=font) + sp


def render(route, out):
    base = Image.open(BASE_PNG).convert("RGB")
    dur = route["duration"]
    nfr = int(dur * FPS)
    f_city = ImageFont.truetype(F_TITLE, 40)
    f_date = ImageFont.truetype(F_ITAL, 34)
    f_cart = ImageFont.truetype(F_TITLE, 46)
    f_cart2 = ImageFont.truetype(F_ITAL, 34)
    f_num = ImageFont.truetype(F_TITLE, 64)
    f_lab = ImageFont.truetype(F_TITLE, 28)
    segs = []
    for s in route["segments"]:
        dense = densify([(p["lon"], p["lat"], p["size"]) for p in s["points"]])
        segs.append((s, dense))
    static_cities = route.get("cities", [])
    cam = route.get("camera", {"from": [0.5, 0.5, 1.0], "to": [0.5, 0.5, 1.0]})

    proc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                             "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                             "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", out],
                            stdin=subprocess.PIPE)
    for fr in range(nfr):
        t = fr / FPS
        # camera: centre (fraction of base) and zoom, eased between keyframes
        e = smooth((t - cam.get("t0", 0)) / max(0.01, cam.get("t1", dur) - cam.get("t0", 0)))
        cx = cam["from"][0] + (cam["to"][0] - cam["from"][0]) * e
        cy = cam["from"][1] + (cam["to"][1] - cam["from"][1]) * e
        z = cam["from"][2] + (cam["to"][2] - cam["from"][2]) * e
        cw, ch = BW / z, BH / z
        x0 = min(max(cx * BW - cw / 2, 0), BW - cw)
        y0 = min(max(cy * BH - ch / 2, 0), BH - ch)
        sc = W / cw
        P = lambda x, y: ((x - x0) * sc, (y - y0) * sc)

        frame = base.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BICUBIC)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)

        # cities that are always shown
        for c in static_cities:
            px, py = P(*to_px(c["lon"], c["lat"]))
            d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=INK)
            off = c.get("off", [14, -26])
            d.text((px + off[0], py + off[1]), c["name"], font=f_city, fill=INK)

        heads = []
        for s, dense in segs:
            if s["end"] <= s["start"]:
                prog = 1.0
            else:
                prog = smooth((t - s["start"]) / (s["end"] - s["start"])) if t >= s["start"] else -1
            if prog < 0:
                continue
            total = dense[-1][3]
            upto = prog * total
            col = tuple(s.get("color", RED))
            pts = [p for p in dense if p[3] <= upto]
            if len(pts) > 1:
                band = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                bd = ImageDraw.Draw(band)
                left, right = [], []
                for i, p in enumerate(pts):
                    a = pts[max(0, i - 2)]
                    b = pts[min(len(pts) - 1, i + 2)]
                    dx, dy = b[0] - a[0], b[1] - a[1]
                    ln = math.hypot(dx, dy) or 1
                    nx, ny = -dy / ln, dx / ln
                    hw = (4 + p[2] / route.get("max_size", 422000) * 30) * sc * (BW / W) / 2
                    cx_, cy_ = P(p[0], p[1])
                    left.append((cx_ + nx * hw, cy_ + ny * hw))
                    right.append((cx_ - nx * hw, cy_ - ny * hw))
                poly = left + right[::-1]
                bd.polygon(poly, fill=col + (230,), outline=(40, 15, 10, 255))
                band = band.filter(ImageFilter.GaussianBlur(0.8))
                lay.alpha_composite(band)
                d = ImageDraw.Draw(lay)
            if s.get("arrow") and len(pts) > 2:
                ex, ey = P(pts[-1][0], pts[-1][1])
                bx, by = P(pts[-3][0], pts[-3][1])
                dx, dy = ex - bx, ey - by
                ln = math.hypot(dx, dy) or 1
                ux, uy = dx / ln, dy / ln
                L = 46 * sc * (BW / W) / 2.6
                tri = [(ex + ux * L, ey + uy * L), (ex - uy * L * 0.75, ey + ux * L * 0.75),
                       (ex + uy * L * 0.75, ey - ux * L * 0.75)]
                d.polygon(tri, fill=col + (240,), outline=(20, 30, 20, 255))
            if pts:
                hx, hy = P(pts[-1][0], pts[-1][1])
                heads.append((hx, hy, pts[-1][2], col, prog < 1 and not s.get("arrow"), s.get("counter", True)))
            # city markers appear when reached
            cum = 0.0
            for i, p in enumerate(s["points"]):
                if not p.get("name"):
                    continue
                reach = [q for q in dense if abs(q[0] - to_px(p["lon"], p["lat"])[0]) < 4
                         and abs(q[1] - to_px(p["lon"], p["lat"])[1]) < 4]
                at = reach[0][3] if reach else 0
                if upto + 1 >= at:
                    k = 1.0 if prog >= 1 else min(1.0, (upto - at) / (0.03 * total) + 0.25)
                    px, py = P(*to_px(p["lon"], p["lat"]))
                    alpha = int(255 * k)
                    d.ellipse([px - 9, py - 9, px + 9, py + 9], fill=BLACK + (alpha,), outline=(240, 225, 190, alpha), width=2)
                    off = p.get("off", [16, -52])
                    d.text((px + off[0], py + off[1]), p["name"], font=f_city, fill=INK + (alpha,))
                    if p.get("date"):
                        d.text((px + off[0], py + off[1] + 42), p["date"], font=f_date, fill=(110, 40, 30, alpha))

        # glowing head
        for hx, hy, _, col, moving, _c in heads:
            if moving:
                r = 14 + 4 * math.sin(t * 8)
                d.ellipse([hx - r, hy - r, hx + r, hy + r], fill=(255, 240, 200, 200), outline=col + (255,), width=4)

        # cartouche
        if route.get("title"):
            d.rectangle([60, 60, 700, 190], fill=(236, 222, 188, 225), outline=INK + (255,), width=3)
            spaced(d, (90, 80), route["title"], f_cart, INK, 4)
            d.text((92, 136), route.get("subtitle", ""), font=f_cart2, fill=(110, 40, 30))

        # army counter
        cheads = [h for h in heads if h[5]]
        if route.get("legend"):
            lx, ly = 60, H - 60 - 52 * len(route["legend"]) - 30
            d.rectangle([lx, ly, lx + 430, H - 60], fill=(236, 222, 188, 225), outline=INK + (255,), width=3)
            for i, (name, c) in enumerate(route["legend"]):
                yy = ly + 28 + i * 52
                d.rectangle([lx + 28, yy + 8, lx + 98, yy + 24], fill=tuple(c) + (255,))
                d.text((lx + 116, yy - 6), name, font=f_date, fill=INK)
        if cheads and route.get("counter", True):
            heads = cheads
            n = int(round(heads[-1][2] / 1000.0)) * 1000
            box = [W - 520, H - 200, W - 60, H - 60]
            d.rectangle(box, fill=(236, 222, 188, 225), outline=INK + (255,), width=3)
            spaced(d, (box[0] + 30, box[1] + 18), route.get("counter_label", "GRANDE ARMÉE"), f_lab, INK, 5)
            d.text((box[0] + 28, box[1] + 50), f"{n:,}".replace(",", ".") + " Mann", font=f_num, fill=heads[-1][3])

        frame = Image.alpha_composite(frame.convert("RGBA"), lay).convert("RGB")
        proc.stdin.write(frame.tobytes())
    proc.stdin.close()
    proc.wait()


if __name__ == "__main__":
    if not os.path.exists(BASE_PNG) or "--rebuild" in sys.argv:
        build_base()
    render(json.load(open(sys.argv[1])), sys.argv[2])
