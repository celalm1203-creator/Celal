#!/usr/bin/env python3
"""Procedural sound effects, soft music beds and the final mix.

Everything is synthesised with numpy (no sample library needed), so it runs offline.

Usage:
  python3 audio.py mix plan.json voice.mp3 out.wav     # build the full soundtrack
  python3 audio.py demo out_dir                        # write every effect as a wav to listen to
  python3 audio.py list                                # print effect and mood names

plan.json (written by render.js):
  {"duration": 123.4,
   "events": [{"t": 3.2, "name": "sword_clash", "gain": -20}, ...],      # one-shots
   "beds":   [{"from": 0, "to": 8.5, "name": "wind", "gain": -34}, ...],  # loops / ambience
   "music":  [{"from": 0, "to": 30, "mood": "mystery", "gain": -36}],
   "sfxLevel": 0, "musicLevel": 0, "duck": 0.6}
Gains are dB. One-shots are peak-normalised before gain, beds and music RMS-normalised.
"""
import json, os, subprocess, sys, hashlib
import numpy as np

SR = 44100
RNG = np.random.default_rng


# ---------------------------------------------------------------- helpers
def t_axis(dur):
    return np.arange(int(dur * SR)) / SR


def norm_peak(x, peak=1.0):
    m = np.max(np.abs(x)) if len(x) else 0
    return x * (peak / m) if m > 0 else x


def norm_rms(x, rms=0.1):
    r = np.sqrt(np.mean(x ** 2)) if len(x) else 0
    return x * (rms / r) if r > 0 else x


def fft_filter(x, lo=None, hi=None, bands=None, tilt=0.0):
    """Zero-phase FFT filter. lo/hi are soft high-/low-pass corners in Hz.
    bands: list of (centre, width, gain) gaussian peaks (formants)."""
    n = len(x)
    if n == 0:
        return x
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    g = np.ones_like(f)
    if lo:
        g *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4)
    if hi:
        g *= 1 / (1 + (f / hi) ** 4)
    if bands:
        b = np.zeros_like(f)
        for c, w, gain in bands:
            b += gain * np.exp(-0.5 * ((f - c) / w) ** 2)
        g *= b + 0.02
    if tilt:
        g *= (np.maximum(f, 20) / 1000.0) ** tilt
    return np.fft.irfft(X * g, n)


def env_ad(n, a=0.005, d=0.3, curve=1.0):
    """attack (s) then exponential decay with time-constant d (s)."""
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / max(d, 1e-4) * curve)
    return e


def fade(x, fi=0.01, fo=0.05):
    n = len(x)
    a, b = min(n, int(fi * SR)), min(n, int(fo * SR))
    if a:
        x[:a] *= np.linspace(0, 1, a)
    if b:
        x[-b:] *= np.linspace(1, 0, b)
    return x


def reverb(x, secs=1.2, mix=0.25, damp=3000, seed=1):
    n = int(secs * SR)
    r = RNG(seed)
    ir = r.standard_normal(n) * np.exp(-np.arange(n) / SR / (secs / 6.0))
    ir = fft_filter(ir, hi=damp)
    ir[:int(0.012 * SR)] = 0
    ir = norm_peak(ir, 1) * 0.5
    L = len(x) + n
    N = 1 << (L - 1).bit_length()
    wet = np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(ir, N), N)[:L]
    out = np.zeros(L)
    out[:len(x)] += x
    wet = norm_rms(wet, np.sqrt(np.mean(x ** 2)) + 1e-9)
    return out * (1 - mix) + wet * mix


def place(buf, x, start):
    i = int(start * SR)
    if i >= len(buf) or i + len(x) <= 0:
        return
    if i < 0:
        x, i = x[-i:], 0
    j = min(len(buf), i + len(x))
    buf[i:j] += x[: j - i]


def saw(f, t, phase=0):
    p = np.cumsum(f / SR) if np.ndim(f) else f * t
    return 2 * ((p + phase) % 1) - 1


def sine(f, t):
    p = np.cumsum(f / SR) if np.ndim(f) else f * t
    return np.sin(2 * np.pi * p)


def noise(n, seed):
    return RNG(seed).standard_normal(n)


# ---------------------------------------------------------------- one-shots
def sword_clash(seed=0, dur=1.4):
    r = RNG(seed)
    n = int(dur * SR); t = np.arange(n) / SR
    x = np.zeros(n)
    base = r.uniform(1500, 2300)
    for k, ratio in enumerate([1, 1.47, 2.09, 2.56, 3.2, 3.9, 4.6, 5.7]):
        f = base * ratio * r.uniform(0.98, 1.02)
        x += np.sin(2 * np.pi * f * t + r.uniform(0, 6)) * np.exp(-t / r.uniform(0.12, 0.6)) / (1 + 0.3 * k)
    tr = fft_filter(noise(n, seed + 7), lo=2500) * env_ad(n, 0.0005, 0.012)
    x = norm_peak(x) * 0.6 + norm_peak(tr) * 0.9
    return reverb(fade(x, 0, 0.1), 0.9, 0.2, 6000, seed)


