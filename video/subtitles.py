#!/usr/bin/env python3
"""Build German subtitles (SRT) for the joined video by aligning the script
to the narration pauses of each part.

Usage: python3 subtitles.py out.srt
Sentence boundaries are placed on detected pauses with a small dynamic
programme (keeps a steady speaking rate); cues inside a sentence are split
at commas/colons and timed by syllable count.
"""
import re, subprocess, sys, json

PARTS = [  # (audio, script file, video file)
    ("assets/Teil1.mp3", "script/teil1.txt", "teil1.mp4"),
    ("assets/Teil2.mp3", "script/teil2.txt", "teil2.mp4"),
    ("assets/Teil3.mp3", "script/teil3.txt", "teil3.mp4"),
    ("assets/Teil4.mp3", "script/teil4.txt", "teil4.mp4"),
    ("assets/Teil5.mp3", "script/teil5.txt", "teil5.mp4"),
]
MAXC = 42  # characters per subtitle line


def dur(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                 "-of", "csv=p=0", f], capture_output=True, text=True).stdout)


def pauses(f):
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", f, "-af", "silencedetect=noise=-32dB:d=0.15",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", err)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]
    return list(zip(st, en))


def syl(text):
    n = 0
    for w in re.findall(r"[\wÄÖÜäöüßéÉ'.]+", text):
        if re.fullmatch(r"[\d.]+", w):
            n += max(2, int(len(w.replace(".", "")) * 1.6))
        else:
            n += max(1, len(re.findall(r"[aeiouyäöüé]+", w.lower())))
    return n


def sentences(text):
    text = " ".join(text.split())
    parts = re.split(r"(?<=[.?!])\s+(?=[A-ZÄÖÜ„])", text)
    months = ("Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August",
              "September", "Oktober", "November", "Dezember")
    out = []
    for p in parts:
        if out and re.search(r"\b\d{1,2}\.$", out[-1]) and p.startswith(months):
            out[-1] += " " + p   # "Am 19. Oktober" is not a sentence end
        else:
            out.append(p)
    return [p for p in out if p]


def chunks(sent):
    """split a sentence into cue-sized pieces at punctuation"""
    if len(sent) <= 2 * MAXC:
        return [sent]
    pieces = re.split(r"(?<=[,:;])\s+|\s+(?=–)", sent)
    out, cur = [], ""
    for p in pieces:
        if cur and len(cur) + 1 + len(p) > 2 * MAXC:
            out.append(cur)
            cur = p
        else:
            cur = (cur + " " + p).strip()
    if cur:
        out.append(cur)
    return out


def wrap(t):
    if len(t) <= MAXC:
        return t
    words = t.split()
    best, bi = 1e9, 1
    for i in range(1, len(words)):
        a, b = " ".join(words[:i]), " ".join(words[i:])
        sc = max(len(a), len(b))
        if sc < best:
            best, bi = sc, i
    return " ".join(words[:bi]) + "\n" + " ".join(words[bi:])


def align(audio, text):
    D = dur(audio)
    ps = [p for p in pauses(audio) if p[0] > 0.2 and p[1] < D - 0.05]
    # speech span
    sp_start = 0.0
    allp = pauses(audio)
    if allp and allp[0][0] < 0.05:
        sp_start = allp[0][1]
    sp_end = D
    if allp and allp[-1][1] >= D - 0.05:
        sp_end = allp[-1][0]
    sents = sentences(text)
    S = [syl(s) for s in sents]
    n, m = len(sents), len(ps)
    # boundary candidates: index 0 = start, 1..m = pauses, m+1 = end
    cand = [(sp_start, sp_start)] + ps + [(sp_end, sp_end)]

    def speech(a, b):  # speaking time between candidate a end and candidate b start, minus inner pauses
        t0, t1 = cand[a][1], cand[b][0]
        inner = sum(p[1] - p[0] for p in cand[a + 1:b])
        return t1 - t0 - inner

    total_speech = speech(0, m + 1)
    rate = total_speech / sum(S)
    INF = float("inf")
    # dp[i][j]: first i sentences placed, sentence i ends at candidate j
    dp = [[INF] * (m + 2) for _ in range(n + 1)]
    bk = [[None] * (m + 2) for _ in range(n + 1)]
    dp[0][0] = 0
    for i in range(n):
        for j in range(m + 2):
            if dp[i][j] == INF:
                continue
            # place k sentences (1..3) in span j -> jj
            for k in range(1, 4):
                if i + k > n:
                    break
                sk = sum(S[i:i + k])
                for jj in range(j + 1, m + 2):
                    if i + k == n and jj != m + 1:
                        continue
                    if i + k < n and jj == m + 1:
                        continue
                    d = speech(j, jj)
                    exp = rate * sk
                    c = (d - exp) ** 2 / exp
                    c += 1.2 * (k - 1)  # prefer one sentence per pause span
                    if jj <= m:
                        c += 0.6 * max(0, 0.45 - (cand[jj][1] - cand[jj][0])) / 0.45
                    if d > 2.2 * exp + 2:
                        break
                    v = dp[i][j] + c
                    if v < dp[i + k][jj]:
                        dp[i + k][jj] = v
                        bk[i + k][jj] = (i, j, k)
    # backtrack
    groups, i, j = [], n, m + 1
    while i > 0:
        pi, pj, k = bk[i][j]
        groups.append((pi, k, pj, j))
        i, j = pi, pj
    groups.reverse()
    cues = []
    for (i0, k, a, b) in groups:
        # speech segments inside span
        segs, t = [], cand[a][1]
        for p in cand[a + 1:b]:
            segs.append((t, p[0]))
            t = p[1]
        segs.append((t, cand[b][0]))
        tot = sum(e - s for s, e in segs)

        def at(frac):  # speech fraction -> absolute time
            x = frac * tot
            for s, e in segs:
                if x <= e - s + 1e-9:
                    return s + x
                x -= e - s
            return segs[-1][1]

        pieces = [c for s in sents[i0:i0 + k] for c in chunks(s)]
        ws = [syl(p) for p in pieces]
        W, acc = sum(ws), 0
        for p, w in zip(pieces, ws):
            st, en = at(acc / W), at((acc + w) / W)
            # snap to nearby pause edges
            for s_, e_ in segs:
                if abs(st - s_) < 0.35:
                    st = s_
                if abs(en - e_) < 0.35:
                    en = e_
            cues.append([st, en, p])
            acc += w
    return cues


def ts(t):
    t = max(0, t)
    h, r = divmod(t, 3600)
    mnt, s = divmod(r, 60)
    return f"{int(h):02d}:{int(mnt):02d}:{int(s):02d},{int(round((s - int(s)) * 1000)) % 1000:03d}"


def main(out):
    off, allc = 0.0, []
    for audio, script, video in PARTS:
        for st, en, t in align(audio, open(script).read()):
            allc.append([st + off, en + off, t])
        off += dur(video)
    # readable timing: min 1.0s, small lead-out, no overlap
    for i, c in enumerate(allc):
        c[1] = max(c[1] + 0.25, c[0] + 1.0)
        if i + 1 < len(allc):
            c[1] = min(c[1], allc[i + 1][0] - 0.04)
    with open(out, "w") as f:
        for i, (st, en, t) in enumerate(allc, 1):
            f.write(f"{i}\n{ts(st)} --> {ts(en)}\n{wrap(t)}\n\n")
    print(len(allc), "cues")


if __name__ == "__main__":
    main(sys.argv[1])
