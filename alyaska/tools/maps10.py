#!/usr/bin/env python3
"""Teil 10 maps: mockery, the Senate, the name, payment, the gold legend, the transfer in Sitka, the date line,
the Russians leave, what remains.

  python3 tools/maps10.py M10_01 ...            -> maps/<id>.mp4
  python3 tools/maps10.py M10_01 --still 4,8    -> build/<id>_still_<t>.png
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map_alaska as M
from map_alaska import (Image, ImageDraw, W, H, INK, RED, RUS, PAPER, put, pin, fpt, write, lerp, ease, ramp,
                        partial, dashed, chaikin, state, base)
from maps6 import B, cam, cam_lerp, line_px, shade_geom, dot, glow, stamp, ship, L, CAPS, IT, SPB, SITKA, KODIAK
from maps7 import USA_C, church, coin
from maps8 import arrow, xmark, stream, rail, count_label
from maps9 import us_parts, WASH, NY, GOLDT

ICE = (120, 170, 205)
ICE_D = (40, 80, 110)
GREEN = (60, 120, 60)
UNALASKA, KENAI, STPAUL = (-166.54, 53.88), (-151.26, 60.55), (-170.28, 57.12)
LONDON, MOSCOW = (-0.12, 51.5), (37.62, 55.75)
AK_LAB = (-153.0, 65.0)


def veil(lay, a, col=PAPER):
    if a > 0:
        lay.alpha_composite(Image.new("RGBA", (W, H), col + (int(255 * a),)))


# ---------------------------------------------------------------- small icons
def tree(d, x, y, a=1.0, s=1.0):
    if a <= 0:
        return
    c, h = GREEN + (int(255 * a),), PAPER + (int(200 * a),)
    for k, (w, yy) in enumerate(((16, 0), (12, -12), (8, -22))):
        pts = [(x - w * s, y + yy * s), (x + w * s, y + yy * s), (x, y + (yy - 16) * s)]
        d.polygon(pts, fill=c, outline=h)
    d.line([(x, y), (x, y + 8 * s)], fill=(90, 60, 30, int(255 * a)), width=max(2, int(4 * s)))


def fish(d, x, y, a=1.0, s=1.0, col=(70, 110, 140)):
    if a <= 0:
        return
    c, h = col + (int(255 * a),), PAPER + (int(220 * a),)
    d.ellipse([x - 20 * s, y - 9 * s, x + 14 * s, y + 9 * s], fill=c, outline=h, width=2)
    d.polygon([(x + 10 * s, y), (x + 26 * s, y - 11 * s), (x + 26 * s, y + 11 * s)], fill=c, outline=h)
    d.ellipse([x - 13 * s, y - 3 * s, x - 8 * s, y + 2 * s], fill=h)


def anchor(d, x, y, a=1.0, s=1.0, col=INK):
    if a <= 0:
        return
    c, h = col + (int(255 * a),), PAPER + (int(220 * a),)
    for cc, w in ((h, 9), (c, 4)):
        d.ellipse([x - 7 * s, y - 30 * s, x + 7 * s, y - 16 * s], outline=cc, width=w)
        d.line([(x, y - 16 * s), (x, y + 14 * s)], fill=cc, width=w)
        d.line([(x - 12 * s, y - 8 * s), (x + 12 * s, y - 8 * s)], fill=cc, width=w)
        d.arc([x - 18 * s, y - 6 * s, x + 18 * s, y + 18 * s], 20, 160, fill=cc, width=w)


def calendar(lay, x, y, a, wd, day, mon, sub, col=RED, s=1.0):
    """a tear-off calendar sheet: weekday, big day number, month"""
    if a <= 0:
        return
    w, h = 300 * s, 330 * s
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    d.rounded_rectangle([x - w / 2 + 8, y - h / 2 + 10, x + w / 2 + 8, y + h / 2 + 10], 16, fill=(60, 50, 40, int(70 * a)))
    d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], 16, fill=(250, 244, 230, int(250 * a)),
                        outline=INK + (int(255 * a),), width=4)
    d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y - h / 2 + 78 * s], 16, fill=col + (int(255 * a),))
    for k in (-1, 1):
        d.ellipse([x + k * 70 * s - 9, y - h / 2 - 12, x + k * 70 * s + 9, y - h / 2 + 6], fill=INK + (int(255 * a),))
    lay.alpha_composite(g)
    put(lay, CAPS(wd, int(40 * s), PAPER, 0.16), x, y - h / 2 + 40 * s, a)
    put(lay, L(day, int(140 * s), INK, 0.02), x, y + 10 * s, a)
    put(lay, CAPS(mon, int(36 * s), INK, 0.16), x, y + 110 * s, a)
    if sub:
        put(lay, IT(sub, int(42 * s), INK), x, y + h / 2 + 46 * s, a)


def ak_ice(lay, P, b, k):
    """Alaska from Russian red to icy blue"""
    ak = state("Alaska")
    shade_geom(lay, P, b, ak, RUS, 0.40 * (1 - k), RUS, 4)
    if k > 0:
        shade_geom(lay, P, b, ak, (205, 228, 242), 0.75 * k, ICE, 5)


# ---------------------------------------------------------------- M10_01: 7 million for a block of ice?
def m10_01(dur):
    P = base("pacific")
    labs = dict(ak=CAPS("ALASKA", 76, RUS, 0.25), q=IT("für einen Eisklotz?", 66, ICE_D), qm=L("?", 200, RED, 0.0))

    def frame(t):
        im, b = cam(P, (-150.0, 61.0), lerp(0.62, 0.58, t / dur))
        lay = im.convert("RGBA")
        ak_ice(lay, P, b, ramp(t, 1.7, 0.7))
        x, y = fpt(P, b, *AK_LAB)
        put(lay, labs["ak"], x, y, 1)
        if t > 0.15:
            put(lay, count_label(t, 0.15, 0.9, 7000000, "{} $", 96, GOLDT), W / 2, 120, ramp(t, 0.15, 0.25))
        put(lay, labs["q"], W / 2, H * 0.86, ramp(t, 2.0, 0.35))
        a = ramp(t, 2.4, 0.25)
        if a > 0:
            k = 1 + 0.4 * (1 - ease((t - 2.4) / 0.3))
            q = labs["qm"].resize((int(labs["qm"].width * k), int(labs["qm"].height * k)))
            put(lay, q, x + 360, y - 10, a)
        return lay
    return frame


# ---------------------------------------------------------------- M10_02: the nicknames
def m10_02(dur):
    P = base("pacific")
    labs = dict(ak=CAPS("ALASKA", 76, ICE_D, 0.25), h=CAPS("SPOTTNAMEN", 66, INK, 0.2),
                e1=IT("„Seward's Folly“", 44, INK), e2=IT("„Seward's Icebox“", 44, INK), e3=IT("„Polar Bear Garden“", 44, INK))

    def frame(t):
        im, b = cam(P, (-150.0, 61.0), lerp(0.58, 0.54, t / dur))
        lay = im.convert("RGBA")
        ak_ice(lay, P, b, 1.0)
        x, y = fpt(P, b, *AK_LAB)
        put(lay, labs["ak"], x, y, 1)
        put(lay, labs["h"], W * 0.22, 96, ramp(t, 1.7, 0.35))
        for (tx, tt, sx, sy, ang, e) in (("SEWARDS TORHEIT", 3.2, W * 0.73, H * 0.15, 5, "e1"),
                                         ("SEWARDS EISSCHRANK", 4.8, W * 0.72, H * 0.54, -6, "e2"),
                                         ("EISBÄRENGARTEN", 6.3, W * 0.30, H * 0.80, -4, "e3")):
            stamp(lay, tx, sx, sy, t, tt, 62, RED, ang)
            put(lay, labs[e], sx, sy + 78, ramp(t, tt + 0.3, 0.3))
        return lay
    return frame


# ---------------------------------------------------------------- M10_04: forests, fish, harbours
def m10_04(dur):
    P = base("pacific")
    labs = dict(ak=CAPS("ALASKA", 70, RUS, 0.25), w=CAPS("WÄLDER", 54, GREEN, 0.2), f=CAPS("FISCHE", 54, (50, 90, 120), 0.2),
                h=CAPS("HÄFEN", 54, INK, 0.2))
    TREES = [(-136.0, 58.4), (-134.0, 57.0), (-132.5, 55.8), (-146.0, 61.3), (-149.5, 61.8), (-151.5, 63.4),
             (-143.0, 63.5), (-156.0, 62.0)]
    FISH = [(-143.0, 57.8), (-149.0, 57.2), (-160.0, 55.0), (-166.0, 57.6), (-139.0, 56.6), (-155.5, 54.8)]
    PORTS = [SITKA, KODIAK, UNALASKA]

    def frame(t):
        im, b = cam(P, (-150.0, 60.5), lerp(0.56, 0.52, t / dur))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        shade_geom(lay, P, b, state("Alaska"), RUS, 0.30, RUS, 4)
        put(lay, labs["ak"], *fpt(P, b, -154.0, 66.3), 1)
        for i, p in enumerate(TREES):
            tree(d, *fpt(P, b, *p), ramp(t, 0.75 + i * 0.05, 0.25), 2.0)
        for i, p in enumerate(FISH):
            x, y = fpt(P, b, *p)
            fish(d, x + 6 * math.sin(t * 3 + i), y, ramp(t, 1.65 + i * 0.06, 0.25), 1.9)
        for i, p in enumerate(PORTS):
            anchor(d, *fpt(P, b, *p), ramp(t, 2.25 + i * 0.08, 0.25), 1.9)
        put(lay, labs["w"], W * 0.22, H * 0.86, ramp(t, 0.8, 0.3))
        put(lay, labs["f"], W * 0.50, H * 0.86, ramp(t, 1.7, 0.3))
        put(lay, labs["h"], W * 0.78, H * 0.86, ramp(t, 2.3, 0.3))
        return lay
    return frame


# ---------------------------------------------------------------- M10_05: the name from the Aleut language
ALEUT = [(172.9, 52.9), (174.2, 52.4), (177.6, 51.9), (-178.8, 51.8), (-176.6, 51.9), (-174.0, 52.2), (-171.5, 52.5),
         (-169.5, 52.8), (-168.0, 53.3), (-166.6, 53.8), (-164.8, 54.4), (-162.6, 54.6)]


def m10_05(dur):
    P = base("pacific")
    labs = dict(n=CAPS("EIN NAME", 62, INK, 0.2), al=CAPS("ALEUTEN", 56, RUS, 0.25), sp=IT("Sprache der Aleuten", 46, INK),
                w=IT("„alaxsxaq“", 60, RED), big=CAPS("ALASKA", 120, RUS, 0.3), gl=IT("ungefähr: „das große Land“", 66, INK))

    def frame(t):
        if t < 5.8:
            im, b = cam(P, (-170.0, 57.0), lerp(0.60, 0.56, t / 5.8))
        else:
            im, b = cam_lerp(P, (-170.0, 57.0), (-152.0, 61.0), (t - 5.8) / 1.0, 0.56, 0.66)
        lay = im.convert("RGBA")
        shade_geom(lay, P, b, state("Alaska"), RUS, 0.30 + 0.12 * ramp(t, 6.1, 0.5), RUS, 4)
        put(lay, labs["n"], W / 2, 96, ramp(t, 1.1, 0.35) * (1 - ramp(t, 5.9, 0.3)))
        a = ramp(t, 3.6, 0.4) * (1 - ramp(t, 5.9, 0.4))
        for i, p in enumerate(ALEUT):
            x, y = fpt(P, b, *p)
            ai = a * ramp(t, 3.6 + i * 0.07, 0.3)
            glow(lay, x, y, ai * (0.6 + 0.2 * math.sin(t * 4 + i)), (255, 214, 90), 30)
            dot(ImageDraw.Draw(lay), x, y, RUS, 9, ai)
        x0, y0 = fpt(P, b, -175.0, 51.0)
        put(lay, labs["al"], x0, y0 + 70, a)
        put(lay, labs["sp"], x0, y0 + 130, a)
        put(lay, labs["w"], x0, y0 - 80, ramp(t, 4.9, 0.35) * (1 - ramp(t, 5.9, 0.4)))
        a2 = ramp(t, 6.1, 0.4)
        if a2 > 0:
            x, y = fpt(P, b, -152.0, 64.5)
            k = 1 + 0.35 * (1 - ease((t - 6.1) / 0.5))
            im2 = labs["big"].resize((int(labs["big"].width * k), int(labs["big"].height * k)))
            put(lay, im2, x, y, a2)
            put(lay, labs["gl"], W / 2, H * 0.88, ramp(t, 8.9, 0.4))
        return lay
    return frame


# ---------------------------------------------------------------- M10_06: Senate vote 37 : 2
def m10_06(dur):
    A = B("america")
    labs = dict(s=CAPS("DER SENAT STIMMT ZU", 62, INK, 0.16), dt=IT("9. April 1867", 48, INK),
                ja=CAPS("DAFÜR", 46, USA_C, 0.2), ne=CAPS("DAGEGEN", 46, RED, 0.2))
    seats = []
    for row, (r, n) in enumerate(((250, 17), (330, 22))):
        for i in range(n):
            ang = math.pi * (1 - i / (n - 1))
            seats.append((r, ang))
    seats.sort(key=lambda s: -s[1])

    def frame(t):
        im, b = cam(A, (-92.0, 38.5), 0.74)
        lay = im.convert("RGBA")
        shade_geom(lay, A, b, us_parts()[2], USA_C, 0.35, USA_C, 3)
        veil(lay, 0.55)
        d = ImageDraw.Draw(lay)
        put(lay, labs["s"], W / 2, 96, ramp(t, 0.1, 0.35))
        put(lay, labs["dt"], W / 2, 168, ramp(t, 0.4, 0.35))
        cx, cy = W / 2, H * 0.80
        n_yes = int(37 * ease((t - 1.8) / 1.6))
        n_no = 2 if t > 3.9 else 0
        for i, (r, ang) in enumerate(seats):
            x, y = cx + r * math.cos(ang), cy - r * math.sin(ang)
            if i < n_yes:
                col = USA_C
            elif i >= 39 - n_no:
                col = RED
            else:
                col = (200, 190, 170)
            d.ellipse([x - 15, y - 15, x + 15, y + 15], fill=col + (255,), outline=PAPER + (255,), width=3)
        if t > 1.8:
            put(lay, count_label(t, 1.8, 1.6, 37, "{}", 150, USA_C), W * 0.20, H * 0.62, ramp(t, 1.8, 0.25))
            put(lay, labs["ja"], W * 0.20, H * 0.76, ramp(t, 1.8, 0.25))
        if t > 3.9:
            put(lay, L("2", 150, RED, 0.02), W * 0.80, H * 0.62, ramp(t, 3.9, 0.25))
            put(lay, labs["ne"], W * 0.80, H * 0.76, ramp(t, 3.9, 0.25))
        return lay
    return frame


# ---------------------------------------------------------------- M10_07: payment takes more than a year
def m10_07(dur):
    A = B("america")
    labs = dict(h=CAPS("DIE BEZAHLUNG", 62, INK, 0.2), m=L("März 1867", 50, INK), ms=IT("Vertrag", 44, INK),
                j=L("Juli 1868", 50, INK), js=IT("Geld bewilligt", 44, INK), y=L("über 1 Jahr", 70, RED, 0.03),
                rh=CAPS("REPRÄSENTANTENHAUS", 46, USA_C, 0.14), z=IT("zögert …", 50, INK), w=L("Washington", 46, INK))
    x0, x1, yb = W * 0.16, W * 0.84, H * 0.62

    def prog(t):
        # fast start, a long stall while the House hesitates, then the end
        if t < 0.4:
            return 0.0
        if t < 3.4:
            return 0.45 * ease((t - 0.4) / 3.0)
        if t < 6.0:
            return 0.45 + 0.07 * (t - 3.4) / 2.6
        return min(1.0, 0.52 + 0.48 * ease((t - 6.0) / 1.6))

    def frame(t):
        im, b = cam(A, (-80.0, 39.0), lerp(0.42, 0.40, t / dur))
        lay = im.convert("RGBA")
        shade_geom(lay, A, b, us_parts()[2], USA_C, 0.30, USA_C, 3)
        xw, yw = fpt(A, b, *WASH)
        veil(lay, 0.45)
        d = ImageDraw.Draw(lay)
        put(lay, labs["h"], W / 2, 96, ramp(t, 0.1, 0.35))
        d.rounded_rectangle([x0, yb - 14, x1, yb + 14], 14, fill=(225, 214, 190, 255), outline=INK + (255,), width=3)
        p = prog(t)
        if p > 0:
            d.rounded_rectangle([x0, yb - 14, x0 + (x1 - x0) * p, yb + 14], 14, fill=GOLDT + (255,))
        for x, lab, sub, t0 in ((x0, "m", "ms", 0.2), (x1, "j", "js", 6.3)):
            a = ramp(t, t0, 0.3)
            d.ellipse([x - 22, yb - 22, x + 22, yb + 22], fill=(INK if x == x0 else GREEN) + (int(255 * a),),
                      outline=PAPER + (int(255 * a),), width=4)
            put(lay, labs[lab], x, yb - 78, a)
            put(lay, labs[sub], x, yb + 66, ramp(t, t0 + (0 if x == x0 else 2.3), 0.3))
        put(lay, labs["y"], W / 2, yb - 150, ramp(t, 1.9, 0.3))
        xs = x0 + (x1 - x0) * 0.48
        a = ramp(t, 3.6, 0.35) * (1 - ramp(t, 6.4, 0.3))
        put(lay, labs["rh"], xs, yb + 120, a)
        put(lay, labs["z"], xs, yb + 176, ramp(t, 4.6, 0.3) * (1 - ramp(t, 6.4, 0.3)))
        if 4.6 < t < 6.6:
            for i in range(3):
                put(lay, L("?", 60, RED, 0.0), xs - 60 + i * 60, yb - 60 - 10 * math.sin(t * 6 + i), ramp(t, 4.6 + i * 0.2, 0.2) * (1 - ramp(t, 6.3, 0.3)))
        stamp(lay, "BEWILLIGT", x1 - 60, yb + 190, t, 8.8, 60, GREEN, -6)
        return lay
    return frame


# ---------------------------------------------------------------- M10_08: the legend of the sunken gold ship
def m10_08(dur):
    At = B("atlantic")
    labs = dict(q=IT("Wohin ist das Geld gegangen?", 56, INK), leg=CAPS("EINE LEGENDE", 62, INK, 0.2),
                ny=L("New York", 46), spb=L("St. Petersburg", 46), g=IT("ein Schiff voller Gold", 48, GOLDT))
    path = [NY, (-60.0, 42.0), (-40.0, 47.5), (-20.0, 51.5), (-6.0, 50.2), (1.5, 51.3), (4.0, 54.5), (8.3, 57.6),
            (11.0, 57.5), (12.6, 55.6), (15.5, 55.4), (19.5, 57.6), (23.0, 59.4), SPB]
    SINK = 0.93

    def frame(t):
        im, b = cam(At, (-22.0, 50.0), lerp(1.0, 0.97, t / dur))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        put(lay, labs["q"], W / 2, H * 0.88, ramp(t, 0.2, 0.35) * (1 - ramp(t, 2.3, 0.3)))
        put(lay, labs["leg"], W / 2, H * 0.88, ramp(t, 2.4, 0.35) * (1 - ramp(t, 8.4, 0.3)))
        for p, lab, anc, dx, dy in ((NY, "ny", "lm", 10, -40), (SPB, "spb", "rm", -24, 6)):
            x, y = fpt(At, b, *p)
            dot(d, x, y, USA_C if lab == "ny" else RUS, 12)
            put(lay, labs[lab], x + dx, y + dy, 1, anc)
        pl = line_px(At, b, path, 4, 2)
        k = SINK * ease((t - 3.4) / 4.0)
        if k > 0:
            p = partial(pl, k)
            dashed(d, p, PAPER + (200,), 11, 16, 12)
            dashed(d, p, GOLDT + (255,), 6, 16, 12)
            x, y = p[-1]
            sink = ramp(t, 7.3, 0.9)
            if sink < 1:
                g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                ship(g, x, y + 30 * sink, 1 - sink, 1.7, INK)
                lay.alpha_composite(g)
                glow(lay, x, y - 10, (1 - sink) * 0.7, (255, 200, 70), 46)
                put(lay, labs["g"], x - 50, y - 70, ramp(t, 5.0, 0.3) * (1 - sink), "rm")
            if t > 7.3:
                for r in range(3):
                    f = ((t - 7.3) * 0.8 - r * 0.3)
                    if 0 < f < 1:
                        rr = 20 + 60 * f
                        d.ellipse([x - rr, y + 20 - rr * 0.4, x + rr, y + 20 + rr * 0.4], outline=(60, 90, 120, int(220 * (1 - f))), width=4)
            if t > 8.6:
                xmark(d, x, y + 10, ramp(t, 8.6, 0.25), 60, 14)
                stamp(lay, "STIMMT NICHT", W / 2, H * 0.80, t, 8.7, 70, RED, -5)
        return lay
    return frame


# ---------------------------------------------------------------- M10_09: transferred by banks; railway equipment
def m10_09(dur):
    At, E = B("atlantic"), B("europe")
    labs = dict(bk=CAPS("ÜBER BANKEN", 62, INK, 0.2), w=L("Washington", 46), lo=L("London", 46), spb=L("St. Petersburg", 46),
                ei=CAPS("EISENBAHNEN", 62, INK, 0.2), sub=IT("Ausrüstung für neue Bahnlinien", 48, INK),
                mo=L("Moskau", 46), ku=L("Kursk", 44), ki=L("Kiew", 44), rj=L("Rjasan", 44), r=CAPS("RUSSLAND", 64, RUS, 0.25))
    p1 = [WASH, (-60.0, 44.0), (-35.0, 50.5), (-10.0, 52.5), LONDON]
    p2 = [LONDON, (8.0, 55.0), (18.0, 58.0), SPB]
    KURSK, KIEV, RYAZAN, KOZLOV = (36.19, 51.73), (30.52, 50.45), (39.73, 54.63), (40.49, 52.9)
    rails = [[SPB, (33.0, 58.0), (35.9, 56.86), MOSCOW], [MOSCOW, (36.6, 54.2), KURSK, (33.5, 51.2), KIEV],
             [MOSCOW, (38.8, 55.1), RYAZAN, KOZLOV]]
    T2 = 2.4

    def phase1(t):
        im, b = cam(At, (-22.0, 50.0), 1.0)
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        put(lay, labs["bk"], W / 2, H * 0.88, ramp(t, 0.1, 0.35))
        for p, lab, col, anc, dx, dy in ((WASH, "w", USA_C, "lm", 10, -40), (LONDON, "lo", INK, "rm", -24, 10),
                                         (SPB, "spb", RUS, "rm", -24, 6)):
            x, y = fpt(At, b, *p)
            dot(d, x, y, col, 12)
            put(lay, labs[lab], x + dx, y + dy, 1, anc)
        a = line_px(At, b, p1, 4, 2)
        c = line_px(At, b, p2, 4, 2)
        for pl_, t0_, d_ in ((a, 0.3, 0.9), (c, 1.1, 0.8)):
            pp = partial(pl_, ease((t - t0_) / d_))
            dashed(d, pp, PAPER + (200,), 11, 16, 12)
            dashed(d, pp, GOLDT + (255,), 6, 16, 12)
        stream(d, a, t, 0.5, 8, GOLDT, 8, 0.8)
        stream(d, c, t, 1.3, 6, GOLDT, 8, 0.9)
        return lay

    def phase2(t):
        im, b = cam(E, (35.0, 55.3), lerp(0.62, 0.58, t / dur))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        put(lay, labs["r"], *fpt(E, b, 48.0, 57.0), 1)
        for i, r in enumerate(rails):
            rail(d, line_px(E, b, r, 6, 2), ease((t - T2 - 0.4 - i * 0.6) / 1.4), 1.0, INK)
        for p, lab, anc, dx, dy in ((SPB, "spb", "lm", 22, 0), (MOSCOW, "mo", "lm", 26, -24), (KURSK, "ku", "lm", 22, 0),
                                    (KIEV, "ki", "rm", -22, 0), (RYAZAN, "rj", "lm", 22, -8)):
            x, y = fpt(E, b, *p)
            dot(d, x, y, RUS if lab in ("spb", "mo") else INK, 11)
            put(lay, labs[lab], x + dx, y + dy, ramp(t, T2 + 0.3, 0.3), anc)
        put(lay, labs["ei"], W / 2, 96, ramp(t, T2 + 2.6, 0.35))
        put(lay, labs["sub"], W / 2, H * 0.90, ramp(t, T2 + 2.9, 0.35))
        return lay

    def frame(t):
        if t < T2:
            return phase1(t)
        k = ramp(t, T2, 0.4)
        f2 = phase2(t)
        if k >= 1:
            return f2
        return Image.blend(phase1(t).convert("RGBA"), f2, k)
    return frame


# ---------------------------------------------------------------- M10_10: 18 October 1867, back to Sitka
def m10_10(dur):
    P = base("pacific")
    labs = dict(d=L("18. Oktober 1867", 96, RED, 0.04), s=CAPS("SITKA", 64, INK, 0.25), ak=CAPS("ALASKA", 70, RUS, 0.25))

    def frame(t):
        im, b = cam_lerp(P, (-150.0, 60.0), (-136.5, 57.4), t / dur, 0.70, 0.22)
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        shade_geom(lay, P, b, state("Alaska"), RUS, 0.35, RUS, 4)
        put(lay, labs["ak"], *fpt(P, b, *AK_LAB), 1 - ramp(t, 1.0, 0.5))
        x, y = fpt(P, b, *SITKA)
        pin(d, x, y, t, 1.2, 18)
        put(lay, labs["s"], x - 34, y - 10, ramp(t, 1.5, 0.35), "rm")
        put(lay, labs["d"], W / 2, 110, ramp(t, 0.1, 0.35))
        return lay
    return frame


# ---------------------------------------------------------------- M10_11: Alaska now belongs to the USA
def m10_11(dur):
    P = base("pacific")
    cs = M.countries("50m")
    labs = dict(ak=CAPS("ALASKA", 80, RUS, 0.25), ak2=CAPS("ALASKA", 80, USA_C, 0.25), us=CAPS("USA", 70, USA_C, 0.3),
                r=CAPS("RUSSLAND", 56, RUS, 0.25), n=CAPS("GEHÖRT JETZT DEN USA", 58, USA_C, 0.16))
    ak = state("Alaska")

    def frame(t):
        im, b = cam(P, (-150.0, 57.0), lerp(0.90, 0.86, t / dur))
        lay = im.convert("RGBA")
        shade_geom(lay, P, b, cs["RUS"], RUS, 0.30, RUS, 3)
        put(lay, labs["r"], *fpt(P, b, 162.0, 64.5), 1)
        shade_geom(lay, P, b, us_parts()[2], USA_C, 0.40, USA_C, 3)
        put(lay, labs["us"], *fpt(P, b, -116.0, 41.5), 1)
        k = ramp(t, 0.3, 0.9)
        flash = 1 + 0.6 * (1 - ease((t - 0.3) / 1.2)) * (t > 0.3)
        shade_geom(lay, P, b, ak, RUS, 0.42 * (1 - k), RUS, 4)
        shade_geom(lay, P, b, ak, USA_C, min(0.8, 0.45 * k * flash), USA_C, 5)
        x, y = fpt(P, b, *AK_LAB)
        put(lay, labs["ak"], x, y, 1 - k)
        put(lay, labs["ak2"], x, y, k)
        put(lay, labs["n"], W / 2, H * 0.90, ramp(t, 1.6, 0.35))
        return lay
    return frame


# ---------------------------------------------------------------- M10_12: two calendars
def m10_12(dur):
    P = base("pacific")
    cs = M.countries("50m")
    labs = dict(h=CAPS("ZWEI KALENDER", 62, INK, 0.2), r=CAPS("RUSSLAND", 56, RUS, 0.25), us=CAPS("AMERIKA", 56, USA_C, 0.25),
                d=L("12 Tage Unterschied", 64, RED, 0.03))

    def frame(t):
        im, b = cam(P, (-150.0, 57.0), lerp(0.98, 0.95, t / dur))
        lay = im.convert("RGBA")
        shade_geom(lay, P, b, cs["RUS"], RUS, 0.30, RUS, 3)
        shade_geom(lay, P, b, us_parts()[2], USA_C, 0.40, USA_C, 3)
        shade_geom(lay, P, b, state("Alaska"), USA_C, 0.40, USA_C, 4)
        veil(lay, 0.25 * ramp(t, 2.8, 0.5))
        put(lay, labs["h"], W / 2, 96, ramp(t, 1.5, 0.35))
        xr, yr = W * 0.18, H * 0.50
        xu, yu = W * 0.82, H * 0.50
        put(lay, labs["r"], xr, yr - 250, ramp(t, 2.9, 0.3))
        calendar(lay, xr, yr, ramp(t, 3.1, 0.35), "FREITAG", "6", "OKTOBER", "julianisch – alt", RUS, 0.9)
        put(lay, labs["us"], xu, yu - 250, ramp(t, 6.3, 0.3))
        calendar(lay, xu, yu, ramp(t, 6.5, 0.35), "FREITAG", "18", "OKTOBER", "gregorianisch – heute", USA_C, 0.9)
        put(lay, labs["d"], W / 2, H * 0.90, ramp(t, 7.6, 0.35))
        return lay
    return frame


# ---------------------------------------------------------------- M10_13: the date line moves to the other side of Alaska
OLD_DL = [(-141.0, 72.0), (-141.0, 66.0), (-141.0, 60.3), (-137.5, 58.6), (-135.0, 55.0), (-135.5, 48.0), (-138.0, 40.0)]
NEW_DL = [(-169.0, 72.0), (-168.9, 66.0), (-170.0, 63.0), (-176.0, 58.5), (-182.5, 53.5), (-187.0, 48.0), (-180.0, 40.0)]


def m10_13(dur):
    P = base("pacific")
    labs = dict(h=CAPS("DATUMSGRENZE", 62, INK, 0.2), v=IT("vorher", 50, RUS), j=IT("jetzt", 54, RED), ak=CAPS("ALASKA", 70, USA_C, 0.25))

    def frame(t):
        im, b = cam(P, (-158.0, 59.0), lerp(0.74, 0.71, t / dur))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        shade_geom(lay, P, b, state("Alaska"), USA_C, 0.38, USA_C, 4)
        put(lay, labs["ak"], *fpt(P, b, *AK_LAB), 1)
        put(lay, labs["h"], W / 2, 96, ramp(t, 0.3, 0.35))
        a = ramp(t, 0.4, 0.4)
        k = ease((t - 2.0) / 1.4)
        ghost = line_px(P, b, OLD_DL, 6, 2)
        if k > 0:
            dashed(d, ghost, RUS + (int(110 * k),), 4, 12, 12)
        pts = [(lerp(o[0], n[0], k), lerp(o[1], n[1], k)) for o, n in zip(OLD_DL, NEW_DL)]
        pl = line_px(P, b, pts, 6, 2)
        if a > 0:
            dashed(d, partial(pl, ease((t - 0.4) / 0.8)), (RED if k > 0.5 else RUS) + (int(255 * a),), 7, 20, 12)
        xo, yo = fpt(P, b, -141.0, 69.0)
        put(lay, labs["v"], xo + 26, yo, a * (1 - ramp(t, 1.9, 0.2)) + 0.6 * ramp(t, 3.4, 0.3), "lm")
        xn, yn = fpt(P, b, *pts[1])
        put(lay, labs["j"], xn - 26, yn, ramp(t, 3.3, 0.3), "rm")
        if 2.0 < t < 3.6:
            for yy in (0.35, 0.55, 0.75):
                y = H * yy
                arrow(d, [(W * 0.62, y), (W * 0.40, y)], ease((t - 2.0) / 0.8), RED, 7, 24, 1 - ramp(t, 3.3, 0.3))
        return lay
    return frame


# ---------------------------------------------------------------- M10_14: to bed on Friday, wake up on Friday, 12 days later
def m10_14(dur):
    P = base("pacific")
    labs = dict(s=CAPS("SITKA", 56, INK, 0.25), sl=IT("schlafen gehen", 48, INK), wa=IT("aufwachen", 48, INK),
                p=L("+ 12 Tage", 110, RED, 0.03))

    def frame(t):
        im, b = cam(P, (-136.0, 57.3), lerp(0.22, 0.20, t / dur))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        shade_geom(lay, P, b, state("Alaska"), USA_C, 0.30, USA_C, 4)
        x, y = fpt(P, b, *SITKA)
        dot(d, x, y, RED, 14)
        put(lay, labs["s"], x + 26, y, 1 - ramp(t, 1.8, 0.4), "lm")
        veil(lay, 0.35 * ramp(t, 2.0, 0.5))
        xl, xr, yc = W * 0.27, W * 0.73, H * 0.50
        a1 = ramp(t, 2.3, 0.35)
        calendar(lay, xl, yc, a1, "FREITAG", "6", "OKTOBER", None, RUS)
        put(lay, labs["sl"], xl, yc + 220, a1)
        d = ImageDraw.Draw(lay)
        arrow(d, chaikin([(xl + 170, yc - 40), (W / 2, yc - 130), (xr - 175, yc - 40)], 3), ease((t - 3.8) / 1.0), INK, 9, 30)
        a2 = ramp(t, 5.8, 0.35)
        calendar(lay, xr, yc, a2, "FREITAG", "18", "OKTOBER", None, USA_C)
        put(lay, labs["wa"], xr, yc + 220, ramp(t, 3.9, 0.35))
        a3 = ramp(t, 7.3, 0.3)
        if a3 > 0:
            k = 1 + 0.4 * (1 - ease((t - 7.3) / 0.35))
            im2 = labs["p"].resize((int(labs["p"].width * k), int(labs["p"].height * k)))
            put(lay, im2, W / 2, H * 0.17, a3)
        return lay
    return frame


# ---------------------------------------------------------------- M10_15: the choice: go back within three years, or stay
def m10_15(dur):
    P = base("pacific")
    cs = M.countries("50m")
    labs = dict(h=CAPS("DIE WAHL", 66, INK, 0.2), r=CAPS("RUSSLAND", 60, RUS, 0.25), ak=CAPS("ALASKA", 64, USA_C, 0.25),
                z=L("zurück nach Russland – innerhalb von 3 Jahren", 50, RUS),
                b=L("bleiben – Amerikaner werden", 50, USA_C), m=CAPS("DIE MEISTEN GEHEN ZURÜCK", 58, RUS, 0.14))
    target = (150.0, 59.5)

    def frame(t):
        im, b = cam(P, (-170.0, 59.0), lerp(0.86, 0.82, t / dur))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        shade_geom(lay, P, b, cs["RUS"], RUS, 0.32, RUS, 3)
        shade_geom(lay, P, b, state("Alaska"), USA_C, 0.38, USA_C, 4)
        put(lay, labs["r"], *fpt(P, b, 172.0, 65.5), 1)
        put(lay, labs["ak"], *fpt(P, b, -152.0, 67.2), 1)
        put(lay, labs["h"], W / 2, 96, ramp(t, 1.5, 0.35))
        xs, ys = fpt(P, b, *SITKA)
        dot(d, xs, ys, RED, 13)
        pl = line_px(P, b, [SITKA, (-150.0, 55.5), (-170.0, 52.0), (170.0, 52.5), (158.0, 55.0), target], 6, 3)
        arrow(d, pl, ease((t - 3.4) / 1.4), RUS, 10, 32)
        xt, yt = fpt(P, b, *target)
        put(lay, labs["z"], W / 2, H * 0.90, ramp(t, 3.2, 0.3) * (1 - ramp(t, 8.1, 0.3)))
        ab = ramp(t, 5.7, 0.35) * (1 - 0.35 * ramp(t, 8.6, 0.5))
        if ab > 0:
            r = 46 + 6 * math.sin(t * 4)
            d.ellipse([xs - r, ys - r, xs + r, ys + r], outline=USA_C + (int(255 * ab),), width=7)
            put(lay, labs["b"], xs - 120, ys + 140, ab)
        stream(d, pl, t, 8.3, 22, RUS, 8, 0.55)
        put(lay, labs["m"], W / 2, H * 0.92, ramp(t, 8.5, 0.35))
        return lay
    return frame


# ---------------------------------------------------------------- M10_16: what remains: orthodox churches, to this day
def m10_16(dur):
    P = base("pacific")
    labs = dict(h=CAPS("BIS HEUTE", 66, INK, 0.2), k=IT("orthodoxe Kirchen · russische Namen · russische Wörter", 46, INK),
                ak=CAPS("ALASKA", 70, USA_C, 0.25))
    CH = [SITKA, KODIAK, UNALASKA, KENAI, STPAUL, (-151.67, 60.05), (-161.48, 61.79), (-134.42, 58.30), (-158.6, 59.0),
          (-149.9, 61.2), (-146.35, 61.13)]

    def frame(t):
        im, b = cam(P, (-152.0, 60.5), lerp(0.60, 0.56, t / dur))
        lay = im.convert("RGBA")
        shade_geom(lay, P, b, state("Alaska"), USA_C, 0.36, USA_C, 4)
        put(lay, labs["ak"], *fpt(P, b, -151.0, 67.3), 1)
        for i, p in enumerate(CH):
            x, y = fpt(P, b, *p)
            church(lay, x, y, ramp(t, 0.1 + i * 0.12, 0.25), 1.5)
        put(lay, labs["h"], W / 2, 96, ramp(t, 1.5, 0.35))
        put(lay, labs["k"], W / 2, H * 0.90, ramp(t, 0.4, 0.4))
        return lay
    return frame


MAPS10 = {"M10_01": (m10_01, 3.5), "M10_02": (m10_02, 8.4), "M10_04": (m10_04, 3.4), "M10_05": (m10_05, 10.7),
          "M10_06": (m10_06, 5.45), "M10_07": (m10_07, 10.2), "M10_08": (m10_08, 10.1), "M10_09": (m10_09, 6.85),
          "M10_10": (m10_10, 3.5), "M10_11": (m10_11, 3.6), "M10_12": (m10_12, 8.75), "M10_13": (m10_13, 4.5),
          "M10_14": (m10_14, 9.7), "M10_15": (m10_15, 11.7), "M10_16": (m10_16, 5.95)}

if __name__ == "__main__":
    ids = [a for a in sys.argv[1:] if a.startswith("M")]
    still = [float(x) for x in sys.argv[sys.argv.index("--still") + 1].split(",")] if "--still" in sys.argv else None
    for mid in ids:
        fn, dur = MAPS10[mid]
        f = fn(dur)
        if still is not None:
            for s in still:
                p = os.path.join(M.BUILD, f"{mid}_still_{s}.png")
                f(s).convert("RGB").save(p)
                print("wrote", p)
        else:
            write(f, dur, os.path.join(M.ROOT, "maps", f"{mid}.mp4"))
