#!/usr/bin/env python3
"""YouTube thumbnail 1280x720: flag painting + Alaska silhouette with price tag."""
import math, sys
sys.path.insert(0, "tools")
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
from map_alaska import state

W, H = 1280, 720
BLACK = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
SERIF = "/usr/share/fonts/opentype/linux-libertine/LinLibertine_RB.otf"
bg = Image.open("assets/teil1/L1_05.jpg").convert("RGB")
s = max(W / bg.width, H / bg.height)
bg = bg.resize((round(bg.width * s), round(bg.height * s)), Image.LANCZOS)
ox = round((bg.width - W) * 0.20)
bg = bg.crop((ox, 0, ox + W, H))
bg = ImageEnhance.Contrast(ImageEnhance.Color(bg).enhance(1.15)).enhance(1.12)
im = bg.convert("RGBA")
# vignette / darken right half for the map
sh = Image.new("L", (W, H), 0)
d = ImageDraw.Draw(sh)
for x in range(W):
    d.line([(x, 0), (x, H)], fill=int(150 * max(0, (x - 520) / 760) ** 1.2))
im.alpha_composite(Image.merge("RGBA", (*(Image.new("L", (W, H), 0),) * 3, sh)))
bot = Image.new("L", (W, H), 0)
d = ImageDraw.Draw(bot)
for y in range(H):
    d.line([(0, y), (W, y)], fill=int(190 * max(0, (y - 400) / 320) ** 1.3))
im.alpha_composite(Image.merge("RGBA", (*(Image.new("L", (W, H), 0),) * 3, bot)))

# Alaska silhouette
g = state("Alaska")
polys = [p for p in g.geoms] if g.geom_type == "MultiPolygon" else [g]
def pj(lon, lat):
    if lon > 0:
        lon -= 360
    return (lon + 152) * math.cos(math.radians(lat)) * 18.5, -(lat - 63) * 18.5
cx, cy = 1000, 300
mask = Image.new("L", (W * 2, H * 2), 0)
md = ImageDraw.Draw(mask)
for p in polys:
    if p.area < 0.02:
        continue
    pts = [(2 * (cx + x), 2 * (cy + y)) for x, y in (pj(*c) for c in p.exterior.coords)]
    md.polygon(pts, fill=255)
mask = mask.resize((W, H), Image.LANCZOS)
shadow = mask.filter(ImageFilter.GaussianBlur(14))
im.alpha_composite(Image.merge("RGBA", (*(Image.new("L", (W, H), 0),) * 3, shadow.point(lambda v: v * 0.8))), (10, 14))
edge = mask.filter(ImageFilter.MaxFilter(9))
im.alpha_composite(Image.merge("RGBA", (Image.new("L", (W, H), 250), Image.new("L", (W, H), 244),
                                        Image.new("L", (W, H), 230), edge)))
im.alpha_composite(Image.merge("RGBA", (Image.new("L", (W, H), 196), Image.new("L", (W, H), 40),
                                        Image.new("L", (W, H), 36), mask)))

def text(xy, s, font, fill, stroke=8, anchor="la", rot=0):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    ld.text(xy, s, font=font, fill=(0, 0, 0, 160), anchor=anchor, stroke_width=stroke + 6, stroke_fill=(0, 0, 0, 90))
    lay = lay.filter(ImageFilter.GaussianBlur(6))
    ImageDraw.Draw(lay).text(xy, s, font=font, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(15, 12, 10))
    if rot:
        lay = lay.rotate(rot, center=xy, resample=Image.BICUBIC)
    im.alpha_composite(lay)

# price tag
tag = Image.new("RGBA", (420, 150), (0, 0, 0, 0))
td = ImageDraw.Draw(tag)
td.rounded_rectangle([6, 6, 414, 144], 18, fill=(246, 214, 92), outline=(30, 22, 10), width=7)
td.text((210, 77), "7,2 MIO. $", font=ImageFont.truetype(BLACK, 82), fill=(30, 22, 10), anchor="mm")
tag = tag.rotate(-8, expand=True, resample=Image.BICUBIC)
sh2 = tag.split()[3].filter(ImageFilter.GaussianBlur(10))
im.alpha_composite(Image.merge("RGBA", (*(Image.new("L", sh2.size, 0),) * 3, sh2.point(lambda v: v * 0.7))), (812, 452))
im.alpha_composite(tag, (800, 440))

text((40, 470), "RUSSLAND", ImageFont.truetype(BLACK, 92), (255, 255, 255))
text((40, 568), "VERKAUFT?!", ImageFont.truetype(BLACK, 120), (255, 214, 72))
im.convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "thumbnail.jpg", quality=93)
