#!/usr/bin/env python3
"""Teil 9 maps: Civil War, Russian fleets 1863, the decision to sell, Stoeckl and Seward, the price, the purchase.

  python3 tools/maps9.py M9_01 ...            -> maps/<id>.mp4
  python3 tools/maps9.py M9_01 --still 4,8    -> build/<id>_still_<t>.png
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map_alaska as M
from map_alaska import (Image, ImageDraw, W, H, INK, RED, RUS, PAPER, SEA_TXT, put, pin, fpt, write, lerp, ease, ramp,
                        partial, dashed, chaikin, state, base)
from maps6 import B, cam, cam_lerp, line_px, shade_geom, dot, glow, stamp, ship, L, CAPS, IT, SPB, SF
from maps7 import USA_C, BRIT, coin
from maps8 import arrow, burst, count_label, xmark
from shapely.geometry import box
from shapely.ops import unary_union

GREYC = (120, 116, 108)
ICE = (120, 170, 205)
GOLDT = (150, 108, 22)
WASH, NY = (-77.04, 38.90), (-74.0, 40.70)
CSA = ["South Carolina", "Mississippi", "Florida", "Alabama", "Georgia", "Louisiana", "Texas", "Virginia", "Arkansas",
       "North Carolina", "Tennessee"]
_G = {}


def us_parts():
    if not _G:
        from maps7 import states
        cs = M.countries("50m")
        low48 = cs["USA"].intersection(box(-125.5, 24.0, -66.0, 49.5))
        csa = states(CSA)
        _G["csa"] = csa
        _G["union"] = low48.difference(csa.buffer(0.01))
        _G["low48"] = low48
    return _G["union"], _G["csa"], _G["low48"]


def civil(lay, Bs, b, merge=0.0):
    union, csa, _ = us_parts()
    shade_geom(lay, Bs, b, union, USA_C, 0.45, USA_C, 3)
    if merge < 1:
        shade_geom(lay, Bs, b, csa, GREYC, 0.50 * (1 - merge), GREYC, 3)
    if merge > 0:
        shade_geom(lay, Bs, b, csa, USA_C, 0.45 * merge, USA_C, 3)


def ice_box(lay, x, y, text, a):
    if a <= 0:
        return
    lab = CAPS(text, 58, (40, 80, 110), 0.16)
    w, h = lab.width + 70, lab.height + 40
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], 18, fill=(214, 234, 246, int(225 * a)),
                        outline=ICE + (int(255 * a),), width=6)
    for i in range(9):  # frost cracks
        cx = x - w / 2 + 20 + i * (w - 40) / 8
        d.line([(cx, y - h / 2 + 4), (cx + 14, y - h / 2 + 22), (cx + 4, y - h / 2 + 34)], fill=(255, 255, 255, int(200 * a)), width=3)
    lay.alpha_composite(g)
    put(lay, lab, x, y + 4, a)


def firework(lay, x, y, t, t0, col):
    k = (t - t0) / 0.9
    if k < 0 or k > 1:
        return
    d = ImageDraw.Draw(lay)
    r = 20 + 70 * ease(k)
    a = int(255 * (1 - k))
    for i in range(12):
        ang = i * math.pi / 6
        d.line([(x + math.cos(ang) * r * 0.55, y + math.sin(ang) * r * 0.55), (x + math.cos(ang) * r, y + math.sin(ang) * r)],
               fill=col + (a,), width=5)
    glow(lay, x, y, 0.6 * (1 - k), col, 50)


# ---------------------------------------------------------------- M9_01: 1861 civil war, talks on ice
def m9_01(dur):
    A = B("america")
    labs = dict(y=L("1861", 92, RED, 0.06), b=CAPS("BÜRGERKRIEG", 74, INK, 0.2), n=CAPS("NORDEN", 60, USA_C, 0.25),
                s=CAPS("SÜDEN", 60, (80, 76, 70), 0.25), g=IT("Gespräche über Alaska", 50, INK))

    def frame(t):
        im, b = cam(A, (-92.0, 38.5), lerp(0.78, 0.74, t / dur))
        lay = im.convert("RGBA")
        a = ramp(t, 1.6, 0.5)
        if a > 0:
            union, csa, _ = us_parts()
            shade_geom(lay, A, b, union, USA_C, 0.45 * a, USA_C, 3)
            shade_geom(lay, A, b, csa, GREYC, 0.50 * a, GREYC, 3)
        put(lay, labs["n"], *fpt(A, b, -90.0, 42.5), ramp(t, 2.0, 0.4))
        put(lay, labs["s"], *fpt(A, b, -87.5, 32.6), ramp(t, 2.2, 0.4))
        for i, p in enumerate([(-77.5, 38.6), (-84.0, 37.0), (-88.5, 36.3), (-92.0, 36.4), (-79.5, 38.0)]):
            x, y = fpt(A, b, *p)
            for rep in range(3):
                burst(lay, x, y, t, 2.4 + i * 0.3 + rep * 0.9, 36)
        put(lay, labs["y"], W / 2, 96, ramp(t, 0.1, 0.3))
        put(lay, labs["b"], W / 2, 176, ramp(t, 1.6, 0.35))
        put(lay, labs["g"], W * 0.80, H * 0.74, ramp(t, 4.3, 0.35))
        ice_box(lay, W * 0.80, H * 0.84, "AUF EIS", ramp(t, 4.9, 0.3))
        return lay
    return frame


# ---------------------------------------------------------------- M9_02: Russia and the USA come close
def m9_02(dur):
    Bw = base("pacific")
    cs = M.countries("50m")
    labs = dict(r=CAPS("RUSSLAND", 70, RUS, 0.25), u=CAPS("USA", 70, USA_C, 0.3), n=IT("erstaunlich nahe", 60, INK))
    rus = unary_union([cs["RUS"], state("Alaska")])

    def frame(t):
        im, b = cam(Bw, (-150.0, 58.0), lerp(1.0, 0.97, t / dur))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        shade_geom(lay, Bw, b, rus, RUS, 0.38, RUS, 3)
        shade_geom(lay, Bw, b, us_parts()[2], USA_C, 0.45, USA_C, 3)
        xr, yr = fpt(Bw, b, 162.0, 62.5)
        xu, yu = fpt(Bw, b, -112.0, 41.0)
        put(lay, labs["r"], xr, yr, 1)
        put(lay, labs["u"], xu, yu, 1)
        k = ease((t - 1.2) / 1.4)
        mx, my = (xr + xu) / 2, H * 0.72
        for s, e in (((xr, yr + 50), (mx - 50, my)), ((xu, yu + 50), (mx + 50, my))):
            pl = chaikin([s, ((s[0] + e[0]) / 2, (s[1] + e[1]) / 2 + 60), e], 3)
            arrow(d, pl, k, (150, 108, 22), 9, 30)
        glow(lay, mx, my, ramp(t, 2.6, 0.4) * (0.8 + 0.2 * math.sin(t * 5)), (255, 214, 90), 90)
        put(lay, labs["n"], mx, my + 90, ramp(t, 2.7, 0.4))
        return lay
    return frame


# ---------------------------------------------------------------- M9_03: 1863 Russian fleets in New York and San Francisco
def m9_03(dur):
    Bn = B("northam")
    labs = dict(y=L("1863", 92, RED, 0.06), ny=L("New York", 50), sf=L("San Francisco", 50), u=CAPS("USA", 90, USA_C, 0.3),
                at=IT("Atlantik-Flotte", 46, RUS), pa=IT("Pazifik-Flotte", 46, RUS), w=L("Willkommen!", 64, RED, 0.03))

    def frame(t):
        im, b = cam(Bn, (-98.0, 39.0), lerp(0.88, 0.84, t / dur))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        civil(lay, Bn, b, 0.0)
        put(lay, labs["u"], *fpt(Bn, b, -98.0, 41.0), 1)
        put(lay, labs["y"], W / 2, 96, ramp(t, 0.1, 0.3))
        xn, yn = fpt(Bn, b, *NY)
        xs, ys = fpt(Bn, b, *SF)
        for (x, y, sx, t0, lab, dy) in ((xn, yn, W + 80, 0.9, "at", 90), (xs, ys, -80, 1.7, "pa", 90)):
            k = ease((t - t0) / 1.8)
            if k > 0:
                px, py = lerp(sx, x + (60 if sx > x else -60), k), lerp(y + 140, y + 20, k)
                for j in range(3):
                    ship(lay, px + (j - 1) * 46, py + abs(j - 1) * 30, 1, 0.95, RUS)
                put(lay, labs[lab], px, py + dy, ramp(t, t0 + 0.3, 0.3) * (1 - ramp(t, 4.6, 0.4)))
        dot(d, xn, yn, USA_C, 12)
        dot(d, xs, ys, USA_C, 12)
        put(lay, labs["ny"], xn - 24, yn - 44, ramp(t, 2.6, 0.3), "rm")
        put(lay, labs["sf"], xs + 24, ys - 44, ramp(t, 3.4, 0.3), "lm")
        for i in range(6):
            for (x, y) in ((xn, yn), (xs, ys)):
                firework(lay, x + ((i * 53) % 120) - 60, y - 60 - ((i * 37) % 90), t, 5.0 + i * 0.35,
                         [(255, 214, 90), (230, 90, 70), (120, 170, 230)][i % 3])
        put(lay, labs["w"], W / 2, 176, ramp(t, 5.1, 0.35))
        return lay
    return frame


# ---------------------------------------------------------------- M9_04: the war is over; December 1866
def m9_04(dur):
    A = B("america")
    labs = dict(v=CAPS("DER KRIEG IST VORBEI", 62, INK, 0.16), y=L("1865", 92, RED, 0.06), d=L("Dezember 1866", 80, RED, 0.04),
                u=CAPS("USA", 100, USA_C, 0.3))

    def frame(t):
        im, b = cam(A, (-92.0, 38.5), lerp(0.74, 0.70, t / dur))
        lay = im.convert("RGBA")
        civil(lay, A, b, ramp(t, 0.4, 0.9))
        put(lay, labs["u"], *fpt(A, b, -95.0, 39.0), ramp(t, 0.9, 0.4))
        a = 1 - ramp(t, 2.3, 0.3)
        put(lay, labs["y"], W / 2, 96, a)
        put(lay, labs["v"], W / 2, 176, ramp(t, 0.3, 0.35) * a)
        put(lay, labs["d"], W / 2, 110, ramp(t, 2.5, 0.35))
        return lay
    return frame


# ---------------------------------------------------------------- M9_06: the decision: Alaska will be sold, at least 5 million
def m9_06(dur):
    P = base("pacific")
    labs = dict(e=CAPS("DIE ENTSCHEIDUNG", 62, INK, 0.16), ak=CAPS("ALASKA", 76, RUS, 0.25), r=CAPS("RUSSLAND", 54, RUS, 0.25))
    ak = state("Alaska")

    def frame(t):
        im, b = cam(P, (-160.0, 60.0), lerp(0.78, 0.70, ease(t / dur)))
        lay = im.convert("RGBA")
        pulse = 1 + 0.3 * math.sin(t * 3) * ramp(t, 1.6, 0.5)
        shade_geom(lay, P, b, ak, RUS, min(0.8, 0.40 * pulse), RUS, 4)
        x, y = fpt(P, b, -153.0, 65.0)
        put(lay, labs["ak"], x, y, 1)
        put(lay, labs["r"], *fpt(P, b, 165.0, 64.0), 1)
        put(lay, labs["e"], W / 2, 96, ramp(t, 0.1, 0.35))
        stamp(lay, "WIRD VERKAUFT", x + 20, y + 130, t, 1.8, 70, RED, -7)
        if t > 5.3:
            put(lay, count_label(t, 5.3, 0.9, 5000000, "mindestens {} $", 70, GOLDT), W / 2, H * 0.86, ramp(t, 5.3, 0.25))
            for i in range(5):
                coin(lay, W / 2 - 160 + i * 80, H * 0.86 - 80, ramp(t, 5.5 + i * 0.12, 0.2), 22)
        return lay
    return frame


# ---------------------------------------------------------------- M9_07: Stoeckl travels back to Washington; Seward
def m9_07(dur):
    At = B("atlantic")
    labs = dict(s=L("Stöckel", 46, RUS), spb=L("St. Petersburg", 46), w=L("Washington", 54, INK),
                sw=CAPS("WILLIAM SEWARD", 52, USA_C, 0.12), sw2=IT("US-Außenminister", 44, INK))
    path = [SPB, (24.5, 59.7), (19.5, 57.8), (14.5, 55.4), (11.5, 56.9), (8.5, 57.9), (3.5, 56.0), (1.2, 51.1), (-5.5, 49.4), (-20.0, 47.5), (-40.0, 43.5), (-60.0, 39.5), (-72.0, 37.0), (-76.1, 37.0), WASH]

    def frame(t):
        if t < 3.6:
            im, b = cam(At, (-25.0, 50.0), lerp(1.0, 0.98, t / 3.6))
        else:
            im, b = cam_lerp(At, (-25.0, 50.0), (-70.0, 42.0), (t - 3.6) / 1.4, 0.98, 0.55)
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        xs, ys = fpt(At, b, *SPB)
        dot(d, xs, ys, RED, 12)
        put(lay, labs["spb"], xs - 24, ys + 4, 1, "rm")
        pl = line_px(At, b, path, 4, 2)
        k = ease((t - 0.2) / 2.6)
        if k > 0:
            p = partial(pl, k)
            dashed(d, p, RUS + (230,), 5, 16, 12)
            x, y = p[-1]
            ship(lay, x, y, 1 - ramp(t, 3.2, 0.3), 1.0, RUS)
            put(lay, labs["s"], x, y + 50, ramp(t, 0.3, 0.3) * (1 - ramp(t, 3.0, 0.3)))
        xw, yw = fpt(At, b, *WASH)
        pin(d, xw, yw, t, 1.3, 16)
        put(lay, labs["w"], xw + 30, yw - 34, ramp(t, 1.4, 0.3), "lm")
        a = ramp(t, 5.4, 0.35)
        if a > 0:
            x0, y0 = xw + 40, yw + 80
            d.rounded_rectangle([x0, y0, x0 + 560, y0 + 140], 16, fill=PAPER + (int(225 * a),), outline=USA_C + (int(255 * a),), width=5)
            put(lay, labs["sw"], x0 + 280, y0 + 50, a)
            put(lay, labs["sw2"], x0 + 280, y0 + 104, a)
        return lay
    return frame


# ---------------------------------------------------------------- M9_09: Seward wants Alaska, Greenland, the Caribbean
def m9_09(dur):
    Sb = B("seward")
    cs = M.countries("50m")
    labs = dict(g=L("Amerika größer machen", 64, USA_C, 0.03), u=CAPS("USA", 90, USA_C, 0.3), ak=CAPS("ALASKA", 60, RUS, 0.25),
                gr=CAPS("GRÖNLAND", 56, INK, 0.2), dk=IT("dänisch", 44, INK), ka=CAPS("KARIBIK", 56, INK, 0.2),
                ws=IT("Dänische Antillen", 44, INK))
    ak = state("Alaska")
    STT = (-64.9, 18.35)

    def frame(t):
        im, b = cam(Sb, (-95.0, 48.0), lerp(1.0, 0.97, t / dur))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        shade_geom(lay, Sb, b, us_parts()[2], USA_C, 0.45, USA_C, 3)
        put(lay, labs["u"], *fpt(Sb, b, -98.0, 39.0), 1)
        put(lay, labs["g"], W * 0.24, H * 0.90, ramp(t, 2.6, 0.35))
        xw, yw = fpt(Sb, b, *WASH)
        dot(d, xw, yw, USA_C, 12)
        targets = [(ak, (-152.0, 63.0), "ak", None, 4.7, RUS), (cs["GRL"], (-38.0, 66.5), "gr", "dk", 6.2, INK),
                   (None, STT, "ka", "ws", 7.2, INK)]
        for g, p, lab, sub, t0, col in targets:
            a = ramp(t, t0, 0.4)
            x, y = fpt(Sb, b, *p)
            if g is not None:
                shade_geom(lay, Sb, b, g, col if col == RUS else (200, 190, 160), (0.42 if col == RUS else 0.35) * max(a, 0.6 if col == RUS else 0),
                           col, 3 + int(3 * a))
            else:
                glow(lay, x, y, a * (0.8 + 0.2 * math.sin(t * 5)), (255, 214, 90), 60)
            pl = chaikin([(xw, yw), ((xw + x) / 2, min(yw, y) - 90), (x, y + (40 if y < yw else -30))], 3)
            arrow(d, pl, ease((t - t0) / 0.8), USA_C, 10, 32)
            put(lay, labs[lab], x, y - (0 if lab != "ka" else 60), max(a, 1.0 if lab == "ak" else 0))
            if sub:
                put(lay, labs[sub], x, y + (52 if lab != "ka" else -8), a)
        return lay
    return frame


# ---------------------------------------------------------------- M9_10: the price: 7 million, plus 200 000, 7.2 million
def m9_10(dur):
    P = base("pacific")
    labs = dict(ak=CAPS("ALASKA", 76, RUS, 0.25), sw=L("Seward bietet", 50, USA_C), st=L("Stöckel will", 50, RUS),
                p2=L("+ 200 000 $", 70, RED, 0.03), ei=CAPS("EINIGUNG", 60, INK, 0.2), fin=L("7 200 000 $", 120, GOLDT, 0.03))
    ak = state("Alaska")

    def frame(t):
        im, b = cam(P, (-150.0, 61.0), lerp(0.62, 0.56, t / dur))
        lay = im.convert("RGBA")
        veil = Image.new("RGBA", (W, H), PAPER + (int(90 * ramp(t, 6.3, 0.4)),))
        shade_geom(lay, P, b, ak, RUS, 0.40, RUS, 4)
        put(lay, labs["ak"], *fpt(P, b, -153.0, 66.0), 1)
        lay.alpha_composite(veil)
        fa = 1 - ramp(t, 6.2, 0.3)
        put(lay, labs["sw"], W * 0.30, H * 0.70, ramp(t, 0.2, 0.3) * fa)
        if t > 0.6:
            put(lay, count_label(t, 0.6, 0.9, 7000000, "{} $", 76, USA_C), W * 0.30, H * 0.80, ramp(t, 0.6, 0.25) * fa)
        put(lay, labs["st"], W * 0.72, H * 0.70, ramp(t, 2.7, 0.3) * fa)
        put(lay, labs["p2"], W * 0.72, H * 0.80, ramp(t, 3.4, 0.3) * fa)
        put(lay, labs["ei"], W / 2, H * 0.62, ramp(t, 5.2, 0.3) * fa)
        a = ramp(t, 6.4, 0.35)
        if a > 0:
            glow(lay, W / 2, H * 0.55, a, (255, 214, 90), 220)
            k = 1 + 0.3 * (1 - ease((t - 6.4) / 0.4))
            im2 = labs["fin"].resize((int(labs["fin"].width * k), int(labs["fin"].height * k)))
            put(lay, im2, W / 2, H * 0.55, a)
            for i in range(8):
                coin(lay, W / 2 + 430 * math.cos(i * 0.785), H * 0.55 + 190 * math.sin(i * 0.785), ramp(t, 6.6 + i * 0.08, 0.2), 24)
        return lay
    return frame


# ---------------------------------------------------------------- M9_12: in one night the USA buys a huge land
def m9_12(dur):
    P = base("pacific")
    cs = M.countries("50m")
    labs = dict(n=CAPS("IN EINER EINZIGEN NACHT", 60, INK, 0.14), ak=CAPS("ALASKA", 80, RUS, 0.25),
                ak2=CAPS("ALASKA", 80, USA_C, 0.25), r=CAPS("RUSSLAND", 56, RUS, 0.25), us=CAPS("USA", 70, USA_C, 0.3))
    ak = state("Alaska")

    def frame(t):
        im, b = cam(P, (-150.0, 57.0), lerp(0.92, 0.86, t / dur))
        lay = im.convert("RGBA")
        shade_geom(lay, P, b, cs["RUS"], RUS, 0.30, RUS, 3)
        put(lay, labs["r"], *fpt(P, b, 162.0, 64.5), 1)
        shade_geom(lay, P, b, us_parts()[2], USA_C, 0.40, USA_C, 3)
        put(lay, labs["us"], *fpt(P, b, -116.0, 41.5), 1)
        k = ramp(t, 1.5, 1.0)
        flash = 1 + 0.6 * (1 - ease((t - 1.5) / 1.2)) * (t > 1.5)
        shade_geom(lay, P, b, ak, RUS, 0.42 * (1 - k), RUS, 4)
        shade_geom(lay, P, b, ak, USA_C, min(0.8, 0.45 * k * flash), USA_C, 5)
        x, y = fpt(P, b, -153.0, 65.0)
        put(lay, labs["ak"], x, y, 1 - k)
        put(lay, labs["ak2"], x, y, k)
        put(lay, labs["n"], W / 2, H * 0.90, ramp(t, 0.2, 0.35))
        if t > 3.2:
            put(lay, count_label(t, 3.2, 1.2, 1717856, "{} km²", 64, USA_C), x, y + 100, ramp(t, 3.2, 0.3))
        return lay
    return frame


MAPS9 = {"M9_01": (m9_01, 7.2), "M9_02": (m9_02, 5.6), "M9_03": (m9_03, 7.3), "M9_04": (m9_04, 4.8),
         "M9_06": (m9_06, 8.2), "M9_07": (m9_07, 7.55), "M9_09": (m9_09, 9.4), "M9_10": (m9_10, 9.55), "M9_12": (m9_12, 7.8)}

if __name__ == "__main__":
    ids = [a for a in sys.argv[1:] if a.startswith("M")]
    still = [float(x) for x in sys.argv[sys.argv.index("--still") + 1].split(",")] if "--still" in sys.argv else None
    for mid in ids:
        fn, dur = MAPS9[mid]
        f = fn(dur)
        if still is not None:
            for s in still:
                p = os.path.join(M.BUILD, f"{mid}_still_{s}.png")
                f(s).convert("RGB").save(p)
                print("wrote", p)
        else:
            write(f, dur, os.path.join(M.ROOT, "maps", f"{mid}.mp4"))
