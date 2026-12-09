#!/usr/bin/env python3
"""YouTube thumbnail: python3 thumbnail.py base.jpg out.jpg"""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

FD = "/usr/share/fonts/opentype"
F_BOLD = f"{FD}/linux-libertine/LinLibertine_RB.otf"
F_SEMI = f"{FD}/linux-libertine/LinLibertine_RZ.otf"
W, H = 1280, 720
GOLD = (232, 196, 120)
CREAM = (250, 240, 222)


def spaced_w(d, text, font, sp):
    return sum(d.textlength(c, font=font) for c in text) + sp * (len(text) - 1)


def spaced(d, xy, text, font, fill, sp, **kw):
    x, y = xy
    for c in text:
        d.text((x, y), c, font=font, fill=fill, **kw)
        x += d.textlength(c, font=font) + sp


def main(src, out):
    im = Image.open(src).convert("RGB").resize((W, H), Image.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(1.10)
    im = ImageEnhance.Color(im).enhance(1.08)
    im = ImageEnhance.Sharpness(im).enhance(1.3)

    # darken the upper-left so the text pops off the red sky
    shade = Image.new("L", (W, H), 0)
    sd = ImageDraw.Draw(shade)
    for x in range(W):
        for_y = max(0.0, 1 - x / 820)
        sd.line([(x, 0), (x, H)], fill=int(170 * for_y ** 1.4))
    vert = Image.linear_gradient("L").resize((W, H)).point(lambda v: 255 - v)  # top strong
    shade = Image.composite(shade, Image.new("L", (W, H), 0), vert.point(lambda v: min(255, v + 90)))
    im = Image.composite(Image.new("RGB", (W, H), (12, 4, 2)), im, shade)

    # vignette
    vig = Image.new("L", (W, H), 0)
    ImageDraw.Draw(vig).ellipse([-260, -200, W + 260, H + 200], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(120))
    im = Image.composite(im, Image.new("RGB", (W, H), (0, 0, 0)), vig)

    txt = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(txt)
    f_top = ImageFont.truetype(F_SEMI, 40)
    f_big = ImageFont.truetype(F_BOLD, 118)
    f_sub = ImageFont.truetype(F_BOLD, 50)
    x0 = 56
    spaced(d, (x0 + 4, 48), "RUSSLAND 1812", f_top, GOLD, 12)
    d.text((x0, 92), "NAPOLEONS", font=f_big, fill=CREAM)
    d.text((x0, 204), "UNTERGANG", font=f_big, fill=CREAM)
    # red banner with the hook
    sub = "600.000 MANN – VERLOREN"
    sw = spaced_w(d, sub, f_sub, 3)
    by = 348
    d.rectangle([x0, by, x0 + sw + 44, by + 74], fill=(150, 18, 14, 235))
    d.rectangle([x0, by, x0 + 8, by + 74], fill=GOLD + (255,))
    spaced(d, (x0 + 28, by + 8), sub, f_sub, (255, 246, 230), 3)

    # shadow for legibility
    a = txt.split()[3]
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh.putalpha(a.filter(ImageFilter.GaussianBlur(9)).point(lambda v: min(255, int(v * 1.6))))
    base = im.convert("RGBA")
    base.alpha_composite(sh, (4, 6))
    base.alpha_composite(txt)
    base.convert("RGB").save(out, quality=92, optimize=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
