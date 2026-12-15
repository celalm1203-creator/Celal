import sys, shutil, os
sys.path.insert(0, "tools")
import numpy as np
from PIL import Image, ImageFilter
from retouch_teil4_lib import patch
from retouch_teil6 import smear

O, D = "assets/teil9/orig", "assets/teil9"
os.makedirs(D, exist_ok=True)
for f in sorted(os.listdir(O)):
    if f.endswith(".jpg") and not os.path.exists(f"{D}/{f}"):
        shutil.copy(f"{O}/{f}", f"{D}/{f}")


def save_crop(n, box):
    im = Image.open(f"{O}/{n}.jpg").convert("RGB")
    im.crop(box).resize((1344, 768), Image.LANCZOS).save(f"{D}/{n}.jpg", quality=95)


# electric-looking lamp shades cut away
save_crop("L9_03", (0, 0, 1040, 594))      # table lamp right
save_crop("L9_08", (0, 0, 1150, 657))      # bedside lamp right
save_crop("L9_10", (220, 0, 1344, 642))    # lamp left
save_crop("L9_11", (64, 0, 1344, 731))     # lamp edge left
save_crop("L9_12", (330, 0, 1344, 579))    # big table lamp left

# L9_04: the scars looked like fresh bloody cuts -> tone the red down to healed scar tissue
im = Image.open(f"{O}/L9_04.jpg").convert("RGB")
a = np.asarray(im).astype(float)
for x0, y0, x1, y1 in [(555, 285, 655, 395), (725, 315, 805, 385)]:
    reg = a[y0:y1, x0:x1]
    r, g, b = reg[..., 0], reg[..., 1], reg[..., 2]
    red = np.clip((r - (g + b) / 2 - 42) / 35, 0, 1)
    yy, xx = np.mgrid[0:reg.shape[0], 0:reg.shape[1]]
    win = np.clip(np.minimum.reduce([xx, yy, reg.shape[1] - 1 - xx, reg.shape[0] - 1 - yy]) / 12, 0, 1)
    red = red * win
    m = Image.fromarray((red * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))
    red = np.asarray(m).astype(float)[..., None] / 255
    skin = np.array([196, 150, 128], float)
    reg[:] = reg * (1 - 0.75 * red) + (0.55 * skin + 0.45 * reg.mean(-1, keepdims=True)) * 0.75 * red
Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(f"{D}/L9_04.jpg", quality=95)

# L9_05: signature bottom right
im = Image.open(f"{O}/L9_05.jpg").convert("RGB")
patch(im, (1210, 732, 1300, 760), -110, 0, feather=6)
im.save(f"{D}/L9_05.jpg", quality=95)

# L9_14: map title, clock lettering, London skyline in the window
im = Image.open(f"{O}/L9_14.jpg").convert("RGB")
for b, r in [((22, 6, 180, 84), 6), ((1158, 188, 1268, 282), 6), ((845, 130, 1030, 330), 10)]:
    smear(im, b, r=r)
im.save(f"{D}/L9_14.jpg", quality=95)

# L9_15: "ALASKA" on the wall map, book spines
im = Image.open(f"{O}/L9_15.jpg").convert("RGB")
smear(im, (462, 98, 590, 132), r=6)
im.crop((0, 0, 1166, 666)).resize((1344, 768), Image.LANCZOS).save(f"{D}/L9_15.jpg", quality=95)  # book spines cut away
