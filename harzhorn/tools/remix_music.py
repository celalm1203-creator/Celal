#!/usr/bin/env python3
"""Make the music audible without rendering the pictures again.

    python3 tools/remix_music.py plan/teilN_shots.json out/teilN.mp4 out/teilN_m.mp4 [extra_vol] [duck_db]

Adds a second, time-aligned layer of the part's music bed (same file, same fades as montage.py) on top of
the finished mix and ducks it under the voice with a sidechain compressor: in pauses the music is clearly
audible, while somebody speaks it drops back. The video stream is copied.
"""
import json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main(plan_path, src, out, extra=0.35, duck_ratio=3):
    plan = json.load(open(plan_path))
    mus = plan["music"]
    total = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                            "-of", "csv=p=0", src]).decode())
    fo = mus.get("fade_out", 3)
    fc = (f"[1:a]atrim=0:{total:.3f},volume={extra},afade=t=in:d={mus.get('fade_in', 2)},"
          f"afade=t=out:st={max(0, total - fo):.3f}:d={fo},aformat=channel_layouts=stereo:sample_rates=48000[m];"
          f"[0:a]aformat=channel_layouts=stereo:sample_rates=48000,asplit=2[a][sc];"
          f"[m][sc]sidechaincompress=threshold=0.03:ratio={duck_ratio}:attack=30:release=600:makeup=1[md];"
          f"[a][md]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[aout]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-stream_loop", "-1", "-i", os.path.join(ROOT, mus["file"]),
                    "-filter_complex", fc, "-map", "0:v", "-map", "[aout]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-t", f"{total:.3f}", "-movflags", "+faststart", out], check=True)
    print("wrote", out)


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], a[1], a[2], *(float(x) for x in a[3:]))
