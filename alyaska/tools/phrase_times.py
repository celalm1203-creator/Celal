#!/usr/bin/env python3
"""Exact phrase timings: match the script's words to Whisper's word timestamps.

  python3 phrase_times.py script_tts.txt whisper.json out.json
"""
import difflib, json, re, sys

def norm(w):
    return re.sub(r"[^\wäöüß]", "", w.lower())

text = re.sub(r"\s+", " ", open(sys.argv[1], encoding="utf-8").read()).strip()
phrases = [p.strip() for p in re.split(r"(?<=[.,:;?!…])\s+", text) if p.strip()]
ws = [w for s in json.load(open(sys.argv[2])) for w in s["words"]]
wn = [norm(w[2]) for w in ws]
toks, owner = [], []
for i, p in enumerate(phrases):
    for t in p.split():
        toks.append(norm(t)); owner.append(i)
sm = difflib.SequenceMatcher(a=toks, b=wn, autojunk=False)
tmap = {}
for a, b, n in sm.get_matching_blocks():
    for k in range(n):
        tmap[a + k] = b + k
out = []
for i, p in enumerate(phrases):
    idx = [k for k in range(len(toks)) if owner[k] == i]
    hit = [tmap[k] for k in idx if k in tmap]
    if hit:
        s, e = ws[min(hit)][0], ws[max(hit)][1]
        # first/last token unmatched (e.g. spelled-out numbers): extend to neighbouring whisper words
        if idx[0] not in tmap and min(hit) > 0:
            prev = [tmap[k] for k in range(idx[0]) if k in tmap]
            s = ws[(max(prev) + 1) if prev else 0][0]
        if idx[-1] not in tmap:
            nxt = [tmap[k] for k in range(idx[-1] + 1, len(toks)) if k in tmap]
            e = ws[(min(nxt) - 1) if nxt else len(ws) - 1][1]
    else:
        s = e = None
    out.append({"i": i, "start": s, "end": e, "text": p, "matched": f"{len(hit)}/{len(idx)}"})
for o in out:
    print(f"{o['i']:>3} {o['start']:7.2f}-{o['end']:7.2f} [{o['matched']:>5}] {o['text'][:85]}")
json.dump(out, open(sys.argv[3], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