def sword_draw(seed=0):
    n = int(0.9 * SR); t = np.arange(n) / SR
    nz = noise(n, seed)
    out = np.zeros(n)
    seg = 2048
    for i in range(0, n, seg):
        c = 1800 + 5000 * (i / n)
        out[i:i + seg] = fft_filter(nz[i:i + seg], bands=[(c, 900, 1), (c * 1.6, 1200, 0.5)])
    amp = np.clip(t / 0.55, 0, 1) ** 1.5 * (t < 0.6) + (t >= 0.6) * np.exp(-(t - 0.6) / 0.05)
    ring = sum(np.sin(2 * np.pi * f * t) for f in (3100, 4520, 6100)) * np.exp(-np.maximum(0, t - 0.58) / 0.25) * (t > 0.58)
    return reverb(norm_peak(out * amp) + 0.35 * norm_peak(ring), 0.7, 0.18, 7000, seed)


def whoosh(seed=0, dur=0.55, lo=250, hi=1600):
    n = int(dur * SR); t = np.arange(n) / SR
    nz = noise(n, seed); out = np.zeros(n); seg = 1024
    for i in range(0, n, seg):
        p = i / n
        c = lo + (hi - lo) * np.sin(np.pi * p)
        out[i:i + seg] = fft_filter(nz[i:i + seg], bands=[(c, c * 0.5, 1)])
    return norm_peak(out * np.sin(np.pi * t / dur) ** 2)


def thunk(seed=0):
    n = int(0.15 * SR); t = np.arange(n) / SR
    return norm_peak(np.sin(2 * np.pi * (180 - 400 * t) * t) * np.exp(-t / 0.03) + 0.3 * fft_filter(noise(n, seed), hi=900) * np.exp(-t / 0.02))


def arrow(seed=0):
    w = whoosh(seed, 0.28, 900, 3800)
    out = np.zeros(int(0.45 * SR)); out[:len(w)] += w; place(out, 0.4 * thunk(seed), 0.27)
    return norm_peak(out)


def arrows_volley(seed=0):
    r = RNG(seed); out = np.zeros(int(2.4 * SR))
    for k in range(14):
        place(out, arrow(seed + k) * r.uniform(0.3, 0.9), r.uniform(0, 1.6))
    return norm_peak(reverb(out, 1.0, 0.2, 5000, seed))


def impact(seed=0):
    n = int(2.2 * SR); t = np.arange(n) / SR
    body = np.sin(2 * np.pi * np.cumsum(45 + 70 * np.exp(-t / 0.08)) / SR) * np.exp(-t / 0.6)
    nz = fft_filter(noise(n, seed), hi=500) * np.exp(-t / 0.15)
    return reverb(norm_peak(body) + 0.5 * norm_peak(nz), 2.0, 0.3, 1500, seed)


def drum(seed=0, f0=62):
    n = int(1.0 * SR); t = np.arange(n) / SR
    body = np.sin(2 * np.pi * np.cumsum(f0 + 40 * np.exp(-t / 0.04)) / SR) * np.exp(-t / 0.35)
    skin = fft_filter(noise(n, seed), hi=700) * np.exp(-t / 0.05)
    return reverb(norm_peak(body + 0.4 * norm_peak(skin)), 1.2, 0.2, 2000, seed)


def horn(seed=0, f=98, dur=2.4):
    n = int(dur * SR); t = np.arange(n) / SR
    fr = f * (1 + 0.006 * np.sin(2 * np.pi * 5 * t)) * (1 + 0.03 * np.exp(-t / 0.2))
    x = saw(fr, t) + 0.5 * saw(fr * 2.003, t)
    x = fft_filter(x, hi=1400)
    a = np.minimum(1, t / 0.35) * np.minimum(1, (dur - t) / 0.5)
    return reverb(norm_peak(x * a), 2.2, 0.35, 2500, seed)


def fanfare(seed=0):
    out = np.zeros(int(3.2 * SR))
    for i, (st, f, d) in enumerate([(0, 392, .22), (.25, 392, .22), (.5, 523, .3), (.85, 659, .3), (1.2, 784, 1.4)]):
        n = int(d * SR); t = np.arange(n) / SR
        x = fft_filter(saw(f, t) + 0.4 * saw(2 * f, t), hi=2500) * np.minimum(1, t / 0.03) * np.minimum(1, (d - t) / 0.08)
        place(out, x, st)
    return reverb(norm_peak(out), 1.8, 0.3, 4000, seed)


def bell(seed=0, f=196):
    n = int(5 * SR); t = np.arange(n) / SR
    x = sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t / d) for m, a, d in
            [(0.5, .6, 3.5), (1, 1, 2.8), (1.19, .5, 2), (1.5, .4, 1.6), (2, .45, 1.3), (2.5, .25, .9), (3, .2, .7)])
    return reverb(norm_peak(x), 2.5, 0.3, 5000, seed)


def cannon(seed=0, far=False):
    n = int(3.0 * SR); t = np.arange(n) / SR
    nz = fft_filter(noise(n, seed), hi=260 if far else 600) * np.exp(-t / (0.35 if far else 0.25))
    sub = np.sin(2 * np.pi * np.cumsum(38 + 60 * np.exp(-t / 0.05)) / SR) * np.exp(-t / 0.5)
    crack = fft_filter(noise(n, seed + 1), lo=1500) * np.exp(-t / 0.008) * (0.1 if far else 0.6)
    return reverb(norm_peak(norm_peak(nz) + 0.8 * norm_peak(sub) + crack), 2.8, 0.45 if far else 0.3, 1200, seed)


