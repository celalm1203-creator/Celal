#!/usr/bin/env python3
"""Teil 7 maps: decline of the company, priests and churches, few Russians, the neighbours grow.

  python3 tools/maps7.py M7_01 ...            -> maps/<id>.mp4
  python3 tools/maps7.py M7_01 --still 4,8    -> build/<id>_still_<t>.png
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map_alaska as M
from map_alaska import (Image, ImageDraw, W, H, INK, RED, RUS, PAPER, SEA_TXT, F_CAPS, F_BOLD, F_ITAL, label, put, pin,
                        to_frame, fpt, write, lerp, ease, ramp, view_m, partial, dashed, fog, arrowhead, chaikin, state,
                        base, _cross)
from maps6 import (B, cam, cam_lerp, line_px, route, shade, shade_geom, dot, glow, stamp, L, CAPS, IT, GREY, SPB,
                   SITKA, GOLD)
from shapely.ops import unary_union

USA_C = (44, 74, 140)
MEX_C = (70, 120, 60)
BRIT = (128, 78, 138)
NATIVE = (70, 86, 44)

# ---------------------------------------------------------------- icons
def church(lay, x, y, a=1.0, s=1.0):
    if a <= 0:
        return
    im = Image.new("RGBA", (int(60 * s), int(80 * s)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    al = int(255 * a)
    cx = 30 * s
    d.rectangle([cx - 13 * s, 42 * s, cx + 13 * s, 70 * s], fill=INK + (al,))
    d.ellipse([cx - 9 * s, 26 * s, cx + 9 * s, 46 * s], fill=INK + (al,))
    d.polygon([(cx - 4 * s, 29 * s), (cx + 4 * s, 29 * s), (cx, 20 * s)], fill=INK + (al,))
    d.line([(cx, 4 * s), (cx, 22 * s)], fill=INK + (al,), width=max(2, int(3 * s)))
    d.line([(cx - 6 * s, 10 * s), (cx + 6 * s, 10 * s)], fill=INK + (al,), width=max(2, int(3 * s)))
    d.line([(cx - 4 * s, 16 * s), (cx + 4 * s, 14 * s)], fill=INK + (al,), width=max(1, int(2 * s)))
    halo = im.getchannel("A").filter(M.ImageFilter.MaxFilter(7)).filter(M.ImageFilter.GaussianBlur(3))
    bg = Image.new("RGBA", im.size, PAPER + (0,))
    bg.putalpha(halo.point(lambda v: int(v * 0.85)))
    bg.alpha_composite(im)
    lay.alpha_composite(bg, (int(x - cx), int(y - 70 * s)))


def fort(lay, x, y, a=1.0, s=1.0, col=RUS):
    if a <= 0:
        return
    d = ImageDraw.Draw(lay)
    al = int(255 * a)
    r = 15 * s
    d.rectangle([x - r - 4, y - r - 4, x + r + 4, y + r + 4], fill=PAPER + (int(200 * a),))
    d.rectangle([x - r, y - r, x + r, y + r], fill=col + (al,), outline=INK + (al,), width=3)
    for dx in (-r, r):
        for dy in (-r, r):
            d.rectangle([x + dx - 5, y + dy - 5, x + dx + 5, y + dy + 5], fill=INK + (al,))
    d.line([(x, y - r), (x, y - r - 26 * s)], fill=INK + (al,), width=3)
    d.polygon([(x, y - r - 26 * s), (x + 18 * s, y - r - 20 * s), (x, y - r - 14 * s)], fill=RED + (al,))


def coin(lay, x, y, a=1.0, r=18):
    if a <= 0:
        return
    d = ImageDraw.Draw(lay)
    d.ellipse([x - r - 3, y - r - 3, x + r + 3, y + r + 3], fill=PAPER + (int(200 * a),))
    d.ellipse([x - r, y - r, x + r, y + r], fill=(206, 160, 50, int(255 * a)), outline=(120, 84, 10, int(255 * a)), width=3)
    d.ellipse([x - r * 0.55, y - r * 0.55, x + r * 0.55, y + r * 0.55], outline=(150, 108, 22, int(255 * a)), width=2)


# ---------------------------------------------------------------- M7_01: the company goes downhill, sea otters wiped out
OTTER = [(156.5, 51.0), (161.5, 55.0), (166.5, 55.0), (173.0, 52.9), (179.0, 51.6), (-176.0, 51.8), (-169.0, 52.9),
         (-164.0, 54.5), (-159.0, 55.6), (-154.0, 57.2), (-151.0, 59.3), (-146.5, 60.3), (-141.0, 59.8),
         (-137.0, 58.2), (-135.5, 56.5), (-133.0, 54.5), (-130.5, 52.5), (-127.5, 50.0), (-124.5, 47.0),
         (-124.2, 43.0), (-124.0, 40.0), (-122.8, 37.5)]


def m7_01(dur):
    P = base("pacific")
    labs = dict(y=L("1820 – 1840", 64, INK, 0.06), rak=CAPS("RUSSISCH-AMERIKANISCHE KOMPANIE", 40, RUS, 0.12),
                down=L("geht bergab", 54, RED), so=CAPS("SEEOTTER", 46, (110, 70, 30), 0.25),
                aus=L("fast ausgerottet", 60, RED), ak=CAPS("ALASKA", 64), ka=CAPS("KAMTSCHATKA", 44))
    ak = state("Alaska")
    import random
    rnd = random.Random(7)
    keep = sorted(rnd.sample(range(1, 60), 6))

    def frame(t):
        im, b = cam(P, (-160.0, 55.0), lerp(0.80, 0.74, t / dur))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        shade_geom(lay, P, b, ak, RUS, 0.28, RUS, 3)
        put(lay, labs["ak"], *fpt(P, b, -152.0, 64.0), 1)
        put(lay, labs["ka"], *fpt(P, b, 158.0, 61.5), 1)
        put(lay, labs["y"], W * 0.31, H * 0.50, ramp(t, 0.1, 0.4))
        put(lay, labs["rak"], W * 0.31, H * 0.50 + 74, ramp(t, 1.6, 0.4))
        a = ramp(t, 4.9, 0.3)
        if a > 0:
            x0, y0 = W * 0.31 - 160, H * 0.50 + 120
            d.line([(x0, y0), (x0 + 60, y0 + 60)], fill=RED + (int(255 * a),), width=9)
            arrowhead(d, (x0, y0), (x0 + 70, y0 + 70), RED + (int(255 * a),), 34)
            put(lay, labs["down"], x0 + 90, y0 + 74, a, "lm")
        # sea otter range along the coasts: a broad band, that crumbles to a few dots
        pl = line_px(P, b, OTTER, 6, 3)
        fade = ramp(t, 6.6, 1.6)
        band = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(band).line(pl, fill=(120, 80, 40, int(150 * (1 - fade) * ramp(t, 0.3, 0.6))), width=34,
                                   joint="curve")
        lay.alpha_composite(band.filter(M.ImageFilter.GaussianBlur(6)))
        if t > 0.5:
            n = 60
            for i in range(1, n):
                p = partial(pl, i / n)[-1]
                alive = i in keep or fade < 0.3 + 0.7 * ((i * 37) % n) / n
                if alive:
                    d.ellipse([p[0] - 7, p[1] - 7, p[0] + 7, p[1] + 7], fill=(90, 56, 24, int(230 * ramp(t, 0.5, 0.5))))
        put(lay, labs["so"], W * 0.62, H * 0.74, ramp(t, 0.6, 0.4) * (1 - fade * 0.4))
        put(lay, labs["aus"], W * 0.62, H * 0.74 + 70, ramp(t, 7.9, 0.35))
        return lay
    return frame


# ---------------------------------------------------------------- M7_02: the state pays every year
def m7_02(dur):
    Bw = B("world6")
    labs = dict(spb=L("Sankt Petersburg", 48), st=L("Geld vom Staat", 58, (120, 84, 10), 0.04),
                j=IT("jedes Jahr", 50), ra=CAPS("RUSSISCH-AMERIKA", 44, RUS, 0.12))
    ak = state("Alaska")
    arc = [SPB, (60.0, 72.0), (100.0, 77.5), (150.0, 76.0), (-170.0, 68.5), (-150.0, 61.0), SITKA]

    def frame(t):
        (xa, ya), (xb, yb) = Bw.fwd.transform(*SPB), Bw.fwd.transform(*SITKA)
        im, b = view_m(Bw, (xa + xb) / 2 + 2e5, (ya + yb) / 2, lerp(0.80, 0.76, ease(t / dur)))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        shade_geom(lay, Bw, b, ak, RUS, 0.32, RUS, 3)
        put(lay, labs["ra"], *fpt(Bw, b, -152.0, 66.5), 1)
        x, y = fpt(Bw, b, *SPB)
        dot(d, x, y, RED, 13)
        put(lay, labs["spb"], x + 26, y + 44, 1, "lm")
        pl = chaikin([fpt(Bw, b, *p) for p in arc], 4)
        dashed(d, pl, (150, 108, 22, int(200 * ramp(t, 0.1, 0.3))), 4, 12, 12)
        for k in range(3):
            ph = ((t - 0.2) / 1.5 - k / 3)
            if ph >= 0:
                f = ph % 1.0
                p = partial(pl, max(0.01, f))[-1]
                coin(lay, *p, min(1, 4 * f) * min(1, 4 * (1 - f)), 20)
        put(lay, labs["st"], W / 2, 120, ramp(t, 0.2, 0.35))
        put(lay, labs["j"], W / 2, 186, ramp(t, 1.3, 0.35))
        return lay
    return frame


# ---------------------------------------------------------------- M7_03: ten years with the Aleuts on Unalaska
UNALASKA = (-166.54, 53.88)


def m7_03(dur):
    A = base("alaska")
    labs = dict(u=L("Unalaska", 52), al=CAPS("ALEUTEN", 60, SEA_TXT, 0.3), y=IT("1824 – 1834", 48),
                sp=IT("lernt ihre Sprache", 46), ak=CAPS("ALASKA", 64))

    def frame(t):
        im, b = cam(A, (-160.0, 57.0), lerp(0.62, 0.52, ease(t / dur)))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        put(lay, labs["ak"], *fpt(A, b, -153.0, 63.0), 1)
        put(lay, labs["al"], *fpt(A, b, -171.0, 52.6), ramp(t, 0.3, 0.4))
        x, y = fpt(A, b, *UNALASKA)
        pin(d, x, y, t, 0.05, 15)
        church(lay, x + 4, y - 22, ramp(t, 0.4, 0.3), 1.0)
        put(lay, labs["u"], x + 40, y + 6, ramp(t, 0.2, 0.3), "lm")
        n = int(round(10 * ease((t - 0.3) / 0.9)))
        if t > 0.25:
            put(lay, L(f"{n} JAHRE", 74, RED, 0.06), W / 2, 110, ramp(t, 0.25, 0.25))
        put(lay, labs["y"], W / 2, 180, ramp(t, 0.9, 0.3))
        put(lay, labs["sp"], x + 40, y + 62, ramp(t, 2.0, 0.35), "lm")
        return lay
    return frame


# ---------------------------------------------------------------- M7_04: orthodox churches, still today
CHURCHES = [(-166.54, 53.88), (-152.41, 57.79), (-135.34, 57.05), (-170.28, 57.12), (-151.26, 60.55), (-161.32, 61.78),
            (-158.5, 59.0), (-149.36, 61.46), (-174.2, 52.2), (-162.03, 55.08), (-134.42, 58.30), (-151.67, 60.05),
            (-148.0, 60.07), (-161.76, 60.71), (-165.78, 54.13), (-152.77, 58.0)]


def m7_04(dur):
    A = base("alaska")
    labs = dict(t=CAPS("ORTHODOXE KIRCHEN", 58, INK, 0.16), h=IT("bis heute", 50, RED), ak=CAPS("ALASKA", 64))

    def frame(t):
        im, b = cam(A, (-155.0, 58.8), lerp(0.80, 0.74, t / dur))
        lay = im.convert("RGBA")
        put(lay, labs["ak"], *fpt(A, b, -151.0, 64.6), 1)
        for i, p in enumerate(CHURCHES):
            t0 = 0.2 + i * 0.17
            a = ramp(t, t0, 0.2)
            if a > 0:
                x, y = fpt(A, b, *p)
                k = 1 + 0.5 * (1 - ease((t - t0) / 0.25))
                church(lay, x, y, a, 0.9 * k)
        put(lay, labs["t"], W / 2, 96, ramp(t, 2.5, 0.4))
        put(lay, labs["h"], W / 2, 166, ramp(t, 2.8, 0.4))
        return lay
    return frame


# ---------------------------------------------------------------- M7_05: a few hundred Russians, coast forts, interior peoples
INTERIOR = [(-141.0, 69.6), (-141.0, 60.8), (-145.0, 62.0), (-150.0, 62.4), (-154.0, 61.3), (-157.5, 60.3),
            (-160.0, 61.6), (-162.0, 63.2), (-161.0, 65.4), (-164.0, 66.6), (-161.0, 68.4), (-156.5, 70.4), (-150.0, 70.0)]
FORTS = [(-135.34, 57.05), (-152.41, 57.79), (-166.54, 53.88), (-151.26, 60.55), (-162.04, 63.48), (-158.5, 58.95)]
PEOPLES = [("ATHABASKEN", (-149.0, 64.6)), ("YUP'IK", (-161.0, 61.0)), ("INUPIAT", (-158.0, 67.6))]


def m7_05(dur):
    A = base("alaska")
    labs = dict(r=L("NUR EIN PAAR HUNDERT RUSSEN", 60, RUS, 0.06), ng=IT("nie gesehen", 58, INK),
                k=IT("Festungen an der Küste", 48, RUS), ak=CAPS("ALASKA", 64),
                pp={n: CAPS(n, 52, NATIVE, 0.2) for n, _ in PEOPLES})
    ak = state("Alaska")

    def frame(t):
        im, b = cam(A, (-151.5, 61.8), lerp(0.98, 0.92, t / dur))
        lay = im.convert("RGBA")
        shade_geom(lay, A, b, ak, RUS, 0.12, RUS, 3)
        put(lay, labs["r"], W * 0.66, H * 0.92, ramp(t, 1.2, 0.4))
        fa = ramp(t, 3.1, 0.8) * (1 - 0.65 * ramp(t, 9.0, 1.2))
        fog(lay, chaikin([fpt(A, b, *p) for p in INTERIOR + INTERIOR[:1]], 3), 0.75 * fa, 60, (214, 208, 196))
        put(lay, labs["ng"], *fpt(A, b, -151.0, 66.0), ramp(t, 3.4, 0.4) * (1 - ramp(t, 9.0, 0.5)))
        for i, p in enumerate(FORTS):
            t0 = 6.2 + i * 0.25
            a = ramp(t, t0, 0.2)
            x, y = fpt(A, b, *p)
            fort(lay, x, y, a, 0.9)
        put(lay, labs["k"], *fpt(A, b, -144.0, 57.2), ramp(t, 7.4, 0.4))
        for i, (n, p) in enumerate(PEOPLES):
            put(lay, labs["pp"][n], *fpt(A, b, *p), ramp(t, 9.2 + i * 0.35, 0.4))
        return lay
    return frame


# ---------------------------------------------------------------- M7_06 / M7_07: Hudson's Bay Company, the USA grows
US1830 = ["Maine", "New Hampshire", "Vermont", "Massachusetts", "Rhode Island", "Connecticut", "New York", "New Jersey",
          "Pennsylvania", "Delaware", "Maryland", "Virginia", "West Virginia", "North Carolina", "South Carolina",
          "Georgia", "Florida", "Alabama", "Mississippi", "Tennessee", "Kentucky", "Ohio", "Indiana", "Illinois",
          "Michigan", "Wisconsin", "Minnesota", "Iowa", "Missouri", "Arkansas", "Louisiana", "Oklahoma", "Kansas",
          "Nebraska", "South Dakota", "North Dakota", "Montana", "Wyoming", "District of Columbia"]
TEXAS = ["Texas"]
OREGON = ["Washington", "Oregon", "Idaho"]
CESSION = ["California", "Nevada", "Utah", "Arizona", "New Mexico", "Colorado"]
_U = {}


def states(names):
    k = tuple(names)
    if k not in _U:
        import json
        fs = M.load("ne_50m_admin_1_states_provinces")
        g = [M.shape(f["geometry"]) for f in fs if f["properties"]["name"] in names
             and f["properties"].get("admin") == "United States of America"]
        _U[k] = unary_union([x.buffer(0.02) for x in g]).buffer(-0.01)
    return _U[k]


def us_layers(lay, Bn, b, t_tex, t_ore, t_ces, t, mex_a=1.0):
    cs = M.countries("50m")
    shade_geom(lay, Bn, b, cs["MEX"], MEX_C, 0.42 * mex_a, MEX_C, 3)
    for names, t0 in ((TEXAS, t_tex), (CESSION, t_ces)):
        a = ramp(t, t0, 0.5)
        if a < 1:
            shade_geom(lay, Bn, b, states(names), MEX_C, 0.42 * mex_a * (1 - a), MEX_C, 3)
    shade_geom(lay, Bn, b, states(US1830), USA_C, 0.45, USA_C, 3)
    for names, t0 in ((TEXAS, t_tex), (OREGON, t_ore), (CESSION, t_ces)):
        a = ramp(t, t0, 0.5)
        if a > 0:
            flash = 1 + 0.6 * (1 - ease((t - t0) / 0.8))
            shade_geom(lay, Bn, b, states(names), USA_C, min(0.8, 0.45 * a * flash), USA_C, 4)


def m7_06(dur):
    Bn = B("northam")
    cs = M.countries("50m")
    labs = dict(ak=CAPS("RUSSISCH-AMERIKA", 44, RUS, 0.12), hbc=CAPS("HUDSON'S BAY COMPANY", 54, BRIT, 0.12),
                hb2=IT("britisch – heute Kanada", 46, BRIT), us=CAPS("USA", 96, USA_C, 0.3),
                mx=CAPS("MEXIKO", 60, MEX_C, 0.25), n=IT("Die Nachbarn werden stärker", 54),
                tx=L("1845 Texas", 44, USA_C), ore=L("1846 Oregon", 44, USA_C), y=L("1848", 90, RED, 0.06),
                ca=CAPS("KALIFORNIEN", 50, USA_C, 0.16))
    ak = state("Alaska")
    T_TEX, T_ORE, T_CES = 8.2, 8.9, 10.9

    def frame(t):
        if t < 6.9:
            im, b = cam_lerp(Bn, (-135.0, 60.0), (-118.0, 56.0), t / 6.9, 0.62, 0.78)
        else:
            im, b = cam_lerp(Bn, (-118.0, 56.0), (-104.0, 39.0), (t - 6.9) / 2.2, 0.78, 0.86)
        lay = im.convert("RGBA")
        shade_geom(lay, Bn, b, ak, RUS, 0.40, RUS, 3)
        put(lay, labs["ak"], *fpt(Bn, b, -152.0, 64.5), 1)
        put(lay, labs["n"], W / 2, 90, ramp(t, 0.6, 0.4) * (1 - ramp(t, 2.6, 0.4)))
        a = ramp(t, 2.8, 0.6)
        shade_geom(lay, Bn, b, cs["CAN"], BRIT, 0.36 * a, BRIT, 3)
        put(lay, labs["hbc"], *fpt(Bn, b, -105.0, 59.5), ramp(t, 3.0, 0.4))
        x, y = fpt(Bn, b, -105.0, 59.5)
        put(lay, labs["hb2"], x, y + 62, ramp(t, 5.8, 0.4))
        if t > 7.0:
            us_layers(lay, Bn, b, T_TEX, T_ORE, T_CES, t, ramp(t, 7.0, 0.5))
            put(lay, labs["us"], *fpt(Bn, b, -92.0, 39.5), ramp(t, 7.2, 0.4))
            put(lay, labs["mx"], *fpt(Bn, b, -103.5, 24.5), ramp(t, 7.4, 0.4))
            put(lay, labs["tx"], *fpt(Bn, b, -99.0, 31.2), ramp(t, T_TEX, 0.3) * (1 - ramp(t, 10.6, 0.4)))
            put(lay, labs["ore"], *fpt(Bn, b, -120.5, 44.8), ramp(t, T_ORE, 0.3) * (1 - ramp(t, 10.6, 0.4)))
            put(lay, labs["y"], W * 0.5, 96, ramp(t, T_CES - 0.1, 0.3))
            put(lay, labs["ca"], *fpt(Bn, b, -117.0, 35.8), ramp(t, 12.5, 0.4))
        return lay
    return frame


def m7_07(dur):
    Bn = B("northam")
    cs = M.countries("50m")
    labs = dict(at=CAPS("ATLANTIK", 56, SEA_TXT, 0.3), pa=CAPS("PAZIFIK", 56, SEA_TXT, 0.3),
                oz=L("von Ozean zu Ozean", 60, USA_C, 0.04), us=CAPS("USA", 96, USA_C, 0.3),
                ak=CAPS("ALASKA", 80, RUS, 0.25), q=L("?", 150, RED, 0), hbc=CAPS("BRITISCH", 44, BRIT, 0.2))
    ak = state("Alaska")
    T_PAN = 5.5

    def frame(t):
        if t < T_PAN:
            im, b = cam(Bn, (-100.0, 40.0), lerp(0.86, 0.84, t / T_PAN))
        else:
            im, b = cam_lerp(Bn, (-100.0, 40.0), (-138.0, 58.0), (t - T_PAN) / 2.0, 0.84, 0.82)
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        shade_geom(lay, Bn, b, cs["CAN"], BRIT, 0.36, BRIT, 3)
        put(lay, labs["hbc"], *fpt(Bn, b, -108.0, 57.5), 1)
        us_layers(lay, Bn, b, -9, -9, -9, t)
        put(lay, labs["us"], *fpt(Bn, b, -98.0, 39.0), 1)
        put(lay, labs["at"], *fpt(Bn, b, -71.0, 31.0), ramp(t, 2.8, 0.4))
        put(lay, labs["pa"], *fpt(Bn, b, -131.0, 36.0), ramp(t, 3.4, 0.4))
        xa, ya = fpt(Bn, b, -77.0, 38.0)
        xp, yp = fpt(Bn, b, -121.5, 38.5)
        k = ease((t - 3.2) / 1.2)
        fo = 1 - ramp(t, T_PAN, 0.5)
        if k > 0 and fo > 0:
            mx, my = (xa + xp) / 2, min(ya, yp) - 70
            pl = chaikin([(mx, my), ((mx + xa) / 2, my + 10), (xa, ya)], 3)
            pr = chaikin([(mx, my), ((mx + xp) / 2, my + 10), (xp, yp)], 3)
            for p in (pl, pr):
                q = partial(p, k)
                d.line(q, fill=USA_C + (int(255 * fo),), width=8, joint="curve")
                if k >= 1:
                    arrowhead(d, q[-4], q[-1], USA_C + (int(255 * fo),), 34)
            put(lay, labs["oz"], mx, my - 70, ramp(t, 3.6, 0.4) * (1 - ramp(t, T_PAN, 0.4)))
        a = ramp(t, T_PAN + 0.4, 0.6)
        shade_geom(lay, Bn, b, ak, RUS, 0.30 + 0.25 * a, RUS, 4)
        x, y = fpt(Bn, b, -151.0, 64.0)
        put(lay, labs["ak"], x, y, ramp(t, T_PAN + 0.6, 0.4))
        glow(lay, x + 10, y + 120, ramp(t, T_PAN + 1.0, 0.5) * (0.8 + 0.2 * math.sin(t * 4)), (255, 200, 120), 110)
        put(lay, labs["q"], x + 10, y + 120, ramp(t, T_PAN + 1.0, 0.4))
        return lay
    return frame


MAPS7 = {"M7_01": (m7_01, 9.3), "M7_02": (m7_02, 3.45), "M7_03": (m7_03, 3.25), "M7_04": (m7_04, 4.45),
         "M7_05": (m7_05, 12.05), "M7_06": (m7_06, 14.95), "M7_07": (m7_07, 10.35)}

if __name__ == "__main__":
    ids = [a for a in sys.argv[1:] if a.startswith("M")]
    still = [float(x) for x in sys.argv[sys.argv.index("--still") + 1].split(",")] if "--still" in sys.argv else None
    for mid in ids:
        fn, dur = MAPS7[mid]
        f = fn(dur)
        if still is not None:
            for s in still:
                p = os.path.join(M.BUILD, f"{mid}_still_{s}.png")
                f(s).convert("RGB").save(p)
                print("wrote", p)
        else:
            write(f, dur, os.path.join(M.ROOT, "maps", f"{mid}.mp4"))
