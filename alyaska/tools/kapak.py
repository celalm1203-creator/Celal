#!/usr/bin/env python3
"""Final thumbnail: user's Leonardo portraits (cut out) over our own map, plus text."""
import sys
sys.path.insert(0, "tools")
import map_alaska as M
from map_alaska import Image, ImageDraw, W, H, base, state
from maps6 import cam, shade_geom
from maps7 import USA_C, BRIT
from maps9 import us_parts
from PIL import ImageFilter, ImageEnhance, ImageFont
from thumbs import solid, grad, text, tag, BK, YEL

TW, TH = 1280, 720
P = base("pacific")
cs = M.countries("50m")
mp, b = cam(P, (-146.0, 55.5), 0.80)
lay = mp.convert("RGBA")
shade_geom(lay, P, b, cs["RUS"], (190, 40, 30), 0.38, (150, 30, 25), 3)
shade_geom(lay, P, b, cs["CAN"], BRIT, 0.22, BRIT, 3)
shade_geom(lay, P, b, us_parts()[2], USA_C, 0.40, USA_C, 3)
ak = state("Alaska")
# Alaska: glow + strong red
gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
M.fill_geom(gl, M.to_frame(P.geom_px(ak), b), (255, 190, 70), 1.0, (255, 190, 70), 30)
lay.alpha_composite(gl.filter(ImageFilter.GaussianBlur(30)))
shade_geom(lay, P, b, ak, (215, 30, 25), 0.88, (255, 240, 220), 6)
mp = lay.convert("RGB").resize((TW, TH), Image.LANCZOS)
# warm, darker, vintage grade so it sits with the painting
mp = ImageEnhance.Contrast(ImageEnhance.Brightness(ImageEnhance.Color(mp).enhance(1.05)).enhance(0.80)).enhance(1.18)
im = mp.convert("RGBA")
im.alpha_composite(solid((60, 30, 10), Image.new("L", (TW, TH), 50)))
im.alpha_composite(solid((0, 0, 0), grad(TW, TH, lambda x, y: 255 * min(1, (abs(x - .5) * 1.25) ** 2.2 + max(0, y - .55) ** 1.5 * 1.6))))
# red light from the left, blue from the right
im.alpha_composite(solid((170, 25, 20), grad(TW, TH, lambda x, y: 80 * max(0, 1 - x / 0.38))))
im.alpha_composite(solid((25, 55, 170), grad(TW, TH, lambda x, y: 80 * max(0, (x - 0.62) / 0.38))))

cut = Image.open("kapak/cut_birefnet-portrait.png").convert("RGBA")
s = TH / cut.height
cut = cut.resize((round(cut.width * s), TH), Image.LANCZOS)
ox = (TW - cut.width) // 2
a = cut.split()[3]
halo = Image.new("L", (TW, TH), 0); halo.paste(a, (ox, 0))
im.alpha_composite(solid((0, 0, 0), halo.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(22)).point(lambda v: int(v * .85))))
im.alpha_composite(cut, (ox, 0))
# bottom darkening for the headline
im.alpha_composite(solid((0, 0, 0), grad(TW, TH, lambda x, y: 230 * max(0, (y - 0.68) / 0.32) ** 1.3)))
tag(im, 640, 468, "7,2 MIO. $", 64, -6)
text(im, (TW / 2, 700), "GRÖSSTER FEHLER?", 116, YEL, "ms")
im.convert("RGB").save("kapak/kapak_final.jpg", quality=95)
