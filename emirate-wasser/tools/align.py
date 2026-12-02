#!/usr/bin/env python3
"""Find when each sentence of the narration starts and ends in the user's recording.

  python3 align.py voice.mp3 text.txt [--json out.json]

Method (works offline, no speech recognition needed):
  1. detect pauses in the recording with ffmpeg silencedetect (threshold adapts to the recording)
  2. split the text into sentences and estimate each one's length from its letter count
  3. snap every estimated sentence boundary to the nearest real pause
Prints a table (start / end / text) and writes JSON [{i, start, end, text}].
Check the table against what you hear if something looks off; the estimate is good when the
speaker pauses between sentences, rougher for very fast speech without pauses.
"""
import json, re, subprocess, sys


def duration(f):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).decode())


def silences(f, db, d=0.18):
    p = subprocess.run(["ffmpeg", "-hide_banner", "-i", f, "-af", f"silencedetect=n={db}dB:d={d}", "-f", "null", "-"], capture_output=True, text=True)
    s, out = None, []
    for line in p.stderr.splitlines():
        m = re.search(r"silence_start: ([\d.]+)", line)
        if m: s = float(m.group(1))
        m = re.search(r"silence_end: ([\d.]+)", line)
        if m and s is not None: out.append((s, float(m.group(1)))); s = None
    return out


def sentences(text):
    text = re.sub(r"\s+", " ", text.replace("\n", " \n ")).strip()
    parts = re.split(r"(?<=[.!?…:;])\s+|\s*\n\s*", text)
    return [p.strip() for p in parts if re.search(r"\w", p or "")]


def weight(s):
    letters = len(re.findall(r"\w", s))
    digits = len(re.findall(r"\d", s))
    return letters + digits * 2.5 + 4  # numbers are read out long; small constant per sentence


def align(audio, text):
    D = duration(audio)
    sents = sentences(text)
    best = None
    for db in (-45, -40, -35, -30, -26):
        sil = silences(audio, db)
        inner = [x for x in sil if x[0] > 0.05 and x[1] < D - 0.05]
        if best is None or abs(len(inner) - (len(sents) - 1) * 1.5) < abs(len(best[1]) - (len(sents) - 1) * 1.5):
            best = (db, inner, sil)
    db, inner, allsil = best
    lead = allsil[0][1] if allsil and allsil[0][0] <= 0.05 else 0.0
    tail = allsil[-1][0] if allsil and allsil[-1][1] >= D - 0.05 else D
    speech_pauses = [p for p in inner if lead < p[0] < tail]
    talk = (tail - lead) - sum(e - s for s, e in speech_pauses)

    def real_time(speech_t):  # speech-only clock -> real clock (pauses skipped)
        t, acc = lead, 0.0
        for s, e in speech_pauses:
            seg = s - t
            if acc + seg >= speech_t: return t + (speech_t - acc)
            acc += seg; t = e
        return t + (speech_t - acc)

    ws = [weight(s) for s in sents]; tot = sum(ws)
    cum, est = 0, []
    for w in ws[:-1]:
        cum += w; est.append(real_time(talk * cum / tot))
    used, cuts = set(), []
    for i, b in enumerate(est):
        window = max(1.2, 0.35 * (talk * ws[i] / tot))
        cands = [(abs((s + e) / 2 - b), k) for k, (s, e) in enumerate(speech_pauses) if k not in used and abs((s + e) / 2 - b) <= window and (not cuts or s > cuts[-1][1])]
        if cands:
            _, k = min(cands); used.add(k); cuts.append(speech_pauses[k])
        else:
            cuts.append((b, b))
    out, start = [], lead
    for i, s in enumerate(sents):
        end = cuts[i][0] if i < len(cuts) else tail
        out.append({"i": i, "start": round(start, 2), "end": round(end, 2), "text": s})
        if i < len(cuts): start = cuts[i][1]
    return out, D, db


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__); sys.exit(1)
    audio, txt = sys.argv[1], sys.argv[2]
    text = open(txt, encoding="utf-8").read() if not txt.startswith("text:") else txt[5:]
    res, D, db = align(audio, text)
    print(f"audio {D:.2f}s, {len(res)} sentences, pause threshold {db} dB")
    for r in res:
        print(f"{r['i']:>3}  {r['start']:7.2f} - {r['end']:7.2f}  ({r['end'] - r['start']:5.2f}s)  {r['text'][:90]}")
    if "--json" in sys.argv:
        p = sys.argv[sys.argv.index("--json") + 1]
        json.dump({"duration": D, "sentences": res}, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("written", p)
