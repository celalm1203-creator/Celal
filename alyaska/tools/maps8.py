#!/usr/bin/env python3
"""Teil 8 maps: Crimean War, Petropavlovsk 1854, the neutrality deal, empty treasury, the idea to sell.

  python3 tools/maps8.py M8_01 ...            -> maps/<id>.mp4
  python3 tools/maps8.py M8_01 --still 4,8    -> build/<id>_still_<t>.png
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map_alaska as M
from map_alaska import (Image, ImageDraw, W, H, INK, RED, RUS, PAPER, SEA_TXT, label, put, pin, fpt, write, lerp, ease,
                        ramp, partial, dashed, fog, arrowhead, chaikin, state, base)
from maps6 import (B, cam, cam_lerp, line_px, shade_geom, dot, glow, stamp, ship, L, CAPS, IT, SPB, SITKA, SF)
from maps7 import USA_C, MEX_C, BRIT, fort, coin, us_layers, states, TEXAS, CESSION
from shapely.ops import unary_union

FR_C = (58, 104, 176)
OTT_C = (52, 124, 96)
GOLDC = (206, 160, 50)

RUS1853 = ["RUS", "UKR", "BLR", "MDA", "LTU", "LVA", "EST", "FIN", "GEO", "ARM", "AZE"]
OTT1853 = ["TUR", "BGR", "MKD", "ALB", "BIH", "KOS", "SRB", "SYR", "IRQ", "LBN", "ISR", "PSE", "JOR", "CYP"]
_G = {}


def group(keys):
    k = tuple(keys)
    if k not in _G:
        cs = M.countries("50m")
        _G[k] = unary_union([cs[c].buffer(0.02) for c in keys if c in cs]).buffer(-0.01)
    return _G[k]


def xmark(d, x, y, a, r=40, w=12):
    if a <= 0:
        return
    c = RED + (int(255 * a),)
    k = ease(a)
    d.line([(x - r * k, y - r * k), (x + r * k, y + r * k)], fill=c, width=w)
    d.line([(x + r * k, y - r * k), (x - r * k, y + r * k)], fill=c, width=w)


def arrow(d, pl, k, col, w=9, head=30, a=1.0):
    if k <= 0 or a <= 0:
        return
    p = partial(pl, min(1, k))
    if len(p) < 2:
        return
    d.line(p, fill=col + (int(255 * a),), width=w, joint="curve")
    arrowhead(d, p[-4] if len(p) > 4 else p[0], p[-1], col + (int(255 * a),), head)


def stream(d, pl, t, t0, n=14, col=INK, r=6, speed=0.45, a=1.0):
    """little dots flowing along a pixel polyline"""
    if t < t0 or a <= 0:
        return
    for i in range(n):
        f = ((t - t0) * speed - i / n)
        if f < 0:
            continue
        f %= 1.0
        x, y = partial(pl, max(0.01, f))[-1]
        al = a * min(1, 5 * f) * min(1, 5 * (1 - f))
        d.ellipse([x - r, y - r, x + r, y + r], fill=col + (int(240 * al),), outline=PAPER + (int(200 * al),), width=2)


def rail(d, pl, k, a=1.0, col=INK):
    if k <= 0 or a <= 0:
        return
    p = partial(pl, k)
    if len(p) < 2:
        return
    c = col + (int(255 * a),)
    d.line(p, fill=PAPER + (int(220 * a),), width=13, joint="curve")
    d.line(p, fill=c, width=6, joint="curve")
    acc = 0.0
    for (x0, y0), (x1, y1) in zip(p, p[1:]):
        seg = math.hypot(x1 - x0, y1 - y0)
        if seg == 0:
            continue
        ux, uy = (x1 - x0) / seg, (y1 - y0) / seg
        s = (16 - acc) % 16
        while s < seg:
            cx, cy = x0 + ux * s, y0 + uy * s
            d.line([(cx - uy * 9, cy + ux * 9), (cx + uy * 9, cy - ux * 9)], fill=c, width=3)
            s += 16
        acc = (acc + seg) % 16


def burst(lay, x, y, t, t0, r=46):
    """cannon flash: a quick bright pop and a fading smoke ring"""
    k = (t - t0) / 0.7
    if k < 0 or k > 1:
        return
    glow(lay, x, y, (1 - k) * 1.0, (255, 190, 80), r * (0.6 + 0.6 * k))
    d = ImageDraw.Draw(lay)
    rr = r * (0.3 + 0.9 * k)
    d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=(90, 80, 70, int(200 * (1 - k))), width=5)


def count_label(t, t0, d_, to, fmt, size=74, col=RED):
    n = int(round(to * ease((t - t0) / d_)))
    return L(fmt.format(f"{n:,}".replace(",", " ")), size, col, 0.04)


# ---------------------------------------------------------------- M8_01: the Crimean War, the sides
BLACKSEA = (34.0, 43.3)
SEVASTOPOL = (33.52, 44.6)


def m8_01(dur):
    E = B("europe")
    labs = dict(y=L("1853", 92, RED, 0.06), k=CAPS("KRIMKRIEG", 78, INK, 0.22), r=CAPS("RUSSLAND", 70, RUS, 0.25),
                o=CAPS("OSMANISCHES REICH", 46, OTT_C, 0.14), gb=CAPS("GROSSBRITANNIEN", 40, BRIT, 0.1),
                fr=CAPS("FRANKREICH", 46, FR_C, 0.14), bs=CAPS("SCHWARZES MEER", 46, SEA_TXT, 0.2),
                kr=CAPS("KRIM", 44, RED, 0.2), vs=IT("gegen", 50, INK))
    rus, ott = group(RUS1853), group(OTT1853)
    cs = M.countries("50m")

    def frame(t):
        if t < 9.6:
            im, b = cam(E, (24.0, 50.5), lerp(0.98, 0.94, t / 9.6))
        else:
            im, b = cam_lerp(E, (24.0, 50.5), (34.0, 45.0), (t - 9.6) / 1.6, 0.94, 0.42)
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        shade_geom(lay, E, b, rus, RUS, 0.42 * ramp(t, 4.6, 0.5), RUS, 3)
        shade_geom(lay, E, b, ott, OTT_C, 0.42 * ramp(t, 6.6, 0.5), OTT_C, 3)
        shade_geom(lay, E, b, cs["GBR"], BRIT, 0.48 * ramp(t, 8.0, 0.4), BRIT, 3)
        shade_geom(lay, E, b, cs["FRA"], FR_C, 0.42 * ramp(t, 9.1, 0.4), FR_C, 3)
        za = 1 - ramp(t, 9.8, 0.4)
        put(lay, labs["r"], *fpt(E, b, 40.0, 56.5), ramp(t, 4.8, 0.4) * za)
        put(lay, labs["o"], *fpt(E, b, 33.5, 39.0), ramp(t, 6.8, 0.4) * za)
        put(lay, labs["gb"], *fpt(E, b, -1.5, 52.6), ramp(t, 8.1, 0.4) * za)
        put(lay, labs["fr"], *fpt(E, b, 2.5, 46.6), ramp(t, 9.2, 0.4) * za)
        put(lay, labs["y"], W / 2, 92, ramp(t, 0.9, 0.3) * za)
        put(lay, labs["k"], W / 2, 176, ramp(t, 2.3, 0.4) * za)
        # zoomed on the Black Sea: Crimea, fighting at Sevastopol
        zb = ramp(t, 10.6, 0.4)
        put(lay, labs["bs"], *fpt(E, b, 34.5, 42.4), zb)
        x, y = fpt(E, b, *SEVASTOPOL)
        put(lay, labs["kr"], x + 40, y - 120, zb)
        for i, (dx, dy) in enumerate([(0, -10), (30, -40), (70, -15), (-25, -30), (95, -45)]):
            for rep in range(3):
                burst(lay, x + dx, y + dy, t, 10.7 + i * 0.22 + rep * 0.55)
        return lay
    return frame


# ---------------------------------------------------------------- M8_02: summer 1854, the allied squadron sails to Kamchatka
PETRO = (158.65, 53.02)
SQUAD = [(-157.9, 21.3), (-165.0, 32.0), (-178.0, 42.0), (170.0, 48.5), (162.0, 52.0), (158.9, 52.85)]


def m8_02(dur):
    P = base("pacific")
    labs = dict(y=L("SOMMER 1854", 76, RED, 0.06), ka=CAPS("KAMTSCHATKA", 52, RUS, 0.2),
                p=L("Petropawlowsk", 54, INK), al=IT("Briten + Franzosen", 50, INK),
                ak=CAPS("ALASKA", 60, RUS, 0.2))

    def frame(t):
        im, b = cam_lerp(P, (-175.0, 47.0), (161.0, 54.0), (t - 1.0) / 6.0, 0.96, 0.40)
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        shade_geom(lay, P, b, state("Alaska"), RUS, 0.28, RUS, 3)
        put(lay, labs["ak"], *fpt(P, b, -152.0, 64.0), 1)
        put(lay, labs["y"], W / 2, 96, ramp(t, 0.1, 0.35))
        pl = line_px(P, b, SQUAD, 8, 3)
        k = ease((t - 2.4) / 4.2)
        if k > 0:
            p = partial(pl, k)
            dashed(d, p, INK + (170,), 4, 14, 12)
            x, y = p[-1]
            ship(lay, x - 22, y + 6, ramp(t, 2.4, 0.3), 0.9, BRIT)
            ship(lay, x + 20, y + 12, ramp(t, 2.4, 0.3), 0.9, FR_C)
            put(lay, labs["al"], x + 30, y + 80, ramp(t, 2.8, 0.4) * (1 - ramp(t, 6.0, 0.4)), "lm")
        put(lay, labs["ka"], *fpt(P, b, 160.0, 57.6), ramp(t, 4.6, 0.4))
        x, y = fpt(P, b, *PETRO)
        pin(d, x, y, t, 6.4, 16)
        put(lay, labs["p"], x - 40, y + 70, ramp(t, 6.5, 0.35), "rm")
        return lay
    return frame


# ---------------------------------------------------------------- M8_03 / M8_04: the battle in Avacha Bay
BATT = [(158.646, 53.005), (158.668, 53.013), (158.632, 52.993), (158.690, 52.985), (158.655, 53.034)]
INBAY = [(158.575, 52.985), (158.600, 52.965), (158.560, 52.960)]
HILL = (158.662, 53.040)
LAND_FROM = (158.612, 53.022)


_SH = {}


def shore(lat, lon0=158.52, dlon=0.0):
    """first land point east of the bay at this latitude (+ dlon inland)"""
    key = (lat, lon0)
    if key not in _SH:
        Pb = B("petro")
        from shapely.geometry import Point
        land = unary_union(Pb.land_polys())
        lon = lon0
        while lon < 158.9 and not land.contains(Point(*Pb.px(lon, lat))):
            lon += 0.002
        _SH[key] = lon
    return (_SH[key] + dlon, lat)


def petro_pts():
    city = shore(53.012, dlon=0.006)
    batt = [shore(la, dlon=0.002) for la in (52.992, 53.003, 53.022, 53.03)] + [shore(52.94, 158.62, 0.004)]
    hill = shore(53.042, dlon=0.03)
    return city, batt, hill


def petro_labels():
    return dict(p=L("Petropawlowsk", 56, INK), ab=CAPS("AWATSCHA-BUCHT", 46, SEA_TXT, 0.2),
                pz=CAPS("PAZIFIK", 52, SEA_TXT, 0.3))


def m8_03(dur):
    Pb = B("petro")
    labs = petro_labels()

    def frame(t):
        im, b = cam(Pb, (158.62, 52.98), lerp(0.66, 0.60, t / dur))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        put(lay, labs["ab"], *fpt(Pb, b, 158.47, 52.948), 1)
        put(lay, labs["pz"], *fpt(Pb, b, 158.80, 52.90), 1)
        city, BATT, _ = petro_pts()
        x, y = fpt(Pb, b, *city)
        pin(d, x, y, t, 0.05, 16)
        put(lay, labs["p"], x + 40, y - 30, 1, "lm")
        for i, p in enumerate(BATT):
            a = ramp(t, 1.3 + i * 0.18, 0.25)
            if a > 0:
                fort(lay, *fpt(Pb, b, *p), a, 0.7)
        if t > 1.7:
            put(lay, count_label(t, 1.7, 0.9, 1000, "≈ {} MANN"), W / 2, 110, ramp(t, 1.7, 0.25))
        for i, p in enumerate(INBAY):
            xs, ys = fpt(Pb, b, *p)
            ship(lay, xs, ys, ramp(t, 2.6 + i * 0.15, 0.3), 1.2, BRIT if i != 1 else FR_C)
        return lay
    return frame


def m8_04(dur):
    Pb = B("petro")
    labs = petro_labels()
    labs["h"] = IT("Hügel", 48, INK)

    def frame(t):
        im, b = cam(Pb, (158.63, 52.995), lerp(0.56, 0.62, ease(t / dur)))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        put(lay, labs["ab"], *fpt(Pb, b, 158.47, 52.948), 1)
        city, BATT, HILL = petro_pts()
        x, y = fpt(Pb, b, *city)
        dot(d, x, y, RED, 13)
        put(lay, labs["p"], x + 40, y + 30, 1, "lm")
        for p in BATT:
            fort(lay, *fpt(Pb, b, *p), 1, 0.7)
        hx, hy = fpt(Pb, b, *HILL)
        put(lay, labs["h"], hx + 60, hy - 50, 1, "lm")
        # the landing: an enemy arrow onto the shore, red counter-attacks from the hill push it back
        lx, ly = fpt(Pb, b, *LAND_FROM)
        land = chaikin([(hx - 330, hy + 230), (hx - 200, hy + 90), (hx - 40, hy + 20)], 3)
        back = 1 - ramp(t, 1.3, 1.0)
        arrow(d, land, ease(t / 0.6) * (0.25 + 0.75 * back), BRIT, 12, 36, 1 - ramp(t, 2.0, 0.5))
        for i, off in enumerate((-50, 0, 50)):
            pl = chaikin([(hx + 80 + off * 0.4, hy - 60 + off), (hx + 10, hy + off * 0.3), (hx - 110, hy + 50 + off * 0.5)], 3)
            arrow(d, pl, ease((t - 0.35 - i * 0.12) / 0.8), RED, 10, 32, 1 - ramp(t, 3.4, 0.4))
        stamp(lay, "ABGEWEHRT", W / 2, 120, t, 2.0, 70, RED, -6)
        # the ships sail away
        for i, p in enumerate(INBAY):
            xs, ys = fpt(Pb, b, *p)
            ex, ey = fpt(Pb, b, 158.74, 52.86)
            k = ease((t - 3.0 - i * 0.1) / 1.8)
            ship(lay, lerp(xs, ex, k), lerp(ys, ey, k), 1 - 0.6 * k, 1.2, BRIT if i != 1 else FR_C)
        return lay
    return frame


# ---------------------------------------------------------------- M8_05: who reaches Kamchatka reaches Alaska; no army, no fleet
def m8_05(dur):
    P = base("pacific")
    labs = dict(ka=CAPS("KAMTSCHATKA", 50, INK, 0.2), ak=CAPS("ALASKA", 72, RUS, 0.25),
                ar=CAPS("ARMEE", 60, INK, 0.2), fl=CAPS("FLOTTE", 60, INK, 0.2))
    ak = state("Alaska")
    hop = [(162.0, 52.0), (175.0, 50.5), (-170.0, 52.0), (-158.0, 56.5), (-150.0, 59.5)]

    def frame(t):
        if t < 3.4:
            im, b = cam(P, (-175.0, 56.0), lerp(0.80, 0.78, t / 3.4))
        else:
            im, b = cam_lerp(P, (-175.0, 56.0), (-150.0, 60.0), (t - 3.4) / 1.6, 0.78, 0.50)
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        ka_g = M.countries("50m")["RUS"].intersection(M.box(155.0, 50.5, 165.0, 62.0))
        shade_geom(lay, P, b, ka_g, (255, 222, 120), 0.45 * ramp(t, 0.2, 0.4) * (1 - ramp(t, 3.6, 0.5)), (230, 170, 40), 6)
        put(lay, labs["ka"], *fpt(P, b, 160.0, 57.8), ramp(t, 0.2, 0.3) * (1 - ramp(t, 3.4, 0.4)))
        pl = line_px(P, b, hop, 8, 3)
        arrow(d, pl, ease((t - 1.4) / 1.4), BRIT, 10, 34, 1 - ramp(t, 3.6, 0.5))
        shade_geom(lay, P, b, ak, RUS, 0.30 + 0.2 * ramp(t, 2.0, 0.4), RUS, 4)
        put(lay, labs["ak"], *fpt(P, b, -153.0, 65.0), 1)
        x1, y1 = W * 0.30, H * 0.78
        x2, y2 = W * 0.70, H * 0.78
        a1, a2 = ramp(t, 5.6, 0.3), ramp(t, 7.2, 0.3)
        if a1 > 0:
            d.rounded_rectangle([x1 - 210, y1 - 70, x1 + 210, y1 + 70], 16, fill=PAPER + (int(200 * a1),))
        if a2 > 0:
            d.rounded_rectangle([x2 - 210, y2 - 70, x2 + 210, y2 + 70], 16, fill=PAPER + (int(200 * a2),))
        put(lay, labs["ar"], x1, y1, a1)
        put(lay, labs["fl"], x2, y2, a2)
        xmark(d, x1, y1, ramp(t, 6.0, 0.25), 70, 14)
        xmark(d, x2, y2, ramp(t, 7.6, 0.25), 70, 14)
        return lay
    return frame


# ---------------------------------------------------------------- M8_06: the two companies leave each other alone
def m8_06(dur):
    Bn = base("pacific")
    cs = M.countries("50m")
    labs = dict(ra=CAPS("RUSSISCH-AMERIKA", 46, RUS, 0.12), hb=CAPS("HUDSON'S BAY COMPANY", 52, BRIT, 0.12),
                rak=L("Russisch-Amerikanische Kompanie", 36, RUS), hbc=L("britisch", 40, BRIT),
                y=L("1854", 80, RED, 0.06), ru=IT("einander in Ruhe lassen", 52, INK),
                rg=IT("Die Regierungen stimmen zu", 48, INK))
    ak = state("Alaska")
    border = [(-141.0, 69.6), (-141.0, 60.3), (-137.5, 59.0), (-135.0, 59.6), (-133.4, 58.4), (-131.0, 56.3),
              (-130.0, 55.0)]

    def frame(t):
        im, b = cam(Bn, (-137.0, 59.5), lerp(0.64, 0.60, t / dur))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        shade_geom(lay, Bn, b, cs["CAN"], BRIT, 0.36, BRIT, 3)
        shade_geom(lay, Bn, b, ak, RUS, 0.40, RUS, 3)
        put(lay, labs["ra"], *fpt(Bn, b, -156.5, 63.6), 1)
        x, y = fpt(Bn, b, -156.5, 63.6)
        put(lay, labs["rak"], x, y + 56, 1)
        put(lay, labs["hb"], *fpt(Bn, b, -110.0, 60.5), 1)
        x, y = fpt(Bn, b, -110.0, 60.5)
        put(lay, labs["hbc"], x, y + 56, 1)
        # the border turns into a white "peace line"
        pl = line_px(Bn, b, border, 6, 3)
        a = ramp(t, 1.6, 0.6)
        if a > 0:
            g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(g).line(pl, fill=(255, 250, 230, int(230 * a)), width=26, joint="curve")
            lay.alpha_composite(g.filter(M.ImageFilter.GaussianBlur(6)))
            ImageDraw.Draw(lay).line(pl, fill=INK + (int(255 * a),), width=5, joint="curve")
        put(lay, labs["y"], W * 0.78, 92, ramp(t, 0.2, 0.35))
        put(lay, labs["ru"], W * 0.78, 168, ramp(t, 2.0, 0.4) * (1 - ramp(t, 3.9, 0.3)))
        put(lay, labs["rg"], W * 0.78, 168, ramp(t, 4.1, 0.35) * (1 - ramp(t, 8.9, 0.3)))
        stamp(lay, "NEUTRAL", *fpt(Bn, b, -141.0, 68.2), t, 2.3, 60, INK, -10)
        stamp(lay, "GESCHÄFTSABKOMMEN", W / 2, H * 0.84, t, 9.3, 66, RED, -4)
        return lay
    return frame


# ---------------------------------------------------------------- M8_07: 1856, war lost, the treasury is empty
def m8_07(dur):
    E = B("europe")
    labs = dict(y=L("1856", 92, RED, 0.06), r=CAPS("RUSSLAND", 70, RUS, 0.25),
                k=L("Staatskasse: leer", 62, RED, 0.03), spb=L("Sankt Petersburg", 44))
    rus = group(RUS1853)

    def frame(t):
        im, b = cam(E, (32.0, 52.0), lerp(0.80, 0.74, t / dur))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        shade_geom(lay, E, b, rus, RUS, 0.42 - 0.18 * ramp(t, 1.7, 1.0), RUS, 3)
        put(lay, labs["r"], *fpt(E, b, 46.0, 50.0), 1)
        put(lay, labs["y"], W * 0.80, 110, ramp(t, 0.7, 0.3))
        stamp(lay, "NIEDERLAGE", *fpt(E, b, 34.0, 45.4), t, 1.6, 70, RED, -7)
        x, y = fpt(E, b, *SPB)
        dot(d, x, y, RED, 12)
        put(lay, labs["spb"], x - 24, y + 6, 1, "rm")
        # coins drain out of St Petersburg
        for i in range(7):
            t0 = 3.2 + i * 0.16
            k = (t - t0) / 1.1
            if 0 < k < 1:
                coin(lay, x + (i - 3) * 34, y + 40 + 260 * ease(k), 1 - k, 20)
        put(lay, labs["k"], x + 150, y + 190, ramp(t, 3.6, 0.35), "lm")
        return lay
    return frame


# ---------------------------------------------------------------- M8_08: reforms, railways, money
MOSCOW, KURSK, KIEV, ODESSA = (37.62, 55.75), (36.19, 51.73), (30.52, 50.45), (30.73, 46.48)
NIZHNY, WARSAW, RIGA, DUNA = (44.0, 56.33), (21.01, 52.23), (24.1, 56.95), (26.53, 55.87)
RAILS = [[MOSCOW, KURSK, KIEV], [KIEV, ODESSA], [MOSCOW, NIZHNY], [SPB, DUNA, WARSAW], [RIGA, DUNA]]


def m8_08(dur):
    E = B("europe")
    labs = dict(bf=L("Bauern befreien", 56, INK), lb=CAPS("LEIBEIGENSCHAFT", 56, INK, 0.12),
                eb=L("Eisenbahnen bauen", 56, INK), g=CAPS("GELD", 110, (150, 108, 22), 0.2),
                sv=L("sehr viel", 60, RED), m=L("Moskau", 44), spb=L("St. Petersburg", 44))
    rus = group(RUS1853)

    def frame(t):
        im, b = cam(E, (33.0, 54.0), lerp(0.62, 0.58, t / dur))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        shade_geom(lay, E, b, rus, RUS, 0.22, RUS, 3)
        for c, n, dx, dy, an in ((MOSCOW, "m", 26, -36, "lm"), (SPB, "spb", -26, 0, "rm")):
            x, y = fpt(E, b, *c)
            dot(d, x, y, RED, 12)
            put(lay, labs[n], x + dx, y + dy, 1, an)
        # serfdom crossed out
        a = ramp(t, 0.4, 0.35) * (1 - ramp(t, 5.0, 0.4))
        YL = H * 0.80
        put(lay, labs["lb"], W * 0.27, YL, a)
        k = ease((t - 1.3) / 0.5)
        if k > 0 and a > 0:
            w = labs["lb"].width * 0.42
            d.line([(W * 0.27 - w, YL), (W * 0.27 - w + 2 * w * k, YL)], fill=RED + (int(255 * a),), width=10)
        put(lay, labs["bf"], W * 0.27, YL + 70, ramp(t, 1.5, 0.35) * (1 - ramp(t, 5.0, 0.4)))
        # railways
        x, y = fpt(E, b, *SPB)
        rail(d, line_px(E, b, [SPB, MOSCOW], 6, 2), 1.0)
        for i, r in enumerate(RAILS):
            rail(d, line_px(E, b, r, 6, 2), ease((t - 2.8 - i * 0.25) / 1.4))
        put(lay, labs["eb"], W * 0.74, H * 0.84, ramp(t, 2.9, 0.35) * (1 - ramp(t, 5.0, 0.4)))
        # money
        ga = ramp(t, 5.4, 0.3)
        if ga > 0:
            veil = Image.new("RGBA", (W, H), PAPER + (int(120 * ga),))
            lay.alpha_composite(veil)
            for i in range(14):
                cx = W / 2 + 520 * math.cos(i * 2.4) * (0.5 + 0.5 * ((i * 7) % 5) / 5)
                cy = H / 2 + 300 * math.sin(i * 2.4) * (0.5 + 0.5 * ((i * 3) % 5) / 5)
                coin(lay, cx, cy, ramp(t, 5.4 + i * 0.12, 0.2), 26)
        put(lay, labs["g"], W / 2, H / 2, ga)
        put(lay, labs["sv"], W / 2, H / 2 - 110, ramp(t, 6.3, 0.3))
        return lay
    return frame


# ---------------------------------------------------------------- M8_09: next war the British take it anyway - for free
def m8_09(dur):
    Bn = base("pacific")
    cs = M.countries("50m")
    labs = dict(ra=CAPS("ALASKA", 70, RUS, 0.25), br=CAPS("BRITEN", 60, BRIT, 0.25),
                nk=IT("im nächsten Krieg", 54, INK), jg=L("jetzt – für Geld?", 66, (150, 108, 22), 0.03))
    ak = state("Alaska")

    def frame(t):
        im, b = cam(Bn, (-138.0, 59.0), lerp(0.62, 0.58, t / dur))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        shade_geom(lay, Bn, b, cs["CAN"], BRIT, 0.36, BRIT, 3)
        tk = ramp(t, 2.2, 1.6) * (1 - ramp(t, 5.8, 0.6))
        shade_geom(lay, Bn, b, ak, RUS, 0.40 * (1 - tk), RUS, 3)
        shade_geom(lay, Bn, b, ak, BRIT, 0.5 * tk, BRIT, 3)
        x, y = fpt(Bn, b, -154.0, 63.5)
        put(lay, labs["ra"], x, y, 1)
        put(lay, labs["br"], *fpt(Bn, b, -121.0, 58.0), 1)
        put(lay, labs["nk"], W / 2, 100, ramp(t, 1.6, 0.35) * (1 - ramp(t, 5.8, 0.3)))
        for i, (s, e) in enumerate((((-122.0, 58.0), (-145.0, 63.5)), ((-125.0, 63.0), (-148.0, 67.0)),
                                    ((-128.0, 54.0), (-140.0, 59.6)))):
            pl = line_px(Bn, b, [s, e], 6, 2)
            arrow(d, pl, ease((t - 2.0 - i * 0.2) / 1.2), BRIT, 11, 36, 1 - ramp(t, 5.6, 0.4))
        stamp(lay, "UMSONST", x + 40, y + 180, t, 4.5, 74, RED, -8)
        if t > 5.9:
            for i in range(6):
                coin(lay, x - 110 + i * 60, y + 290, ramp(t, 6.0 + i * 0.1, 0.2), 22)
        put(lay, labs["jg"], W / 2, H * 0.88, ramp(t, 6.4, 0.35))
        return lay
    return frame


# ---------------------------------------------------------------- M8_10: 1858 gold in British Columbia
FRASER = [(-123.05, 49.12), (-122.4, 49.17), (-121.75, 49.3), (-121.45, 49.4), (-121.43, 49.85), (-121.55, 50.25),
          (-121.93, 50.69)]
VICTORIA = (-123.37, 48.43)


def m8_10(dur):
    Bw = B("westcoast")
    labs = dict(y=L("1858", 92, RED, 0.06), bc=CAPS("BRITISCH-KOLUMBIEN", 46, BRIT, 0.12),
                g=CAPS("GOLD!", 64, (150, 108, 22), 0.2), fr=IT("Fraser River", 46, INK),
                sf=L("San Francisco", 44), us=CAPS("USA", 70, USA_C, 0.3), ak=CAPS("RUSS. AMERIKA", 46, RUS, 0.14))
    bc = state("British Columbia")
    ak = state("Alaska")

    def frame(t):
        im, b = cam(Bw, (-123.5, 47.5), lerp(0.82, 0.78, t / dur))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        shade_geom(lay, Bw, b, ak, RUS, 0.36, RUS, 3)
        put(lay, labs["ak"], *fpt(Bw, b, -138.0, 59.6), 1)
        shade_geom(lay, Bw, b, bc, BRIT, 0.36 * ramp(t, 1.5, 0.5), BRIT, 3)
        put(lay, labs["bc"], *fpt(Bw, b, -127.5, 53.2), ramp(t, 1.7, 0.4))
        put(lay, labs["us"], *fpt(Bw, b, -115.0, 42.0), 1)
        put(lay, labs["y"], W * 0.80, 100, ramp(t, 0.1, 0.3))
        pl = line_px(Bw, b, FRASER, 6, 3)
        ga = ramp(t, 2.9, 0.4)
        if ga > 0:
            g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(g).line(pl, fill=(255, 205, 70, int(240 * ga)), width=30, joint="curve")
            lay.alpha_composite(g.filter(M.ImageFilter.GaussianBlur(9)))
            ImageDraw.Draw(lay).line(pl, fill=GOLDC + (int(255 * ga),), width=8, joint="curve")
        x, y = pl[-1]
        put(lay, labs["g"], x + 40, y - 40, ga, "lm")
        put(lay, labs["fr"], x + 40, y + 24, ramp(t, 3.3, 0.4), "lm")
        # gold seekers: by ship from San Francisco to Victoria, then up the river
        sx, sy = fpt(Bw, b, *SF)
        dot(d, sx, sy, USA_C, 11)
        put(lay, labs["sf"], sx + 22, sy, 1, "lm")
        sea = line_px(Bw, b, [SF, (-125.2, 41.0), (-125.6, 46.5), (-124.9, 48.4), VICTORIA, (-123.05, 49.12)], 6, 3)
        stream(d, sea, t, 4.5, 18, INK, 7, 0.55)
        stream(d, pl, t, 5.0, 10, INK, 6, 0.8)
        stream(d, line_px(Bw, b, [(-120.0, 47.0), (-120.6, 48.6), (-121.45, 49.4)], 6, 2), t, 4.8, 8, INK, 6, 0.7)
        if t > 4.7:
            put(lay, count_label(t, 4.7, 1.4, 30000, "≈ {} Goldsucher", 52, INK), W * 0.80, 176, ramp(t, 4.7, 0.3))
        return lay
    return frame


# ---------------------------------------------------------------- M8_11: what if gold is found in Alaska?
def m8_11(dur):
    A = base("alaska")
    labs = dict(q=L("Gold in Alaska?", 64, (150, 108, 22), 0.03), ak=CAPS("ALASKA", 64, RUS, 0.25),
                am=CAPS("AMERIKANER", 48, USA_C, 0.16), br=CAPS("BRITEN", 48, BRIT, 0.2),
                tg=L("Tausende – bewaffnet", 54, INK), g=IT("kleine Garnison", 48, RUS), qq=L("?", 120, RED, 0))
    ak = state("Alaska")

    def frame(t):
        im, b = cam(A, (-146.0, 61.0), lerp(0.84, 0.78, t / dur))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        shade_geom(lay, A, b, M.countries("50m")["CAN"], BRIT, 0.30, BRIT, 3)
        shade_geom(lay, A, b, ak, RUS, 0.32, RUS, 3)
        put(lay, labs["ak"], *fpt(A, b, -158.0, 63.0), 1)
        # golden question in the interior
        gx, gy = fpt(A, b, -149.0, 65.3)
        ga = ramp(t, 2.9, 0.4) * (1 - 0.5 * ramp(t, 4.8, 0.5))
        glow(lay, gx, gy, ga * (0.8 + 0.2 * math.sin(t * 4)), (255, 205, 70), 120)
        put(lay, labs["q"], gx, gy, ga)
        # thousands come: Americans by sea from the south, British overland from the east
        arrs = [([(-133.0, 52.0), (-139.0, 57.0), (-145.0, 60.0)], USA_C), ([(-138.0, 52.5), (-147.0, 56.5), (-151.0, 59.5)], USA_C),
                ([(-128.0, 56.0), (-133.0, 58.5), (-136.0, 59.5)], USA_C),
                ([(-128.0, 64.0), (-137.0, 64.5), (-143.5, 64.5)], BRIT), ([(-129.0, 61.0), (-137.0, 62.0), (-144.0, 62.5)], BRIT)]
        for i, (pts, col) in enumerate(arrs):
            pl = line_px(A, b, pts, 6, 3)
            arrow(d, pl, ease((t - 4.9 - i * 0.18) / 1.3), col, 11, 34)
            stream(d, pl, t, 5.6 + i * 0.1, 6, col, 6, 0.6)
        put(lay, labs["am"], *fpt(A, b, -140.0, 53.6), ramp(t, 6.3, 0.4))
        put(lay, labs["br"], *fpt(A, b, -131.0, 62.2), ramp(t, 7.4, 0.4))
        put(lay, labs["tg"], W * 0.27, H * 0.90, ramp(t, 5.0, 0.35))
        x, y = fpt(A, b, *SITKA)
        fort(lay, x, y, ramp(t, 8.3, 0.3), 0.8)
        put(lay, labs["g"], x - 40, y + 50, ramp(t, 8.5, 0.35), "rm")
        put(lay, labs["qq"], x + 60, y - 50, ramp(t, 9.4, 0.3))
        return lay
    return frame


# ---------------------------------------------------------------- M8_12: it happened before - Texas and California
def m8_12(dur):
    Bn = B("northam")
    labs = dict(tx=CAPS("TEXAS", 54, MEX_C, 0.2), ca=CAPS("KALIFORNIEN", 50, MEX_C, 0.16),
                mx=CAPS("MEXIKO", 60, MEX_C, 0.25), us=CAPS("USA", 90, USA_C, 0.3), si=IT("zuerst die Siedler", 54, INK),
                w=CAPS("DANN IST DAS LAND WEG", 58, RED, 0.12),
                tx2=CAPS("TEXAS", 54, USA_C, 0.2), ca2=CAPS("KALIFORNIEN", 50, USA_C, 0.16))
    tx_g, ca_g = states(TEXAS), states(CESSION)
    T_TX, T_CA = 8.0, 8.3

    def frame(t):
        im, b = cam(Bn, (-103.0, 36.5), lerp(0.78, 0.74, t / dur))
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        us_layers(lay, Bn, b, T_TX, -9, T_CA, t)
        for g, t0 in ((tx_g, 3.1), (ca_g, 3.8)):
            a = ramp(t, t0, 0.3) * (1 - ramp(t, 7.6, 0.4))
            if a > 0:
                shade_geom(lay, Bn, b, g, (255, 222, 120), 0.5 * a, (255, 200, 60), 8)
        put(lay, labs["us"], *fpt(Bn, b, -89.0, 39.5), 1)
        put(lay, labs["mx"], *fpt(Bn, b, -102.0, 23.5), ramp(t, 4.6, 0.4))
        sw = ramp(t, 8.1, 0.4)
        put(lay, labs["tx"], *fpt(Bn, b, -99.0, 31.0), ramp(t, 3.1, 0.3) * (1 - sw))
        put(lay, labs["ca"], *fpt(Bn, b, -117.0, 37.0), ramp(t, 3.8, 0.3) * (1 - sw))
        put(lay, labs["tx2"], *fpt(Bn, b, -99.0, 31.0), sw)
        put(lay, labs["ca2"], *fpt(Bn, b, -117.0, 37.0), sw)
        # settlers stream in
        for pts in ([(-92.0, 35.5), (-96.0, 32.5), (-99.0, 31.0)], [(-94.5, 38.5), (-105.0, 40.5), (-114.0, 39.5), (-120.0, 38.8)],
                    [(-90.5, 32.0), (-95.0, 30.5), (-97.5, 29.8)]):
            stream(d, line_px(Bn, b, pts, 6, 3), t, 6.2, 10, USA_C, 7, 0.6, 1 - ramp(t, 9.0, 0.5))
        put(lay, labs["si"], W / 2, 96, ramp(t, 6.4, 0.35) * (1 - ramp(t, 7.9, 0.3)))
        put(lay, labs["w"], W / 2, 96, ramp(t, 8.1, 0.3))
        return lay
    return frame


# ---------------------------------------------------------------- M8_13: sell to whom? Not the British. That leaves the USA.
def m8_13(dur):
    Bn = base("pacific")
    cs = M.countries("50m")
    labs = dict(q=L("An wen verkaufen?", 66, INK, 0.03), ak=CAPS("ALASKA", 76, RUS, 0.25),
                br=CAPS("BRITEN", 64, BRIT, 0.25), fe=IT("der größte Feind", 52, BRIT), us=CAPS("USA", 100, USA_C, 0.3))
    ak = state("Alaska")

    def frame(t):
        if t < 6.8:
            im, b = cam(Bn, (-136.0, 58.5), lerp(0.66, 0.64, t / 6.8))
        else:
            im, b = cam_lerp(Bn, (-136.0, 58.5), (-124.0, 52.0), (t - 6.8) / 1.6, 0.64, 0.96)
        lay = im.convert("RGBA")
        d = ImageDraw.Draw(lay)
        pulse = 1 + 0.35 * ramp(t, 4.1, 0.4) * (0.5 + 0.5 * math.sin((t - 4.1) * 6)) * (1 - ramp(t, 6.6, 0.4))
        shade_geom(lay, Bn, b, cs["CAN"], BRIT, min(0.8, 0.36 * pulse), BRIT, 3)
        us_layers(lay, Bn, b, -9, -9, -9, t)
        ua = ramp(t, 7.3, 0.5)
        if ua > 0:
            shade_geom(lay, Bn, b, cs["USA"].difference(ak.buffer(0.5)), USA_C, 0.25 * ua * (1 + 0.5 * math.sin(t * 5)),
                       USA_C, 5)
        shade_geom(lay, Bn, b, ak, RUS, 0.45, RUS, 4)
        x, y = fpt(Bn, b, -154.0, 63.5)
        put(lay, labs["ak"], x, y, 1)
        put(lay, labs["q"], W / 2, 96, ramp(t, 0.2, 0.35) * (1 - ramp(t, 6.8, 0.3)))
        bx, by = fpt(Bn, b, -113.0, 61.0)
        put(lay, labs["br"], bx, by, 1)
        put(lay, labs["fe"], bx, by + 64, ramp(t, 4.3, 0.4) * (1 - ramp(t, 6.8, 0.3)))
        pl = chaikin([(x + 140, y + 40), ((x + bx) / 2, min(y, by) - 40), (bx - 140, by - 10)], 3)
        arrow(d, pl, ease((t - 1.9) / 0.8), BRIT, 11, 36, 1 - ramp(t, 6.8, 0.4))
        mx, my = pl[len(pl) // 2]
        xmark(d, mx, my, ramp(t, 2.8, 0.25) * (1 - ramp(t, 6.8, 0.4)), 60, 16)
        ux, uy = fpt(Bn, b, -110.0, 42.0)
        put(lay, labs["us"], ux, uy, ua)
        if ua > 0:
            pu = chaikin([(ux - 60, uy - 60), ((ux + x) / 2 - 120, (uy + y) / 2 + 60), (x + 100, y + 80)], 3)
            arrow(d, pu, ease((t - 7.8) / 1.2), USA_C, 12, 40)
        return lay
    return frame


MAPS8 = {"M8_01": (m8_01, 12.55), "M8_02": (m8_02, 8.25), "M8_03": (m8_03, 4.05), "M8_04": (m8_04, 4.85),
         "M8_05": (m8_05, 9.15), "M8_06": (m8_06, 13.15), "M8_07": (m8_07, 5.6), "M8_08": (m8_08, 8.05),
         "M8_09": (m8_09, 9.0), "M8_10": (m8_10, 7.55), "M8_11": (m8_11, 11.35), "M8_12": (m8_12, 10.15),
         "M8_13": (m8_13, 12.2)}

if __name__ == "__main__":
    ids = [a for a in sys.argv[1:] if a.startswith("M")]
    still = [float(x) for x in sys.argv[sys.argv.index("--still") + 1].split(",")] if "--still" in sys.argv else None
    for mid in ids:
        fn, dur = MAPS8[mid]
        f = fn(dur)
        if still is not None:
            for s in still:
                p = os.path.join(M.BUILD, f"{mid}_still_{s}.png")
                f(s).convert("RGB").save(p)
                print("wrote", p)
        else:
            write(f, dur, os.path.join(M.ROOT, "maps", f"{mid}.mp4"))
