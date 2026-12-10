#!/usr/bin/env python3
"""M3_01: cross-section of the Bernauer Strasse in 1961 (house = East, sidewalk = West).

    python3 tools/schema_bernauer.py            -> maps/M3_01.mp4
    python3 tools/schema_bernauer.py --still t out.png
"""
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from map_cold import (DDR, EB_HI, F_BOLD, F_ITAL, F_REG, INK, SEA, W, H, FPS, WB_HI,  # noqa: E402
                      ease, label, lerp, put, ramp)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SS = 2
DUR = 4.4
GROUND = 830          # street level (y)
FACADE = 1150          # x of the house front = sector border
HOUSE_L = 560


def frame(t, rng):
    img = Image.new("RGB", (W * SS, H * SS), SEA)
    d = ImageDraw.Draw(img, "RGBA")
    k = SS
    push = 1 + 0.03 * ease(t / DUR)

    def P(x, y):
        return ((x - W / 2) * push + W / 2) * k, ((y - H / 2) * push + H / 2) * k

    def rect(x0, y0, x1, y1, col, a=255):
        d.rectangle([*P(x0, y0), *P(x1, y1)], fill=(*(int(c) for c in col), int(a)))

    # sky gradient band and ground
    rect(0, GROUND, W, H, (30, 34, 36))
    # house (East): appears first
    ha = ease(ramp(t, 0.0, 0.4))
    east = lerp((70, 72, 74), EB_HI, ease(ramp(t, 0.15, 0.5)))
    rect(HOUSE_L, 250, FACADE, GROUND, east, 255 * ha)
    rect(HOUSE_L - 12, 232, FACADE + 12, 252, (50, 46, 46), 255 * ha)  # cornice
    for row in range(5):
        for col in range(4):
            x = HOUSE_L + 50 + col * 140
            y = 290 + row * 105
            if row == 4 and col == 3:
                continue  # door goes here
            rect(x, y, x + 70, y + 72, (28, 26, 28), 230 * ha)
    # door
    rect(FACADE - 120, GROUND - 120, FACADE - 60, GROUND, (28, 26, 28), 230 * ha)

    # sidewalk + street (West)
    wa = ease(ramp(t, 0.55, 0.5))
    west = lerp((52, 56, 58), WB_HI, wa)
    rect(FACADE, GROUND - 14, FACADE + 260, GROUND + 10, west)        # sidewalk (raised)
    rect(FACADE, GROUND + 10, W, H, (34, 44, 56), 255 * wa)       # West ground
    rect(FACADE + 260, GROUND - 4, W - 60, GROUND + 10, lerp((44, 47, 49), (62, 96, 128), wa))  # street
    rect(FACADE + 260, GROUND - 14, FACADE + 268, GROUND + 10, (210, 205, 195), 200)  # kerb

    # sector border at the facade
    ba = ease(ramp(t, 0.9, 0.5))
    for y in range(150, GROUND + 60, 34):
        d.line([P(FACADE + 2, y), P(FACADE + 2, min(y + 20, GROUND + 60))], fill=(246, 240, 226, int(235 * ba)),
               width=4 * k)

    # jump arrow: from 3rd-floor window to the sidewalk
    ja = ramp(t, 2.2, 1.0)
    if ja > 0:
        x0, y0 = FACADE - 60, 520
        x1, y1 = FACADE + 150, GROUND - 26
        n = 60
        pts = []
        for i in range(int(n * ease(ja)) + 1):
            u = i / n
            x = x0 + (x1 - x0) * u
            y = y0 + (y1 - y0) * u * u - 120 * u * (1 - u)
            pts.append(P(x, y))
        if len(pts) > 1:
            d.line(pts, fill=(246, 236, 214, 235), width=5 * k, joint="curve")
        if ja >= 0.98:
            ax, ay = P(x1, y1)
            s = 16 * k
            d.polygon([(ax, ay + 4 * k), (ax - s, ay - s * 1.1), (ax + s * 0.6, ay - s * 1.3)],
                      fill=(246, 236, 214, 240))

    img = img.resize((W, H), Image.LANCZOS).convert("RGBA")

    def at(x, y):
        return ((x - W / 2) * push + W / 2), ((y - H / 2) * push + H / 2)

    put(img, label("OST-BERLIN", F_BOLD, 46, (250, 232, 226), 0.16), *at((HOUSE_L + FACADE) / 2, 180),
        ease(ramp(t, 0.35, 0.4)))
    put(img, label("WEST-BERLIN", F_BOLD, 46, (230, 240, 255), 0.16), *at(FACADE + 400, 640),
        ease(ramp(t, 0.75, 0.4)))
    put(img, label("Gehweg", F_ITAL, 28, INK, 0.0), *at(FACADE + 130, GROUND + 52), ease(ramp(t, 0.85, 0.4)))
    put(img, label("Sektorengrenze", F_ITAL, 28, INK, 0.0), *at(FACADE + 120, 150), ease(ramp(t, 1.1, 0.4)))
    put(img, label("1961", F_BOLD, 92, INK, 0.06), 84, 150, ease(ramp(t, 0.0, 0.4)), "lm")
    put(img, label("BERNAUER STRASSE", F_REG, 24, (200, 194, 178), 0.22), 88, 226, ease(ramp(t, 0.0, 0.4)), "lm")
    put(img, label("Schematische Darstellung", F_ITAL, 18, (175, 170, 160), 0.0, 0.7), W - 26, H - 22, 0.9, "rb")

    yy, xx = np.mgrid[0:H, 0:W]
    r = np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2))
    vig = (1 - 0.42 * np.clip(r - 0.35, 0, None) ** 1.6)[..., None]
    a = np.asarray(img.convert("RGB"), np.float32) * vig + rng.normal(0, 4.0, (H, W, 1))
    return np.clip(a, 0, 255).astype(np.uint8)


def main():
    rng = np.random.default_rng(3)
    if len(sys.argv) > 1 and sys.argv[1] == "--still":
        Image.fromarray(frame(float(sys.argv[2]), rng)).save(sys.argv[3])
        return
    out = os.path.join(ROOT, "maps", "M3_01.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                          "-crf", "16", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(round(DUR * FPS)):
        p.stdin.write(frame(i / FPS, rng).tobytes())
    p.stdin.close()
    p.wait()
    print("wrote", out)


if __name__ == "__main__":
    main()
