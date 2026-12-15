#!/usr/bin/env python3
"""Teil 12 maps: the five reasons, a cool calculation, what lay under the ice, the outro.

  python3 tools/maps12.py M12_01 ...            -> maps/<id>.mp4
  python3 tools/maps12.py M12_01 --still 4,8    -> build/<id>_still_<t>.png
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map_alaska as M
from map_alaska import (Image, ImageDraw, W, H, INK, RED, RUS, PAPER, put, pin, fpt, write, lerp, ease, ramp,
                        partial, dashed, chaikin, state, base)
from maps6 import B, cam, cam_lerp, line_px, shade_geom, dot, glow, stamp, ship, L, CAPS, IT, SPB, SITKA
from maps7 import USA_C, BRIT, coin, fort
from maps8 import arrow, xmark, stream, burst, count_label
from maps9 import us_parts, GOLDT
from maps10 import veil, ak_ice
from maps11 import drop, PRUDHOE, NOME, DAWSON

GOLDG = (255, 214, 90)
GREEN = (60, 120, 60)
CRIMEA = (34.1, 44.9)
VICTORIA = (-123.4, 48.4)
AMUR = [(121.0, 53.3), (127.5, 53.5), (133.0, 51.0), (137.5, 51.5), (141.0, 53.0), (140.5, 48.0), (135.0, 47.5),
        (131.0, 47.6), (127.0, 49.5), (122.0, 51.0)]
REASONS = ["GELD", "SCHUTZ", "KEIN GEWINN", "ENTFERNUNG", "STRATEGIE"]
_rb = {}


def reasons_bar(lay, active, t=0.0, a=1.0, intro=None):
    """bottom strip with the five reasons: done ones ticked, the active one glowing"""
    if a <= 0:
        return
    d = ImageDraw.Draw(lay)
    tw, th, gap = 362, 78, 10
    x0 = (W - (5 * tw + 4 * gap)) / 2
    y0 = H - th - 26
    for i, name in enumerate(REASONS):
        ai = a if intro is None else a * ramp(t, intro + i * 0.25, 0.3)
        if ai <= 0:
            continue
        n = i + 1
        x = x0 + i * (tw + gap)
        state_ = "done" if n < active else "active" if n == active else "todo"
        fill = {"done": (236, 228, 208), "active": (250, 238, 200), "todo": (226, 220, 206)}[state_]
        edge = {"done": GREEN, "active": GOLDT, "todo": (150, 142, 128)}[state_]
        if state_ == "active":
            glow(lay, x + tw / 2, y0 + th / 2, ai * (0.45 + 0.15 * math.sin(t * 4)), GOLDG, 120)
            d = ImageDraw.Draw(lay)
        d.rounded_rectangle([x, y0, x + tw, y0 + th], 14, fill=fill + (int(235 * ai),), outline=edge + (int(255 * ai),),
                            width=5 if state_ == "active" else 3)
        cx, cy = x + 40, y0 + th / 2
        d.ellipse([cx - 24, cy - 24, cx + 24, cy + 24], fill=edge + (int(255 * ai),))
        key = (n, state_)
        if key not in _rb:
            _rb[key] = (L(str(n), 40, PAPER, 0.0, M.F_BOLD) if state_ != "done" else None,
                        CAPS(name, 31, INK if state_ != "todo" else (105, 98, 88), 0.06))
        num, lab = _rb[key]
        if num is not None:
            put(lay, num, cx, cy + 2, ai)
        else:
            d.line([(cx - 11, cy + 1), (cx - 3, cy + 10), (cx + 12, cy - 10)], fill=PAPER + (int(255 * ai),), width=6)
        put(lay, lab, x + 72, cy + 2, ai, "lm")


def big_number(lay, n, title, t, t0=0.0):
    """the reason number drops in big in the centre, shrinks away; the title stays on top"""
    a = ramp(t, t0, 0.15) * (1 - ramp(t, t0 + 1.0, 0.35))
    if a > 0:
        veil(lay, 0.45 * a)
        k = 1.4 - 0.4 * ease((t - t0) / 0.25)
        im = L(f"{n}.", 260, RED, 0.0)
        im = im.resize((int(im.width * k), int(im.height * k)))
        put(lay, im, W / 2, H * 0.44, a)
    put(lay, CAPS(f"GRUND {n}: {title}", 60, INK, 0.16), W / 2, 96, ramp(t, t0 + 0.4, 0.35))


def otter(d, x, y, a, s=1.0):
    if a <= 0:
        return
    c, h = (110, 78, 50, int(255 * a)), PAPER + (int(220 * a),)
    d.ellipse([x - 22 * s, y - 8 * s, x + 14 * s, y + 8 * s], fill=c, outline=h, width=2)
    d.ellipse([x + 8 * s, y - 13 * s, x + 24 * s, y + 3 * s], fill=c, outline=h, width=2)
    d.line([(x - 22 * s, y), (x - 36 * s, y + 6 * s)], fill=c, width=max(2, int(5 * s)))


# ---------------------------------------------------------------- M12_01: why did Russia sell Alaska? five reasons
def m12_01(dur):
    P = base("pacific")
    labs = dict(w=CAPS("WARUM?", 110, RED, 0.2), f=CAPS("FÜNF GRÜNDE", 66, INK, 0.2), ak=CAPS("ALASKA", 76, RUS, 0.25))

    def frame(t):
        im, b = cam(P, (-152.0, 60.0), lerp(0.80, 0.74, t / dur))
        lay = im.convert("RGBA")
        shade_geom(lay, P, b, state("Alaska"), RUS, 0.40, RUS, 4)
        put(lay, labs["ak"], *fpt(P, b, -153.0, 65.0), 1)
        a = ramp(t, 0.3, 0.3)
        if a > 0:
            k = 1 + 0.4 * (1 - ease((t - 0.3) / 0.3))
            im2 = labs["w"].resize((int(labs["w"].width * k), int(labs["w"].height * k)))
            put(lay, im2, W / 2, 120, a)
        put(lay, labs["f"], W / 2, H * 0.80, ramp(t, 3.4, 0.35))
        reasons_bar(lay, 0, t, 1.0, intro=4.0)
        return lay
    return frame


# ---------------------------------------------------------------- M12_02: 1. money
def m12_02(dur):
    E = B("europe")
    labs = dict(r=CAPS("RUSSLAND", 70, RUS, 0.25), k=L("Krimkrieg", 50, RED), s=CAPS("STAATSKASSE", 44, INK, 0.16),
                rf=IT("Geld für Reformen dringend nötig", 50, INK))

    def frame(t):
        im, b = cam(E, (38.0, 54.0), lerp(0.92, 0.88, t / dur))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        shade_geom(lay, E, b, M.countries("50m")["RUS"], RUS, 0.32, RUS, 3)
        put(lay, labs["r"], *fpt(E, b, 44.0, 57.0), 1)
        x, y = fpt(E, b, *CRIMEA)
        if t > 2.4:
            for r in range(3):
                burst(lay, x + (r - 1) * 30, y - 10 * r, t, 2.5 + r * 0.35, 40)
        pin(d, x, y, t, 2.5, 15)
        put(lay, labs["k"], x - 30, y - 40, ramp(t, 2.6, 0.3), "rm")
        # treasury gauge
        a = ramp(t, 3.4, 0.3)
        if a > 0:
            gx, gy, gw, gh = W * 0.05, H * 0.36, 380, 46
            put(lay, labs["s"], gx + gw / 2, gy - 40, a)
            d.rounded_rectangle([gx, gy, gx + gw, gy + gh], 12, fill=(225, 214, 190, int(240 * a)), outline=INK + (int(255 * a),), width=3)
            f = 1 - ease((t - 3.6) / 1.1)
            if f > 0.01:
                d.rounded_rectangle([gx + 4, gy + 4, gx + 4 + (gw - 8) * f, gy + gh - 4], 10, fill=GOLDT + (int(255 * a),))
            stamp(lay, "LEER", gx + gw / 2, gy + 120, t, 4.7, 76, RED, -8)
        put(lay, labs["rf"], W / 2, 172, ramp(t, 5.8, 0.35))
        for i in range(5):
            coin(lay, 110 + i * 72, 700 - 10 * math.sin(t * 3 + i), ramp(t, 6.0 + i * 0.1, 0.2), 20)
        big_number(lay, 1, "GELD", t)
        reasons_bar(lay, 1, t)
        return lay
    return frame


# ---------------------------------------------------------------- M12_03: 2. Alaska could not be defended
def m12_03(dur):
    P = base("pacific")
    cs = M.countries("50m")
    labs = dict(ak=CAPS("ALASKA", 70, RUS, 0.25), ca=CAPS("BRITISCH-KANADA", 50, BRIT, 0.16),
                v=IT("nicht zu verteidigen", 54, INK), br=L("britische Flotte", 46, BRIT))

    def frame(t):
        im, b = cam(P, (-142.0, 58.0), lerp(0.74, 0.70, t / dur))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        shade_geom(lay, P, b, cs["CAN"], BRIT, 0.30, BRIT, 3)
        shade_geom(lay, P, b, state("Alaska"), RUS, 0.40, RUS, 4)
        put(lay, labs["ak"], *fpt(P, b, -153.0, 65.0), 1)
        put(lay, labs["ca"], *fpt(P, b, -118.0, 58.5), 1)
        xs, ys = fpt(P, b, *SITKA)
        fort(lay, xs, ys, ramp(t, 1.0, 0.3), 0.8, RUS)
        put(lay, labs["v"], W / 2, 172, ramp(t, 1.3, 0.35))
        xv, yv = fpt(P, b, *VICTORIA)
        for i in range(3):
            k = ease((t - 4.6 - i * 0.2) / 1.6)
            if k > 0:
                pl = chaikin([(xv + 20 * i, yv + 30 * i), (xv - 150, yv - 120), (xs + 60 + 30 * i, ys + 40)], 3)
                p = partial(pl, k)
                ship(lay, p[-1][0], p[-1][1] + 20 * i, 1, 1.0, BRIT)
                if i == 0:
                    arrow(d, pl, k, BRIT, 7, 26, 0.8)
        put(lay, labs["br"], xv - 20, yv + 70, ramp(t, 4.8, 0.3), "rm")
        x, y = fpt(P, b, -158.0, 56.0)
        stamp(lay, "UMSONST", x, y, t, 6.7, 80, RED, -8)
        big_number(lay, 2, "VERTEIDIGUNG", t)
        reasons_bar(lay, 2, t)
        return lay
    return frame


# ---------------------------------------------------------------- M12_04: 3. the colony earned nothing any more
OT = [(-176.0, 51.6), (-169.0, 52.8), (-163.0, 54.6), (-157.0, 56.2), (-152.5, 57.3), (-147.0, 59.6), (-141.0, 59.6),
      (-136.5, 57.6)]


def m12_04(dur):
    P = base("pacific")
    labs = dict(ak=CAPS("ALASKA", 70, RUS, 0.25), o=L("Seeotter ausgerottet", 50, INK), g=CAPS("KOMPANIE", 40, INK, 0.16),
                v=L("Verluste", 50, RED))

    def frame(t):
        im, b = cam(P, (-155.0, 59.0), lerp(0.72, 0.68, t / dur))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        shade_geom(lay, P, b, state("Alaska"), RUS, 0.36, RUS, 4)
        put(lay, labs["ak"], *fpt(P, b, -153.0, 65.0), 1)
        for i, p in enumerate(OT):
            x, y = fpt(P, b, *p)
            otter(d, x, y + 30, ramp(t, 0.9 + i * 0.05, 0.25) * (1 - ramp(t, 3.4 + i * 0.12, 0.4)) + 0.25 * ramp(t, 3.4, 0.4), 1.4)
            if t > 3.4 + i * 0.12:
                xmark(d, x, y + 30, ramp(t, 3.4 + i * 0.12, 0.2), 20, 6)
        put(lay, labs["o"], W * 0.30, H * 0.74, ramp(t, 3.4, 0.35))
        # profit chart, top right
        a = ramp(t, 5.0, 0.3)
        if a > 0:
            cx, cy, cw, ch = W * 0.66, H * 0.20, 520, 300
            d.rounded_rectangle([cx, cy, cx + cw, cy + ch], 16, fill=PAPER + (int(225 * a),), outline=INK + (int(255 * a),), width=3)
            put(lay, labs["g"], cx + cw / 2, cy + 34, a)
            base_y = cy + ch * 0.62
            d.line([(cx + 30, base_y), (cx + cw - 30, base_y)], fill=(150, 140, 120, int(255 * a)), width=2)
            pts = [(cx + 40 + i * (cw - 80) / 7, cy + 80 + (i ** 1.6) * 16) for i in range(8)]
            k = ease((t - 5.1) / 1.4)
            p = partial(pts, k)
            if len(p) > 1:
                d.line(p, fill=RED + (int(255 * a),), width=7, joint="curve")
                put(lay, labs["v"], p[-1][0] - 20, p[-1][1] + 34, ramp(t, 6.2, 0.3), "rm")
        big_number(lay, 3, "KEIN GEWINN", t)
        reasons_bar(lay, 3, t)
        return lay
    return frame


# ---------------------------------------------------------------- M12_05: 4. the distance; Russia looks to the Amur
def m12_05(dur):
    Bw = B("world6")
    cs = M.countries("50m")
    labs = dict(spb=L("St. Petersburg", 46), si=L("Sitka", 46), m=IT("monatelang unterwegs", 56, INK),
                h=L("nur ein paar hundert Russen", 50, RUS), am=CAPS("AMUR", 60, GREEN, 0.25), a2=IT("neue Gebiete in Asien", 50, INK))
    arc = [SPB, (60.0, 72.0), (100.0, 77.5), (150.0, 76.0), (-170.0, 68.5), (-150.0, 61.0), SITKA]

    def frame(t):
        im, b = cam(Bw, (125.0, 64.0), lerp(1.0, 0.97, t / dur))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        shade_geom(lay, Bw, b, cs["RUS"], RUS, 0.28, RUS, 3)
        shade_geom(lay, Bw, b, state("Alaska"), RUS, 0.40, RUS, 4)
        xs, ys = fpt(Bw, b, *SPB)
        xa, ya = fpt(Bw, b, *SITKA)
        dot(d, xs, ys, RED, 12)
        put(lay, labs["spb"], xs + 24, ys + 30, 1, "lm")
        dot(d, xa, ya, RED, 12)
        put(lay, labs["si"], xa - 24, ya + 30, 1, "rm")
        pl = line_px(Bw, b, arc, 8, 3)
        k = ease((t - 1.6) / 3.0)
        if k > 0:
            p = partial(pl, k)
            dashed(d, p, PAPER + (200,), 11, 16, 12)
            dashed(d, p, INK + (255,), 5, 16, 12)
            put(lay, labs["m"], W / 2, H * 0.80, ramp(t, 4.3, 0.35) * (1 - ramp(t, 8.3, 0.3)))
        a = ramp(t, 6.2, 0.35) * (1 - ramp(t, 8.3, 0.3))
        if a > 0:
            for i in range(7):
                dot(d, xa - 40 + (i % 4) * 26, ya - 40 - (i // 4) * 26, RUS, 8, a)
            put(lay, labs["h"], W / 2, 175, a)
        g = ramp(t, 8.6, 0.5)
        if g > 0:
            M.fill_geom(lay, M.to_frame(Bw.geom_px(M.Polygon(AMUR)), b), GREEN, 0.45 * g, GREEN, 4)
            xm, ym = fpt(Bw, b, 132.0, 50.5)
            arrow(ImageDraw.Draw(lay), chaikin([(xs + 10, ys + 30), ((xs + xm) / 2 - 60, (ys + ym) / 2 + 110), (xm - 60, ym - 10)], 3),
                  ease((t - 8.7) / 1.6), GREEN, 9, 30)
            put(lay, labs["a2"], W / 2, 175, ramp(t, 10.0, 0.35))
            put(lay, labs["am"], xm + 140, ym - 150, ramp(t, 12.6, 0.3))
        big_number(lay, 4, "ENTFERNUNG", t)
        reasons_bar(lay, 4, t, 1 - ramp(t, 8.2, 0.4))
        return lay
    return frame


# ---------------------------------------------------------------- M12_06: 5. the cleverest reason: Canada between American land
def m12_06(dur):
    Sb = B("seward")
    cs = M.countries("50m")
    labs = dict(ak=CAPS("ALASKA", 60, RUS, 0.25), ak2=CAPS("ALASKA", 60, USA_C, 0.25), us=CAPS("USA", 80, USA_C, 0.3),
                ca=CAPS("BRITISCH-KANADA", 54, BRIT, 0.16), g=IT("Russland spielt gegen Großbritannien", 54, INK),
                z=L("von zwei Seiten umzingelt", 54, RED),
                q=IT("„Der Feind meines Feindes ist mein Freund.“", 58, INK))
    ak = state("Alaska")

    def frame(t):
        im, b = cam(Sb, (-121.0, 52.0), lerp(0.74, 0.70, t / dur))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        shade_geom(lay, Sb, b, cs["CAN"], BRIT, 0.34, BRIT, 3)
        shade_geom(lay, Sb, b, us_parts()[2], USA_C, 0.42, USA_C, 3)
        k = ramp(t, 6.6, 0.9)
        shade_geom(lay, Sb, b, ak, RUS, 0.42 * (1 - k), RUS, 4)
        shade_geom(lay, Sb, b, ak, USA_C, 0.45 * k, USA_C, 4)
        x, y = fpt(Sb, b, -147.0, 55.0)
        put(lay, labs["ak"], x, y, 1 - k)
        put(lay, labs["ak2"], x, y, k)
        put(lay, labs["us"], *fpt(Sb, b, -112.0, 43.0), 1)
        put(lay, labs["ca"], *fpt(Sb, b, -105.0, 58.0), 1)
        put(lay, labs["g"], W * 0.70, H * 0.22, ramp(t, 3.0, 0.35) * (1 - ramp(t, 8.8, 0.3)))
        if t > 8.9:
            pulse = 0.5 + 0.5 * math.sin(t * 5)
            for (lon, lat), (tl, tt) in (((-150.0, 63.0), (-128.0, 60.0)), ((-100.0, 43.0), (-100.0, 52.0)),
                                         ((-75.0, 43.0), (-80.0, 50.0))):
                p0, p1 = fpt(Sb, b, lon, lat), fpt(Sb, b, tl, tt)
                arrow(d, [p0, p1], ease((t - 8.9) / 0.8), USA_C, 12, 36)
            shade_geom(lay, Sb, b, cs["CAN"], BRIT, 0.12 * pulse * ramp(t, 9.5, 0.4), None)
            put(lay, labs["z"], W * 0.74, H * 0.22, ramp(t, 9.4, 0.35) * (1 - ramp(t, 13.3, 0.3)))
        a = ramp(t, 13.6, 0.35)
        if a > 0:
            veil(lay, 0.35 * a)
            put(lay, labs["q"], W / 2, H * 0.40, a)
        big_number(lay, 5, "STRATEGIE", t)
        reasons_bar(lay, 5, t)
        return lay
    return frame


# ---------------------------------------------------------------- M12_07: no stupidity, a cool calculation
def m12_07(dur):
    P = base("pacific")
    labs = dict(d=CAPS("DUMMHEIT?", 76, INK, 0.2), r=CAPS("EINE KÜHLE RECHNUNG", 70, USA_C, 0.16),
                v=L("verkaufen", 58, INK), vv=L("7 200 000 $", 80, GOLDT, 0.03), l=L("verlieren", 58, INK),
                ll=L("0 $", 80, RED, 0.03), o=IT("ein Land, das man nicht halten kann", 52, INK))

    def frame(t):
        im, b = cam(P, (-150.0, 60.0), lerp(0.80, 0.76, t / dur))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        shade_geom(lay, P, b, state("Alaska"), RUS, 0.36, RUS, 4)
        veil(lay, 0.55)
        reasons_bar(lay, 6, t)
        a = ramp(t, 0.1, 0.3) * (1 - ramp(t, 3.3, 0.3))
        put(lay, labs["d"], W / 2, H * 0.38, a)
        if t > 1.9:
            xmark(d, W / 2, H * 0.38, ramp(t, 1.9, 0.3) * (1 - ramp(t, 3.3, 0.3)), 150, 18)
        put(lay, labs["r"], W / 2, 110, ramp(t, 3.4, 0.35))
        put(lay, labs["o"], W / 2, H * 0.30, ramp(t, 7.6, 0.35))
        for x, k1, k2, t0 in ((W * 0.30, "v", "vv", 5.4), (W * 0.70, "l", "ll", 9.4)):
            a = ramp(t, t0, 0.35)
            if a > 0:
                d.rounded_rectangle([x - 280, H * 0.40, x + 280, H * 0.70], 20, fill=PAPER + (int(230 * a),),
                                    outline=(GOLDT if k1 == "v" else RED) + (int(255 * a),), width=5)
                put(lay, labs[k1], x, H * 0.47, a)
                put(lay, labs[k2], x, H * 0.60, a)
        if t > 9.8:
            put(lay, L(">", 120, INK, 0.0), W / 2, H * 0.55, ramp(t, 9.8, 0.3))
        stamp(lay, "UMSONST", W * 0.70, H * 0.78, t, 10.0, 56, RED, -8)
        return lay
    return frame


# ---------------------------------------------------------------- M12_08: what lay under the ice
def m12_08(dur):
    P = base("pacific")
    labs = dict(h=CAPS("UNTER DEM EIS", 66, ICE_D := (40, 80, 110), 0.2), ak=CAPS("ALASKA", 76, (40, 80, 110), 0.25),
                g=CAPS("GOLD", 50, GOLDT, 0.2), o=CAPS("ÖL", 50, INK, 0.2))

    def frame(t):
        im, b = cam(P, (-151.0, 62.0), lerp(0.62, 0.58, t / dur))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        ak_ice(lay, P, b, 1.0 - 0.6 * ramp(t, 2.4, 0.8))
        put(lay, labs["ak"], *fpt(P, b, -156.0, 61.3), 1)
        put(lay, labs["h"], W / 2, H * 0.88, ramp(t, 1.4, 0.35))
        for p, t0 in ((DAWSON, 2.3), (NOME, 2.5), ((-150.5, 64.8), 2.7), ((-142.0, 64.2), 2.9)):
            x, y = fpt(P, b, *p)
            a = ramp(t, t0, 0.3)
            glow(lay, x, y, a * (0.7 + 0.2 * math.sin(t * 6)), GOLDG, 60)
            coin(lay, x, y, a, 18)
        xn, yn = fpt(P, b, *NOME)
        put(lay, labs["g"], xn - 30, yn + 50, ramp(t, 2.6, 0.3), "rm")
        xp, yp = fpt(P, b, *PRUDHOE)
        a = ramp(t, 3.0, 0.3)
        glow(lay, xp, yp, a * 0.6, (60, 50, 40), 60)
        drop(ImageDraw.Draw(lay), xp, yp + 10, a, 1.3)
        put(lay, labs["o"], xp + 40, yp, a, "lm")
        return lay
    return frame


# ---------------------------------------------------------------- M12_09: outro: subscribe, your opinion
def m12_09(dur):
    P = base("pacific")
    labs = dict(ak=CAPS("ALASKA", 76, USA_C, 0.25), ab=CAPS("ABONNIEREN", 54, PAPER, 0.16), k=IT("Schreib es in die Kommentare:", 52, INK),
                f=CAPS("EIN FEHLER?", 54, RED, 0.12), r=CAPS("RICHTIGE ENTSCHEIDUNG?", 42, GREEN, 0.06),
                o=IT("oder", 48, INK), b=IT("Bis zum nächsten Mal!", 64, INK))

    def frame(t):
        im, b = cam(P, (-152.0, 60.0), lerp(0.80, 0.74, t / dur))
        lay = im.convert("RGBA")
        k = ramp(t, 0.2, 1.2)
        shade_geom(lay, P, b, state("Alaska"), RUS, 0.40 * (1 - k), RUS, 4)
        shade_geom(lay, P, b, state("Alaska"), USA_C, 0.40 * k, USA_C, 4)
        put(lay, labs["ak"], *fpt(P, b, -153.0, 65.0), 1 - ramp(t, 2.2, 0.4))
        veil(lay, 0.35 * ramp(t, 2.4, 0.5))
        d = ImageDraw.Draw(lay)
        a = ramp(t, 2.5, 0.3) * (1 - ramp(t, 5.2, 0.3))
        if a > 0:
            s = 1 + 0.08 * math.sin(t * 6) * ramp(t, 2.8, 0.3)
            w, h = 420 * s, 110 * s
            d.rounded_rectangle([W / 2 - w / 2, H * 0.30 - h / 2, W / 2 + w / 2, H * 0.30 + h / 2], 22,
                                fill=(200, 40, 36, int(255 * a)), outline=PAPER + (int(255 * a),), width=4)
            put(lay, labs["ab"], W / 2, H * 0.30 + 2, a)
        put(lay, labs["k"], W / 2, H * 0.30, ramp(t, 5.4, 0.35) * (1 - ramp(t, 10.2, 0.3)))
        for x, hw, key, t0 in ((390, 300, "f", 5.6), (1320, 400, "r", 7.6)):
            a = ramp(t, t0, 0.35)
            if a > 0:
                d.rounded_rectangle([x - hw, H * 0.44, x + hw, H * 0.62], 20, fill=PAPER + (int(235 * a),),
                                    outline=(RED if key == "f" else GREEN) + (int(255 * a),), width=5)
                put(lay, labs[key], x, H * 0.53, a)
        put(lay, labs["o"], 805, H * 0.53, ramp(t, 7.4, 0.3))
        put(lay, labs["b"], W / 2, H * 0.80, ramp(t, 10.3, 0.4))
        return lay
    return frame


MAPS12 = {"M12_01": (m12_01, 6.35), "M12_02": (m12_02, 8.8), "M12_03": (m12_03, 8.35), "M12_04": (m12_04, 7.9),
          "M12_05": (m12_05, 14.7), "M12_06": (m12_06, 17.0), "M12_07": (m12_07, 11.65), "M12_08": (m12_08, 4.45),
          "M12_09": (m12_09, 14.95)}

if __name__ == "__main__":
    ids = [a for a in sys.argv[1:] if a.startswith("M")]
    still = [float(x) for x in sys.argv[sys.argv.index("--still") + 1].split(",")] if "--still" in sys.argv else None
    for mid in ids:
        fn, dur = MAPS12[mid]
        f = fn(dur)
        if still is not None:
            for s in still:
                p = os.path.join(M.BUILD, f"{mid}_still_{s}.png")
                f(s).convert("RGB").save(p)
                print("wrote", p)
        else:
            write(f, dur, os.path.join(M.ROOT, "maps", f"{mid}.mp4"))
