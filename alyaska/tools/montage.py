#!/usr/bin/env python3
"""Ken-Burns montage: still images (or clips) + narration -> MP4, with text overlays and SFX.

Usage: python3 montage.py <plan.json> <output.mp4>

plan.json keys:
  audio, audio_start, audio_end
  shots:    [{img, start, end, move, xf}]   xf: crossfade into this shot (default 0.6)
            moves: in | out | left | right | in:<fx>:<fy>
  overlays: [{type: lower|number|title|chapter, start, end, title, sub, top}]
  ambience: [{type: wind|fire, start, end}]
  sfx:      [{kind: boom|whoosh, at, vol}]
  fade_in, fade_out: seconds of dip from/to black at the very start/end (optional)
"""
import json, math, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FPS = 30
W, H = 1920, 1080
XF = 0.6   # crossfade seconds
Z = 0.18   # zoom amount
FONT_DIR = "/usr/share/fonts/opentype"
F_TITLE = f"{FONT_DIR}/linux-libertine/LinLibertine_RZ.otf"     # semibold
F_BOLD = f"{FONT_DIR}/linux-libertine/LinLibertine_RB.otf"
F_SUB = f"{FONT_DIR}/ebgaramond/EBGaramond12-Italic.otf"
GOLD = (222, 190, 120)
CREAM = (245, 236, 215)


# ---------------------------------------------------------------- camera moves
def zoompan(move, n):
    t = f"(on/{n})"
    e = f"({t}*{t}*(3-2*{t}))"  # smoothstep easing
    cx, cy = "(iw-iw/zoom)/2", "(ih-ih/zoom)/2"
    if move.startswith("in:"):
        _, fx, fy = move.split(":")
        z = f"1+{Z}*{e}"
        x = f"(iw-iw/zoom)*(0.5+({fx}-0.5)*{e})"
        y = f"(ih-ih/zoom)*(0.5+({fy}-0.5)*{e})"
    elif move.startswith("zin:"):  # start already zoomed (crop away edges), then push in gently
        _, z0, fx, fy = move.split(":")
        z = f"{z0}+0.08*{e}"
        x, y = f"(iw-iw/zoom)*{fx}", f"(ih-ih/zoom)*{fy}"
    elif move == "in":
        z, x, y = f"1+{Z}*{e}", cx, cy
    elif move == "out":
        z, x, y = f"{1+Z}-{Z}*{e}", cx, cy
    elif move == "soft":
        z, x, y = f"1+0.07*{e}", cx, cy
    elif move == "softout":
        z, x, y = f"1.07-0.07*{e}", cx, cy
    elif move == "right":
        z, x, y = f"{1+Z}", f"(iw-iw/zoom)*{e}", cy
    elif move == "left":
        z, x, y = f"{1+Z}", f"(iw-iw/zoom)*(1-{e})", cy
    else:
        raise ValueError(move)
    return f"zoompan=z='{z}':x='{x}':y='{y}':d={n}:s={W}x{H}:fps={FPS}"


# ---------------------------------------------------------------- text overlays
def spaced(draw, xy, text, font, fill, spacing, anchor="l"):
    """Draw letter-spaced text; anchor l (left) or m (centre). Returns width."""
    widths = [draw.textlength(c, font=font) for c in text]
    total = sum(widths) + spacing * (len(text) - 1)
    x, y = xy
    if anchor == "m":
        x -= total / 2
    for c, w in zip(text, widths):
        draw.text((x, y), c, font=font, fill=fill)
        x += w + spacing
    return total


def with_shadow(layer_fn, blur=10, strength=200):
    """Render text via layer_fn(draw, color_override) twice: blurred shadow + crisp."""
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    layer_fn(ImageDraw.Draw(shadow), (0, 0, 0, strength))
    shadow = shadow.filter(ImageFilter.GaussianBlur(blur))
    crisp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    layer_fn(ImageDraw.Draw(crisp), None)
    return Image.alpha_composite(shadow, crisp)


