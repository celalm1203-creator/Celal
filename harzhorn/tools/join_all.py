#!/usr/bin/env python3
"""Join the finished parts into one video, loudness-normalised for YouTube (-14 LUFS, -1 dBTP).

    python3 tools/join_all.py out/harzhorn_gesamt.mp4 out/teil1.mp4 out/teil2.mp4 ...

Each part keeps its own fade-in from black; a short fade-out is added at the end of every part so the
cuts between parts are soft. Loudness is measured in a first pass and applied in a second (linear) pass.
"""
import json, re, subprocess, sys

FADE, LAST_FADE = 0.5, 1.5


def duration(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                                capture_output=True, text=True, check=True).stdout)


def main():
    out, parts = sys.argv[1], sys.argv[2:]
    inputs, fc, cat = [], [], ""
    for i, p in enumerate(parts):
        d = duration(p)
        f = LAST_FADE if i == len(parts) - 1 else FADE
        inputs += ["-i", p]
        fc.append(f"[{i}:v]fade=t=out:st={d - f:.3f}:d={f},setsar=1[v{i}]")
        fc.append(f"[{i}:a]afade=t=out:st={d - f:.3f}:d={f},aresample=48000[a{i}]")
        cat += f"[v{i}][a{i}]"
    fc.append(f"{cat}concat=n={len(parts)}:v=1:a=1[v][a]")
    graph = ";".join(fc)
    # pass 1: measure loudness of the joined audio
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats"] + inputs + [
        "-filter_complex", graph + ";[v]nullsink;[a]loudnorm=I=-14:TP=-1:LRA=11:print_format=json[an]",
        "-map", "[an]", "-f", "null", "-"], capture_output=True, text=True, check=True)
    m = json.loads(re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr)[-1])
    ln = (f"loudnorm=I=-14:TP=-1:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-y", "-v", "error"] + inputs + [
        "-filter_complex", graph + f";[a]{ln},aresample=48000[an]", "-map", "[v]", "-map", "[an]",
        "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-maxrate", "4500k", "-bufsize", "9M", "-pix_fmt", "yuv420p", "-r", "30",
        "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out], check=True)
    print("measured", m["input_i"], "LUFS ->", out)


if __name__ == "__main__":
    main()
