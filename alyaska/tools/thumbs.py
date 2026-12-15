#!/usr/bin/env python3
"""Three strong YouTube thumbnails (1280x720)."""
import math, sys
sys.path.insert(0, "tools")
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance, ImageChops
from map_alaska import state

W, H = 1280, 720
XB = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
BK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
import os
if not os.path.exists(BK):
    BK = XB
YEL, RED, WHITE = (255, 210, 40), (205, 30, 30), (255, 255, 255)


def load(p, box_w, box_h, fx=0.5, fy=0.5, zoom=1.0):
    im = Image.open(p).convert("RGB")
    s = max(box_w / im.width, box_h / im.height) * zoom
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = round((im.width - box_w) * fx); y = round((im.height - box_h) * fy)
    im = im.crop((x, y, x + box_w, y + box_h))
    return ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.18)).enhance(1.15)


def grad(w, h, f):
    m = Image.new("L", (w, h))
    px = m.load()
    for y in range(h):
        for x in range(w):
            px[x, y] = max(0, min(255, int(f(x / w, y / h))))
    return m


def alaska_mask(cx, cy, k):
    g = state("Alaska")
    m = Image.new("L", (W * 2, H * 2), 0)
    d = ImageDraw.Draw(m)
    for p in g.geoms:
        if p.area < 0.02:
            continue
        pts = []
        for lon, lat in p.exterior.coords:
            lon = lon - 360 if lon > 0 else lon
            pts.append((2 * (cx + (lon + 152) * math.cos(math.radians(lat)) * k), 2 * (cy - (lat - 63) * k)))
        d.polygon(pts, fill=255)
    return m.resize((W, H), Image.LANCZOS)


def solid(rgb, a):
    return Image.merge("RGBA", (Image.new("L", a.size, rgb[0]), Image.new("L", a.size, rgb[1]), Image.new("L", a.size, rgb[2]), a))


def draw_alaska(im, cx, cy, k, fill=(200, 32, 30), glow=None):
    m = alaska_mask(cx, cy, k)
    if glow:
        im.alpha_composite(solid(glow, m.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(28))))
    im.alpha_composite(solid((0, 0, 0), m.filter(ImageFilter.GaussianBlur(12)).point(lambda v: int(v * .8))), (8, 12))
    im.alpha_composite(solid((255, 250, 240), m.filter(ImageFilter.MaxFilter(9))))
    im.alpha_composite(solid(fill, m))
    return m


def text(im, xy, s, size, fill, anchor="la", stroke=9, font=BK, rot=0):
    f = ImageFont.truetype(font, size)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).text(xy, s, font=f, fill=(0, 0, 0, 200), anchor=anchor, stroke_width=stroke + 8, stroke_fill=(0, 0, 0, 200))
    lay = lay.filter(ImageFilter.GaussianBlur(8))
    ImageDraw.Draw(lay).text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(10, 8, 6))
    if rot:
        lay = lay.rotate(rot, center=xy, resample=Image.BICUBIC)
    im.alpha_composite(lay)


