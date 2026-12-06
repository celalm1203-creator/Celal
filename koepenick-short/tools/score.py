#!/usr/bin/env python3
"""Original background score for "Der Hauptmann von Köpenick" (Shorts), synthesised with numpy.
A small Prussian-style military band with a wink: snare, bass drum, cymbals, timpani, tuba,
trumpets/trombones, clarinet, bassoon, pizzicato strings and glockenspiel. Royalty-free (generated here).

  python3 score.py out.wav [--dur 40.4]

The sections follow the narration timing of this video (seconds):
  0.00 intro (snare roll, tutti hit at 2.0, sparkle for "Uniform")
  4.75 sneaky D-minor tiptoe march (Voigt, Trödler)
 12.92 full Bb-major march ("Trupp Soldaten", "Kommando", "gehorchen")
 20.90 G-minor heist ostinato (Köpenick, Rathaus, Kasse, Quittung)
 30.42 tension (timpani + tremolo), hit on "geschnappt"
 32.94 triumphant C-major march (lacht, Kaiser)
 36.31 soft build, final tutti chord after "Köpenickiade"
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from audio import SR, RNG, fft_filter, reverb, place, norm_peak, mtof, ks_pluck  # noqa: E402

NOTE = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}


def m(name):
    """'C#4' / 'Bb3' -> midi"""
    p, acc = NOTE[name[0]], 0
    rest = name[1:]
    while rest and rest[0] in '#b':
        acc += 1 if rest[0] == '#' else -1; rest = rest[1:]
    return 12 * (int(rest) + 1) + p + acc


def tax(d):
    return np.arange(int(d * SR)) / SR


def envelope(t, dur, a=0.01, d=0.12, s=0.7, r=0.08):
    e = np.minimum(1, t / a) * (s + (1 - s) * np.exp(-np.maximum(0, t - a) / d))
    return e * np.where(t > dur, np.exp(-(t - dur) / max(r / 4, 1e-3)), 1)


# ---------------------------------------------------------------- instruments
def brass(f, dur, bright=7.0, vel=1.0, a=0.025, s=0.75):
    t = tax(dur + 0.12)
    vib = 1 + 0.003 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, np.maximum(0, t - 0.15) / 0.2)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    b = bright * (0.35 + 0.65 * np.minimum(1, t / 0.05)) * (0.7 + 0.3 * vel)
    x = np.zeros_like(t)
    for h in range(1, min(16, int(9000 / f)) + 1):
        x += np.sin(h * ph) * np.exp(-(h - 1) / b) / h ** 0.25
    return x * envelope(t, dur, a, 0.12, s, 0.1) * vel


def tuba(f, dur, vel=1.0):
    return brass(f, dur, bright=2.6, vel=vel, a=0.02, s=0.6)


def reed(f, dur, vel=1.0, odd=True, bright=5.0):  # clarinet (odd) / bassoon (all harmonics)
    t = tax(dur + 0.1)
    vib = 1 + 0.002 * np.sin(2 * np.pi * 5.5 * t)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    x = np.zeros_like(t)
    hs = range(1, 14, 2) if odd else range(1, 12)
    for h in hs:
        if h * f > 9000: break
        x += np.sin(h * ph) * np.exp(-(h - 1) / bright) / h ** (0.6 if odd else 0.9)
    return x * envelope(t, dur, 0.015, 0.08, 0.65, 0.06) * vel


def pizz(f, vel=1.0, dur=0.45, seed=0):
    t = tax(dur)
    x = ks_pluck(f, dur, seed) if f > 60 else np.sin(2 * np.pi * f * t)
    x = fft_filter(x, hi=min(4000, f * 10))
    return norm_peak(x * np.exp(-t / 0.16), 1) * vel


def glock(f, vel=1.0):
    t = tax(1.6)
    x = sum(g * np.sin(2 * np.pi * f * k * t) * np.exp(-t / d) for k, g, d in ((1, 1, 0.9), (2.76, 0.35, 0.35), (5.40, 0.18, 0.15), (8.93, 0.08, 0.07)))
    return x * np.minimum(1, t / 0.002) * vel


def strings(freqs, dur, vel=1.0, trem=0.0, a=0.25):
    t = tax(dur + 0.3)
    x = np.zeros_like(t)
    for f in freqs:
        for dt, phs in ((1.0, 0.0), (1.004, 0.33), (0.996, 0.66)):
            p = f * dt * t + phs
            x += (2 * (p % 1) - 1)
    x = fft_filter(x, hi=max(freqs) * 5)
    am = 1 + trem * np.sin(2 * np.pi * 12.5 * t)
    return x * am * envelope(t, dur, a, 0.3, 0.9, 0.25) * vel / len(freqs)


def snare(vel=1.0, seed=0, short=False):
    d = 0.09 if short else 0.2
    t = tax(d)
    n = RNG(seed).standard_normal(len(t))
    x = fft_filter(n, lo=1500, hi=9000) * np.exp(-t / (0.025 if short else 0.07))
    x += 0.6 * np.sin(2 * np.pi * 185 * t) * np.exp(-t / 0.03)
    return x * vel


def kick(vel=1.0):
    t = tax(0.5)
    f = 48 + 70 * np.exp(-t / 0.04)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.22) * vel


def crash(vel=1.0, seed=3, d=1.6):
    t = tax(d)
    n = RNG(seed).standard_normal(len(t))
    x = fft_filter(n, lo=3200, hi=14000) * np.exp(-t / (d / 3.2)) + 0.4 * fft_filter(RNG(seed + 1).standard_normal(len(t)), bands=[(5200, 400, 1), (7800, 500, 0.7)]) * np.exp(-t / (d / 4))
    return x * np.minimum(1, t / 0.003) * vel


def timp(f, vel=1.0, seed=5):
    t = tax(1.4)
    x = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.7) + 0.45 * np.sin(2 * np.pi * f * 1.5 * t) * np.exp(-t / 0.4) + 0.25 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t / 0.3)
    x += 0.3 * fft_filter(RNG(seed).standard_normal(len(t)), hi=900) * np.exp(-t / 0.02)
    return x * vel


# ---------------------------------------------------------------- arrangement helpers
DUR = 40.4
for i, a in enumerate(sys.argv):
    if a == '--dur': DUR = float(sys.argv[i + 1])
N = int((DUR + 3) * SR)
bus = {k: np.zeros(N) for k in ('brass', 'wood', 'str', 'perc', 'glock')}


def put(b, x, t, g=1.0):
    if t < DUR + 0.5: place(bus[b], x * g, t)


CH = {  # chord tones (pitch classes as note names)
    'Cm': ['C', 'Eb', 'G'], 'C': ['C', 'E', 'G'], 'Dm': ['D', 'F', 'A'], 'A7': ['A', 'C#', 'E', 'G'], 'Gm': ['G', 'Bb', 'D'],
    'Bb': ['Bb', 'D', 'F'], 'F7': ['F', 'A', 'C', 'Eb'], 'Eb': ['Eb', 'G', 'Bb'], 'D7': ['D', 'F#', 'A', 'C'], 'G7': ['G', 'B', 'D', 'F'], 'F': ['F', 'A', 'C'],
}


def chord_notes(ch, octv):
    return [m(n + str(octv)) for n in CH[ch]]


def melody(b, t0, bar, grid, notes, inst, g=1.0, octave=0):
    """notes per bar: list of (slot, name, slots). grid = seconds per slot."""
    for k, bar_notes in enumerate(notes):
        for slot, name, ln in bar_notes:
            f = mtof(m(name) + 12 * octave); t = t0 + k * bar + slot * grid; d = ln * grid * 0.9
            put(b, inst(f, d), t, g)


# =============================================================== 0.00 INTRO
roll_end = 1.92
for k in range(int(roll_end / 0.0625)):
    t = 0.04 + k * 0.0625
    put('perc', snare(0.12 + 0.5 * (t / roll_end) ** 1.5, seed=k, short=True), t)
put('perc', timp(mtof(m('C2')), 0.7), 0.02)
put('str', strings([mtof(m('C2')), mtof(m('G2'))], 1.9, 0.5, trem=0.6, a=0.6), 0.02)
for nn in ('C4', 'Eb4', 'G4', 'C5'): put('brass', brass(mtof(m(nn)), 0.42, vel=1.0), 2.0, 0.55)
put('brass', tuba(mtof(m('C2')), 0.5), 2.0, 1.0)
put('perc', kick(1.0), 2.0); put('perc', crash(0.7), 2.0); put('perc', timp(mtof(m('C2')), 1.0), 2.0)
for k, nn in enumerate(('G5', 'Bb5', 'Eb6', 'G6', 'Bb6', 'Eb7')): put('glock', glock(mtof(m(nn)), 0.8 - k * 0.06), 2.86 + k * 0.11)
put('str', strings([mtof(m(n)) for n in ('Eb3', 'G3', 'Bb3', 'Eb4')], 1.75, 0.45, a=0.4), 2.82)
for k, nn in enumerate(('Bb6', 'G6', 'Eb7')): put('glock', glock(mtof(m(nn)), 0.5), 3.95 + k * 0.16)
put('perc', snare(0.35, 7, True), 4.5); put('perc', snare(0.5, 8, True), 4.62)

# =============================================================== 4.75 SNEAKY TIPTOE (D minor)
t0, BAR = 4.75, 1.0
prog = ['Dm', 'Dm', 'A7', 'Dm', 'Gm', 'Dm', 'A7', 'Dm']
roots = ['D2', 'D2', 'A1', 'D2', 'G1', 'D2', 'A1', 'D2']
for k, (ch, rt) in enumerate(zip(prog, roots)):
    tb = t0 + k * BAR
    r = m(rt) + 12
    put('str', pizz(mtof(r), 0.9, seed=k), tb)
    put('str', pizz(mtof(r + 7), 0.75, seed=k + 20), tb + 0.5)
    for s, oc in ((0.25, 3), (0.75, 3)):
        for j, nn in enumerate(chord_notes(ch, oc)[:3]): put('str', pizz(mtof(nn + 12), 0.35, seed=k * 7 + j), tb + s)
    put('perc', snare(0.18, 30 + k, True), tb + 0.5)
mel = [
    [(0, 'D4', 1), (2, 'F4', 1), (3, 'A4', 1)],
    [(0, 'Bb4', 2), (2, 'A4', 1), (3, 'F4', 1)],
    [(0, 'E4', 1), (1, 'G4', 1), (2, 'A4', 1), (3, 'G4', 1)],
    [(0, 'F4', 2), (2, 'D4', 2)],
    [(0, 'G4', 1), (1, 'Bb4', 1), (2, 'D5', 2)],
    [(0, 'C#5', 1), (1, 'D5', 1), (2, 'A4', 2)],
    [(0, 'G4', 1), (1, 'F4', 1), (2, 'E4', 1), (3, 'C#4', 1)],
    [(0, 'D4', 2)],
]
melody('wood', t0, BAR, 0.25, mel, lambda f, d: reed(f, min(d, 0.16), 0.9, odd=True), 0.55)
melody('wood', t0, BAR, 0.25, mel, lambda f, d: reed(f, min(d, 0.16), 0.8, odd=False, bright=4), 0.35, octave=-1)
for k, nn in enumerate(('D6', 'F6', 'A6', 'D7')): put('glock', glock(mtof(m(nn)), 0.6), 11.25 + k * 0.09)  # "Hauptmannsuniform"
for k in range(6): put('perc', snare(0.25 + k * 0.08, 40 + k, True), 12.5 + k * 0.07)  # fill into the march

# =============================================================== 12.92 FULL MARCH (Bb major)
t0 = 12.92
prog = ['Bb', 'Bb', 'F7', 'Bb', 'Eb', 'Bb', 'F7', 'Bb']
roots = ['Bb1', 'Bb1', 'F1', 'Bb1', 'Eb2', 'Bb1', 'F1', 'Bb1']
for k, (ch, rt) in enumerate(zip(prog, roots)):
    tb = t0 + k * BAR; r = m(rt)
    put('brass', tuba(mtof(r), 0.32, 1.0), tb, 0.9)
    put('brass', tuba(mtof(r + 7 if ch != 'Eb' else r + 7), 0.32, 0.9), tb + 0.5, 0.8)
    for s in (0.25, 0.75):
        for nn in chord_notes(ch, 4)[:3]: put('brass', brass(mtof(nn - 12), 0.13, bright=4, vel=0.6), tb + s, 0.22)
    put('perc', kick(0.9), tb)
    for j, v in enumerate((1.0, 0.35, 0.7, 0.35, 0.9, 0.35, 0.6, 0.45)): put('perc', snare(v * 0.55, 60 + k * 8 + j, j % 2 == 1), tb + j * 0.125)
    if k in (0, 3, 4): put('perc', crash(0.55 if k != 3 else 0.8, 70 + k), tb)
put('perc', timp(mtof(m('Bb1')), 1.0), t0 + 3 * BAR); put('perc', timp(mtof(m('F2')), 0.8), t0 + 3 * BAR + 0.25)  # "Kommando"
mel = [
    [(0, 'F4', 3), (3, 'F4', 1), (4, 'Bb4', 3), (7, 'D5', 1)],
    [(0, 'F5', 4), (4, 'D5', 2), (6, 'Bb4', 2)],
    [(0, 'C5', 3), (3, 'C5', 1), (4, 'Eb5', 3), (7, 'C5', 1)],
    [(0, 'D5', 6), (6, 'F4', 2)],
    [(0, 'G4', 3), (3, 'Bb4', 1), (4, 'Eb5', 3), (7, 'G5', 1)],
    [(0, 'F5', 3), (3, 'D5', 1), (4, 'Bb4', 4)],
    [(0, 'A4', 2), (2, 'C5', 2), (4, 'Eb5', 2), (6, 'A4', 2)],
    [(0, 'Bb4', 4)],
]
melody('brass', t0, BAR, 0.125, mel, lambda f, d: brass(f, d, bright=8, vel=0.95), 0.5)
melody('brass', t0, BAR, 0.125, mel, lambda f, d: brass(f, d, bright=5, vel=0.8), 0.3, octave=-1)
melody('glock', t0, BAR, 0.125, mel[4:7], lambda f, d: glock(f, 0.45), 0.6, octave=1)

# =============================================================== 20.90 HEIST OSTINATO (G minor)
t0 = 20.90
prog = ['Gm', 'Gm', 'Cm', 'D7', 'Gm', 'Gm', 'Eb', 'D7', 'Gm', 'D7']
roots = ['G2', 'G2', 'C3', 'D3', 'G2', 'G2', 'Eb3', 'D3', 'G2', 'D3']
for k, (ch, rt) in enumerate(zip(prog, roots)):
    tb = t0 + k * BAR; r = m(rt); light = k >= 7
    for j, iv in enumerate((0, 7, 12, 7)):
        put('str', pizz(mtof(r + iv), 0.9, seed=100 + k * 4 + j), tb + j * 0.25, 0.8 if not light else 0.55)
        put('wood', reed(mtof(r + iv - 12), 0.12, 0.8, odd=False, bright=3.5), tb + j * 0.25, 0.3 if not light else 0.18)
    for j in range(8): put('perc', snare((0.32 if j in (2, 6) else 0.12) * (0.7 if light else 1), 200 + k * 8 + j, True), tb + j * 0.125)
    if not light: put('perc', kick(0.6), tb)
mot = [
    [(0, 'G4', 1), (2, 'Bb4', 1), (4, 'D5', 1), (6, 'Bb4', 1)],
    [(0, 'A4', 1), (2, 'Bb4', 1), (4, 'G4', 2)],
    [(0, 'Eb5', 1), (2, 'D5', 1), (4, 'C5', 1), (6, 'Bb4', 1)],
    [(0, 'A4', 2), (2, 'F#4', 2), (4, 'D4', 2)],
]
melody('wood', t0, BAR, 0.125, mot + mot, lambda f, d: reed(f, min(d, 0.14), 0.9), 0.5)
melody('wood', t0 + 8 * BAR, BAR, 0.125, [mot[0], mot[3]], lambda f, d: reed(f, min(d, 0.12), 0.7), 0.35)
for nn in ('G3', 'Bb3', 'D4'): put('brass', brass(mtof(m(nn)), 0.3, vel=1.0), 22.66, 0.4)  # "besetzt das Rathaus"
put('brass', tuba(mtof(m('G1')), 0.35), 22.66, 0.9); put('perc', crash(0.5, 81), 22.66)
for nn in ('F3', 'Ab3', 'D4'): put('brass', brass(mtof(m(nn)), 0.25, vel=0.9), 24.9, 0.3)  # "verhaften"
for k, nn in enumerate(('Eb6', 'G6', 'Bb6', 'Eb7', 'G7', 'Bb7')): put('glock', glock(mtof(m(nn)), 0.7), 26.75 + k * 0.07)  # Stadtkasse
for k, nn in enumerate(('G6', 'Bb6', 'D7')): put('glock', glock(mtof(m(nn)), 0.4), 29.2 + k * 0.1)  # signature

# =============================================================== 30.42 TENSION -> "geschnappt"
put('perc', timp(mtof(m('D2')), 0.7), 30.55); put('perc', timp(mtof(m('D2')), 0.8), 31.05)
put('str', strings([mtof(m('D2')), mtof(m('Ab2'))], 1.25, 0.6, trem=0.7, a=0.8), 30.5)
for nn in ('D3', 'F3', 'Ab3', 'B3'): put('brass', brass(mtof(m(nn)), 0.5, bright=5, vel=1.0), 31.72, 0.45)
put('brass', tuba(mtof(m('D1')), 0.6), 31.72, 1.0); put('perc', kick(1.0), 31.72); put('perc', timp(mtof(m('D2')), 1.0), 31.72); put('perc', crash(0.5, 90, 1.0), 31.72)

# =============================================================== 32.94 TRIUMPH (C major)
t0 = 32.94
prog = ['C', 'C', 'G7', 'C']
for k, ch in enumerate(prog):
    tb = t0 + k * BAR; r = m({'C': 'C2', 'G7': 'G1'}[ch])
    put('brass', tuba(mtof(r), 0.32), tb, 0.9); put('brass', tuba(mtof(r + 7), 0.32, 0.9), tb + 0.5, 0.8)
    for s in (0.25, 0.75):
        for nn in chord_notes(ch, 4)[:3]: put('brass', brass(mtof(nn - 12), 0.13, bright=4, vel=0.6), tb + s, 0.22)
    put('perc', kick(0.9), tb)
    for j, v in enumerate((1.0, 0.35, 0.7, 0.35, 0.9, 0.35, 0.6, 0.45)): put('perc', snare(v * 0.55, 300 + k * 8 + j, j % 2 == 1), tb + j * 0.125)
put('perc', crash(0.7, 91), t0); put('perc', crash(0.6, 92), t0 + 3 * BAR)
mel = [
    [(0, 'G4', 3), (3, 'G4', 1), (4, 'C5', 3), (7, 'E5', 1)],
    [(0, 'G5', 4), (4, 'E5', 2), (6, 'C5', 2)],
    [(0, 'D5', 1), (1, 'D5', 1), (2, 'D5', 1), (4, 'F5', 3), (7, 'D5', 1)],  # little fanfare for the Kaiser
    [(0, 'C5', 3)],
]
melody('brass', t0, BAR, 0.125, mel, lambda f, d: brass(f, d, bright=9, vel=1.0), 0.5)
melody('brass', t0, BAR, 0.125, mel, lambda f, d: brass(f, d, bright=5, vel=0.8), 0.3, octave=-1)
melody('glock', t0, BAR, 0.125, mel[:2], lambda f, d: glock(f, 0.45), 0.5, octave=1)

# =============================================================== 36.31 SOFT BUILD -> final chord
t0 = 36.31
prog = ['F', 'C', 'G7', 'G7']
for k, ch in enumerate(prog):
    tb = t0 + k * 0.9
    r = m({'F': 'F2', 'C': 'C3', 'G7': 'G2'}[ch])
    put('str', pizz(mtof(r), 0.8, seed=400 + k), tb, 0.7); put('str', pizz(mtof(r + 7), 0.7, seed=420 + k), tb + 0.45, 0.6)
    put('str', strings([mtof(n) for n in chord_notes(ch, 3)], 0.95, 0.35, a=0.3), tb)
for k, nn in enumerate(('E5', 'G5', 'C6', 'D6', 'F6', 'G6')): put('glock', glock(mtof(m(nn)), 0.35), 36.5 + k * 0.42)
roll_s, roll_e = 38.55, 39.8
for k in range(int((roll_e - roll_s) / 0.0625)):
    t = roll_s + k * 0.0625
    put('perc', snare(0.08 + 0.4 * ((t - roll_s) / (roll_e - roll_s)) ** 2, 500 + k, True), t)
FIN = 39.86
for nn in ('C4', 'E4', 'G4', 'C5', 'E5'): put('brass', brass(mtof(m(nn)), 0.42, bright=9, vel=1.0), FIN, 0.45)
put('brass', tuba(mtof(m('C2')), 0.45), FIN, 1.0); put('perc', kick(1.0), FIN); put('perc', crash(0.8, 99), FIN); put('perc', timp(mtof(m('C2')), 1.0), FIN)
put('glock', glock(mtof(m('C7')), 0.6), FIN)

# ---------------------------------------------------------------- mixdown
levels = {'brass': 1.0, 'wood': 0.9, 'str': 0.45, 'perc': 0.55, 'glock': 0.35}
mix = sum(bus[k] * g for k, g in levels.items())
mix = fft_filter(mix, lo=35)
mix = reverb(mix, 1.6, 0.18, 4500, 7)[:N]
# section levels (dB RMS): soft under storytelling, louder for the march / triumph and the hits
SECT = [(0.0, 1.95, -10), (1.95, 2.80, -3), (2.80, 4.75, -11), (4.75, 12.92, -10), (12.92, 20.90, -5), (20.90, 28.0, -8),
        (28.0, 30.42, -11), (30.42, 31.70, -12), (31.70, 32.94, -6), (32.94, 36.31, -5), (36.31, 39.82, -11), (39.82, DUR + 3, -6)]
gain = np.ones(N)
for a0, a1, db_ in SECT:
    i0, i1 = int(a0 * SR), min(N, int(a1 * SR))
    seg = mix[i0:i1]
    rms = np.sqrt(np.mean(seg ** 2)) if len(seg) else 0
    if rms > 0: gain[i0:i1] = 10 ** (db_ / 20) / rms
k = int(0.03 * SR); gain = np.convolve(gain, np.ones(k) / k, mode='same')
mix = mix * gain
mix = mix[: int(DUR * SR)]
fo = int(0.25 * SR); mix[-fo:] *= np.linspace(1, 0, fo)
mix = np.tanh(norm_peak(mix, 1.0) * 1.3) / np.tanh(1.3)
pcm = (np.clip(mix, -1, 1) * 0.89 * 32767).astype(np.int16)
import wave  # noqa: E402
out = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else 'music.wav'
with wave.open(out, 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print(f'score: {out} ({DUR:.1f} s)')
