#!/usr/bin/env python3
"""Teil 11 maps: forgotten Alaska, Klondike, Nome, the same joke twice, 1942, the gate, statehood, oil, the Cold War,
the Diomede islands.

  python3 tools/maps11.py M11_01 ...            -> maps/<id>.mp4
  python3 tools/maps11.py M11_01 --still 4,8    -> build/<id>_still_<t>.png
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map_alaska as M
from map_alaska import (Image, ImageDraw, W, H, INK, RED, RUS, PAPER, put, pin, fpt, write, lerp, ease, ramp,
                        partial, dashed, chaikin, state, base)
from maps6 import B, cam, cam_lerp, line_px, shade_geom, dot, glow, stamp, ship, L, CAPS, IT, SITKA, SF
from maps7 import USA_C, coin, fort
from maps8 import arrow, burst, stream, count_label
from maps9 import us_parts, GOLDT
from maps10 import veil, calendar

GOLDG = (255, 214, 90)
JAP_C = (176, 74, 64)
SOV_C = (178, 52, 44)
CAN_C = (150, 120, 90)
DAWSON, SKAGWAY, CHILKOOT, BENNETT = (-139.43, 64.06), (-135.33, 59.45), (-135.09, 59.70), (-134.95, 60.0)
SEATTLE, NOME, COLOMA, FROSS = (-122.33, 47.6), (-165.41, 64.50), (-120.89, 38.80), (-123.24, 38.51)
ATTU, KISKA = (173.2, 52.9), (177.5, 52.0)
PRUDHOE, VALDEZ = (-148.34, 70.25), (-146.35, 61.13)
ANCH, FAIRB = (-149.9, 61.2), (-147.7, 64.8)
BIG_D, LITTLE_D = (-169.057, 65.786), (-168.927, 65.755)
AK_LAB = (-153.0, 65.0)
PIPE = [PRUDHOE, (-148.6, 69.4), (-149.4, 68.1), (-150.1, 67.0), (-149.9, 66.1), (-148.6, 65.2), (-147.3, 64.6),
        (-145.7, 63.9), (-145.5, 63.0), (-145.3, 62.0), (-145.8, 61.5), VALDEZ]


def star(lay, x, y, r, a, col=GOLDG):
    if a <= 0:
        return
    d = ImageDraw.Draw(lay)
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.42
        ang = -math.pi / 2 + i * math.pi / 5
        pts.append((x + rr * math.cos(ang), y + rr * math.sin(ang)))
    d.polygon(pts, fill=col + (int(255 * a),), outline=INK + (int(255 * a),))


def plane(d, x, y, a, s=1.0, col=USA_C, ang=math.pi):
    """a small jet silhouette pointing in direction ang"""
    if a <= 0:
        return
    pts = [(26, 0), (6, -4), (-4, -22), (-10, -22), (-4, -4), (-18, -4), (-24, -12), (-28, -12), (-24, 0),
           (-28, 12), (-24, 12), (-18, 4), (-4, 4), (-10, 22), (-4, 22), (6, 4)]
    c, sn = math.cos(ang), math.sin(ang)
    P = [(x + s * (px * c - py * sn), y + s * (px * sn + py * c)) for px, py in pts]
    d.polygon(P, fill=col + (int(255 * a),), outline=PAPER + (int(230 * a),))


def radar(lay, x, y, t, t0, a=1.0, toward=math.pi):
    """radar dish with arcs pulsing in one direction"""
    al = a * ramp(t, t0, 0.3)
    if al <= 0:
        return
    d = ImageDraw.Draw(lay)
    d.ellipse([x - 14, y - 14, x + 14, y + 14], fill=USA_C + (int(255 * al),), outline=PAPER + (int(255 * al),), width=3)
    d.line([(x, y), (x + 18 * math.cos(toward - 0.6), y + 18 * math.sin(toward - 0.6))], fill=PAPER + (int(255 * al),), width=3)
    deg = math.degrees(toward)
    for k in range(3):
        f = ((t - t0) * 0.7 + k / 3) % 1.0
        r = 30 + 120 * f
        d.arc([x - r, y - r, x + r, y + r], deg - 28, deg + 28, fill=USA_C + (int(220 * al * (1 - f)),), width=5)


def rocket(d, x, y, a):
    if a <= 0:
        return
    c, h = INK + (int(255 * a),), PAPER + (int(220 * a),)
    d.polygon([(x, y - 30), (x + 7, y - 16), (x + 7, y + 14), (x - 7, y + 14), (x - 7, y - 16)], fill=c, outline=h)
    d.polygon([(x - 7, y + 4), (x - 15, y + 18), (x - 7, y + 14)], fill=c)
    d.polygon([(x + 7, y + 4), (x + 15, y + 18), (x + 7, y + 14)], fill=c)


def drop(d, x, y, a, s=1.0):
    if a <= 0:
        return
    c, h = (30, 28, 26, int(255 * a)), PAPER + (int(230 * a),)
    d.polygon([(x, y - 34 * s), (x + 18 * s, y - 2 * s), (x - 18 * s, y - 2 * s)], fill=c)
    d.ellipse([x - 19 * s, y - 20 * s, x + 19 * s, y + 18 * s], fill=c, outline=h, width=3)


def mountain(d, x, y, a, s=1.0):
    if a <= 0:
        return
    d.polygon([(x - 34 * s, y + 18 * s), (x, y - 30 * s), (x + 34 * s, y + 18 * s)], fill=(120, 105, 90, int(255 * a)),
              outline=PAPER + (int(230 * a),))
    d.polygon([(x - 11 * s, y - 14 * s), (x, y - 30 * s), (x + 11 * s, y - 14 * s), (x, y - 9 * s)], fill=(250, 250, 250, int(255 * a)))


# ---------------------------------------------------------------- M11_01: after the purchase Alaska is forgotten
def m11_01(dur):
    P = base("pacific")
    labs = dict(h=CAPS("NACH DEM KAUF", 62, INK, 0.2), ak=CAPS("ALASKA", 76, USA_C, 0.25),
                k=IT("kaum Interesse", 58, INK), s=IT("ein paar Soldaten und Zollbeamte", 50, INK))

    def frame(t):
        im, b = cam(P, (-150.0, 60.5), lerp(0.64, 0.60, t / dur))
        lay = im.convert("RGBA")
        shade_geom(lay, P, b, state("Alaska"), USA_C, 0.30, USA_C, 4)
        veil(lay, 0.25 * ramp(t, 1.6, 1.0), (235, 238, 240))
        put(lay, labs["ak"], *fpt(P, b, *AK_LAB), 1)
        put(lay, labs["h"], W / 2, 96, ramp(t, 0.1, 0.35))
        put(lay, labs["k"], W / 2, 176, ramp(t, 2.2, 0.35))
        for i, p in enumerate([SITKA, (-152.4, 57.8), (-166.5, 53.9), (-149.9, 61.2)]):
            fort(lay, *fpt(P, b, *p), ramp(t, 5.0 + i * 0.2, 0.3), 1.0, USA_C)
        put(lay, labs["s"], W / 2, H * 0.88, ramp(t, 5.2, 0.35))
        return lay
    return frame


# ---------------------------------------------------------------- M11_02: 1896, gold at the Klondike
def m11_02(dur):
    P = base("pacific")
    cs = M.countries("50m")
    labs = dict(y=L("1896", 110, RED, 0.06), ak=CAPS("ALASKA", 66, USA_C, 0.25), ca=CAPS("KANADA", 66, CAN_C, 0.25),
                kl=L("Klondike", 56, INK), g=IT("Grenze", 46, INK))

    def frame(t):
        im, b = cam_lerp(P, (-148.0, 61.5), (-140.0, 63.2), (t - 2.5) / 2.5, 0.56, 0.22)
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        shade_geom(lay, P, b, state("Alaska"), USA_C, 0.30, USA_C, 4)
        shade_geom(lay, P, b, cs["CAN"], CAN_C, 0.22 * ramp(t, 3.0, 0.5), None)
        put(lay, labs["ak"], *fpt(P, b, -147.0, 62.4), 1)
        put(lay, labs["ca"], *fpt(P, b, -132.0, 65.8), ramp(t, 5.4, 0.4))
        bl = line_px(P, b, [(-141.0, 69.6), (-141.0, 60.3)], 10, 1)
        a = ramp(t, 3.0, 0.5)
        if a > 0:
            dashed(d, partial(bl, ease((t - 3.0) / 0.8)), RED + (int(255 * a),), 6, 18, 10)
            x, y = fpt(P, b, -141.0, 66.4)
            put(lay, labs["g"], x - 18, y, a, "rm")
        put(lay, labs["y"], W / 2, 110, ramp(t, 0.6, 0.35))
        x, y = fpt(P, b, *DAWSON)
        pin(d, x, y, t, 4.7, 16, GOLDT)
        put(lay, labs["kl"], x + 30, y - 110, ramp(t, 4.9, 0.3), "lm")
        g = ramp(t, 7.3, 0.4)
        if g > 0:
            glow(lay, x, y, g * (0.8 + 0.2 * math.sin(t * 6)), GOLDG, 110)
            for i in range(10):
                ang = i * 0.628
                k = ease((t - 7.4 - i * 0.03) / 0.6)
                coin(lay, x + math.cos(ang) * 120 * k, y + math.sin(ang) * 80 * k, k, 18)
        stamp(lay, "GOLD!", x + 230, y + 150, t, 7.8, 90, GOLDT, -6)
        return lay
    return frame


# ---------------------------------------------------------------- M11_03: the way leads through Alaska; tens of thousands
def m11_03(dur):
    P = base("pacific")
    cs = M.countries("50m")
    labs = dict(ak=CAPS("ALASKA", 60, USA_C, 0.25), ca=CAPS("KANADA", 60, CAN_C, 0.25), se=L("Seattle", 46),
                sk=L("Skagway", 46), ch=L("Chilkoot-Pass", 44, INK), da=L("Dawson · Klondike", 46, GOLDT),
                z=CAPS("ZEHNTAUSENDE GOLDSUCHER", 58, INK, 0.14), f=IT("zu Fuß über die Berge", 50, INK))
    sea = [SEATTLE, (-124.5, 48.6), (-129.5, 51.5), (-131.5, 53.8), (-133.6, 55.8), (-134.6, 57.6), SKAGWAY]
    land = [SKAGWAY, CHILKOOT, BENNETT, (-135.05, 60.72), (-136.3, 62.1), (-137.5, 62.9), DAWSON]

    def frame(t):
        im, b = cam(P, (-133.0, 56.6), lerp(0.56, 0.53, t / dur))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        shade_geom(lay, P, b, state("Alaska"), USA_C, 0.30, USA_C, 4)
        shade_geom(lay, P, b, cs["CAN"], CAN_C, 0.18, None)
        put(lay, labs["ak"], *fpt(P, b, -151.0, 61.0), 1)
        put(lay, labs["ca"], W * 0.82, H * 0.42, 1)
        ps = line_px(P, b, sea, 6, 3)
        pl = line_px(P, b, land, 6, 3)
        k1 = ease((t - 0.2) / 1.6)
        k2 = ease((t - 1.6) / 1.4)
        if k1 > 0:
            dashed(d, partial(ps, k1), PAPER + (200,), 11, 16, 12)
            dashed(d, partial(ps, k1), INK + (255,), 5, 16, 12)
        if k2 > 0:
            arrow(d, pl, k2, GOLDT, 9, 30)
        for p, lab, anc, dx, dy, t0 in ((SEATTLE, "se", "lm", 24, 0, 0.2), (SKAGWAY, "sk", "rm", -26, 10, 1.4),
                                       (DAWSON, "da", "lm", 26, -6, 2.6)):
            x, y = fpt(P, b, *p)
            dot(d, x, y, GOLDT if lab == "da" else INK, 11, ramp(t, t0, 0.3))
            put(lay, labs[lab], x + dx, y + dy, ramp(t, t0, 0.3), anc)
        if t > 1.6:
            x, y = ps[-1]
            ship(lay, x - 40, y + 30, 1 - ramp(t, 2.2, 0.4), 1.1, INK)
        stream(d, ps, t, 3.0, 16, INK, 7, 0.5)
        stream(d, pl, t, 3.4, 16, GOLDT, 7, 0.45)
        put(lay, labs["z"], W / 2, 96, ramp(t, 3.1, 0.35))
        xc, yc = fpt(P, b, *CHILKOOT)
        mountain(d, xc + 14, yc - 4, ramp(t, 6.9, 0.3), 1.3)
        put(lay, labs["ch"], xc + 60, yc + 4, ramp(t, 7.0, 0.3), "lm")
        put(lay, labs["f"], W / 2, H * 0.90, ramp(t, 7.2, 0.35))
        return lay
    return frame


# ---------------------------------------------------------------- M11_04: gold in Alaska itself: the beach of Nome
def m11_04(dur):
    P = base("pacific")
    labs = dict(y=L("1899", 110, RED, 0.06), ak=CAPS("ALASKA", 70, USA_C, 0.25), n=L("Nome", 70, INK, 0.03),
                s=IT("Gold im Sand am Strand", 54, GOLDT))

    def frame(t):
        im, b = cam_lerp(P, (-153.0, 62.0), (-162.0, 64.0), (t - 0.5) / 2.5, 0.56, 0.36)
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        shade_geom(lay, P, b, state("Alaska"), USA_C, 0.32, USA_C, 4)
        put(lay, labs["ak"], *fpt(P, b, -154.0, 65.4), 1)
        put(lay, labs["y"], W / 2, 110, ramp(t, 0.1, 0.35))
        x, y = fpt(P, b, *NOME)
        g = ramp(t, 1.9, 0.4)
        glow(lay, x, y, g * (0.8 + 0.2 * math.sin(t * 6)), GOLDG, 90)
        pin(d, x, y, t, 1.9, 16, GOLDT)
        put(lay, labs["n"], x - 34, y - 40, ramp(t, 3.6, 0.3), "rm")
        for i in range(6):
            coin(lay, x - 110 + i * 44, y + 62 + 8 * math.sin(t * 4 + i), ramp(t, 4.0 + i * 0.07, 0.2), 16)
        put(lay, labs["s"], W / 2, H * 0.88, ramp(t, 4.3, 0.35))
        return lay
    return frame


# ---------------------------------------------------------------- M11_05: the same joke twice: California and Alaska
def m11_05(dur):
    P = base("pacific")
    labs = dict(ca=CAPS("KALIFORNIEN", 50, INK, 0.2), ak=CAPS("ALASKA", 60, USA_C, 0.25),
                r1=L("Russen gehen 1841", 44, RUS), g1=L("Gold 1848", 46, GOLDT), r2=L("Russen gehen 1867", 44, RUS),
                g2=L("Gold 1896", 46, GOLDT), w=CAPS("DERSELBE WITZ", 66, RED, 0.18), z=IT("zum zweiten Mal", 56, INK))

    def frame(t):
        im, b = cam(P, (-140.0, 52.0), lerp(1.0, 0.97, t / dur))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        shade_geom(lay, P, b, state("Alaska"), USA_C, 0.30, USA_C, 4)
        shade_geom(lay, P, b, state("California"), (200, 170, 110), 0.45 * ramp(t, 0.2, 0.4), INK, 3)
        xf, yf = fpt(P, b, *FROSS)
        xc, yc = fpt(P, b, *COLOMA)
        put(lay, labs["ca"], xc - 10, yc - 100, ramp(t, 0.2, 0.3), "rm")
        dot(d, xf, yf, RUS, 11, ramp(t, 0.5, 0.3))
        put(lay, labs["r1"], xf - 24, yf + 34, ramp(t, 0.6, 0.3), "rm")
        put(lay, labs["ak"], *fpt(P, b, *AK_LAB), 1)
        xs, ys = fpt(P, b, *SITKA)
        dot(d, xs, ys, RUS, 11, ramp(t, 2.0, 0.3))
        put(lay, labs["r2"], xs - 24, ys + 14, ramp(t, 2.1, 0.3), "rm")
        xd, yd = fpt(P, b, *DAWSON)
        for (x, y, lab, t0, anc, dx) in ((xc, yc, "g1", 4.0, "rm", -20), (xd, yd, "g2", 4.6, "lm", 30)):
            a = ramp(t, t0, 0.35)
            glow(lay, x, y, a * (0.8 + 0.2 * math.sin(t * 6)), GOLDG, 70)
            coin(lay, x, y, a, 18)
            put(lay, labs[lab], x + dx, y - 34, a, anc)
        a = ramp(t, 6.4, 0.35)
        if a > 0:
            put(lay, labs["w"], W / 2, 96, a)
            put(lay, labs["z"], W / 2, 170, ramp(t, 7.2, 0.35))
        return lay
    return frame


# ---------------------------------------------------------------- M11_06: 1942, Japan occupies Attu and Kiska
def m11_06(dur):
    P = base("pacific")
    cs = M.countries("50m")
    labs = dict(y=L("1942", 110, RED, 0.06), k=CAPS("ZWEITER WELTKRIEG", 60, INK, 0.16), j=CAPS("JAPAN", 60, JAP_C, 0.25),
                at=L("Attu", 54, INK), ki=L("Kiska", 54, INK), ak=CAPS("ALASKA", 64, USA_C, 0.25),
                e=IT("das einzige besetzte US-Land in Nordamerika", 50, INK))
    src = (148.0, 45.5)

    def frame(t):
        im, b = cam(P, (-178.0, 52.0), lerp(1.0, 0.97, t / dur))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        shade_geom(lay, P, b, cs["JPN"], JAP_C, 0.42 * ramp(t, 2.6, 0.5), JAP_C, 3)
        shade_geom(lay, P, b, state("Alaska"), USA_C, 0.32, USA_C, 4)
        put(lay, labs["ak"], *fpt(P, b, -153.0, 64.5), 1)
        xj, yj = fpt(P, b, 142.0, 41.5)
        put(lay, labs["j"], max(xj, 150), yj, ramp(t, 2.9, 0.4))
        put(lay, labs["y"], W / 2, 110, ramp(t, 0.1, 0.35))
        put(lay, labs["k"], W / 2, 200, ramp(t, 2.0, 0.35))
        for tgt, t0 in ((ATTU, 3.8), (KISKA, 4.4)):
            pl = line_px(P, b, [src, ((src[0] + tgt[0]) / 2, (src[1] + tgt[1]) / 2 - 1.5), tgt], 8, 3)
            arrow(d, pl, ease((t - t0) / 1.6), JAP_C, 10, 32)
        for p, lab, t0, dx in ((ATTU, "at", 6.9, -26), (KISKA, "ki", 7.5, 26)):
            x, y = fpt(P, b, *p)
            a = ramp(t, t0, 0.3)
            if a > 0:
                glow(lay, x, y, a * 0.8, (240, 120, 90), 46)
                dot(d, x, y, JAP_C, 13, a)
                put(lay, labs[lab], x + dx, y - 44, a, "rm" if dx < 0 else "lm")
        xa, ya = fpt(P, b, 175.5, 54.6)
        stamp(lay, "BESETZT", xa, ya + 130, t, 8.0, 70, RED, -6)
        put(lay, labs["e"], W / 2, H * 0.90, ramp(t, 9.0, 0.4))
        return lay
    return frame


# ---------------------------------------------------------------- M11_07: Alaska is the gate between Asia and America
def m11_07(dur):
    P = base("pacific")
    cs = M.countries("50m")
    labs = dict(as_=CAPS("ASIEN", 70, INK, 0.3), am=CAPS("AMERIKA", 70, INK, 0.3), ak=CAPS("ALASKA", 64, USA_C, 0.25),
                t=CAPS("DAS TOR ZWISCHEN ASIEN UND AMERIKA", 54, INK, 0.12))

    def frame(t):
        im, b = cam(P, (-168.0, 58.0), lerp(1.0, 0.96, t / dur))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        ak = state("Alaska")
        pulse = 0.38 + 0.18 * (0.5 + 0.5 * math.sin(t * 4)) * ramp(t, 1.8, 0.4)
        shade_geom(lay, P, b, ak, USA_C, pulse, USA_C, 5)
        put(lay, labs["ak"], *fpt(P, b, *AK_LAB), 1)
        put(lay, labs["as_"], W * 0.12, H * 0.30, ramp(t, 0.2, 0.35))
        put(lay, labs["am"], W * 0.86, H * 0.52, ramp(t, 0.4, 0.35))
        xg, yg = fpt(P, b, -168.5, 65.6)
        k = ease((t - 1.8) / 1.6)
        arrow(d, chaikin([(W * 0.12, H * 0.38), (xg, yg - 40), (W * 0.84, H * 0.60)], 3), k, RED, 10, 32)
        arrow(d, chaikin([(W * 0.84, H * 0.66), (xg, yg + 50), (W * 0.14, H * 0.46)], 3), ease((t - 2.3) / 1.6), INK, 8, 28)
        put(lay, labs["t"], W / 2, H * 0.90, ramp(t, 2.0, 0.4))
        return lay
    return frame


# ---------------------------------------------------------------- M11_08: 1959, the 49th state
def m11_08(dur):
    P = base("pacific")
    labs = dict(y=L("1959", 110, RED, 0.06), ak=CAPS("ALASKA", 76, USA_C, 0.25), us=CAPS("USA", 70, USA_C, 0.3),
                b=CAPS("BUNDESSTAAT", 60, INK, 0.2))

    def frame(t):
        im, b = cam(P, (-132.0, 52.0), lerp(1.0, 0.97, t / dur))
        lay = im.convert("RGBA")
        shade_geom(lay, P, b, us_parts()[2], USA_C, 0.42, USA_C, 3)
        put(lay, labs["us"], *fpt(P, b, -112.0, 42.0), 1)
        k = ramp(t, 2.6, 0.4)
        flash = 1 + 0.7 * (1 - ease((t - 2.6) / 1.0)) * (t > 2.6)
        shade_geom(lay, P, b, state("Alaska"), USA_C, min(0.85, (0.25 + 0.25 * k) * flash), USA_C, 4 + int(3 * k))
        x, y = fpt(P, b, *AK_LAB)
        put(lay, labs["ak"], x, y, 1)
        put(lay, labs["y"], W / 2, 110, ramp(t, 0.1, 0.35))
        if t > 2.6:
            sk = 1 + 0.5 * (1 - ease((t - 2.6) / 0.35))
            star(lay, x + 230, y - 10, 46 * sk, k)
            put(lay, count_label(t, 2.6, 0.8, 49, "{}.", 120, RED), W * 0.73, H * 0.70, k)
            put(lay, labs["b"], W * 0.73, H * 0.82, ramp(t, 3.3, 0.35))
        return lay
    return frame


# ---------------------------------------------------------------- M11_09: 1968, oil at Prudhoe Bay, the pipeline
def m11_09(dur):
    P = base("pacific")
    labs = dict(y=L("1968", 110, RED, 0.06), em=IT("Nordpolarmeer", 50, (60, 90, 120)), pb=L("Prudhoe Bay", 50, INK),
                o=CAPS("GRÖSSTES ÖLFELD DER USA", 54, INK, 0.14), va=L("Valdez", 50, INK), pi=CAPS("PIPELINE", 56, INK, 0.2),
                ak=CAPS("ALASKA", 64, USA_C, 0.25))

    def frame(t):
        im, b = cam_lerp(P, (-150.0, 63.0), (-149.0, 65.4), (t - 1.5) / 2.0, 0.60, 0.42)
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        shade_geom(lay, P, b, state("Alaska"), USA_C, 0.28, USA_C, 4)
        put(lay, labs["ak"], *fpt(P, b, -156.0, 66.0), 1)
        put(lay, labs["y"], W / 2, 110, ramp(t, 0.1, 0.35) * (1 - ramp(t, 4.0, 0.3)))
        put(lay, labs["em"], *fpt(P, b, -158.0, 71.9), ramp(t, 4.2, 0.35) * (1 - ramp(t, 8.3, 0.3)))
        xp, yp = fpt(P, b, *PRUDHOE)
        pin(d, xp, yp, t, 2.9, 15)
        put(lay, labs["pb"], xp + 30, yp + 8, ramp(t, 3.1, 0.3), "lm")
        a = ramp(t, 5.9, 0.3)
        if a > 0:
            glow(lay, xp, yp, a * 0.5, (60, 50, 40), 70)
            drop(ImageDraw.Draw(lay), xp - 60, yp + 10, a, 1.3)
            put(lay, labs["o"], W / 2, 110, a * (1 - ramp(t, 8.4, 0.3)))
        pl = line_px(P, b, PIPE, 6, 3)
        k = ease((t - 8.6) / 3.8)
        if k > 0:
            p = partial(pl, k)
            d = ImageDraw.Draw(lay)
            if len(p) > 1:
                d.line(p, fill=PAPER + (230,), width=15, joint="curve")
                d.line(p, fill=(70, 70, 76, 255), width=8, joint="curve")
            put(lay, labs["pi"], W / 2, 110, ramp(t, 8.6, 0.35))
        xv, yv = fpt(P, b, *VALDEZ)
        dot(ImageDraw.Draw(lay), xv, yv, INK, 12, ramp(t, 12.0, 0.3))
        put(lay, labs["va"], xv + 26, yv + 10, ramp(t, 12.0, 0.3), "lm")
        if t > 9.8:
            put(lay, count_label(t, 9.8, 2.2, 1300, "{} km", 84, RED), W * 0.78, H * 0.56, ramp(t, 9.8, 0.3))
        return lay
    return frame


# ---------------------------------------------------------------- M11_10: oil money for every inhabitant, every year
def m11_10(dur):
    P = base("pacific")
    labs = dict(ak=CAPS("ALASKA", 70, USA_C, 0.25), h=CAPS("ÖL-GELD", 66, GOLDT, 0.2),
                e=IT("für jeden Einwohner", 54, INK), j=L("jedes Jahr", 70, RED, 0.03))

    def frame(t):
        im, b = cam(P, (-150.0, 61.5), lerp(0.60, 0.57, t / dur))
        lay = im.convert("RGBA")
        shade_geom(lay, P, b, state("Alaska"), USA_C, 0.34, USA_C, 4)
        put(lay, labs["ak"], *fpt(P, b, *AK_LAB), 1)
        put(lay, labs["h"], W / 2, 96, ramp(t, 0.3, 0.35))
        for i in range(36):
            lon = -162.0 + (i * 37 % 26)
            lat = 59.6 + (i * 13 % 6) * 0.75
            x, y = fpt(P, b, lon, lat)
            t0 = 0.5 + (i * 0.17) % 3.5
            k = ease((t - t0) / 0.7)
            if k > 0:
                coin(lay, x, lerp(-60, y, k), min(1, 3 * k), 15)
        put(lay, labs["e"], W / 2, H * 0.82, ramp(t, 2.2, 0.35))
        a = ramp(t, 4.5, 0.3)
        if a > 0:
            sk = 1 + 0.35 * (1 - ease((t - 4.5) / 0.35))
            im2 = labs["j"].resize((int(labs["j"].width * sk), int(labs["j"].height * sk)))
            put(lay, im2, W / 2, H * 0.91, a)
        return lay
    return frame


# ---------------------------------------------------------------- M11_11: the Cold War
def m11_11(dur):
    P = base("pacific")
    cs = M.countries("50m")
    labs = dict(h=CAPS("KALTER KRIEG", 66, INK, 0.2), su=CAPS("SOWJETUNION", 66, SOV_C, 0.25), ak=CAPS("ALASKA", 64, USA_C, 0.25),
                r=L("Radar", 44, INK), f=L("Flugzeuge", 44, INK), ra=L("Raketen", 44, INK),
                m=IT("einer der wichtigsten Militärstandorte der USA", 48, INK))
    RAD = [(-165.0, 64.5), (-162.5, 67.9), (-156.8, 71.3), (174.1, 52.7), (-162.0, 59.0)]
    BASES = [ANCH, FAIRB, (-147.0, 64.5)]

    def frame(t):
        im, b = cam(P, (-176.0, 62.0), lerp(0.86, 0.82, t / dur))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        shade_geom(lay, P, b, cs["RUS"], SOV_C, 0.40 * ramp(t, 0.3, 0.5), SOV_C, 3)
        shade_geom(lay, P, b, state("Alaska"), USA_C, 0.38, USA_C, 4)
        put(lay, labs["su"], *fpt(P, b, 158.0, 64.5), ramp(t, 0.5, 0.4))
        put(lay, labs["ak"], *fpt(P, b, -151.0, 67.8), 1)
        put(lay, labs["h"], W / 2, 96, ramp(t, 0.2, 0.35))
        for i, p in enumerate(BASES):
            fort(lay, *fpt(P, b, *p), ramp(t, 2.8 + i * 0.2, 0.3), 1.1, USA_C)
        put(lay, labs["m"], W / 2, H * 0.92, ramp(t, 2.9, 0.4) * (1 - ramp(t, 8.2, 0.3)))
        for i, p in enumerate(RAD):
            x, y = fpt(P, b, *p)
            radar(lay, x, y, t, 5.1 + i * 0.15, 1.0, math.pi * 1.08)
        xr, yr = fpt(P, b, *RAD[4])
        put(lay, labs["r"], xr - 30, yr + 30, ramp(t, 5.3, 0.3), "rm")
        d = ImageDraw.Draw(lay)
        for i in range(3):
            t0 = 6.5 + i * 0.25
            if t > t0:
                f = min(1.0, (t - t0) / 4.0)
                x0, y0 = fpt(P, b, -150.0 + i * 1.5, 63.0 + i * 1.2)
                plane(d, lerp(x0, x0 - 520, ease(f)), y0 - 30 * i, ramp(t, t0, 0.3), 1.3)
        put(lay, labs["f"], *fpt(P, b, -152.0, 58.3), ramp(t, 6.6, 0.3))
        for i, p in enumerate([(-146.5, 64.0), (-149.0, 61.8)]):
            x, y = fpt(P, b, *p)
            rocket(d, x + 40, y, ramp(t, 7.5 + i * 0.15, 0.25))
        x, y = fpt(P, b, -146.0, 63.0)
        put(lay, labs["ra"], x + 70, y + 10, ramp(t, 7.6, 0.3), "lm")
        if t > 8.4:
            xs, ys = fpt(P, b, 165.0, 65.0)
            xa, ya = fpt(P, b, -160.0, 64.5)
            arrow(d, [(xa, ya), (xs + 120, ys)], ease((t - 8.4) / 1.0), SOV_C, 9, 30, 0.9)
        return lay
    return frame


# ---------------------------------------------------------------- M11_12: two islands in the Bering Strait
def m11_12(dur):
    Bb = base("bering")
    labs = dict(h=CAPS("BERINGSTRASSE", 62, INK, 0.2), r=CAPS("RUSSLAND", 62, SOV_C, 0.25), a=CAPS("ALASKA · USA", 62, USA_C, 0.2),
                bd=L("Große Diomedes-Insel", 48, SOV_C), bs=IT("gehört Russland", 44, INK),
                ld=L("Kleine Diomedes-Insel", 48, USA_C), ls=IT("gehört den USA", 44, INK), z=CAPS("ZWEI INSELN", 54, INK, 0.2))

    def frame(t):
        im, b = cam_lerp(Bb, (-169.5, 65.8), (-169.0, 65.77), (t - 1.6) / 1.6, 1.0, 0.22)
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        put(lay, labs["h"], W / 2, 96, ramp(t, 0.6, 0.35))
        put(lay, labs["r"], *fpt(Bb, b, -171.6, 66.25), 1 - ramp(t, 1.8, 0.5))
        put(lay, labs["a"], *fpt(Bb, b, -166.9, 65.25), 1 - ramp(t, 1.8, 0.5))
        xb, yb = fpt(Bb, b, *BIG_D)
        xl, yl = fpt(Bb, b, *LITTLE_D)
        a = ramp(t, 1.9, 0.4)
        for x, y, col in ((xb, yb, SOV_C), (xl, yl, USA_C)):
            glow(lay, x, y, a * (0.5 + 0.2 * math.sin(t * 4)), col, 60)
        put(lay, labs["z"], W / 2, H * 0.90, a * (1 - ramp(t, 3.2, 0.3)))
        a1 = ramp(t, 3.4, 0.35)
        d.line([(xb - 30, yb), (W * 0.38, H * 0.40)], fill=SOV_C + (int(255 * a1),), width=4)
        put(lay, labs["bd"], W * 0.38 - 10, H * 0.40, a1, "rm")
        put(lay, labs["bs"], W * 0.38 - 10, H * 0.40 + 56, a1, "rm")
        a2 = ramp(t, 6.4, 0.35)
        d.line([(xl + 24, yl), (W * 0.62, H * 0.66)], fill=USA_C + (int(255 * a2),), width=4)
        put(lay, labs["ld"], W * 0.62 + 10, H * 0.66, a2, "lm")
        put(lay, labs["ls"], W * 0.62 + 10, H * 0.66 + 56, a2, "lm")
        return lay
    return frame


# ---------------------------------------------------------------- M11_13: 4 km apart, the date line, tomorrow and yesterday
def m11_13(dur):
    Dd = B("diomede")
    labs = dict(bd=CAPS("RUSSLAND", 56, SOV_C, 0.25), ld=CAPS("USA", 56, USA_C, 0.3), dl=CAPS("DATUMSGRENZE", 50, RED, 0.18),
                mo=CAPS("MORGEN", 80, SOV_C, 0.2), ms=IT("Insel von morgen", 46, INK),
                ge=CAPS("GESTERN", 80, USA_C, 0.2), gs=IT("Insel von gestern", 46, INK))
    big, little = sorted(Dd.land_polys(), key=lambda p: -p.area)[:2]
    DL = -168.977

    def frame(t):
        im, b = cam(Dd, (-169.0, 65.772), lerp(1.0, 0.95, t / dur))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        for g, col, a in ((big, SOV_C, 0.30), (little, USA_C, 0.34)):
            M.fill_geom(lay, M.to_frame(g, b), col, a, col, 5)
        xb, yb = fpt(Dd, b, *BIG_D)
        xl, yl = fpt(Dd, b, *LITTLE_D)
        put(lay, labs["bd"], xb, yb - 120, 1 - ramp(t, 8.2, 0.3))
        put(lay, labs["ld"], xl, yl - 90, 1 - ramp(t, 10.4, 0.3))
        # distance bar
        ym = (little.bounds[1] + little.bounds[3]) / 2
        ex = max(x for x, y in big.exterior.coords if abs(y - ym) < 60)
        wx = min(x for x, y in little.exterior.coords if abs(y - ym) < 60)
        xe = (ex - b[0]) * W / (b[2] - b[0])
        xw = (wx - b[0]) * W / (b[2] - b[0])
        a = ramp(t, 0.6, 0.35) * (1 - ramp(t, 6.0, 0.4))
        if a > 0:
            y = (ym - b[1]) * H / (b[3] - b[1])
            k = ease((t - 0.6) / 0.8)
            d.line([(xe, y), (lerp(xe, xw, k), y)], fill=INK + (int(255 * a),), width=6)
            for x in (xe, lerp(xe, xw, k)):
                d.line([(x, y - 16), (x, y + 16)], fill=INK + (int(255 * a),), width=6)
            if t > 1.0:
                put(lay, count_label(t, 1.0, 0.6, 4, "nur {} km", 64, RED), (xe + xw) / 2, y + 60, a)
        pl = line_px(Dd, b, [(DL, 65.86), (DL, 65.68)], 8, 1)
        k = ease((t - 2.9) / 1.2)
        if k > 0:
            dashed(d, partial(pl, k), PAPER + (220,), 14, 22, 12)
            dashed(d, partial(pl, k), RED + (255,), 8, 22, 12)
            x, y = fpt(Dd, b, DL, 65.835)
            put(lay, labs["dl"], x, y - 40, ramp(t, 3.2, 0.35))
        a1 = ramp(t, 8.3, 0.3)
        if a1 > 0:
            sk = 1 + 0.35 * (1 - ease((t - 8.3) / 0.35))
            im2 = labs["mo"].resize((int(labs["mo"].width * sk), int(labs["mo"].height * sk)))
            put(lay, im2, xb, yb - 20, a1)
            put(lay, labs["ms"], xb, yb + 50, a1)
        a2 = ramp(t, 10.5, 0.3)
        if a2 > 0:
            sk = 1 + 0.35 * (1 - ease((t - 10.5) / 0.35))
            im2 = labs["ge"].resize((int(labs["ge"].width * sk), int(labs["ge"].height * sk)))
            put(lay, im2, xl, yl - 10, a2)
            put(lay, labs["gs"], xl, yl + 56, a2)
        return lay
    return frame


MAPS11 = {"M11_01": (m11_01, 8.55), "M11_02": (m11_02, 9.3), "M11_03": (m11_03, 9.25), "M11_04": (m11_04, 5.75),
          "M11_05": (m11_05, 10.5), "M11_06": (m11_06, 14.9), "M11_07": (m11_07, 6.0), "M11_08": (m11_08, 5.9),
          "M11_09": (m11_09, 14.55), "M11_10": (m11_10, 6.85), "M11_11": (m11_11, 11.75), "M11_12": (m11_12, 9.7),
          "M11_13": (m11_13, 12.45)}

if __name__ == "__main__":
    ids = [a for a in sys.argv[1:] if a.startswith("M")]
    still = [float(x) for x in sys.argv[sys.argv.index("--still") + 1].split(",")] if "--still" in sys.argv else None
    for mid in ids:
        fn, dur = MAPS11[mid]
        f = fn(dur)
        if still is not None:
            for s in still:
                p = os.path.join(M.BUILD, f"{mid}_still_{s}.png")
                f(s).convert("RGB").save(p)
                print("wrote", p)
        else:
            write(f, dur, os.path.join(M.ROOT, "maps", f"{mid}.mp4"))
