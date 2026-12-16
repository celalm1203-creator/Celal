#!/usr/bin/env python3
"""Final thumbnail: user's Leonardo portraits (cut out) over our own dramatic map, plus text.
    python3 tools/kapak.py            -> kapak/kapak_final.jpg (+ variant B)"""
import sys
sys.path.insert(0, "tools")
import map_alaska as M
from map_alaska import Image, ImageDraw, W, H, base, state, fpt
from maps6 import cam
from maps9 import us_parts
from PIL import ImageFilter, ImageEnhance, ImageFont, ImageChops, ImageOps
from thumbs import solid, grad, text, tag, BK, YEL, WHITE

TW, TH = 1280, 720
SERIF = "/usr/share/fonts/opentype/linux-libertine/LinLibertine_RB.otf"
P = base("pacific")
cs = M.countries("50m")
relief, b = cam(P, (-147.0, 57.0), 0.74)


def mask(geoms, grow=0):
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    for g in geoms:
        for p in M.polys(M.to_frame(P.geom_px(g), b)):
            d.polygon(list(p.exterior.coords), fill=255)
            for i in p.interiors:
                d.polygon(list(i.coords), fill=0)
    if grow:
        m = m.filter(ImageFilter.MaxFilter(grow))
    return m


land = mask(list(cs.values()))
ak = mask([state("Alaska")])
rus = mask([cs["RUS"]])
us = mask([us_parts()[2]])
lum = ImageOps.autocontrast(relief.convert("L"), cutoff=1)

# ocean: deep navy with a soft light in the middle
ocean = Image.new("RGB", (W, H), (10, 26, 40))
ocean.paste((22, 52, 72), (0, 0), grad(W, H, lambda x, y: 255 * max(0, 1 - ((x - .5) ** 2 + (y - .35) ** 2) * 3.2)).resize((W, H)))
# land: antique gold, shaded by the relief
gold = Image.merge("RGB", [lum.point(lambda v, k=k: int(v * k)) for k in (0.78, 0.62, 0.40)])
img = Image.composite(gold, ocean, land)
# coast glow line
edge = ImageChops.subtract(land.filter(ImageFilter.MaxFilter(5)), land)
img.paste((235, 200, 130), (0, 0), edge.point(lambda v: int(v * .55)))
img = img.convert("RGBA")
# graticule
gr = Image.new("RGBA", (W, H), (0, 0, 0, 0))
gd = ImageDraw.Draw(gr)
for lon in range(-200, -60, 10):
    gd.line([fpt(P, b, lon, la) for la in range(30, 85, 2)], fill=(220, 190, 120, 55), width=2)
for la in range(40, 85, 10):
    gd.line([fpt(P, b, lo, la) for lo in range(-210, -50, 2)], fill=(220, 190, 120, 55), width=2)
img.alpha_composite(gr)
# Russia dark red, America dark blue
img.alpha_composite(solid((150, 20, 15), rus.point(lambda v: int(v * .55))))
img.alpha_composite(solid((25, 50, 140), us.point(lambda v: int(v * .50))))
# Alaska: fire glow + bright red + white rim
img.alpha_composite(solid((255, 120, 30), ak.filter(ImageFilter.MaxFilter(31)).filter(ImageFilter.GaussianBlur(45))))
img.alpha_composite(solid((255, 200, 80), ak.filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.GaussianBlur(12))))
img.alpha_composite(solid((255, 245, 225), ak.filter(ImageFilter.MaxFilter(9))))
red = Image.merge("RGB", [lum.point(lambda v, k=k, o=o: int(o + v * k)) for k, o in ((0.30, 175), (0.10, 18), (0.08, 14))])
img.paste(red, (0, 0), ak)

mp = img.resize((TW, TH), Image.LANCZOS)
im = mp.convert("RGBA")
im.alpha_composite(solid((0, 0, 0), grad(TW, TH, lambda x, y: 255 * min(1, (abs(x - .5) * 1.3) ** 2.4 + max(0, y - .55) ** 1.5 * 1.6))))
im.alpha_composite(solid((190, 25, 20), grad(TW, TH, lambda x, y: 90 * max(0, 1 - x / 0.36))))
im.alpha_composite(solid((25, 60, 190), grad(TW, TH, lambda x, y: 90 * max(0, (x - 0.64) / 0.36))))


def label(im, xy, s, size, fill):
    f = ImageFont.truetype(SERIF, size)
    lay = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    sp = " ".join(s)
    d.text(xy, sp, font=f, fill=(0, 0, 0, 230), anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0, 230))
    lay = lay.filter(ImageFilter.GaussianBlur(4))
    ImageDraw.Draw(lay).text(xy, sp, font=f, fill=fill, anchor="mm")
    im.alpha_composite(lay)


im.save("kapak/_bg0.png")
label(im, (575, 205), "ALASKA", 44, (255, 236, 205))

im.save("kapak/_bg.png")
cut = Image.open("kapak/cut_birefnet-portrait.png").convert("RGBA")
s = TH / cut.height
cut = cut.resize((round(cut.width * s), TH), Image.LANCZOS)
ox = (TW - cut.width) // 2
a = cut.split()[3]
halo = Image.new("L", (TW, TH), 0); halo.paste(a, (ox, 0))
im.alpha_composite(solid((0, 0, 0), halo.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(22)).point(lambda v: int(v * .85))))
im.alpha_composite(cut, (ox, 0))
fg = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
fg.alpha_composite(solid((0, 0, 0), halo.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(22)).point(lambda v: int(v * .85))))
fg.alpha_composite(cut, (ox, 0))
fg.save("kapak/_fg.png")
im.alpha_composite(solid((0, 0, 0), grad(TW, TH, lambda x, y: 235 * max(0, (y - 0.66) / 0.34) ** 1.2)))
base_im = im.copy()

# A: "Der dümmste Deal?"
tag(im, 640, 455, "NUR 7,2 MIO. $", 54, -6)
text(im, (TW / 2, 700), "DER DÜMMSTE DEAL?", 112, YEL, "ms")
im.convert("RGB").save("kapak/kapak_final.jpg", quality=95)

# B: "Spottbillig verkauft!"
im = base_im.copy()
tag(im, 640, 455, "4 $ PRO KM²", 56, -6, (230, 40, 30), WHITE)
text(im, (TW / 2, 700), "SPOTTBILLIG VERKAUFT!", 96, YEL, "ms")
im.convert("RGB").save("kapak/kapak_B.jpg", quality=95)

# C: "Verschenkt?!" - one huge word, fits the title "Russlands größter Fehler?"
im = base_im.copy()
tag(im, 640, 455, "NUR 7,2 MIO. $", 54, -6)
text(im, (TW / 2, 705), "VERSCHENKT?!", 150, YEL, "ms", stroke=10)
im.convert("RGB").save("kapak/kapak_C.jpg", quality=95)

# D: then and now
im = base_im.copy()
tag(im, 560, 440, "1867: 7,2 MIO. $", 44, -6, (230, 40, 30), WHITE)
text(im, (TW / 2, 700), "HEUTE: MILLIARDEN!", 104, YEL, "ms")
im.convert("RGB").save("kapak/kapak_D.jpg", quality=95)
