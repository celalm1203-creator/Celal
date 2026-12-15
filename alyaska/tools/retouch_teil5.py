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
