#!/usr/bin/env python3
"""Time every phrase (text between punctuation marks) of a narration recorded from a known text.

  python3 phrases.py voice.mp3 text.txt [--json out.json]

ElevenLabs pauses at sentence ends and usually at commas. We detect all pauses, then a dynamic
programme assigns phrase boundaries to pauses so that each stretch of speech matches the length
expected from its syllable count. Boundaries that fall on no pause are placed by syllable share.
"""
import json, re, subprocess, sys


def duration(f):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", f]).decode())


def pauses(f, db=-40, d=0.12):
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", f, "-af", f"silencedetect=n={db}dB:d={d}",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", err)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]
    ps = []
    for s, e in zip(st, en):
        if ps and s - ps[-1][1] < 0.15:  # one pause split in two
            ps[-1] = (ps[-1][0], e)
        else:
            ps.append((s, e))
    return ps


def phrases(text):
    text = re.sub(r"\s+", " ", text).strip()
    return [p.strip() for p in re.split(r"(?<=[.,:;?!…])\s+", text) if p.strip()]


def syllables(p):
    s = p.lower()
    n = len(re.findall(r"[aeiouyäöü]+", s))
    n += 3 * len(re.findall(r"\bddr\b", s)) + 2 * len(re.findall(r"\bsed\b", s))
    return max(1, n)


def kind(p):  # strength of the boundary after this phrase
    return "sent" if re.search(r"[.?!:…]$", p) else "comma"


def solve(audio, text):
    D = duration(audio)
    ph = phrases(text)
    syl = [syllables(p) for p in ph]
    ps = pauses(audio)
    lead = ps[0][1] if ps and ps[0][0] < 0.05 else 0.0
    tail = ps[-1][0] if ps and ps[-1][1] > D - 0.05 else D
    inner = [p for p in ps if lead < p[0] and p[1] < tail]
    # virtual pauses at both ends
    P = [(lead, lead)] + inner + [(tail, tail)]
    K = len(P) - 1
    speech = (tail - lead) - sum(e - s for s, e in inner)
    rate = speech / sum(syl)
    N = len(ph)
    INF = float("inf")
    f = [[INF] * (K + 1) for _ in range(N + 1)]
    back = [[None] * (K + 1) for _ in range(N + 1)]
    f[0][0] = 0.0
    for i in range(1, N + 1):
        for j in range(1, K + 1):
            if i == N and j != K or j == K and i != N:
                continue
            best, arg = INF, None
            for i0 in range(max(0, i - 6), i):
                for j0 in range(max(0, j - 6), j):
                    if f[i0][j0] == INF:
                        continue
                    t0, t1 = P[j0][1], P[j][0]
                    skipped = P[j0 + 1:j]
                    talk = (t1 - t0) - sum(e - s for s, e in skipped)
                    exp = rate * sum(syl[i0:i])
                    c = (talk - exp) ** 2 / max(exp, 0.5)
                    for k in range(i0, i - 1):  # boundaries inside the group, not on a pause
                        c += 4.0 if kind(ph[k]) == "sent" else 0.6
                    for s, e in skipped:  # pauses inside a phrase
                        c += 2.0 + 6.0 * (e - s)
                    if f[i0][j0] + c < best:
                        best, arg = f[i0][j0] + c, (i0, j0)
            f[i][j], back[i][j] = best, arg
    # walk back
    groups, i, j = [], N, K
    while i > 0:
        i0, j0 = back[i][j]
        groups.append((i0, i, j0, j))
        i, j = i0, j0
    groups.reverse()
    out = []
    for i0, i1, j0, j1 in groups:
        t0, t1 = P[j0][1], P[j1][0]
        tot = sum(syl[i0:i1])
        acc = 0
        for k in range(i0, i1):
            s = t0 + (t1 - t0) * acc / tot
            acc += syl[k]
            e = t0 + (t1 - t0) * acc / tot
            out.append({"i": k, "start": round(s, 2), "end": round(e, 2), "text": ph[k],
                        "exact": k == i1 - 1})
        # the group's first phrase starts exactly after a pause
    return out, D, rate


if __name__ == "__main__":
    audio, txt = sys.argv[1], sys.argv[2]
    res, D, rate = solve(audio, open(txt, encoding="utf-8").read())
    print(f"audio {D:.2f}s, {len(res)} phrases, {1/rate:.2f} syllables/s")
    for r in res:
        print(f"{r['i']:>3}  {r['start']:7.2f} - {r['end']:7.2f} {' ' if r['exact'] else '~'} {r['text'][:80]}")
    if "--json" in sys.argv:
        p = sys.argv[sys.argv.index("--json") + 1]
        json.dump({"duration": D, "phrases": res}, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("written", p)
