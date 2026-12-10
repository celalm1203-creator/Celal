#!/usr/bin/env python3
"""Word-level timing of a narration with faster-whisper (German).

  HF_HUB_DISABLE_XET=1 python3 whisper_words.py voice.mp3 out.json [script.txt]
The script text (if given) is used as a prompt so names and spelling match the script.
"""
import json, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel

audio, out = sys.argv[1], sys.argv[2]
prompt = open(sys.argv[3], encoding="utf-8").read()[:800] if len(sys.argv) > 3 else None
model = WhisperModel("medium", device="cpu", compute_type="int8")
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", audio, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
                     capture_output=True, check=True).stdout
wav = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
segs, info = model.transcribe(wav, language="de", word_timestamps=True, beam_size=5,
                              initial_prompt=prompt, vad_filter=False)
res = []
for s in segs:
    res.append({"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text,
                "words": [[round(w.start, 2), round(w.end, 2), w.word] for w in s.words]})
    print(f"{s.start:7.2f}-{s.end:7.2f} {s.text}", flush=True)
json.dump(res, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
