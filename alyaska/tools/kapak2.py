#!/usr/bin/env python3
"""Thumbnail styles E-H on the prepared layers kapak/_bg.png (map) and kapak/_fg.png (portraits)."""
import random, sys
sys.path.insert(0, "tools")
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
from thumbs import solid, grad

TW, TH = 1280, 720
BG = Image.open("kapak/_bg.png").convert("RGBA")
BG0 = Image.open("kapak/_bg0.png").convert("RGBA")
FG = Image.open("kapak/_fg.png").convert("RGBA")
GOLD, WHITE, RED = (246, 200, 90), (255, 255, 255), (225, 35, 30)


def font(name, size, var=None):
    f = ImageFont.truetype(f"fonts/{name}.ttf", size)
    if var:
        f.set_variation_by_name(var)
    return f


def rich(im, cx, y, segs, f, track=0, stroke=0, shadow=200, anchor_y="s"):
    """segments [(text, colour)] centred on cx, baseline y"""
    widths = [sum(f.getlength(ch) + track for ch in t) - track for t, _ in segs]
    sp = f.getlength(" ")
    total = sum(widths) + sp * (len(segs) - 1)
    x = cx - total / 2
    lay = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    top = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    d, dt = ImageDraw.Draw(lay), ImageDraw.Draw(top)
    for (t, col), w in zip(segs, widths):
        xx = x
        for ch in t:
            d.text((xx, y), ch, font=f, fill=(0, 0, 0, shadow), anchor="l" + anchor_y, stroke_width=stroke + 10, stroke_fill=(0, 0, 0, shadow))
            dt.text((xx, y), ch, font=f, fill=col, anchor="l" + anchor_y, stroke_width=stroke, stroke_fill=(12, 8, 6))
            xx += f.getlength(ch) + track
        x += w + sp
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(10)))
    im.alpha_composite(top)


def gold_text(im, cx, y, s, f, track=0):
    """big text with a vertical gold gradient, dark edge and glow"""
    m = Image.new("L", (TW, TH), 0)
    d = ImageDraw.Draw(m)
    w = sum(f.getlength(ch) + track for ch in s) - track
    x = cx - w / 2
    for ch in s:
        d.text((x, y), ch, font=f, fill=255, anchor="ls")
        x += f.getlength(ch) + track
    im.alpha_composite(solid((0, 0, 0), m.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * .9))))
    im.alpha_composite(solid((40, 25, 8), m.filter(ImageFilter.MaxFilter(7))))
    g = Image.new("RGB", (TW, TH))
    gd = ImageDraw.Draw(g)
    bb = m.getbbox()
    for yy in range(TH):
        k = min(1, max(0, (yy - bb[1]) / max(1, bb[3] - bb[1])))
        c = [int(a + (b - a) * k) for a, b in zip((255, 236, 170), (196, 128, 40))]
        gd.line([(0, yy), (TW, yy)], fill=tuple(c))
    im.paste(g, (0, 0), m)


def stamp(im, cx, cy, s, f, rot, col=RED):
    w = int(f.getlength(s)) + 90; h = int(f.size * 1.05) + 70
    t = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(t)
    d.rectangle([8, 8, w - 8, h - 8], outline=255, width=12)
    d.rectangle([24, 24, w - 24, h - 24], outline=255, width=4)
    d.text((w / 2, h / 2 + 4), s, font=f, fill=255, anchor="mm")
    random.seed(4)
    noise = Image.new("L", (w, h), 255)
    nd = ImageDraw.Draw(noise)
    for _ in range(w * h // 110):
        x, y = random.randrange(w), random.randrange(h)
        r = random.choice((1, 1, 2, 3))
        nd.ellipse([x - r, y - r, x + r, y + r], fill=random.choice((0, 60, 120)))
    t = ImageChops.multiply(t, noise.filter(ImageFilter.GaussianBlur(0.6)))
    t = t.rotate(rot, expand=True, resample=Image.BICUBIC)
    ox, oy = int(cx - t.width / 2), int(cy - t.height / 2)
    sh = Image.new("L", (TW, TH), 0); sh.paste(t, (ox, oy))
    im.alpha_composite(solid((0, 0, 0), sh.filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * .7))))
    im.alpha_composite(solid(col, sh.point(lambda v: int(v * .95))))


def bottom(im, k=1.0):
    im.alpha_composite(solid((0, 0, 0), grad(TW, TH, lambda x, y: 240 * k * max(0, (y - 0.62) / 0.38) ** 1.1)))


def make(name, behind=None, front=None, bg=None):
    im = (bg or BG).copy()
    if behind:
        behind(im)
    im.alpha_composite(FG)
    bottom(im)
    if front:
        front(im)
    im.convert("RGB").save(f"kapak/kapak_{name}.jpg", quality=95)


# E: rubber stamp VERKAUFT on Alaska + price line
make("E", front=lambda im: (stamp(im, 600, 215, "VERKAUFT", font("Anton-Regular", 120), 12, (250, 244, 228)),
                            rich(im, 640, 690, [("FÜR", WHITE), ("7,2 MILLIONEN", GOLD), ("DOLLAR", WHITE)],
                                 font("Anton-Regular", 92), 3)), bg=BG0)

# F: giant gold ALASKA behind the two men + one line in front
make("F", front=lambda im: (gold_text(im, 615, 250, "ALASKA", font("Cinzel", 112, "Black"), 6), rich(im, 640, 690, [("FÜR", WHITE), ("7,2 MIO. $", RED), ("VERKAUFT", WHITE)],
                           font("Anton-Regular", 104), 3)), bg=BG0)

# G: WARUM VERKAUFT?
make("G", front=lambda im: rich(im, 640, 700, [("WARUM", WHITE), ("VERKAUFT?", RED)], font("Anton-Regular", 150), 4))

# H: the price as the hero
make("H", front=lambda im: (rich(im, 640, 560, [("DER PREIS FÜR GANZ ALASKA", WHITE)], font("Oswald", 42, "SemiBold"), 6),
                            gold_text(im, 640, 705, "7.200.000 $", font("Anton-Regular", 170), 4)))

# I: "Alaska – für wie viel verkauft?"
make("I", front=lambda im: (gold_text(im, 615, 250, "ALASKA", font("Cinzel", 112, "Black"), 6),
                            rich(im, 640, 690, [("FÜR", WHITE), ("WIE VIEL", RED), ("VERKAUFT?", WHITE)],
                                 font("Anton-Regular", 110), 3)), bg=BG0)

# J: "Wie viel kostete Alaska?"
make("J", front=lambda im: rich(im, 640, 690, [("WIE VIEL", RED), ("KOSTETE ALASKA?", WHITE)],
                                font("Anton-Regular", 104), 3))
