import sys, shutil, os
sys.path.insert(0, "tools")
from PIL import Image
from retouch_teil4_lib import patch
from retouch_teil6 import smear

O, D = "assets/teil10/orig", "assets/teil10"
os.makedirs(D, exist_ok=True)
for f in sorted(os.listdir(O)):
    if f.endswith(".jpg"):
        shutil.copy(f"{O}/{f}", f"{D}/{f}")


def soft(im, box, r=3, feather=14):
    """gentle blur: print becomes unreadable but the paper/light keeps its look"""
    from PIL import ImageFilter
    x0, y0, x1, y1 = box
    src = im.crop((x0 - 10, y0 - 10, x1 + 10, y1 + 10)).filter(ImageFilter.GaussianBlur(r)).crop((10, 10, 10 + x1 - x0, 10 + y1 - y0))
    m = Image.new("L", src.size, 0)
    m.paste(255, (feather, feather, src.width - feather, src.height - feather))
    m = m.filter(ImageFilter.GaussianBlur(feather / 2))
    im.paste(src, (x0, y0), m)


def edit(n, fn):
    im = Image.open(f"{D}/{n}.jpg").convert("RGB")
    im = fn(im) or im
    im.save(f"{D}/{n}.jpg", quality=95)


# L10_01: the newsboy's paper says "WASINGTON" (misspelt) -> smear that print
edit("L10_01", lambda im: soft(im, (890, 410, 1095, 550), 3.5))


# L10_03: chandeliers with electric-looking shades -> soften to a blur of light
def l03(im):
    soft(im, (185, 135, 365, 245), 5, 22)
    soft(im, (1020, 215, 1125, 292), 5, 18)
edit("L10_03", l03)

# L10_04: small signature bottom-left
edit("L10_04", lambda im: patch(im, (0, 742, 70, 766), 90, 0, 6))

# L10_06: telegraph poles and wires on the left (none in Sitka 1867), signature -> crop
im = Image.open(f"{O}/L10_06.jpg").convert("RGB")
im = im.crop((390, 60, 1344, 605)).resize((1344, 768), Image.LANCZOS)
soft(im, (240, 445, 335, 535), 9, 20)   # white modern-looking steamer in the fog
im.save(f"{D}/L10_06.jpg", quality=95)


# L10_07: crate lettering "SITKA 1867", signature
def l07(im):
    soft(im, (20, 515, 160, 615), 8, 18)
    patch(im, (1280, 740, 1340, 762), -80, 0, 6)
edit("L10_07", l07)