def explosion(seed=0):
    n = int(4.0 * SR); t = np.arange(n) / SR
    r = RNG(seed)
    nz = fft_filter(noise(n, seed), hi=900) * np.exp(-t / 0.6)
    deb = np.zeros(n)
    for _ in range(60):
        place(deb, fft_filter(noise(1500, r.integers(1e9)), lo=1500) * np.exp(-np.arange(1500) / SR / 0.004) * r.uniform(.05, .3), r.uniform(0.1, 2.5))
    sub = np.sin(2 * np.pi * np.cumsum(30 + 50 * np.exp(-t / 0.1)) / SR) * np.exp(-t / 0.8)
    return reverb(norm_peak(norm_peak(nz) + sub * 0.8 + deb), 2.5, 0.35, 1500, seed)


def gunshot(seed=0):
    n = int(1.2 * SR); t = np.arange(n) / SR
    crack = fft_filter(noise(n, seed), lo=1200) * np.exp(-t / 0.006)
    body = fft_filter(noise(n, seed + 3), hi=1500) * np.exp(-t / 0.05)
    x = norm_peak(crack) + 0.7 * norm_peak(body)
    return reverb(x, 1.6, 0.35, 3000, seed)


def machine_gun(seed=0, dur=1.6, rate=11):
    out = np.zeros(int((dur + 1.4) * SR)); r = RNG(seed)
    for k in range(int(dur * rate)):
        place(out, gunshot(seed + k)[: int(0.35 * SR)] * r.uniform(.7, 1), k / rate + r.uniform(0, 0.008))
    return norm_peak(reverb(out, 1.2, 0.2, 3000, seed))


def pop(seed=0):
    n = int(0.09 * SR); t = np.arange(n) / SR
    return norm_peak(np.sin(2 * np.pi * np.cumsum(500 + 700 * t / 0.09) / SR) * np.sin(np.pi * t / 0.09) ** 2)


def tick(seed=0):
    n = int(0.03 * SR); t = np.arange(n) / SR
    return norm_peak(fft_filter(noise(n, seed), lo=2500, hi=7000) * np.exp(-t / 0.004))


def paper(seed=0):
    n = int(0.5 * SR); r = RNG(seed); out = np.zeros(n)
    for _ in range(25):
        place(out, fft_filter(noise(800, r.integers(1e9)), lo=2000, hi=8000) * np.exp(-np.arange(800) / SR / 0.006) * r.uniform(.2, 1), r.uniform(0, 0.4))
    return norm_peak(out)


def heartbeat(seed=0):
    out = np.zeros(int(1.2 * SR))
    for st, a in ((0, 1), (0.22, .7)):
        n = int(.25 * SR); t = np.arange(n) / SR
        place(out, a * np.sin(2 * np.pi * 50 * t) * np.exp(-t / .06), st)
    return norm_peak(out)


def scream(seed=0):
    """single distant battle cry"""
    r = RNG(seed); d = r.uniform(0.7, 1.3)
    n = int(d * SR); t = np.arange(n) / SR
    f0 = r.uniform(160, 260) * (1 + 0.15 * np.sin(np.pi * t / d)) * (1 + 0.01 * np.sin(2 * np.pi * 6 * t))
    src = saw(f0, t) + 0.3 * noise(n, seed)
    vow = [(750, 120, 1), (1200, 150, .8), (2600, 250, .3)] if r.random() < .5 else [(550, 100, 1), (900, 130, .8), (2500, 250, .3)]
    x = fft_filter(src, bands=vow, hi=4000) * np.sin(np.pi * t / d) ** 0.7
    return norm_peak(x)


ONESHOTS = {
    "sword_clash": sword_clash, "sword_draw": sword_draw, "whoosh": whoosh, "arrow": arrow,
    "arrows_volley": arrows_volley, "impact": impact, "drum": drum, "horn": horn, "fanfare": fanfare,
    "bell": bell, "cannon": cannon, "cannon_far": lambda s=0: cannon(s, True), "explosion": explosion,
    "gunshot": gunshot, "machine_gun": machine_gun, "pop": pop, "tick": tick, "paper": paper,
    "heartbeat": heartbeat, "battle_cry": scream, "thunk": thunk,
}


# ---------------------------------------------------------------- beds (any length)
def bed_wind(dur, seed=0):
    n = int(dur * SR); t = np.arange(n) / SR
    nz = noise(n, seed); out = np.zeros(n); seg = 4096
    for i in range(0, n, seg):
        c = 350 + 250 * np.sin(2 * np.pi * 0.07 * i / SR + seed)
        out[i:i + seg] = fft_filter(nz[i:i + seg], bands=[(c, 180, 1)], hi=1500)
    amp = 0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * t + seed) * np.sin(2 * np.pi * 0.043 * t)
    return out * amp


def bed_rumble(dur, seed=0):
    n = int(dur * SR); t = np.arange(n) / SR
    return fft_filter(noise(n, seed), hi=160) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.2 * t))


def bed_crowd(dur, seed=0, shouty=False):
    n = int(dur * SR); r = RNG(seed); out = np.zeros(n)
    base = fft_filter(noise(n, seed), bands=[(500, 200, 1), (1500, 400, .5)], hi=3000)
    t = np.arange(n) / SR
    out += base * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 2.7 * t + 3 * np.sin(2 * np.pi * 0.3 * t))))
    k = int(dur * (3 if shouty else 0.8))
    for i in range(k):
        place(out, scream(seed * 1000 + i) * r.uniform(.3, 1) * (3 if shouty else 1), r.uniform(0, dur))
    return reverb(out, 1.5, 0.3, 3000, seed)[:n]


