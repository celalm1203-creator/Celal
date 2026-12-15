import sys, shutil, os
sys.path.insert(0, "tools")
from PIL import Image, ImageFilter, ImageDraw
from retouch_teil4_lib import patch
from retouch_teil6 import smear  # noqa: E402  (re-running teil6 retouch is idempotent)

O, D = "assets/teil7/orig", "assets/teil7"
os.makedirs(D, exist_ok=True)
for f in sorted(os.listdir(O)):
    if f.endswith(".jpg") and not os.path.exists(f"{D}/{f}"):
        shutil.copy(f"{O}/{f}", f"{D}/{f}")


def fog(im, box, col, a=0.88, feather=40):
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rectangle(box, fill=int(255 * a))
    m = m.filter(ImageFilter.GaussianBlur(feather))
    im.paste(Image.new("RGB", im.size, col), (0, 0), m)


# L7_01: modern-dressed people in the background melted into the mist (temporary until regenerated)
im = Image.open(f"{O}/L7_01.jpg").convert("RGB")
c = im.getpixel((1250, 200))
fog(im, (785, 245, 1190, 465), c, feather=22)
fog(im, (590, 250, 650, 300), c, a=0.8, feather=12)
im.save(f"{D}/L7_01.jpg", quality=95)

# L7_03: lettering on the boat hull
im = Image.open(f"{O}/L7_03.jpg").convert("RGB")
patch(im, (910, 610, 970, 638), -90, 6, feather=6)
im.save(f"{D}/L7_03.jpg", quality=95)

# L7_06: kerosene lamp (anachronism) cropped away
im = Image.open(f"{O}/L7_06.jpg").convert("RGB")
im.crop((120, 0, 1344, 700)).resize((1344, 768), Image.LANCZOS).save(f"{D}/L7_06.jpg", quality=95)

# L7_07: telegraph-like pole in the distance
im = Image.open(f"{O}/L7_07.jpg").convert("RGB")
patch(im, (724, 436, 740, 492), 22, 0, feather=5)
im.save(f"{D}/L7_07.jpg", quality=95)