def darken(alpha_fn):
    """Full-frame black layer whose alpha per pixel comes from alpha_fn(x, y) (0..255)."""
    small = Image.new("L", (W // 8, H // 8))
    px = small.load()
    for yy in range(H // 8):
        for xx in range(W // 8):
            px[xx, yy] = int(max(0, min(255, alpha_fn(xx * 8, yy * 8))))
    a = small.resize((W, H), Image.BILINEAR)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    img.putalpha(a)
    return img


def make_overlay(o, path):
    typ, title, sub, top = o["type"], o.get("title", ""), o.get("sub", ""), o.get("top", "")
    if typ == "flash":  # camera flash: plain white frame, faded in/out by the caller
        Image.new("RGBA", (W, H), (255, 252, 244, 235)).save(path)
        return
    if typ == "lower":
        bg = darken(lambda x, y: 215 * max(0, 1 - x / 1450) * max(0, min(1, (y - 680) / 160)))
        ft, fs = ImageFont.truetype(F_TITLE, 70), ImageFont.truetype(F_SUB, 44)

        def layer(d, col):
            d.rectangle([110, 812, 250, 817], fill=col or GOLD)
            spaced(d, (108, 830), title, ft, col or CREAM, 6)
            if sub:
                d.text((112, 920), sub, font=fs, fill=col or GOLD)
        img = Image.alpha_composite(bg, with_shadow(layer, 8, 180))
    elif typ == "number":
        bg = darken(lambda x, y: 150 * math.exp(-(((x - W / 2) / 900) ** 2 + ((y - H / 2) / 500) ** 2)))
        fn, fs = ImageFont.truetype(F_BOLD, 230), ImageFont.truetype(F_TITLE, 64)

        def layer(d, col):
            spaced(d, (W / 2, 330), title, fn, col or GOLD, 8, "m")
            w = spaced(d, (W / 2, 640), sub, fs, col or CREAM, 22, "m")
            for sx in (-1, 1):
                x0 = W / 2 + sx * (w / 2 + 40)
                d.rectangle([min(x0, x0 + sx * 160), 676, max(x0, x0 + sx * 160), 679], fill=col or GOLD)
        img = Image.alpha_composite(bg, with_shadow(layer, 14, 230))
    elif typ in ("title", "chapter"):
        bg = darken(lambda x, y: 170 if typ == "title" else 130)
        big = 128 if typ == "title" else 116
        probe = ImageDraw.Draw(Image.new("RGB", (8, 8)))
        while big > 60:  # shrink long titles until they fit with a safe margin
            ft = ImageFont.truetype(F_TITLE, big)
            if sum(probe.textlength(c, font=ft) for c in title) + 10 * (len(title) - 1) <= W - 240:
                break
            big -= 4
        ft, fs, fk = (ImageFont.truetype(F_TITLE, big), ImageFont.truetype(F_TITLE, 62),
                      ImageFont.truetype(F_TITLE, 46))

        def layer(d, col):
            y0 = 360 if typ == "title" else 400
            if top:
                spaced(d, (W / 2, y0), top, fk, col or GOLD, 18, "m")
            d.rectangle([W / 2 - 90, y0 + 78, W / 2 + 90, y0 + 81], fill=col or GOLD)
            spaced(d, (W / 2, y0 + 105), title, ft, col or CREAM, 10, "m")
            if sub:
                spaced(d, (W / 2, y0 + 105 + big + 30), sub, fs, col or GOLD, 20, "m")
        img = Image.alpha_composite(bg, with_shadow(layer, 14, 230))
    elif typ == "tag":  # compact lower-centre keyword card (teasers)
        bg = darken(lambda x, y: 190 * max(0, min(1, (y - 600) / 300)) *
                    math.exp(-(((x - W / 2) / 1100) ** 2)))
        fb, fs = ImageFont.truetype(F_BOLD, 118), ImageFont.truetype(F_TITLE, 46)

        def layer(d, col):
            spaced(d, (W / 2, 770), title, fb, col or GOLD, 6, "m")
            if sub:
                w = spaced(d, (W / 2, 925), sub, fs, col or CREAM, 16, "m")
                for sx in (-1, 1):
                    x0 = W / 2 + sx * (w / 2 + 30)
                    d.rectangle([min(x0, x0 + sx * 110), 952, max(x0, x0 + sx * 110), 954], fill=col or GOLD)
        img = Image.alpha_composite(bg, with_shadow(layer, 12, 230))
    elif typ == "credit":
        fc = ImageFont.truetype(F_SUB, 24)
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))

        def layer(d, col):
            tw = d.textlength(title, font=fc)
            d.text((W - 60 - tw, H - 58), title, font=fc, fill=col or (215, 210, 200, 235))
        img = with_shadow(layer, 4, 220)
    else:
        raise ValueError(typ)
    img.save(path)


# ---------------------------------------------------------------- sound effects
def make_sfx(tmp):
    sr = 44100
    boom = os.path.join(tmp, "boom.wav")
    whoosh = os.path.join(tmp, "whoosh.wav")
    wind = os.path.join(tmp, "wind.wav")
    run(["ffmpeg", "-y", "-f", "lavfi", "-i",
         f"aevalsrc='0.9*sin(2*PI*42*t)*exp(-1.8*t)+0.5*sin(2*PI*63*t)*exp(-3*t)':s={sr}:d=3",
         "-f", "lavfi", "-i", f"anoisesrc=c=brown:a=0.6:r={sr}:d=3",
         "-filter_complex", "[1]lowpass=f=180,afade=t=out:st=0:d=1.6[n];[0][n]amix=inputs=2:normalize=0,"
         "afade=t=in:d=0.01,alimiter=limit=0.9", "-ac", "2", boom])
    run(["ffmpeg", "-y", "-f", "lavfi", "-i", f"anoisesrc=c=pink:a=0.5:r={sr}:d=1.2",
         "-af", "bandpass=f=900:w=1200,afade=t=in:d=0.55:curve=exp,afade=t=out:st=0.55:d=0.65", "-ac", "2", whoosh])
    run(["ffmpeg", "-y", "-f", "lavfi", "-i", f"anoisesrc=c=brown:a=0.7:r={sr}:d=30",
         "-af", "lowpass=f=500,highpass=f=60,tremolo=f=0.15:d=0.6,volume=1.6", "-ac", "2", wind])
    fire = os.path.join(tmp, "fire.wav")
    run(["ffmpeg", "-y", "-f", "lavfi", "-i", f"anoisesrc=c=brown:a=0.8:r={sr}:d=30",
         "-f", "lavfi", "-i", f"anoisesrc=c=white:a=0.3:r={sr}:d=30",
         "-filter_complex", "[0]lowpass=f=700,tremolo=f=0.4:d=0.5[r];"
         "[1]highpass=f=2500,tremolo=f=9:d=0.9,volume=0.35[c];[r][c]amix=inputs=2:normalize=0,volume=1.4",
         "-ac", "2", fire])
    shutter = os.path.join(tmp, "shutter.wav")
    run(["ffmpeg", "-y", "-f", "lavfi", "-i",
         f"aevalsrc='(lt(t,0.012)+0.7*between(t,0.085,0.095))*(random(0)*2-1)':s={sr}:d=0.4",
         "-af", "highpass=f=1200,lowpass=f=9000,aecho=0.6:0.4:9:0.25,volume=3", "-ac", "2", shutter])
    flap = os.path.join(tmp, "flap.wav")  # cloth flapping in gusts
    run(["ffmpeg", "-y", "-f", "lavfi", "-i", f"anoisesrc=c=pink:a=0.7:r={sr}:d=12",
         "-af", "bandpass=f=420:w=500,tremolo=f=7:d=0.85,tremolo=f=0.6:d=0.7,volume=1.8", "-ac", "2", flap])
    riser = os.path.join(tmp, "riser.wav")  # slow tension build into a title card
    run(["ffmpeg", "-y", "-f", "lavfi", "-i",
         f"aevalsrc='(0.5*sin(2*PI*(55*t+9*t*t))+0.3*sin(2*PI*(110*t+18*t*t)))*pow(t/2.6,2)':s={sr}:d=2.6",
         "-f", "lavfi", "-i", f"anoisesrc=c=pink:a=0.4:r={sr}:d=2.6",
         "-filter_complex", "[1]highpass=f=1500,afade=t=in:d=2.5:curve=exp,volume=0.6[n];"
         "[0][n]amix=inputs=2:normalize=0,afade=t=out:st=2.5:d=0.1,alimiter=limit=0.9", "-ac", "2", riser])
    return {"flap": flap, "riser": riser, "boom": boom, "whoosh": whoosh, "wind": wind, "fire": fire, "shutter": shutter}


def run(cmd):
    r = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    if r.returncode:
        sys.stderr.write(r.stderr[-3000:])
        raise SystemExit(f"ffmpeg failed: {' '.join(cmd[:6])}...")


# ---------------------------------------------------------------- main
def main(plan_path, out):
    plan = json.load(open(plan_path))
    base = os.path.dirname(os.path.abspath(plan_path))
    shots = plan["shots"]
    tmp = tempfile.mkdtemp(prefix="montage_")

    xfs = [s.get("xf", XF) for s in shots]  # xf of shot i = transition into shot i
    clips = []
    for i, s in enumerate(shots):
        last = i == len(shots) - 1
        dur = (s["end"] - s["start"]) + (0 if last else xfs[i + 1])
        n = round(dur * FPS)
        src = os.path.join(base, s["img"])
        clip = os.path.join(tmp, f"c{i:03d}.mp4")
        if src.endswith(".mp4"):
            vlen = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
                         "format=duration", "-of", "csv=p=0", src]))
            speed = min(1.0, vlen / dur)
            vf = (f"setpts=PTS/{speed},fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,"
                  f"crop={W}:{H},tpad=stop_mode=clone:stop_duration={dur},trim=duration={dur},setsar=1")
            run(["ffmpeg", "-y", "-i", src, "-an", "-vf", vf, "-c:v", "libx264", "-preset", "medium",
                 "-crf", "12", "-tune", "stillimage", "-pix_fmt", "yuv420p", clip])
        else:
            vf = (f"scale=3840:2160:force_original_aspect_ratio=increase,crop=3840:2160,"
                  f"{zoompan(s.get('move', 'in'), n)},setsar=1")
            run(["ffmpeg", "-y", "-loop", "1", "-framerate", str(FPS), "-t", f"{dur}", "-i", src,
                 "-vf", vf, "-frames:v", str(n), "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                 "-pix_fmt", "yuv420p", clip])
        clips.append((clip, dur))
        print(f"clip {i+1}/{len(shots)} {s['img']} {dur:.2f}s", flush=True)

    total = shots[-1]["end"] - shots[0]["start"]
    inputs, fc = [], []
    for c, _ in clips:
        inputs += ["-i", c]
    prev, offset = "0:v", 0.0
    starts = [0.0]
    for i in range(1, len(clips)):
        starts.append(starts[-1] + clips[i - 1][1] - xfs[i])
    # map clips stay crisp: no grain / vignette while a map is on screen
    maps_on = [(starts[i], starts[i] + clips[i][1]) for i, s_ in enumerate(shots) if s_["img"].endswith(".mp4")]
    clean = "+".join(f"between(t,{a:.3f},{b:.3f})" for a, b in maps_on)
    en = f":enable='not({clean})'" if clean else ""
    for i in range(1, len(clips)):
        offset += clips[i - 1][1] - xfs[i]
        fc.append(f"[{prev}][{i}:v]xfade=transition=fade:duration={xfs[i]}:offset={offset:.3f}[x{i}]")
        prev = f"x{i}"

    # grade: contrast, slight warmth, subtle projector flicker, vignette, grain
    fc.append(f"[{prev}]eq=contrast=1.07:saturation=1.08:eval=frame:"
              f"brightness='0.010*sin(2*PI*t*1.3)+0.006*sin(2*PI*t*7.7)',"
              f"vignette=PI/4.5{en},noise=alls=5:allf=t{en},format=yuva420p[g0]")
    prev = "g0"

    # text overlays
    idx = len(clips)
    for k, o in enumerate(plan.get("overlays", [])):
        png = os.path.join(tmp, f"ov{k}.png")
        s, e = o["start"], o["end"]
        d = e - s
        if o.get("count"):  # number counting up from 0, then holding
            c = o["count"]
            fdir = os.path.join(tmp, f"ov{k}")
            os.makedirs(fdir)
            nf = int(round(d * FPS)) + 1
            prev_txt, prev_png = None, None
            for f in range(nf):
                u = min(1.0, f / FPS / c.get("dur", 1.0))
                v = c["to"] * (1 - (1 - u) ** 3)
                txt = c["fmt"].format(f"{v:.{c.get('dec', 0)}f}".replace(".", ","))
                fp = os.path.join(fdir, f"f{f:04d}.png")
                if txt != prev_txt:
                    make_overlay({**o, "title": txt}, fp)
                    prev_txt, prev_png = txt, fp
                else:
                    os.link(prev_png, fp)
            inputs += ["-framerate", str(FPS), "-i", os.path.join(fdir, "f%04d.png")]
        else:
            make_overlay(o, png)
            inputs += ["-loop", "1", "-framerate", str(FPS), "-t", f"{d:.3f}", "-i", png]
        fin, fout = (0.03, d - 0.05) if o["type"] == "flash" else (0.6, 0.6)
        fc.append(f"[{idx}:v]format=rgba,fade=t=in:st=0:d={fin}:alpha=1,"
                  f"fade=t=out:st={max(0, d-fout):.3f}:d={fout}:alpha=1,setpts=PTS+{s}/TB[o{k}]")
        drift = "0" if o["type"] in ("lower", "credit", "flash") else f"'14*max(0,1-(t-{s})/0.8)'"
        fc.append(f"[{prev}][o{k}]overlay=x=0:y={drift}:enable='between(t,{s},{e})':eof_action=pass[ov{k}]")
        prev = f"ov{k}"
        idx += 1

    fi, fo = plan.get("fade_in", 0), plan.get("fade_out", 0)
    vtail = "format=yuv420p"
    if fi:
        vtail += f",fade=t=in:st=0:d={fi}"
    if fo:
        vtail += f",fade=t=out:st={total-fo:.3f}:d={fo}"
    fc.append(f"[{prev}]{vtail}[vout]")

    # audio: narration + sfx + ambience
    sfx = make_sfx(tmp)
    a_start, a_end = plan.get("audio_start", 0), plan["audio_end"]
    inputs += ["-i", os.path.join(base, plan["audio"])]
    fc.append(f"[{idx}:a]atrim={a_start}:{a_end},asetpts=PTS-STARTPTS,aformat=channel_layouts=stereo,"
              f"apad,atrim=0:{total}[narr]")
    idx += 1
    mix = ["[narr]"]
    for k, o in enumerate(plan.get("overlays", [])):
        if o["type"] in ("credit", "flash") or o.get("silent"):
            continue
        kind, vol = {"lower": ("whoosh", 0.22), "tag": ("whoosh", 0.14)}.get(o["type"], ("boom", 0.55))
        inputs += ["-i", sfx[kind]]
        ms = int(o["start"] * 1000)
        fc.append(f"[{idx}:a]volume={vol},adelay={ms}|{ms}[s{k}]")
        mix.append(f"[s{k}]")
        idx += 1
    for k, x in enumerate(plan.get("sfx", [])):
        inputs += ["-i", sfx[x["kind"]] if x["kind"] in sfx else os.path.join(base, x["kind"])]
        ms = int(x["at"] * 1000)
        fc.append(f"[{idx}:a]volume={x.get('vol', 0.4)},adelay={ms}|{ms}[x{k}]")
        mix.append(f"[x{k}]")
        idx += 1
    for k, a in enumerate(plan.get("ambience", [])):
        d = a["end"] - a["start"]
        inputs += ["-stream_loop", "-1", "-i", sfx[a["type"]]]
        ms = int(a["start"] * 1000)
        fc.append(f"[{idx}:a]atrim=0:{d},volume={a.get('vol', 0.12)},afade=t=in:d=1.5,"
                  f"afade=t=out:st={max(0, d-1.5)}:d=1.5,adelay={ms}|{ms}[w{k}]")
        mix.append(f"[w{k}]")
        idx += 1
    mus = plan.get("music")
    if mus:
        inputs += ["-stream_loop", "-1", "-i", os.path.join(base, mus["file"])]
        fc.append(f"[{idx}:a]atrim=0:{total},volume={mus.get('vol', 0.1)},afade=t=in:d={mus.get('fade_in', 2)},"
                  f"afade=t=out:st={max(0, total-mus.get('fade_out', 2)):.3f}:d={mus.get('fade_out', 2)},"
                  f"aformat=channel_layouts=stereo[mus]")
        mix.append("[mus]")
        idx += 1
    fc.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0:duration=first,"
              f"afade=t=out:st={total-0.5:.3f}:d=0.5,alimiter=limit=0.95[aout]")

    cmd = ["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "[aout]",
           "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-c:a", "aac", "-b:a", "192k",
           "-t", f"{total}", "-movflags", "+faststart", out]
    run(cmd)
    print("done", out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
