#!/usr/bin/env python3
"""Dark, quiet ambient bed for the Cold War chapters (original synthesis, no samples).

  python3 tools/music.py out.wav SECONDS [--key D] [--seed 1]

Low drone + slow minor pad chords (each ~8 s) + a faint high string shimmer, long reverb tail.
Meant to sit about 20 dB under the narration.
"""
import sys
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SR = 44100
NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}


def hz(semitone_from_a4):
    return 440.0 * 2 ** (semitone_from_a4 / 12)


def midi(n):
    return hz(n - 69)


def lowpass(x, f):
    return sosfilt(butter(2, f, "low", fs=SR, output="sos"), x)


def pad_voice(freq, n, rng):
    t = np.arange(n) / SR
    v = np.zeros(n)
    for det in (-0.08, 0.0, 0.07):  # three slightly detuned saws, soft
        f = freq * 2 ** (det / 12)
        ph = rng.random()
        saw = 2 * ((f * t + ph) % 1.0) - 1
        v += saw
    return lowpass(v / 3, min(1400, freq * 4))


def main():
    out, dur = sys.argv[1], float(sys.argv[2])
    key = sys.argv[sys.argv.index("--key") + 1] if "--key" in sys.argv else "D"
    seed = int(sys.argv[sys.argv.index("--seed") + 1]) if "--seed" in sys.argv else 1
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    root = 50 + NOTE[key] - 2  # D3 = 50
    # minor progression i - VI - iv - V (sus) as semitone offsets from the root
    chords = [[0, 3, 7], [-4, 0, 3], [5, 8, 12], [7, 10, 14]]
    seg = 8.0
    L, R = np.zeros(n), np.zeros(n)
    t_all = np.arange(n) / SR
    # drone: root two octaves down + fifth, slow breathing
    drone = (np.sin(2 * np.pi * midi(root - 24) * t_all) * 0.55 +
             np.sin(2 * np.pi * midi(root - 17) * t_all) * 0.25)
    drone *= 0.75 + 0.25 * np.sin(2 * np.pi * t_all / 11.0)
    L += drone * 0.5; R += drone * 0.5
    k = 0
    start = 0.0
    while start < dur:
        ch = chords[k % len(chords)]
        a, b = int(start * SR), min(n, int((start + seg + 3) * SR))
        m = b - a
        env = np.ones(m)
        att, rel = int(2.5 * SR), int(3.0 * SR)
        env[:att] = np.linspace(0, 1, att) ** 2
        env[-rel:] *= np.linspace(1, 0, rel) ** 2
        for j, iv in enumerate(ch):
            v = pad_voice(midi(root + iv), m, rng) * env * 0.16
            pan = 0.35 + 0.3 * j / 2
            L[a:b] += v * (1 - pan); R[a:b] += v * pan
        # faint high shimmer on the fifth of the chord
        sh = np.sin(2 * np.pi * midi(root + ch[2] + 24) * np.arange(m) / SR) * env * 0.025
        sh *= 0.5 + 0.5 * np.sin(2 * np.pi * np.arange(m) / SR / 3.7)
        L[a:b] += sh * 0.6; R[a:b] += sh
        start += seg
        k += 1
    # reverb: exponentially decaying noise impulse
    ir_len = int(3.5 * SR)
    ir = rng.standard_normal(ir_len) * np.exp(-np.arange(ir_len) / (0.9 * SR))
    ir = lowpass(ir, 3000)
    ir /= np.abs(ir).sum() / 40
    Lw = fftconvolve(L, ir)[:n]; Rw = fftconvolve(R, ir * 0.97)[:n]
    L, R = 0.6 * L + 0.4 * Lw, 0.6 * R + 0.4 * Rw
    st = np.stack([L, R], 1)
    st /= np.abs(st).max() / 0.8
    fade = int(2 * SR)
    st[:fade] *= np.linspace(0, 1, fade)[:, None]
    st[-fade:] *= np.linspace(1, 0, fade)[:, None]
    import wave
    with wave.open(out, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((st * 32767).astype(np.int16).tobytes())
    print("written", out, f"{dur:.1f}s")


if __name__ == "__main__":
    main()