def bed_battle(dur, seed=0):
    n = int(dur * SR); r = RNG(seed)
    out = norm_rms(bed_crowd(dur, seed, True), 0.1) + norm_rms(bed_rumble(dur, seed + 1), 0.08)
    for i in range(int(dur * 2.2)):
        c = sword_clash(seed * 100 + i)[: int(0.5 * SR)]
        c = c * np.exp(-np.arange(len(c)) / SR / 0.09)  # short, dry hits so the bed does not ring
        place(out, c * r.uniform(0.04, 0.22), r.uniform(0, dur))
    for i in range(int(dur * 0.3)):
        place(out, drum(seed + i) * 0.15, r.uniform(0, dur))
    return out[:n]


def bed_gallop(dur, seed=0, horses=3):
    n = int(dur * SR); r = RNG(seed); out = np.zeros(n)
    hit_n = int(0.12 * SR); th = np.arange(hit_n) / SR
    for h in range(horses):
        per = r.uniform(0.38, 0.46); off = r.uniform(0, per); tt = off
        while tt < dur:
            for dt in (0, 0.07, 0.15):
                hit = fft_filter(noise(hit_n, r.integers(1e9)), hi=500) * np.exp(-th / 0.03) + np.sin(2 * np.pi * 90 * th) * np.exp(-th / 0.04)
                place(out, hit * r.uniform(.5, 1), tt + dt)
            tt += per
    return out


def bed_march(dur, seed=0):
    n = int(dur * SR); r = RNG(seed); out = np.zeros(n)
    hn = int(0.1 * SR); th = np.arange(hn) / SR; tt = 0
    while tt < dur:
        for _ in range(8):
            step = fft_filter(noise(hn, r.integers(1e9)), lo=150, hi=1800) * np.exp(-th / 0.025)
            place(out, step * r.uniform(.3, 1), tt + r.normal(0, 0.03))
        tt += 0.55
    return reverb(out, 0.8, 0.2, 3000, seed)[:n]


def bed_fire(dur, seed=0):
    n = int(dur * SR); r = RNG(seed)
    out = fft_filter(noise(n, seed), hi=900) * 0.3
    for _ in range(int(dur * 25)):
        m = int(0.004 * SR)
        place(out, fft_filter(noise(m, r.integers(1e9)), lo=1500) * r.uniform(.2, 1.5), r.uniform(0, dur))
    return out


def bed_sea(dur, seed=0):
    n = int(dur * SR); t = np.arange(n) / SR
    sw = 0.5 + 0.5 * np.sin(2 * np.pi * 0.12 * t + seed) ** 2
    return fft_filter(noise(n, seed), hi=1200) * sw + 0.3 * fft_filter(noise(n, seed + 1), lo=2000, hi=6000) * sw ** 3


def bed_artillery(dur, seed=0):
    n = int(dur * SR); r = RNG(seed)
    out = norm_rms(bed_rumble(dur, seed), 0.05)
    tt = r.uniform(0, 1.5)
    while tt < dur:
        place(out, cannon(r.integers(1e6), True) * r.uniform(.2, .6), tt); tt += r.uniform(1.2, 3.5)
    tt = r.uniform(0, 2)
    while tt < dur:
        place(out, machine_gun(r.integers(1e6), r.uniform(.6, 1.5)) * 0.12, tt); tt += r.uniform(3, 7)
    return out[:n]


def bed_engine(dur, seed=0, f=42):
    n = int(dur * SR); t = np.arange(n) / SR
    fr = f * (1 + 0.03 * np.sin(2 * np.pi * 0.3 * t))
    x = fft_filter(saw(fr, t) + 0.5 * saw(fr * 1.5, t), hi=400) + 0.3 * fft_filter(noise(n, seed), hi=300)
    return x


def bed_plane(dur, seed=0):
    n = int(dur * SR); t = np.arange(n) / SR
    fr = 95 * (1 + 0.04 * np.sin(2 * np.pi * 0.08 * t))
    return fft_filter(saw(fr, t) + 0.6 * saw(fr * 2.02, t), hi=900) + 0.4 * fft_filter(noise(n, seed), bands=[(500, 300, 1)])


def bed_city(dur, seed=0):
    return norm_rms(bed_crowd(dur, seed), 0.1) * 0.7 + norm_rms(bed_wind(dur, seed + 4), 0.1) * 0.3


def bed_drums(dur, seed=0, bpm=84):
    n = int(dur * SR); out = np.zeros(n); beat = 60 / bpm; k = 0; tt = 0
    pat = [1, 0, 0.5, 0, 1, 0.4, 0.6, 0]
    while tt < dur:
        a = pat[k % len(pat)]
        if a: place(out, drum(seed + k, 58 if a == 1 else 75) * a, tt)
        tt += beat / 2; k += 1
    return out[:n]


BEDS = {
    "wind": bed_wind, "rumble": bed_rumble, "crowd": bed_crowd, "battle": bed_battle, "gallop": bed_gallop,
    "march": bed_march, "fire": bed_fire, "sea": bed_sea, "artillery": bed_artillery, "engine": bed_engine,
    "tank": lambda d, s=0: bed_engine(d, s, 35), "plane": bed_plane, "city": bed_city, "war_drums": bed_drums,
    "camp": lambda d, s=0: norm_rms(bed_fire(d, s), .1) * .5 + norm_rms(bed_crowd(d, s + 1), .1) * .6 + norm_rms(bed_wind(d, s + 2), .1) * .3,
}


