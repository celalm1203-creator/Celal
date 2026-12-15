import sys, shutil, os
sys.path.insert(0, "tools")
from PIL import Image, ImageFilter
from retouch_teil4_lib import patch


def smear(im, box, r=7, feather=5):
    x0, y0, x1, y1 = box
    pad = 3 * r
    src = im.crop((x0 - pad, y0 - pad, x1 + pad, y1 + pad))
    for _ in range(3):
        src = src.filter(ImageFilter.MedianFilter(9)).filter(ImageFilter.GaussianBlur(r))
    src = src.crop((pad, pad, pad + x1 - x0, pad + y1 - y0))
    m = Image.new("L", src.size, 255).crop((0, 0) + src.size)
    m = Image.new("L", (src.width + 2 * feather, src.height + 2 * feather), 0)
    m.paste(255, (feather, feather, feather + src.width, feather + src.height))
    m = m.filter(ImageFilter.GaussianBlur(feather / 2)).crop((feather, feather, feather + src.width, feather + src.height))
    im.paste(src, (x0, y0), m)


O, D = "assets/teil6/orig", "assets/teil6"
for f in sorted(os.listdir(O)):
    if f.endswith(".jpg") and not os.path.exists(f"{D}/{f}"):
        shutil.copy(f"{O}/{f}", f"{D}/{f}")

jobs = {
 "L6_02": [((0, 735, 120, 768), 140, 0), ((796, 405, 814, 488), -24, 0), ((744, 440, 760, 502), 22, 0)],
 "L6_11": [((0, 715, 230, 768), 250, 0)],
 "L6_14": [((0, 728, 90, 768), 110, 0)],
}
for n, ps in jobs.items():
    im = Image.open(f"{O}/{n}.jpg").convert("RGB")
    for b, dx, dy in ps:
        patch(im, b, dx, dy, feather=6)
    im.save(f"{D}/{n}.jpg", quality=95)

im = Image.open(f"{O}/L6_04.jpg").convert("RGB")       # Cyrillic lettering on the wall map
for b in [(1160, 28, 1340, 104), (1200, 250, 1340, 312)]:
    smear(im, b)
im.save(f"{D}/L6_04.jpg", quality=95)

for n, box in [("L6_08", (0, 40, 1130, 676)),       # modern fountain pen at the right edge
               ("L6_09", (0, 120, 1000, 683))]:     # book spine lettering, signature
    im = Image.open(f"{O}/{n}.jpg").convert("RGB")
    im.crop(box).resize((1344, 768), Image.LANCZOS).save(f"{D}/{n}.jpg", quality=95)

# second batch
for n, box in [("L6_17", (0, 0, 860, 484)),      # modern-looking farmer cut away: fog over the field
               ("L6_18", (0, 0, 840, 473))]:     # modern plastic kayak cut away: empty coast
    im = Image.open(f"{O}/{n}.jpg").convert("RGB")
    im.crop(box).resize((1344, 768), Image.LANCZOS).save(f"{D}/{n}.jpg", quality=95)
for n, ps in {"L6_21": [((1212, 698, 1340, 752), -150, 0)], "L6_22": [((1100, 690, 1240, 730), -150, 0)]}.items():
    im = Image.open(f"{O}/{n}.jpg").convert("RGB")
    for b, dx, dy in ps:
        patch(im, b, dx, dy, feather=6)
    im.save(f"{D}/{n}.jpg", quality=95)
