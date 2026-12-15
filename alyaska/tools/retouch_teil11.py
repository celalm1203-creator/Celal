import sys, shutil, os
sys.path.insert(0, "tools")
from PIL import Image
from retouch_teil4_lib import patch
from retouch_teil10 import soft

O, D = "assets/teil11/orig", "assets/teil11"
os.makedirs(D, exist_ok=True)
for f in sorted(os.listdir(O)):
    if f.endswith(".jpg"):
        shutil.copy(f"{O}/{f}", f"{D}/{f}")


def edit(n, fn):
    im = Image.open(f"{D}/{n}.jpg").convert("RGB")
    fn(im)
    im.save(f"{D}/{n}.jpg", quality=95)


edit("L11_01", lambda im: patch(im, (1282, 724, 1344, 748), -110, 0, 6))   # signature
# L11_02: front climbers carry modern-looking backpacks and trekking poles; signature -> crop to the long line
im = Image.open(f"{O}/L11_02.jpg").convert("RGB")
im.crop((260, 60, 1180, 586)).resize((1344, 768), Image.LANCZOS).save(f"{D}/L11_02.jpg", quality=95)


def l03(im):
    soft(im, (140, 632, 232, 710), 6, 16)        # lettering on the sack
    patch(im, (0, 746, 74, 768), 100, 0, 6)       # signature
edit("L11_03", l03)