# ---------------------------------------------------------------- extra one-shots / beds for this project
def thunder(seed=0):
    n = int(3.5 * SR); r = RNG(seed)
    x = fft_filter(noise(n, seed), hi=220) * env_ad(n, 0.02, 3.2, 1.6)
    crack = fft_filter(noise(int(0.25 * SR), seed + 3), lo=400, hi=3000) * env_ad(int(0.25 * SR), 0.002, 0.2)
    place(x, crack * 0.6, 0.03)
    return reverb(x, 1.6, 0.3)


def coins(seed=0):
    r = RNG(seed); out = np.zeros(int(1.2 * SR))
    for i in range(14):
        m = int(0.12 * SR); t = np.arange(m) / SR; f = r.uniform(2600, 4800)
        place(out, np.sin(2 * np.pi * f * t) * np.exp(-t * 40) * r.uniform(.3, 1), r.uniform(0, 0.8))
    return out


def alarm(seed=0):
    t = np.arange(int(1.4 * SR)) / SR
    f = np.where((t * 4).astype(int) % 2 == 0, 880, 660)
    return np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.3 * fade(np.ones_like(t), 0.01, 0.1)


def splash(seed=0):
    n = int(0.8 * SR)
    return fft_filter(noise(n, seed), lo=500, hi=6000) * env_ad(n, 0.01, 0.6, 2)


def bed_rain(dur, seed=0):
    n = int(dur * SR); r = RNG(seed)
    out = fft_filter(noise(n, seed), lo=800, hi=7000) * 0.5
    for _ in range(int(dur * 60)):
        m = int(0.006 * SR)
        place(out, fft_filter(noise(m, r.integers(1e9)), lo=2500) * r.uniform(.1, .8), r.uniform(0, dur))
    return out


ONESHOTS.update({"thunder": thunder, "coins": coins, "alarm": alarm, "splash": splash,
                 "rain": lambda s=0: bed_rain(2.5, s) * fade(np.ones(int(2.5 * SR)), 0.3, 0.8),
                 "rumble": lambda s=0: bed_rumble(2.0, s) * fade(np.ones(int(2.0 * SR)), 0.2, 0.8),
                 "fire": lambda s=0: bed_fire(2.0, s) * fade(np.ones(int(2.0 * SR)), 0.2, 0.8)})
BEDS["rain"] = bed_rain


# ---------------------------------------------------------------- jungle (Onoda short): insects, leaves, distant birds
def bird(seed=0):
    r = RNG(seed); out = np.zeros(int(0.9 * SR)); f0 = r.uniform(2200, 3400); k = r.integers(2, 5)
    for i in range(k):
        m = int(r.uniform(0.06, 0.11) * SR); t = np.arange(m) / SR
        f = f0 * (1 + 0.35 * np.sin(np.pi * t / t[-1])) * (1 + 0.04 * i)
        place(out, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / t[-1]) ** 2 * 0.6, i * r.uniform(0.11, 0.17))
    return out


def bed_jungle(dur, seed=0):
    n = int(dur * SR); t = np.arange(n) / SR; r = RNG(seed)
    leaves = fft_filter(noise(n, seed), lo=500, hi=2600) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.09 * t + seed)) * 0.35
    insects = fft_filter(noise(n, seed + 5), bands=[(4300, 500, 1)]) * (0.55 + 0.45 * np.sign(np.sin(2 * np.pi * 26 * t))) * 0.5
    insects *= 0.6 + 0.4 * np.sin(2 * np.pi * 0.21 * t + 1.3)
    out = leaves + insects
    for _ in range(int(dur / 1.6) + 1):
        place(out, bird(int(r.integers(1e9))) * r.uniform(0.25, 0.6), r.uniform(0, max(0.1, dur - 0.6)))
    return out


ONESHOTS["bird"] = bird
BEDS["jungle"] = bed_jungle


# ---------------------------------------------------------------- music (very soft)
SCALES = {
    "minor": [0, 2, 3, 5, 7, 8, 10], "dorian": [0, 2, 3, 5, 7, 9, 10], "major": [0, 2, 4, 5, 7, 9, 11],
    "hijaz": [0, 1, 4, 5, 7, 8, 10], "phrygian": [0, 1, 3, 5, 7, 8, 10], "pentatonic": [0, 3, 5, 7, 10],
}
MOODS = {  # root midi, scale, instrument, tempo (s per step), chord roots (scale degrees)
    "mystery": (50, "minor", "pad+pluck", 0.9, [0, 5, 6, 4]),
    "sad": (45, "minor", "piano", 1.1, [0, 5, 3, 4]),
    "epic": (43, "minor", "pad+drum", 0.75, [0, 5, 6, 6]),
    "medieval": (50, "dorian", "flute", 0.6, [0, 6, 0, 4]),
    "oriental": (50, "hijaz", "oud", 0.45, [0, 0, 6, 0]),
    "military": (48, "minor", "pad+snare", 0.5, [0, 3, 4, 0]),
    "triumph": (48, "major", "pad+pluck", 0.7, [0, 3, 4, 0]),
    "tension": (45, "phrygian", "pad+heart", 1.0, [0, 1, 0, 1]),
    "asian": (52, "pentatonic", "pluck", 0.6, [0, 3, 4, 0]),
}


def mtof(m):
    return 440 * 2 ** ((m - 69) / 12)


def ks_pluck(f, dur, seed=0, bright=0.5):
    """Karplus-Strong string, computed one period at a time (vectorised)."""
    n = int(dur * SR); p = max(2, int(SR / f))
    y = np.zeros(n + p)
    y[:p] = RNG(seed).uniform(-1, 1, p)
    for i in range(p, n + p - p, p):
        prev = y[i - p:i]
        y[i:i + p] = 0.498 * (prev + np.roll(prev, -1))
    return y[:n]


