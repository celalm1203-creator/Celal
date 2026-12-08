#!/usr/bin/env python3
"""Ken-Burns montage: still images + narration -> MP4.

Usage: python3 montage.py <plan.json> <output.mp4>
plan.json: {"audio": "...", "audio_start": 0, "audio_end": 54.1,
            "shots": [{"img": "...", "start": 0.0, "end": 7.35, "move": "in"}, ...]}
moves: in, out, left, right, in:<fx>:<fy>  (fx/fy = focus point 0..1)
"""
import json, os, subprocess, sys, tempfile

FPS = 30
W, H = 1920, 1080
XF = 0.6  # crossfade seconds
Z = 0.14  # zoom amount


def zoompan(move, n):
    t = f"(on/{n})"
    cx, cy = "(iw-iw/zoom)/2", "(ih-ih/zoom)/2"
    if move.startswith("in:"):
        _, fx, fy = move.split(":")
        z = f"1+{Z}*{t}"
        x = f"(iw-iw/zoom)*(0.5+({fx}-0.5)*{t})"
        y = f"(ih-ih/zoom)*(0.5+({fy}-0.5)*{t})"
    elif move == "in":
        z, x, y = f"1+{Z}*{t}", cx, cy
    elif move == "out":
        z, x, y = f"{1+Z}-{Z}*{t}", cx, cy
    elif move == "right":  # camera pans to the right
        z, x, y = f"{1+Z}", f"(iw-iw/zoom)*{t}", cy
    elif move == "left":
        z, x, y = f"{1+Z}", f"(iw-iw/zoom)*(1-{t})", cy
    else:
        raise ValueError(move)
    return f"zoompan=z='{z}':x='{x}':y='{y}':d={n}:s={W}x{H}:fps={FPS}"


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def main(plan_path, out):
    plan = json.load(open(plan_path))
    base = os.path.dirname(os.path.abspath(plan_path))
    shots = plan["shots"]
    tmp = tempfile.mkdtemp(prefix="montage_")
    clips = []
    for i, s in enumerate(shots):
        last = i == len(shots) - 1
        dur = (s["end"] - s["start"]) + (0 if last else XF)
        n = round(dur * FPS)
        src = os.path.join(base, s["img"])
        clip = os.path.join(tmp, f"c{i:03d}.mp4")
        if src.endswith(".mp4"):
            # video clip: scale/crop, slow down if shorter than slot, trim
            vlen = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
                     "format=duration", "-of", "csv=p=0", src]))
            speed = min(1.0, vlen / dur)
            vf = (f"setpts=PTS/{speed},fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,"
                  f"crop={W}:{H},tpad=stop_mode=clone:stop_duration={dur},trim=duration={dur},setsar=1")
            run(["ffmpeg", "-y", "-i", src, "-an", "-vf", vf, "-c:v", "libx264", "-preset", "medium",
                 "-crf", "18", "-pix_fmt", "yuv420p", clip])
        else:
            vf = (f"scale=3840:2160:force_original_aspect_ratio=increase,crop=3840:2160,"
                  f"{zoompan(s.get('move', 'in'), n)},setsar=1")
            run(["ffmpeg", "-y", "-loop", "1", "-framerate", str(FPS), "-t", f"{dur}", "-i", src,
                 "-vf", vf, "-frames:v", str(n), "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                 "-pix_fmt", "yuv420p", clip])
        clips.append((clip, dur))
        print(f"clip {i+1}/{len(shots)} {s['img']} {dur:.2f}s", flush=True)

    # chain crossfades
    inputs, fc, prev, offset = [], [], "0:v", 0.0
    for i, (c, d) in enumerate(clips):
        inputs += ["-i", c]
    for i in range(1, len(clips)):
        offset += clips[i - 1][1] - XF
        lab = f"v{i}"
        fc.append(f"[{prev}][{i}:v]xfade=transition=fade:duration={XF}:offset={offset:.3f}[{lab}]")
        prev = lab
    total = shots[-1]["end"] - shots[0]["start"]
    grade = "vignette=PI/5,noise=alls=5:allf=t,format=yuv420p"
    fc.append(f"[{prev}]{grade}[vout]")
    a_start, a_end = plan.get("audio_start", 0), plan["audio_end"]
    ai = len(clips)
    fc.append(f"[{ai}:a]atrim={a_start}:{a_end},asetpts=PTS-STARTPTS,"
              f"apad,atrim=0:{total},afade=t=out:st={total-0.4}:d=0.4[aout]")
    cmd = ["ffmpeg", "-y", *inputs, "-i", os.path.join(base, plan["audio"]),
           "-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "[aout]",
           "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-c:a", "aac", "-b:a", "192k",
           "-t", f"{total}", "-movflags", "+faststart", out]
    run(cmd)
    print("done", out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
