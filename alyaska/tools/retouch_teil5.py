import sys
sys.path.insert(0, "tools")
from PIL import Image
from retouch_teil4_lib import patch
jobs = {
 "L5_04": [((1250, 720, 1344, 768), -120, 0)],
 "L5_06": [((0, 728, 140, 768), 160, 0)],
 "L5_03": [((1188, 712, 1300, 746), -100, 0)],
 "L5_11": [((0, 740, 90, 768), 110, 0)],
}
for n, ps in jobs.items():
    im = Image.open(f"assets/teil5/orig/{n}.jpg").convert("RGB")
    for b, dx, dy in ps: patch(im, b, dx, dy, feather=6)
    im.save(f"assets/teil5/{n}.jpg", quality=95)

from PIL import ImageFilter, ImageDraw


def smear(im, box, r=7, feather=5):
    x0, y0, x1, y1 = box
    pad = 3 * r
    src = im.crop((x0 - pad, y0 - pad, x1 + pad, y1 + pad))
    for _ in range(3):
        src = src.filter(ImageFilter.MedianFilter(9)).filter(ImageFilter.GaussianBlur(r))
    src = src.crop((pad, pad, pad + x1 - x0, pad + y1 - y0))
    m = Image.new("L", (x1 - x0, y1 - y0), 0)
    ImageDraw.Draw(m).rectangle((feather, feather, x1 - x0 - feather, y1 - y0 - feather), fill=255)
    im.paste(src, (x0, y0), m.filter(ImageFilter.GaussianBlur(feather / 2)))


# L5_19: map lettering
im = Image.open("assets/teil5/orig/L5_19.jpg").convert("RGB")
for b in [(792, 58, 914, 92), (1212, 38, 1340, 98), (942, 248, 1194, 284)]:
    smear(im, b)
im.save("assets/teil5/L5_19.jpg", quality=95)

# L5_30: signature
im = Image.open("assets/teil5/orig/L5_30.jpg").convert("RGB")
patch(im, (0, 740, 140, 768), 160, 0, feather=6)
im.save("assets/teil5/L5_30.jpg", quality=95)

# L5_23, L5_26: crop away English lettering (banner, map titles, crate labels, book spines)
for n, box in [("L5_23", (0, 329, 780, 768)), ("L5_26", (280, 0, 1062, 440))]:
    im = Image.open(f"assets/teil5/orig/{n}.jpg").convert("RGB")
    im.crop(box).resize((1344, 768), Image.LANCZOS).save(f"assets/teil5/{n}.jpg", quality=95)

# Teil 5, third batch
im = Image.open("assets/teil5/orig/L5_33.jpg").convert("RGB")
smear(im, (68, 108, 175, 162))
im.save("assets/teil5/L5_33.jpg", quality=95)

im = Image.open("assets/teil5/orig/L5_41.jpg").convert("RGB")   # utility poles
patch(im, (418, 160, 470, 312), -54, 0, feather=8)
patch(im, (604, 205, 646, 348), 52, 0, feather=8)
im.save("assets/teil5/L5_41.jpg", quality=95)

im = Image.open("assets/teil5/orig/L5_46.jpg").convert("RGB")   # modern motor yacht
patch(im, (1172, 396, 1252, 432), 0, 30, feather=6)
im.save("assets/teil5/L5_46.jpg", quality=95)

im = Image.open("assets/teil5/orig/L5_47.jpg").convert("RGB")   # signature
patch(im, (0, 735, 130, 768), 150, 0, feather=6)
im.save("assets/teil5/L5_47.jpg", quality=95)

# Regenerated L5_35 still had crested helmets: keep only the totem poles in the mist
im = Image.open("assets/teil5/orig/L5_35.jpg").convert("RGB")
im = im.crop((846, 0, 1344, 280)).resize((1344, 768), Image.LANCZOS)
patch(im, (690, 736, 770, 768), -90, 0, feather=8)
im.save("assets/teil5/L5_35.jpg", quality=95)

# Regenerated L5_44 church: utility poles on the right, crop to church and cabin
im = Image.open("assets/teil5/orig/L5_44.jpg").convert("RGB")
im.crop((0, 30, 772, 464)).resize((1344, 768), Image.LANCZOS).save("assets/teil5/L5_44.jpg", quality=95)