def tone(f, dur, kind, seed=0):
    n = int(dur * SR); t = np.arange(n) / SR
    if kind == "pluck" or kind == "oud":
        x = ks_pluck(f, dur, seed)
        return fft_filter(x, hi=2500 if kind == "oud" else 3500) * np.exp(-t / (dur * 0.6))
    if kind == "piano":
        x = sum(np.sin(2 * np.pi * f * h * t) / h ** 1.3 for h in (1, 2, 3, 4)) * np.exp(-t / 1.2)
        return x * np.minimum(1, t / 0.005)
    if kind == "flute":
        vib = 1 + 0.004 * np.sin(2 * np.pi * 5 * t)
        x = sine(f * vib, t) + 0.15 * sine(2 * f * vib, t) + 0.05 * fft_filter(noise(n, seed), bands=[(f * 2, 200, 1)])
        return x * np.minimum(1, t / 0.08) * np.minimum(1, (dur - t) / 0.15)
    # pad
    x = sum(fft_filter(saw(f * d, t, ph), hi=f * 4) for d, ph in ((1, 0), (1.004, .3), (0.997, .6)))
    return x * np.minimum(1, t / (dur * 0.4)) * np.minimum(1, (dur - t) / (dur * 0.4))


def music(mood, dur, seed=0):
    root, scale, inst, step, chords = MOODS.get(mood, MOODS["mystery"])
    sc = SCALES[scale]; r = RNG(seed)
    n = int(dur * SR) + SR * 3; out = np.zeros(n)

    def deg(d, octv=0):
        return root + 12 * (octv + d // len(sc)) + sc[d % len(sc)]

    bar = step * 8; k = 0; tt = 0.0
    while tt < dur:  # pads / drones
        c = chords[k % len(chords)]
        for d in (c, c + 2, c + 4):
            place(out, tone(mtof(deg(d, 0)), bar + 1.5, "pad", seed + k) * 0.25, tt)
        if "drum" in inst and k % 2 == 0:
            place(out, drum(seed + k) * 0.5, tt)
        if "heart" in inst:
            place(out, heartbeat(seed) * 0.5, tt); place(out, heartbeat(seed) * 0.4, tt + bar / 2)
        if "snare" in inst:
            for j in range(8):
                m = int(0.08 * SR)
                place(out, fft_filter(noise(m, seed + j + k * 9), lo=1500) * np.exp(-np.arange(m) / SR / .02) * (0.35 if j % 4 == 0 else 0.15), tt + j * step)
        tt += bar; k += 1
    mel_inst = inst.split("+")[-1] if inst.split("+")[-1] in ("pluck", "piano", "flute", "oud") else ("pluck" if inst.startswith("pad") else inst)
    if mel_inst in ("drum", "snare", "heart"):
        mel_inst = None
    if mel_inst:
        tt = bar * 0.5; d = 7
        while tt < dur - 1:
            if r.random() < 0.72:
                d = int(np.clip(d + r.choice([-2, -1, -1, 1, 1, 2, 0]), 3, 12))
                ln = step * r.choice([1, 2, 2, 3])
                place(out, tone(mtof(deg(d, 1)), ln + 1.2, mel_inst, r.integers(1e6)) * 0.35, tt)
                tt += ln
            else:
                tt += step * 2
    out = reverb(out, 3.0, 0.4, 3500, seed)[: int(dur * SR)]
    return fade(out, 1.5, 2.5)



# ---------------------------------------------------------------- composed score (Onoda short): Japanese "in" scale
# koto (Karplus-Strong), taiko, shime ticks, shakuhachi-like flute, soft pads. One continuous piece whose sections
# follow the story: [{"at": s, "style": intro|march|tension|sad|build|climax|still|outro, "hits": [s...]}]
IN_SCALE, YO_SCALE = [0, 1, 5, 7, 8], [0, 2, 5, 7, 9]


def score(sections, dur, seed=0):
    r = RNG(seed); n = int((dur + 4) * SR); out = np.zeros(n)
    ROOT = 52  # E3
    eighth = 0.35; bar = eighth * 8

    def deg(d, scale=IN_SCALE, base=ROOT):
        return base + 12 * (d // len(scale)) + scale[d % len(scale)]

    def rs():
        return int(r.integers(1e6))

    def koto(buf, t, m, vel=0.3, ln=1.8):
        place(buf, tone(mtof(m), ln, "pluck", rs()) * vel, t)

    def taiko(buf, t, vel=0.5, f0=56):
        place(buf, drum(rs(), f0) * vel, t)

    def shime(buf, t, vel=0.05):
        m = int(0.07 * SR)
        place(buf, fft_filter(noise(m, rs()), lo=1800, hi=6500) * np.exp(-np.arange(m) / SR / 0.014) * vel, t)

    def pad(buf, t, ms, ln, vel=0.1):
        for m in ms:
            place(buf, tone(mtof(m), ln, "pad", rs()) * vel, t)

    def flute(buf, t, m, ln, vel=0.2):
        x = tone(mtof(m), ln, "flute", rs())
        k = np.arange(len(x)) / SR  # breathy swell + slight pitch fall-in is implied by the attack
        place(buf, x * np.minimum(1, k / 0.25) * vel, t)

    CHORDS = [[40, 47, 52], [45, 48, 52], [41, 45, 48], [40, 47, 52]]
    OST = [5, 3, 4, 3, 5, 3, 2, 3]  # E4 B3 C4 B3 E4 B3 A3 B3

    bounds = [(sc["at"], sections[i + 1]["at"] if i + 1 < len(sections) else dur, sc) for i, sc in enumerate(sections)]
    for a, b, sc in bounds:
        st, L = sc["style"], b - a
        buf = np.zeros(n)
        nb = max(1, int(np.ceil(L / bar)))
        if st == "intro":
            pad(buf, a, [40, 47, 52], L + 2.0, 0.13)
            taiko(buf, a, 0.95, 48)
            for i, d in enumerate([10, 9, 8, 7, 6, 5]):
                koto(buf, a + 0.35 + i * 0.11, deg(d), 0.22, 2.2)
            koto(buf, a + 1.6, deg(5), 0.25, 2.5)
            lvl = 0.9
        elif st in ("march", "build", "climax"):
            dens = {"march": 1.0, "build": 0.7, "climax": 1.0}[st]
            for k in range(nb):
                t0 = a + k * bar
                if t0 >= b: break
                ramp = (k + 1) / nb if st == "build" else 1.0
                pad(buf, t0, CHORDS[k % 4] + ([59] if st == "climax" else []), bar + 1.2, 0.1 + (0.04 if st == "climax" else 0))
                taiko(buf, t0, (0.55 if st != "build" else 0.3 + 0.25 * ramp), 54)
                if st != "build" or k % 2 == 1:
                    taiko(buf, t0 + 4 * eighth, 0.32 * (ramp if st == "build" else 1), 60)
                for j in range(8):
                    tj = t0 + j * eighth
                    if tj >= b: break
                    if st != "build" or ramp > 0.45:
                        koto(buf, tj, deg(OST[j] + (0 if k % 4 < 2 else 0)), (0.17 if j % 4 else 0.22) * dens * (0.6 + 0.4 * ramp), 1.2)
                    if st != "build":
                        shime(buf, tj, 0.05 if j % 2 else 0.08)
                # melody: one or two longer notes per bar on top
                if st in ("march", "climax"):
                    d = int(r.choice([7, 8, 9, 10] if st == "climax" else [6, 7, 8]))
                    koto(buf, t0 + r.choice([0, 2]) * eighth, deg(d), 0.3, 2.4)
                    if r.random() < 0.7:
                        koto(buf, t0 + r.choice([5, 6]) * eighth, deg(d + int(r.choice([-1, 1, -2]))), 0.26, 2.0)
                if st == "climax":
                    fl = [7, 8, 7, 5][k % 4]
                    flute(buf, t0 + 0.05, deg(fl, base=64 - 12), bar * 0.9, 0.16)
            for h in sc.get("hits", []):
                taiko(buf, h, 0.85, 46)
            lvl = {"march": 0.95, "build": 0.9, "climax": 0.8}[st]
        elif st == "tension":
            pad(buf, a, [40, 41], L + 1.5, 0.11)
            t = a + 0.2
            while t < b - 0.2:
                taiko(buf, t, 0.34, 44); taiko(buf, t + 0.24, 0.24, 44)
                if r.random() < 0.8:
                    koto(buf, t + 0.7, deg(int(r.choice([8, 9, 10, 11]))), 0.13, 2.0)
                t += 1.45
            lvl = 0.75
        elif st == "sad":
            pad(buf, a, [45, 48, 52], L + 2.0, 0.12)
            koto(buf, a, deg(2), 0.2, 3.0); koto(buf, a + 0.12, deg(4), 0.18, 3.0); koto(buf, a + 0.24, deg(5), 0.18, 3.0)
            mel = [7, 6, 5, 6, 4, 5]; t = a + 0.3; i = 0
            while t < b - 0.3:
                ln = [1.2, 0.8, 1.6, 0.8, 1.2, 2.0][i % 6]
                flute(buf, t, deg(mel[i % 6], base=64 - 12), ln + 0.3, 0.2)
                t += ln; i += 1
            lvl = 0.85
        elif st == "still":
            pad(buf, a, [40, 47, 52, 59], L + 2.5, 0.12)
            koto(buf, a + 0.05, deg(10), 0.2, 3.0)
            lvl = 0.7
        elif st == "outro":
            pad(buf, a, [40, 47, 52, 56], L + 3.0, 0.12)
            taiko(buf, a, 0.6, 52)
            for i, d in enumerate([0, 2, 3, 5, 7, 8, 10]):
                koto(buf, a + 0.1 + i * 0.13, deg(d, YO_SCALE), 0.22, 2.2)
            mel = [8, 7, 8, 10, 9, 10]; t = a + 1.2; i = 0
            while t < b - 0.4:
                koto(buf, t, deg(mel[i % 6], YO_SCALE), 0.28, 2.0); t += 0.35 * (2 if i % 3 == 2 else 1); i += 1
            koto(buf, max(a, b - 0.4), deg(5, YO_SCALE), 0.3, 3.0)
            lvl = 0.95
        else:
            lvl = 0
        out += buf * lvl
    out = reverb(out, 2.4, 0.3, 4000, seed)[: int(dur * SR)]
    return fade(out, 0.05, 1.6)

# ---------------------------------------------------------------- cache + mix
CACHE = os.path.expanduser("~/.cache/tarih-videosu/audio")


def cached(key, fn):
    os.makedirs(CACHE, exist_ok=True)
    h = hashlib.md5(key.encode()).hexdigest()[:16]
    p = os.path.join(CACHE, h + ".npy")
    if os.path.exists(p):
        return np.load(p)
    x = fn().astype(np.float32)
    np.save(p, x)
    return x


def get_oneshot(name, seed):
    base = name.split(":")[0]
    if base not in ONESHOTS:
        raise SystemExit(f"unknown sfx '{name}'. Known: {', '.join(sorted(ONESHOTS))}")
    return cached(f"o|{base}|{seed}", lambda: norm_peak(ONESHOTS[base](seed)))


def get_bed(name, dur, seed):
    if name not in BEDS:
        raise SystemExit(f"unknown bed '{name}'. Known: {', '.join(sorted(BEDS))}")
    d = round(dur + 0.5, 1)
    return cached(f"b|{name}|{d}|{seed}", lambda: fade(norm_rms(BEDS[name](d, seed), 0.25), 0.8, 1.2))


def decode(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64)


def db(x):
    return 10 ** (x / 20)


def mix(plan_path, voice_path, out_path):
    plan = json.load(open(plan_path))
    voice = decode(voice_path) if voice_path and voice_path != "-" else np.zeros(1)
    dur = max(plan.get("duration", 0), len(voice) / SR)
    n = int(dur * SR) + SR
    v = np.zeros(n); v[:len(voice)] = voice
    # voice level: active-speech RMS to -20 dBFS
    win = int(0.05 * SR)
    frames = v[: len(v) // win * win].reshape(-1, win)
    rms = np.sqrt(np.mean(frames ** 2, axis=1) + 1e-12)
    active = rms > (np.max(rms) * 0.05 if np.max(rms) > 0 else 1)
    if active.any():
        v *= db(-20) / np.sqrt(np.mean(rms[active] ** 2))
    # ducking envelope (attack 40 ms, release 450 ms)
    act = np.repeat(active.astype(float), win)
    act = np.pad(act, (0, n - len(act)))
    env = np.zeros(n); a, r_ = np.exp(-1 / (0.04 * SR)), np.exp(-1 / (0.45 * SR)); e = 0.0
    # vectorised-ish smoothing on a decimated grid
    step = 256; coarse = act[::step]; out = np.zeros(len(coarse)); e = 0
    ca, cr = a ** step, r_ ** step
    for i, x in enumerate(coarse):
        e = x + (e - x) * (ca if x > e else cr); out[i] = e
    env = np.repeat(out, step)[:n]
    duck = 1 - plan.get("duck", 0.6) * env  # 0.6 -> about -8 dB under speech

    sfx = np.zeros(n); mus = np.zeros(n)
    sl, ml = plan.get("sfxLevel", 0), plan.get("musicLevel", 0)
    for i, ev in enumerate(plan.get("events", [])):
        x = get_oneshot(ev["name"], ev.get("seed", i))
        place(sfx, x * db(ev.get("gain", -20) + sl), ev["t"])
    for i, b in enumerate(plan.get("beds", [])):
        d = b["to"] - b["from"]
        if d <= 0.2: continue
        x = get_bed(b["name"], d, b.get("seed", i))[: int(d * SR)].copy()
        fade(x, min(0.8, d / 4), min(1.2, d / 3))
        place(sfx, x * db(b.get("gain", -32) + sl), b["from"])
    for i, m in enumerate(plan.get("music", [])):
        d = m["to"] - m["from"]
        if d <= 1: continue
        if m.get("score"):
            x = cached("s|" + json.dumps(m["score"], sort_keys=True) + f"|{round(d,2)}|{m.get('seed', i)}|v2", lambda: norm_rms(score([dict(c, at=c["at"] - m["from"], hits=[h - m["from"] for h in c.get("hits", [])]) for c in m["score"]], round(d, 2), m.get("seed", i)), 0.25))
        else:
            x = cached(f"m|{m['mood']}|{round(d,1)}|{m.get('seed', i)}", lambda: norm_rms(music(m["mood"], round(d, 1), m.get("seed", i)), 0.25))
        place(mus, x * db(m.get("gain", -36) + ml), m["from"])
    mduck = 1 - plan.get("musicDuck", plan.get("duck", 0.6)) * env
    full = v + sfx * duck + mus * mduck
    full = np.tanh(full * 1.2) / 1.2  # soft safety limiter
    pcm = (np.clip(full, -1, 1) * 32767).astype(np.int16)
    import wave
    with wave.open(out_path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    print(f"mix ok: {dur:.1f}s, {len(plan.get('events', []))} sfx, {len(plan.get('beds', []))} beds, {len(plan.get('music', []))} music")


def demo(out_dir):
    import wave
    os.makedirs(out_dir, exist_ok=True)

    def w(name, x):
        pcm = (np.clip(norm_peak(x, 0.8), -1, 1) * 32767).astype(np.int16)
        with wave.open(os.path.join(out_dir, name + ".wav"), "wb") as f:
            f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes(pcm.tobytes())
    for k in ONESHOTS: w(k, get_oneshot(k, 1))
    for k in BEDS: w("bed_" + k, get_bed(k, 6, 1))
    for k in MOODS: w("music_" + k, music(k, 16, 1))
    print("written to", out_dir)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "mix":
        mix(sys.argv[2], sys.argv[3], sys.argv[4])
    elif cmd == "demo":
        demo(sys.argv[2])
    elif cmd == "list":
        print("one-shots:", ", ".join(sorted(ONESHOTS)))
        print("beds:", ", ".join(sorted(BEDS)))
        print("music moods:", ", ".join(sorted(MOODS)))
    else:
        print(__doc__)