def tag(im, x, y, s, size=78, rot=-7, bg=YEL, fg=(25, 18, 8)):
    f = ImageFont.truetype(BK, size)
    tw = f.getbbox(s)[2] + 60; th = size + 50
    t = Image.new("RGBA", (tw + 20, th + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(t)
    d.rounded_rectangle([10, 10, tw + 10, th + 10], 16, fill=bg, outline=(20, 14, 6), width=7)
    d.text(((tw + 20) / 2, (th + 20) / 2 + 2), s, font=f, fill=fg, anchor="mm")
    t = t.rotate(rot, expand=True, resample=Image.BICUBIC)
    sh = t.split()[3].filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * .75))
    im.alpha_composite(solid((0, 0, 0), sh), (x - t.width // 2 + 10, y - t.height // 2 + 14))
    im.alpha_composite(t, (x - t.width // 2, y - t.height // 2))


def stamp(im, x, y, s, size, rot, col=RED):
    f = ImageFont.truetype(BK, size)
    bw = f.getbbox(s)[2] + 70; bh = size + 56
    t = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(t)
    d.rectangle([6, 6, bw - 6, bh - 6], outline=col + (255,), width=10)
    d.text((bw / 2, bh / 2 + 3), s, font=f, fill=col + (255,), anchor="mm")
    t = t.rotate(rot, expand=True, resample=Image.BICUBIC)
    sh = t.split()[3].filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * .6))
    im.alpha_composite(solid((0, 0, 0), sh), (x - t.width // 2 + 4, y - t.height // 2 + 6))
    im.alpha_composite(t, (x - t.width // 2, y - t.height // 2))


def v1(out):
    """Zar vs Seward, Alaska between them"""
    im = Image.new("RGBA", (W, H), (14, 12, 12, 255))
    tz = load("assets/teil8/L8_07.jpg", 520, 720, 0.40, 0.0, 1.12).convert("RGBA")
    sw = load("assets/teil9/L9_03.jpg", 520, 720, 0.50, 0.0, 1.12).convert("RGBA")
    tz.putalpha(grad(520, 720, lambda x, y: 255 * min(1, (1 - x) / 0.25)))
    sw.putalpha(grad(520, 720, lambda x, y: 255 * min(1, x / 0.25)))
    im.alpha_composite(tz, (0, 0)); im.alpha_composite(sw, (760, 0))
    # red / blue light from the sides
    im.alpha_composite(solid((170, 20, 20), grad(W, H, lambda x, y: 70 * max(0, 1 - x / 0.45))))
    im.alpha_composite(solid((20, 50, 160), grad(W, H, lambda x, y: 70 * max(0, (x - 0.55) / 0.45))))
    im.alpha_composite(solid((0, 0, 0), grad(W, H, lambda x, y: 210 * max(0, (y - 0.62) / 0.38) ** 1.2)))
    draw_alaska(im, 655, 250, 11.5, glow=(255, 180, 60))
    tag(im, 640, 445, "7,2 MIO. $", 62, -6)
    text(im, (W / 2, 690), "GRÖSSTER FEHLER?", 108, YEL, "ms")
    im.convert("RGB").save(out, quality=94)


def v2(out):
    """big Tsar + Alaska with VERKAUFT stamp"""
    im = Image.new("RGBA", (W, H), (20, 16, 14, 255))
    bg = load("assets/teil1/L1_16.jpg", W, H, 0.5, 0.5).convert("RGBA")
    bg = Image.blend(bg, Image.new("RGBA", (W, H), (10, 14, 22, 255)), 0.45)
    im.alpha_composite(bg)
    tz = load("assets/teil8/L8_07.jpg", 640, 720, 0.40, 0.0, 1.32).convert("RGBA")
    tz.putalpha(grad(640, 720, lambda x, y: 255 * min(1, (1 - x) / 0.28)))
    im.alpha_composite(tz, (0, 0))
    draw_alaska(im, 960, 300, 17.0, glow=(255, 120, 40))
    stamp(im, 945, 330, "VERKAUFT", 86, 14, (235, 235, 225))
    im.alpha_composite(solid((0, 0, 0), grad(W, H, lambda x, y: 220 * max(0, (y - 0.6) / 0.4) ** 1.2)))
    text(im, (40, 690), "FÜR 7,2 MIO. $?!", 116, YEL, "ls")
    im.convert("RGB").save(out, quality=94)


def v3(out):
    """flag falling on bayonets"""
    im = load("assets/teil1/L1_10.jpg", W, H, 0.5, 0.0).convert("RGBA")
    im.alpha_composite(solid((0, 0, 0), grad(W, H, lambda x, y: 200 * max(0, (y - 0.55) / 0.45) ** 1.1)))
    im.alpha_composite(solid((0, 0, 0), grad(W, H, lambda x, y: 120 * max(0, 1 - x / 0.5))))
    text(im, (40, 560), "ALASKA", 130, WHITE, "ls")
    text(im, (40, 690), "VERKAUFT!", 150, YEL, "ls")
    tag(im, 1060, 110, "7,2 MIO. $", 70, 6)
    im.convert("RGB").save(out, quality=94)


if __name__ == "__main__":
    os.makedirs("thumbs", exist_ok=True)
    v1("thumbs/thumb_A.jpg"); v2("thumbs/thumb_B.jpg"); v3("thumbs/thumb_C.jpg")
