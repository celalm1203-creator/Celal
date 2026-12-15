#!/usr/bin/env python3
"""Teil 6 maps: supply route, Rezanov, California, Fort Ross, Sutter, gold rush.

  python3 tools/maps6.py M6_01 M6_02 ...        -> maps/<id>.mp4
  python3 tools/maps6.py M6_01 --still 4.0      -> build/<id>_still.png
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map_alaska as M
from map_alaska import (Image, ImageDraw, ImageFilter, W, H, INK, RED, RUS, GOLD, PAPER, SEA_TXT, F_CAPS, F_BOLD,
                        F_ITAL, label, put, pin, fill_geom, to_frame, fpt, write, lerp, ease, ramp, view_m, partial,
                        dashed, fog, arrowhead, chaikin, geoline, state, base, _cross, _px3)
from maps6_bases import B

GREY = (120, 112, 100)
SPAIN = (196, 150, 40)
WHEAT = (205, 160, 60)
FROST = (236, 243, 250)

IRK, YAK, OKH = (104.3, 52.3), (129.7, 62.0), (143.3, 59.4)
SITKA, KODIAK = (-135.34, 57.05), (-152.4, 57.6)
SPB, ROME, KRAS = (30.3, 59.9), (12.5, 41.9), (92.9, 56.0)
SF, FROSS, SFORT, COLOMA = (-122.42, 37.80), (-123.24, 38.51), (-121.47, 38.57), (-120.89, 38.80)
LAND = [IRK, (112.0, 57.0), (121.0, 60.5), YAK]
LAND2 = [YAK, (135.5, 60.9), (139.5, 60.0), OKH]
SEA_R = [OKH, (148.0, 57.5), (153.5, 54.0), (156.2, 50.6), (161.0, 50.6), (168.0, 51.6), (176.0, 51.0),
         (-176.0, 51.0), (-168.0, 52.4), (-161.0, 54.3), (-155.0, 56.5), KODIAK, (-147.0, 58.6), (-140.0, 58.4), SITKA]
NEU_HELV = [(-121.78, 38.42), (-121.30, 38.40), (-121.12, 38.75), (-121.30, 39.25), (-121.62, 39.42),
            (-121.92, 39.12), (-121.95, 38.70)]


# ---------------------------------------------------------------- helpers
def cam(Bs, lonlat, frac):
    X, Y = Bs.fwd.transform(*lonlat)
    return view_m(Bs, X, Y, frac)


def cam_lerp(Bs, a, b, k, fa, fb):
    """camera moving between two lon/lat centres (interpolated in projected metres)"""
    Xa, Ya = Bs.fwd.transform(*a)
    Xb, Yb = Bs.fwd.transform(*b)
    k = ease(k)
    return view_m(Bs, lerp(Xa, Xb, k), lerp(Ya, Yb, k), lerp(fa, fb, k))


def line_px(Bs, b, pts, n=8, smooth=3):
    return chaikin([fpt(Bs, b, *p) for p in geoline(pts, n)], smooth)


def route(d, pl, k, col, w=6, dash=True, head="dot"):
    """draw the first fraction k of pixel polyline pl; returns (head point, direction point)"""
    p = partial(pl, k)
    if len(p) < 2:
        return None, None
    if dash:
        dashed(d, p, col + (255,), w)
    else:
        d.line(p, fill=col + (255,), width=w, joint="curve")
    if head == "dot":
        x, y = p[-1]
        d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=col + (255,), outline=(250, 240, 220, 255), width=3)
    elif head == "arrow" and k >= 0.999:
        arrowhead(d, p[-4] if len(p) > 4 else p[0], p[-1], col + (255,), 26)
    return p[-1], p[-4] if len(p) > 4 else p[0]


def ship(lay, x, y, a=1.0, s=1.0, col=INK):
    if a <= 0 or x is None:
        return
    im = Image.new("RGBA", (int(80 * s), int(80 * s)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = 40 * s, 52 * s
    al = int(255 * a)
    d.polygon([(cx - 26 * s, cy), (cx + 26 * s, cy), (cx + 16 * s, cy + 12 * s), (cx - 16 * s, cy + 12 * s)],
              fill=col + (al,), outline=PAPER + (al,))
    d.line([(cx, cy), (cx, cy - 42 * s)], fill=col + (al,), width=max(2, int(3 * s)))
    d.polygon([(cx + 3 * s, cy - 40 * s), (cx + 3 * s, cy - 6 * s), (cx + 24 * s, cy - 8 * s)], fill=PAPER + (al,),
              outline=col + (al,))
    d.polygon([(cx - 3 * s, cy - 36 * s), (cx - 3 * s, cy - 6 * s), (cx - 21 * s, cy - 8 * s)], fill=PAPER + (al,),
              outline=col + (al,))
    halo = im.getchannel("A").filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(3))
    bg = Image.new("RGBA", im.size, PAPER + (0,))
    bg.putalpha(halo.point(lambda v: int(v * 0.6)))
    bg.alpha_composite(im)
    lay.alpha_composite(bg, (int(x - cx), int(y - cy - 4 * s)))


_st = {}


def stamp(lay, text, x, y, t, t0, size=64, col=RED, angle=-8):
    """rubber stamp: drops in (scale 1.5 -> 1), then stays"""
    a = ramp(t, t0, 0.18)
    if a <= 0:
        return
    key = (text, size, col, angle)
    if key not in _st:
        L = label(text, size, col, F_CAPS, 0.12, PAPER)
        pad = int(size * 0.35)
        im = Image.new("RGBA", (L.width + 2 * pad, L.height + pad), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([6, 6, im.width - 7, im.height - 7], radius=10, fill=PAPER + (150,), outline=col + (255,),
                            width=max(5, size // 11))
        im.alpha_composite(L, (pad, pad // 2))
        _st[key] = im.rotate(angle, resample=Image.BICUBIC, expand=True)
    im = _st[key]
    k = 1 + 0.5 * (1 - ease((t - t0) / 0.18))
    if k > 1.001:
        im = im.resize((int(im.width * k), int(im.height * k)), Image.BICUBIC)
    put(lay, im, x, y, a)


def shade(lay, Bs, b, pts, col, alpha, blur=6, smooth=3):
    if alpha <= 0:
        return
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).polygon(chaikin([fpt(Bs, b, *p) for p in pts + pts[:1]], smooth), fill=col + (int(255 * alpha),))
    lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))


def shade_geom(lay, Bs, b, g, col, alpha, outline=None, width=4):
    fill_geom(lay, to_frame(Bs.geom_px(g), b), col, alpha, outline, width)


def dot(d, x, y, col=INK, r=10, a=1.0):
    if a <= 0:
        return
    d.ellipse([x - r, y - r, x + r, y + r], fill=col + (int(255 * a),), outline=(250, 240, 220, int(255 * a)), width=3)


def glow(lay, x, y, a, col=(255, 214, 90), r=70):
    if a <= 0:
        return
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([x - r, y - r, x + r, y + r], fill=col + (int(200 * a),))
    lay.alpha_composite(g.filter(ImageFilter.GaussianBlur(r * 0.45)))


def L(text, size=46, col=INK, tr=0.04, font=F_BOLD):
    return label(text, size, col, font, tr)


def CAPS(text, size=60, col=INK, tr=0.2):
    return label(text, size, col, F_CAPS, tr)


def IT(text, size=42, col=INK):
    return label(text, size, col, F_ITAL, 0.03)


# ---------------------------------------------------------------- M6_01 / M6_02: the supply route
def supply_cam(t, dur):
    Bs = B("supply")
    k = (t - 4.6) / 5.2
    if k <= 0:
        return cam(Bs, (121.0, 57.0), lerp(0.56, 0.53, t / 4.6))
    return cam_lerp(Bs, (121.0, 57.0), (-172.0, 57.0), k, 0.53, 0.96)


def m6_01(dur):
    """flour, salt, tools: by horse from Irkutsk to Okhotsk, then by ship across the ocean to Sitka"""
    Bs = B("supply")
    labs = dict(sib=CAPS("SIBIRIEN", 80, INK, 0.3), irk=L("Irkutsk"), yak=L("Jakutsk"), okh=L("Ochotsk"),
                sit=L("Sitka", 50), om=CAPS("OCHOTSKISCHES MEER", 40, SEA_TXT, 0.16), ak=CAPS("ALASKA", 64),
                pf=IT("mit Pferden", 46), sch=IT("mit dem Schiff", 46), pac=CAPS("PAZIFIK", 56, SEA_TXT, 0.4))
    items = [(L("Mehl", 50, RED), 0.28), (L("Salz", 50, RED), 1.0), (L("Werkzeug", 50, RED), 1.72)]

    def frame(t):
        im, b = supply_cam(t, dur)
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        put(lay, labs["sib"], *fpt(Bs, b, 118.0, 65.5), ramp(t, 0.0, 0.5))
        x, y = fpt(Bs, b, *IRK)
        pin(d, x, y, t, 0.05, 14)
        put(lay, labs["irk"], x - 26, y + 42, ramp(t, 0.1, 0.4), "rm")
        for i, (li, t0) in enumerate(items):
            put(lay, li, x + 34, y - 120 + i * 62, ramp(t, t0, 0.3) * (1 - ramp(t, 4.6, 0.6)), "lm")
        land = line_px(Bs, b, LAND + LAND2[1:])
        route(d, land, ease((t - 4.7) / 2.4), INK, 6, True, "dot")
        if t > 5.0:
            xy, yy = fpt(Bs, b, *YAK)
            dot(d, xy, yy, INK, 9, ramp(t, 5.5, 0.3))
            put(lay, labs["yak"], xy + 22, yy - 34, ramp(t, 5.6, 0.3), "lm")
        put(lay, labs["pf"], *fpt(Bs, b, 119.5, 61.4), ramp(t, 5.3, 0.4))
        put(lay, labs["om"], *fpt(Bs, b, 149.0, 56.2), ramp(t, 6.3, 0.5))
        xo, yo = fpt(Bs, b, *OKH)
        if t > 6.9:
            pin(d, xo, yo, t, 7.0, 13)
            put(lay, labs["okh"], xo + 24, yo - 36, ramp(t, 7.0, 0.3), "lm")
        put(lay, labs["ak"], *fpt(Bs, b, -153.0, 63.5), ramp(t, 7.6, 0.5))
        put(lay, labs["pac"], *fpt(Bs, b, -175.0, 46.0), ramp(t, 8.0, 0.5))
        sea = line_px(Bs, b, SEA_R)
        hd, _ = route(d, sea, ease((t - 7.7) / 2.3), RED, 6, True, None)
        ship(lay, *(hd or (None, None)), ramp(t, 7.7, 0.3), 1.1)
        put(lay, labs["sch"], *fpt(Bs, b, -178.0, 48.2), ramp(t, 8.3, 0.4))
        xs, ys = fpt(Bs, b, *SITKA)
        if t > 9.9:
            pin(d, xs, ys, t, 9.95, 13)
        put(lay, labs["sit"], xs - 22, ys + 44, ramp(t, 9.95, 0.3), "rm")
        return lay
    return frame


def m6_02(dur):
    """often more than a year on the way; cargo spoils, ships sink"""
    Bs = B("supply")
    labs = dict(okh=L("Ochotsk"), sit=L("Sitka", 50), irk=L("Irkutsk"), ak=CAPS("ALASKA", 64),
                verd=IT("Ladung verdorben", 44, (110, 70, 30)), sink=IT("Schiff gesunken", 46, RED),
                ub=L("ÜBER 1 JAHR", 70, RED, 0.08))
    spoil = [(124.0, 59.6), (137.0, 60.5), (158.0, 50.4), (-171.0, 51.4)]
    wreck = (172.0, 50.9)

    def frame(t):
        im, b = cam_lerp(Bs, (-176.0, 57.2), (178.0, 55.5), t / dur, 0.96, 0.84)
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        put(lay, labs["ak"], *fpt(Bs, b, -153.0, 63.5), 1)
        land, sea = line_px(Bs, b, LAND + LAND2[1:]), line_px(Bs, b, SEA_R)
        route(d, land, 1, INK, 6, True, None)
        route(d, sea, 1, RED, 6, True, None)
        for p, lb in ((IRK, "irk"), (OKH, "okh"), (SITKA, "sit")):
            x, y = fpt(Bs, b, *p)
            dot(d, x, y, RED if p != IRK else INK, 11)
            put(lay, labs[lb], x + (24 if p == OKH else -22), y + (-36 if p == OKH else 44), 1, "lm" if p == OKH else "rm")
        # a ship crawling along the whole route while the months count up
        k = ease(min(1, t / 2.2))
        full = land + sea
        hd = partial(full, 0.15 + 0.75 * k)
        ship(lay, *hd[-1], ramp(t, 0.0, 0.2) * (1 - ramp(t, 5.2, 0.4)), 1.0)
        n = 1 + int(13 * k)
        if t < 2.25:
            put(lay, L(f"{n} MONATE", 70, RED, 0.08), W / 2, 110, ramp(t, 0.1, 0.25))
        else:
            put(lay, labs["ub"], W / 2, 110, 1)
        for i, p in enumerate(spoil):
            a = ramp(t, 2.8 + i * 0.3, 0.25)
            if a > 0:
                x, y = fpt(Bs, b, *p)
                d.ellipse([x - 20, y - 20, x + 20, y + 20], fill=(150, 110, 60, int(220 * a)),
                          outline=(250, 240, 220, int(255 * a)), width=3)
                _cross(d, x, y, (250, 240, 220, int(255 * a)), 9, 4)
        xv, yv = fpt(Bs, b, *spoil[0])
        put(lay, labs["verd"], xv, yv + 50, ramp(t, 3.0, 0.35))
        a = ramp(t, 5.3, 0.25)
        if a > 0:
            x, y = fpt(Bs, b, *wreck)
            for r0 in (0.0, 0.5):
                ph = ((t - 5.3 + r0) % 1.0)
                R = 22 + 60 * ph
                d.ellipse([x - R, y - R * 0.55, x + R, y + R * 0.55], outline=RED + (int(200 * (1 - ph) * a),), width=4)
            _cross(d, x, y, RED + (int(255 * a),), 24, 9)
            put(lay, labs["sink"], x, y + 66, a)
        return lay
    return frame


# ---------------------------------------------------------------- M6_03: Rezanov comes from St Petersburg
def m6_03(dur):
    Bw = B("world6")
    labs = dict(rus=CAPS("RUSSLAND", 90, INK, 0.35), spb=L("Sankt Petersburg", 50), sit=L("Sitka", 50),
                ra=CAPS("RUSSISCH-AMERIKA", 44, RUS, 0.12), eu=CAPS("EUROPA", 54, INK, 0.25))
    ak = state("Alaska")
    arc = [SPB, (60.0, 72.0), (100.0, 77.5), (150.0, 76.0), (-170.0, 68.5), (-150.0, 61.0), SITKA]

    def frame(t):
        (xa, ya), (xb, yb) = Bw.fwd.transform(*SPB), Bw.fwd.transform(*SITKA)
        im, b = view_m(Bw, (xa + xb) / 2 + 2e5, (ya + yb) / 2, lerp(0.84, 0.78, ease(t / dur)))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        shade_geom(lay, Bw, b, ak, RUS, 0.32 * ramp(t, 0.2, 0.5), RUS, 3)
        put(lay, labs["rus"], *fpt(Bw, b, 95.0, 61.0), ramp(t, 0.0, 0.5))
        put(lay, labs["eu"], *fpt(Bw, b, 35.0, 52.0), ramp(t, 0.0, 0.5))
        put(lay, labs["ra"], *fpt(Bw, b, -152.0, 66.5), ramp(t, 0.4, 0.5))
        x, y = fpt(Bw, b, *SPB)
        pin(d, x, y, t, 1.9, 14)
        put(lay, labs["spb"], x + 26, y + 44, ramp(t, 2.0, 0.35), "lm")
        pl = chaikin([fpt(Bw, b, *p) for p in arc], 4)
        route(d, pl, ease((t - 2.3) / 2.2), RED, 7, False, "arrow")
        xs, ys = fpt(Bw, b, *SITKA)
        if t > 4.45:
            pin(d, xs, ys, t, 4.5, 14)
        put(lay, labs["sit"], xs, ys + 50, ramp(t, 4.5, 0.3))
        return lay
    return frame


# ---------------------------------------------------------------- M6_04: to Spanish California, no trade
COAST = [SITKA, (-136.6, 55.2), (-134.4, 51.6), (-129.6, 48.0), (-126.2, 44.0), (-124.9, 40.6), (-123.5, 38.3), SF]


def m6_04(dur):
    Bc = B("westcoast")
    ca = state("California")
    labs = dict(sit=L("Sitka", 50), sf=L("San Francisco", 50), y=L("1806", 66, RED, 0.06),
                sp=CAPS("SPANISCHES", 50, (120, 84, 10), 0.18), sp2=CAPS("KALIFORNIEN", 50, (120, 84, 10), 0.18),
                lm=IT("Lebensmittel kaufen", 46), ra=CAPS("RUSSISCH-AMERIKA", 40, RUS, 0.12))
    ak = state("Alaska")

    def frame(t):
        if t < 4.6:
            im, b = cam_lerp(Bc, (-133.5, 51.5), (-124.0, 41.0), t / 4.6, 0.74, 0.50)
        else:
            im, b = cam_lerp(Bc, (-124.0, 41.0), (-122.8, 38.6), (t - 4.6) / (dur - 4.6), 0.50, 0.40)
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        shade_geom(lay, Bc, b, ak, RUS, 0.3, RUS, 3)
        put(lay, labs["ra"], *fpt(Bc, b, -138.0, 59.6), 1)
        shade_geom(lay, Bc, b, ca, SPAIN, 0.38 * ramp(t, 3.0, 0.5), SPAIN, 4)
        put(lay, labs["sp"], *fpt(Bc, b, -119.6, 39.0), ramp(t, 3.1, 0.4))
        put(lay, labs["sp2"], *fpt(Bc, b, -119.3, 38.15), ramp(t, 3.3, 0.4))
        xs, ys = fpt(Bc, b, *SITKA)
        dot(d, xs, ys, RED, 12)
        put(lay, labs["sit"], xs + 24, ys - 36, 1, "lm")
        pl = line_px(Bc, b, COAST)
        hd, _ = route(d, pl, ease((t - 0.9) / 3.2), RED, 6, True, None)
        ship(lay, *(hd or (None, None)), 1.0, 1.15)
        put(lay, labs["y"], *fpt(Bc, b, -132.2, 49.0), ramp(t, 1.3, 0.4))
        x, y = fpt(Bc, b, *SF)
        if t > 3.9:
            pin(d, x, y, t, 3.95, 14)
        put(lay, labs["sf"], x - 30, y + 46, ramp(t, 4.0, 0.35), "rm")
        put(lay, labs["lm"], x - 34, y - 70, ramp(t, 5.1, 0.4) * (1 - ramp(t, 7.4, 0.3) * 0.5), "rm")
        stamp(lay, "HANDEL VERBOTEN", *fpt(Bc, b, -118.6, 35.6), t, 7.6, 60)
        return lay
    return frame


# ---------------------------------------------------------------- M6_05: grain, back to Sitka
def m6_05(dur):
    Bc = B("westcoast")
    ca = state("California")
    labs = dict(sit=L("Sitka", 50), sf=L("San Francisco", 50), g=L("GETREIDE", 56, (130, 92, 12), 0.1),
                z=IT("zurück nach Sitka", 46))

    def frame(t):
        im, b = cam_lerp(Bc, (-123.2, 40.0), (-128.5, 47.3), (t - 2.4) / (dur - 2.4), 0.46, 0.78)
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        shade_geom(lay, Bc, b, ca, SPAIN, 0.38, SPAIN, 4)
        x, y = fpt(Bc, b, *SF)
        dot(d, x, y, RED, 12)
        put(lay, labs["sf"], x + 26, y + 40, 1, "lm")
        xs, ys = fpt(Bc, b, *SITKA)
        dot(d, xs, ys, RED, 12)
        put(lay, labs["sit"], xs + 24, ys - 36, 1, "lm")
        a = ramp(t, 2.3, 0.3)
        glow(lay, x - 40, y - 20, a * 0.7, (240, 200, 90), 60)
        put(lay, labs["g"], x - 40, y - 70, a, "rm")
        pl = line_px(Bc, b, COAST[::-1])
        hd, _ = route(d, pl, ease((t - 2.7) / (dur - 2.8)), GOLD, 6, True, None)
        ship(lay, *(hd or (x, y)), ramp(t, 0.0, 0.3), 1.15, (110, 74, 10))
        put(lay, labs["z"], *fpt(Bc, b, -131.0, 46.0), ramp(t, 3.0, 0.4))
        return lay
    return frame


# ---------------------------------------------------------------- M6_06: Tsar and Pope; the winter road; death
DEATH = list(reversed(SEA_R)) + [(139.5, 60.0), (135.5, 60.9), YAK, (121.0, 60.5), (112.0, 57.0), IRK, (98.0, 55.0), KRAS]
PLANNED = [KRAS, (80.0, 55.5), (65.0, 57.0), (50.0, 58.5), SPB]
SIB = [(58, 70), (75, 74), (100, 77), (130, 73), (160, 69), (165, 60), (150, 52), (125, 49), (100, 49), (80, 50), (60, 54)]


def m6_06(dur):
    Bw = B("world6")
    labs = dict(z=L("ZAR", 62, RED, 0.12), spb=IT("Sankt Petersburg", 40), p=L("PAPST", 62, RED, 0.12),
                rom=IT("Rom", 40), sit=L("Sitka", 50), er=IT("Erlaubnis zur Heirat?", 52),
                sib=CAPS("SIBIRIEN", 78, INK, 0.3), w=IT("Winter 1806/07", 46, (40, 70, 110)),
                kr=L("† Krasnojarsk, 1807", 52, INK))

    def frame(t):
        if t < 6.3:
            im, b = cam(Bw, (85.0, 68.0), lerp(1.0, 0.96, t / 6.3))
        else:
            im, b = cam_lerp(Bw, (85.0, 68.0), (110.0, 60.0), (t - 6.3) / 4.4, 0.96, 0.62)
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        fog(lay, [fpt(Bw, b, *p) for p in SIB], 0.55 * ramp(t, 8.2, 0.8), 50, FROST)
        xs, ys = fpt(Bw, b, *SITKA)
        dot(d, xs, ys, RED, 12)
        put(lay, labs["sit"], xs, ys + 48, 1)
        x1, y1 = fpt(Bw, b, *SPB)
        pin(d, x1, y1, t, 0.55, 15)
        put(lay, labs["z"], x1 + 30, y1 - 40, ramp(t, 0.6, 0.3), "lm")
        put(lay, labs["spb"], x1 + 30, y1 + 14, ramp(t, 0.7, 0.3), "lm")
        x2, y2 = fpt(Bw, b, *ROME)
        pin(d, x2, y2, t, 1.6, 15)
        put(lay, labs["p"], x2 + 30, y2 - 40, ramp(t, 1.65, 0.3), "lm")
        put(lay, labs["rom"], x2 + 30, y2 + 14, ramp(t, 1.75, 0.3), "lm")
        put(lay, labs["er"], W * 0.5, 96, ramp(t, 2.3, 0.4) * (1 - ramp(t, 5.6, 0.5)))
        pa = ramp(t, 4.3, 0.5)
        if pa > 0:
            pp = line_px(Bw, b, PLANNED)
            dashed(d, pp, GREY + (int(200 * pa),), 4, 10, 12)
        pl = line_px(Bw, b, DEATH)
        k = ease((t - 4.3) / 6.0) if t < 10.3 else 1
        route(d, pl, 0.999 * k, RED, 6, True, "dot")
        put(lay, labs["sib"], *fpt(Bw, b, 108.0, 66.0), ramp(t, 7.0, 0.5))
        put(lay, labs["w"], *fpt(Bw, b, 122.0, 55.0), ramp(t, 8.3, 0.4))
        a = ramp(t, 10.4, 0.25)
        if a > 0:
            xk, yk = fpt(Bw, b, *KRAS)
            d.ellipse([xk - 26, yk - 26, xk + 26, yk + 26], fill=PAPER + (int(230 * a),))
            d.line([(xk, yk - 22), (xk, yk + 22)], fill=INK + (int(255 * a),), width=7)
            d.line([(xk - 14, yk - 8), (xk + 14, yk - 8)], fill=INK + (int(255 * a),), width=7)
            put(lay, labs["kr"], xk, yk + 70, a)
        return lay
    return frame


# ---------------------------------------------------------------- M6_07 / M6_08: grain in America, Fort Ross
GRAIN = [(-124.0, 39.4), (-122.8, 39.6), (-122.1, 39.0), (-122.3, 38.2), (-123.0, 38.0), (-123.6, 38.4)]


def wheat_field(lay, pts_px, a, col=(150, 104, 20), step=30):
    """wheat-ear symbols filling a pixel polygon"""
    if a <= 0:
        return
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon(pts_px, fill=255)
    sym = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(sym)
    xs, ys = [p[0] for p in pts_px], [p[1] for p in pts_px]
    for j, y in enumerate(range(int(min(ys)), int(max(ys)) + 1, step)):
        for x in range(int(min(xs)) + (j % 2) * step // 2, int(max(xs)) + 1, step):
            d.line([(x, y + 9), (x, y - 7)], fill=col + (255,), width=2)
            for k in (-6, -1, 4):
                d.ellipse([x - 5, y + k - 3, x - 1, y + k + 2], fill=col + (255,))
                d.ellipse([x + 1, y + k - 3, x + 5, y + k + 2], fill=col + (255,))
    sym.putalpha(Image.fromarray((np.asarray(sym.getchannel("A"), np.float32) * np.asarray(m, np.float32) / 255 * a).astype(np.uint8)))
    lay.alpha_composite(sym)


def m6_07(dur):
    Bc = B("westcoast")
    ca = state("California")
    labs = dict(sf=L("San Francisco", 48), idee=IT("Resanows Idee:", 50),
                g=L("EIGENES GETREIDE", 58, (120, 84, 10), 0.08), g2=IT("in Amerika", 50, (120, 84, 10)),
                sit=L("Sitka", 48))

    def frame(t):
        im, b = cam_lerp(Bc, (-126.5, 44.5), (-122.6, 38.7), t / dur, 0.55, 0.27)
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        shade_geom(lay, Bc, b, ca, SPAIN, 0.25, SPAIN, 3)
        x, y = fpt(Bc, b, *SF)
        dot(d, x, y, RED, 11)
        put(lay, labs["sf"], x + 24, y + 34, 1, "lm")
        xs, ys = fpt(Bc, b, *SITKA)
        dot(d, xs, ys, RED, 11)
        put(lay, labs["sit"], xs + 22, ys - 34, 1, "lm")
        a = ramp(t, 2.6, 0.6)
        shade(lay, Bc, b, GRAIN, WHEAT, 0.55 * a, 8)
        wheat_field(lay, chaikin([fpt(Bc, b, *p) for p in GRAIN + GRAIN[:1]], 3), a)
        put(lay, labs["idee"], W * 0.22, H * 0.30, ramp(t, 0.9, 0.4))
        put(lay, labs["g"], W * 0.22, H * 0.30 + 72, ramp(t, 2.7, 0.4))
        put(lay, labs["g2"], W * 0.22, H * 0.30 + 136, ramp(t, 3.5, 0.4))
        return lay
    return frame


def m6_08(dur):
    Bk = B("calif")
    labs = dict(sf=L("San Francisco", 48), y=L("1812", 84, RED, 0.06), fe=IT("russische Festung", 46),
                fr=CAPS("FORT ROSS", 62, RUS, 0.16), n=IT("nördlich von San Francisco", 44),
                pz=CAPS("PAZIFIK", 60, SEA_TXT, 0.4))
    arc = [SF, (-122.75, 37.95), (-123.05, 38.2), FROSS]

    def frame(t):
        im, b = cam_lerp(Bk, (-122.45, 38.25), (-122.85, 38.35), t / dur, 0.98, 0.80)
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        put(lay, labs["pz"], *fpt(Bk, b, -123.35, 37.75), 1)
        x, y = fpt(Bk, b, *SF)
        dot(d, x, y, RED, 12)
        put(lay, labs["sf"], x + 26, y + 4, 1, "lm")
        put(lay, labs["y"], W * 0.78, H * 0.16, ramp(t, 0.45, 0.35))
        pl = chaikin([fpt(Bk, b, *p) for p in arc], 4)
        route(d, pl, ease((t - 2.9) / 1.4), RUS, 7, False, "arrow")
        put(lay, labs["n"], *fpt(Bk, b, -123.35, 38.05), ramp(t, 3.0, 0.4))
        xf, yf = fpt(Bk, b, *FROSS)
        if t > 4.35:
            pin(d, xf, yf, t, 4.4, 15, RUS)
        put(lay, labs["fe"], xf + 30, yf + 30, ramp(t, 4.5, 0.3), "lm")
        put(lay, labs["fr"], xf + 30, yf - 34, ramp(t, 5.0, 0.3), "lm")
        return lay
    return frame


# ---------------------------------------------------------------- M6_09: 1841 sold; M6_10: Baden
def m6_09(dur):
    Bk = B("calif")
    labs = dict(fr=CAPS("FORT ROSS", 58, RUS, 0.16), y=L("1841", 84, RED, 0.06))

    def frame(t):
        im, b = cam(Bk, (-123.0, 38.45), lerp(0.62, 0.55, t / dur))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        xf, yf = fpt(Bk, b, *FROSS)
        pin(d, xf, yf, t + 1, 0, 16, RUS)
        put(lay, labs["fr"], xf + 34, yf - 36, 1, "lm")
        put(lay, labs["y"], W * 0.78, H * 0.16, ramp(t, 0.0, 0.3))
        stamp(lay, "VERKAUFT", xf + 230, yf + 110, t, 0.65, 66)
        return lay
    return frame


BADEN = [(7.55, 47.57), (8.6, 47.6), (9.0, 47.68), (9.6, 47.62), (9.25, 47.92), (8.9, 48.02), (8.62, 48.25),
         (8.42, 48.62), (8.62, 48.95), (8.92, 49.25), (9.3, 49.52), (9.62, 49.75), (9.32, 49.82), (8.9, 49.62),
         (8.58, 49.56), (8.44, 49.36), (8.2, 48.98), (7.95, 48.62), (7.72, 48.3), (7.58, 47.95)]


def m6_10(dur):
    Bg = base("germany")
    labs = dict(b=CAPS("BADEN", 66, RED, 0.25), k=L("Kandern", 44), fr=CAPS("FRANKREICH", 46, GREY, 0.18),
                ch=CAPS("SCHWEIZ", 46, GREY, 0.18), de=CAPS("DEUTSCHE STAATEN", 50, GREY, 0.18))
    cs = M.countries("10m")

    def frame(t):
        im, b = cam_lerp(Bg, (9.6, 50.2), (8.9, 49.0), t / dur, 1.0, 0.8)
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        for code in ("DEU", "FRA", "CHE", "AUT", "LUX", "BEL", "NLD", "CZE", "DNK", "POL"):
            g = to_frame(Bg.geom_px(cs[code]), b)
            for pg in M.polys(g):
                d.line(list(pg.exterior.coords), fill=GREY + (150,), width=3, joint="curve")
        put(lay, labs["fr"], *fpt(Bg, b, 5.6, 48.4), 1)
        put(lay, labs["ch"], *fpt(Bg, b, 8.9, 47.35), 1)
        put(lay, labs["de"], *fpt(Bg, b, 10.8, 51.3), 1 - ramp(t, 1.0, 0.5) * 0.5)
        a = ramp(t, 0.6, 0.6)
        shade(lay, Bg, b, BADEN, RED, 0.30 * a, 5)
        if a > 0:
            d.line(chaikin([fpt(Bg, b, *p) for p in BADEN + BADEN[:1]], 3), fill=RED + (int(230 * a),), width=4,
                   joint="curve")
        put(lay, labs["b"], *fpt(Bg, b, 9.6, 48.55), ramp(t, 1.3, 0.35))
        x, y = fpt(Bg, b, 7.66, 47.71)
        pin(d, x, y, t, 1.5, 13)
        put(lay, labs["k"], x + 28, y + 6, ramp(t, 1.6, 0.3), "lm")
        return lay
    return frame


# ---------------------------------------------------------------- M6_11: Sutter's land; Russians sell out and leave
def m6_11(dur):
    Bk = B("calif")
    labs = dict(sf=L("San Francisco", 46), fr=L("Fort Ross", 48), sfo=L("Sutters Fort", 48),
                nh=CAPS("NEU-HELVETIEN", 54, (40, 90, 40), 0.14), nh2=IT("Sutters Land", 44, (40, 90, 40)),
                k=L("Kanonen", 48, RED), v=L("Vieh", 48, RED), w=L("Werkzeug", 48, RED),
                ab=IT("Die Russen ziehen ab", 46, RUS))

    def frame(t):
        im, b = cam(Bk, (-122.15, 38.55), lerp(1.0, 0.94, t / dur))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        shade(lay, Bk, b, NEU_HELV, (70, 130, 60), 0.42 * ramp(t, 0.9, 0.6), 6)
        xn, yn = fpt(Bk, b, -121.2, 39.12)
        put(lay, labs["nh"], xn, yn, ramp(t, 1.1, 0.4), "lm")
        put(lay, labs["nh2"], xn + 10, yn + 60, ramp(t, 1.4, 0.4), "lm")
        x, y = fpt(Bk, b, *SF)
        dot(d, x, y, INK, 10)
        put(lay, labs["sf"], x + 22, y + 4, 1, "lm")
        xs, ys = fpt(Bk, b, *SFORT)
        pin(d, xs, ys, t + 1, 0, 14, (40, 90, 40))
        put(lay, labs["sfo"], xs + 26, ys + 36, 1, "lm")
        leave = ramp(t, 6.1, 0.5)
        col = tuple(int(lerp(c, g, leave)) for c, g in zip(RUS, GREY))
        xf, yf = fpt(Bk, b, *FROSS)
        dot(d, xf, yf, col, 14)
        put(lay, labs["fr"], xf - 24, yf - 34, 1, "rm")
        arc = chaikin([(xf, yf), ((xf + xs) / 2, min(yf, ys) - 120), (xs, ys)], 4)
        route(d, arc, ease((t - 3.0) / 0.9), RED, 6, True, "arrow")
        mx, my = (xf + xs) / 2, min(yf, ys) - 150
        for i, (k, t0) in enumerate((("k", 3.8), ("v", 4.6), ("w", 5.1))):
            put(lay, labs[k], mx - 90, my - 190 + i * 56, ramp(t, t0, 0.3))
        if leave > 0:
            p = chaikin([(xf, yf), (xf - 120, yf - 60), (xf - 260, yf - 210)], 3)
            route(d, p, ease((t - 6.2) / 0.9), RUS, 6, True, "arrow")
            put(lay, labs["ab"], xf - 140, yf - 270, leave, "mm")
        return lay
    return frame


# ---------------------------------------------------------------- M6_12: seven years later, 1848: the sawmill
def m6_12(dur):
    Bk = B("calif")
    labs = dict(sfo=L("Sutters Fort", 46), nh=CAPS("NEU-HELVETIEN", 50, (40, 90, 40), 0.14),
                mill=L("Sutters Sägemühle", 50), j=IT("+ 7 Jahre", 50, RED))

    def frame(t):
        if t < 2.4:
            im, b = cam(Bk, (-121.9, 38.6), 0.96)
        else:
            im, b = cam_lerp(Bk, (-121.9, 38.6), (-121.1, 38.72), (t - 2.4) / (dur - 2.6), 0.96, 0.48)
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        shade(lay, Bk, b, NEU_HELV, (70, 130, 60), 0.42, 6)
        xn, yn = fpt(Bk, b, -121.2, 39.12)
        put(lay, labs["nh"], xn, yn, 1 - ramp(t, 2.6, 0.6), "lm")
        xs, ys = fpt(Bk, b, *SFORT)
        dot(d, xs, ys, (40, 90, 40), 13)
        put(lay, labs["sfo"], xs + 26, ys + 36, 1, "lm")
        yr = 1841 + int(round(7 * ease((t - 0.25) / 1.5)))
        big = L(str(yr), 110, RED if yr == 1848 else INK, 0.06)
        put(lay, big, W / 2, 130, ramp(t, 0.0, 0.25))
        put(lay, labs["j"], W / 2 + 230, 140, ramp(t, 0.9, 0.3), "lm")
        xm, ym = fpt(Bk, b, *COLOMA)
        glow(lay, xm, ym, ramp(t, 5.8, 0.5), (255, 210, 80), 80)
        if t > 5.8:
            pin(d, xm, ym, t, 5.85, 15, GOLD)
        put(lay, labs["mill"], xm + 34, ym - 40, ramp(t, 5.9, 0.3), "lm")
        return lay
    return frame


# ---------------------------------------------------------------- M6_13: the gold rush streams in
STREAMS = [([(-74.0, 40.7), (-87.6, 41.9), (-94.6, 39.1), (-104.8, 41.1), (-112.0, 41.6), (-119.0, 39.8), (-120.9, 38.9)], 0.3),
           ([(-90.2, 38.6), (-106.0, 35.7), (-114.5, 34.6), (-118.6, 36.4), (-120.8, 38.5)], 0.8),
           ([(-99.1, 19.4), (-105.3, 23.5), (-110.9, 29.1), (-115.5, 32.6), (-119.2, 35.6), (-120.7, 38.3)], 1.3),
           ([(-115.5, 21.5), (-119.5, 27.5), (-121.8, 32.5), (-122.6, 37.6)], 1.8),
           ([(-139.0, 30.0), (-130.0, 35.0), (-122.8, 37.9)], 2.2)]


def m6_13(dur):
    Ba = B("america")
    ca = state("California")
    labs = dict(gr=CAPS("GOLDRAUSCH", 64, (130, 92, 12), 0.22), k=CAPS("KALIFORNIEN", 46, (110, 76, 8), 0.16),
                m=IT("Menschen", 46))

    def frame(t):
        im, b = cam(Ba, (-106.0, 34.0), lerp(0.72, 0.64, t / dur))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        shade_geom(lay, Ba, b, ca, GOLD, 0.55 * ramp(t, 0.1, 0.5), (150, 104, 14), 4)
        xc, yc = fpt(Ba, b, -120.9, 38.8)
        glow(lay, xc, yc, ramp(t, 0.3, 0.6) * (0.75 + 0.25 * math.sin(t * 5)), (255, 210, 80), 110)
        put(lay, labs["k"], *fpt(Ba, b, -117.8, 35.6), ramp(t, 0.3, 0.4))
        put(lay, labs["gr"], W * 0.70, H * 0.60, ramp(t, 1.0, 0.4))
        for pts, t0 in STREAMS:
            pl = line_px(Ba, b, pts, 6, 3)
            route(d, pl, ease((t - t0) / 1.6), RED, 7, False, "arrow")
        n = int(300000 * ease((t - 2.7) / 1.8) / 1000) * 1000
        a = ramp(t, 2.7, 0.3)
        if a > 0:
            put(lay, L(f"{n:,}".replace(",", "."), 84, RED, 0.04), W * 0.70, H * 0.74, a)
            put(lay, labs["m"], W * 0.70, H * 0.74 + 74, a)
        return lay
    return frame


# ---------------------------------------------------------------- M6_14: the Russians were gone, then gold
def m6_14(dur):
    Bk = B("calif")
    labs = dict(fr=L("Fort Ross", 50), fry=L("1841: Russen weg", 48, GREY), g=L("1848: GOLD", 56, (140, 96, 10), 0.06),
                j=IT("nur 7 Jahre", 50, RED))

    def frame(t):
        im, b = cam(Bk, (-122.05, 38.62), lerp(1.0, 0.93, t / dur))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        shade(lay, Bk, b, NEU_HELV, (70, 130, 60), 0.3, 6)
        xf, yf = fpt(Bk, b, *FROSS)
        dot(d, xf, yf, GREY, 15)
        _cross(d, xf, yf, PAPER + (255,), 8, 4)
        put(lay, labs["fr"], xf + 28, yf - 38, 1, "lm")
        put(lay, labs["fry"], xf + 28, yf + 30, ramp(t, 0.2, 0.4), "lm")
        xm, ym = fpt(Bk, b, *COLOMA)
        glow(lay, xm, ym, ramp(t, 2.6, 0.5) * (0.8 + 0.2 * math.sin(t * 6)), (255, 210, 80), 90)
        if t > 2.6:
            pin(d, xm, ym, t, 2.65, 16, GOLD)
        put(lay, labs["g"], xm + 36, ym + 4, ramp(t, 2.8, 0.35), "lm")
        a = ramp(t, 3.3, 0.5)
        if a > 0:
            pl = chaikin([(xf, yf), ((xf + xm) / 2, min(yf, ym) - 140), (xm, ym)], 4)
            dashed(d, partial(pl, ease((t - 3.3) / 0.7)), RED + (255,), 4, 14, 12)
            put(lay, labs["j"], (xf + xm) / 2, min(yf, ym) - 190, a)
        return lay
    return frame


# ---------------------------------------------------------------- M6_15: and now it repeats -- in Alaska
def m6_15(dur):
    P = base("pacific")
    ak = state("Alaska")
    labs = dict(a=CAPS("ALASKA", 96, RUS, 0.3), k=CAPS("KALIFORNIEN", 44, (110, 76, 8), 0.16), q=L("?", 140, GOLD, 0))
    ca = state("California")

    def frame(t):
        im, b = cam_lerp(P, (-121.0, 39.0), (-148.0, 58.5), (t - 0.3) / 3.0, 0.32, 0.62)
        lay = im.convert("RGBA")
        shade_geom(lay, P, b, ca, GOLD, 0.45, (150, 104, 14), 3)
        put(lay, labs["k"], *fpt(P, b, -118.5, 36.5), 1)
        a = ramp(t, 2.4, 0.6)
        shade_geom(lay, P, b, ak, RUS, 0.35 * a, RUS, 4)
        put(lay, labs["a"], *fpt(P, b, -152.0, 64.0), ramp(t, 2.8, 0.4))
        x, y = fpt(P, b, -147.0, 61.3)
        glow(lay, x, y, ramp(t, 3.3, 0.6) * (0.8 + 0.2 * math.sin(t * 4)), (255, 210, 80), 120)
        put(lay, labs["q"], x, y - 10, ramp(t, 3.5, 0.4))
        return lay
    return frame


MAPS6 = {"M6_01": (m6_01, 10.3), "M6_02": (m6_02, 7.4), "M6_03": (m6_03, 5.5), "M6_04": (m6_04, 11.2),
         "M6_05": (m6_05, 4.7), "M6_06": (m6_06, 11.6), "M6_07": (m6_07, 6.1), "M6_08": (m6_08, 6.0),
         "M6_09": (m6_09, 3.0), "M6_10": (m6_10, 2.5), "M6_11": (m6_11, 8.0), "M6_12": (m6_12, 7.2),
         "M6_13": (m6_13, 6.0), "M6_14": (m6_14, 5.3), "M6_15": (m6_15, 7.2)}

if __name__ == "__main__":
    ids = [a for a in sys.argv[1:] if a.startswith("M")]
    still = [float(x) for x in sys.argv[sys.argv.index("--still") + 1].split(",")] if "--still" in sys.argv else None
    for mid in ids:
        fn, dur = MAPS6[mid]
        f = fn(dur)
        if still is not None:
            for s in still:
                p = os.path.join(M.BUILD, f"{mid}_still_{s}.png")
                f(s).convert("RGB").save(p)
                print("wrote", p)
        else:
            write(f, dur, os.path.join(M.ROOT, "maps", f"{mid}.mp4"))
