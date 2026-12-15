import sys, shutil, os
sys.path.insert(0, "tools")
from PIL import Image
from retouch_teil6 import smear

O, D = "assets/teil8/orig", "assets/teil8"
os.makedirs(D, exist_ok=True)
for f in sorted(os.listdir(O)):
    if f.endswith(".jpg") and not os.path.exists(f"{D}/{f}"):
        shutil.copy(f"{O}/{f}", f"{D}/{f}")

# L8_06: lettering on the two wall maps ("Российская империя", "British Empire")
im = Image.open(f"{O}/L8_06.jpg").convert("RGB")
for b in [(160, 92, 316, 152), (1160, 36, 1270, 100)]:
    smear(im, b, r=6)
im.save(f"{D}/L8_06.jpg", quality=95)
