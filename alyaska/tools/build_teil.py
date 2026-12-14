#!/usr/bin/env python3
"""Build one part (Teil) of the Harzhorn video from its shot plan (tool taken over from the Mauer video).

  python3 tools/build_teil.py plan/teil1_shots.json out.mp4 [--until SECONDS]

- inserts the planned pauses into the narration
- Leonardo shots (L*): full frame, optional blur boxes over stray lettering
- archive shots (A*): print with a white border on a blurred background + source credit
  (black-and-white by default, "bw": false keeps a modern colour photo in colour)
- map shots (M*): ready-made clips from maps/<id>.mp4 (a dark placeholder if still missing)
Everything is handed to montage.py (Ken Burns, crossfades, grade, overlays, sound).
"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import montage  # noqa: E402

BW, BH = 3840, 2160


def find_src(teil, sid):
    d = os.path.join(ROOT, "assets", f"teil{teil}")
    for name in (f"{sid}.jpg", f"{sid}.png", f"screens/{sid}_crop.png"):
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p
    return None


def trim_white(im):
    """Remove white paper margins and the Bundesarchiv caption strip."""
    g = ImageOps.grayscale(im)
    w, h = g.size
    px = g.load()

    def light(line):
        vals = list(line)
        return sum(v > 225 for v in vals) / len(vals) > 0.9

    top, bot, left, right = 0, h - 1, 0, w - 1
    while top < h // 4 and light(px[x, top] for x in range(w)): top += 1
    while bot > h * 3 // 4 and light(px[x, bot] for x in range(w)): bot -= 1
    while left < w // 4 and light(px[left, y] for y in range(top, bot)): left += 1
    while right > w * 3 // 4 and light(px[right, y] for y in range(top, bot)): right -= 1
    return im.crop((left, top, right + 1, bot + 1))


def archive_frame(src, out, bw=True):
    photo = trim_white(Image.open(src).convert("RGB"))
    if not bw:
        return colour_frame(photo, out)
    photo = ImageOps.autocontrast(ImageOps.grayscale(photo), cutoff=0.5)
    # background: the same photo, blurred and dark
    bg = ImageOps.fit(photo, (BW, BH), Image.LANCZOS).filter(ImageFilter.GaussianBlur(60))
    bg = ImageEnhance.Brightness(bg).enhance(0.32).convert("RGB")
    # foreground print
    maxw, maxh = int(BW * 0.80), int(BH * 0.80)
    r = min(maxw / photo.width, maxh / photo.height)
    fg = photo.resize((int(photo.width * r), int(photo.height * r)), Image.LANCZOS)
    fg = fg.filter(ImageFilter.UnsharpMask(radius=3, percent=60, threshold=2))
    tone = Image.merge("RGB", [fg.point(lambda v: min(255, int(v * 1.02 + 4))), fg,
                               fg.point(lambda v: int(v * 0.95))])  # faint warm paper tone
    b = 26
    card = Image.new("RGB", (tone.width + 2 * b, tone.height + 2 * b), (236, 232, 222))
    card.paste(tone, (b, b))
    x0, y0 = (BW - card.width) // 2, (BH - card.height) // 2
    shadow = Image.new("L", (BW, BH), 0)
    ImageDraw.Draw(shadow).rectangle([x0 + 18, y0 + 24, x0 + card.width + 18, y0 + card.height + 24], fill=200)
    shadow = shadow.filter(ImageFilter.GaussianBlur(28))
    bg.paste(Image.new("RGB", (BW, BH), (0, 0, 0)), (0, 0), shadow)
    bg.paste(card, (x0, y0))
    bg.save(out, quality=95)


def colour_frame(photo, out):
    """modern colour photo: same print layout as the archive photos, colours slightly muted"""
    photo = ImageEnhance.Color(ImageOps.autocontrast(photo, cutoff=0.3)).enhance(0.85)
    bg = ImageOps.fit(photo, (BW, BH), Image.LANCZOS).filter(ImageFilter.GaussianBlur(60))
    bg = ImageEnhance.Brightness(bg).enhance(0.30)
    r = min(BW * 0.80 / photo.width, BH * 0.80 / photo.height)
    fg = photo.resize((int(photo.width * r), int(photo.height * r)), Image.LANCZOS)
    fg = fg.filter(ImageFilter.UnsharpMask(radius=3, percent=50, threshold=2))
    b = 26
    card = Image.new("RGB", (fg.width + 2 * b, fg.height + 2 * b), (236, 232, 222))
    card.paste(fg, (b, b))
    x0, y0 = (BW - card.width) // 2, (BH - card.height) // 2
    shadow = Image.new("L", (BW, BH), 0)
    ImageDraw.Draw(shadow).rectangle([x0 + 18, y0 + 24, x0 + card.width + 18, y0 + card.height + 24], fill=200)
    bg.paste(Image.new("RGB", (BW, BH), (0, 0, 0)), (0, 0), shadow.filter(ImageFilter.GaussianBlur(28)))
    bg.paste(card, (x0, y0))
    bg.save(out, quality=95)


def blur_shape(draw, b):
    """Draw one blur shape into a mask; return its blur radius."""
    if isinstance(b, dict):
        if "poly" in b:
            draw.polygon([tuple(p) for p in b["poly"]], fill=255)
        elif "ring" in b:  # [cx, cy, outer, inner] or [cx, cy, outer_x, outer_y, inner_x, inner_y]
            r = b["ring"]
            cx, cy = r[0], r[1]
            ox, oy, ix, iy = (r[2], r[2], r[3], r[3]) if len(r) == 4 else r[2:6]
            draw.ellipse((cx - ox, cy - oy, cx + ox, cy + oy), fill=255)
            draw.ellipse((cx - ix, cy - iy, cx + ix, cy + iy), fill=0)
        return b.get("r", 10)
    x0, y0, x1, y1 = b[:4]
    draw.rounded_rectangle((x0, y0, x1, y1), radius=min(8, (y1 - y0) // 3), fill=255)
    return b[4] if len(b) > 4 else 10


def cleaned_leonardo(src, boxes, out):
    """Hide stray lettering. Each entry, in source pixels, is [x0, y0, x1, y1(, radius)],
    {"poly": [[x, y], ...], "r": radius} or {"ring": [...], "r": radius}; {"keep": [[x, y], ...]}
    marks an area that stays sharp. All edges are soft, so no hard shape shows."""
    im = Image.open(src).convert("RGB")
    keep = Image.new("L", im.size, 0)
    masks = {}
    for b in boxes:
        if isinstance(b, dict) and "keep" in b:
            ImageDraw.Draw(keep).polygon([tuple(p) for p in b["keep"]], fill=255)
            continue
        shape = Image.new("L", im.size, 0)
        radius = blur_shape(ImageDraw.Draw(shape), b)
        masks[radius] = ImageChops.lighter(masks[radius], shape) if radius in masks else shape
    for radius, mask in masks.items():
        mask = ImageChops.subtract(mask, keep).filter(ImageFilter.GaussianBlur(3))
        im = Image.composite(im.filter(ImageFilter.GaussianBlur(radius)), im, mask)
    hsv = np.asarray(im.convert("HSV"), np.float32)
    if hsv[..., 1].mean() < 18:  # a black-and-white Leonardo image: give it the cold night toning
        im = ImageOps.colorize(im.convert("L"), black=(8, 12, 16), mid=(104, 112, 116), white=(236, 230, 214))
    im.save(out, quality=95)


def placeholder(sid, out):
    im = Image.new("RGB", (BW, BH), (14, 16, 20))
    montage_font = montage.ImageFont.truetype(montage.F_TITLE, 120)
    ImageDraw.Draw(im).text((BW // 2, BH // 2), f"{sid} fehlt", font=montage_font, fill=(90, 90, 90), anchor="mm")
    im.save(out)


def with_pauses(audio, pauses, out):
    """Insert silence at the given times; return a function mapping old time -> new time."""
    pauses = sorted(pauses, key=lambda p: p["at"])
    parts, prev, fc, n = [], 0.0, [], 0
    for p in pauses:
        fc.append(f"[0:a]atrim={prev}:{p['at']},asetpts=PTS-STARTPTS[a{n}]")
        fc.append(f"anullsrc=r=44100:cl=mono,atrim=0:{p['dur']}[s{n}]")
        parts += [f"[a{n}]", f"[s{n}]"]
        prev, n = p["at"], n + 1
    fc.append(f"[0:a]atrim={prev},asetpts=PTS-STARTPTS[a{n}]")
    parts.append(f"[a{n}]")
    fc.append(f"{''.join(parts)}concat=n={len(parts)}:v=0:a=1,aformat=sample_rates=44100:channel_layouts=mono[out]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", audio, "-filter_complex", ";".join(fc),
                    "-map", "[out]", out], check=True)

    def shift(t):
        return t + sum(p["dur"] for p in pauses if p["at"] <= t + 1e-6)
    return shift


def sound(kind):
    """built-in effect name (boom, whoosh, shutter ...) or a file path relative to the project"""
    p = os.path.join(ROOT, kind)
    return p if os.path.exists(p) else kind


def main():
    plan_path, out = sys.argv[1], sys.argv[2]
    until = float(sys.argv[sys.argv.index("--until") + 1]) if "--until" in sys.argv else None
    plan = json.load(open(plan_path))
    teil = plan.get("teil", 1)
    build = os.path.join(ROOT, "build", f"teil{teil}")
    os.makedirs(build, exist_ok=True)

    voice = os.path.join(build, "voice.wav")
    shift = with_pauses(os.path.join(ROOT, plan["audio"]), plan.get("insert_pauses", []), voice)

    shots = []
    for s in plan["shots"]:
        sid, kind = s["id"], s["id"][0]
        start, end = shift(s["start"]), shift(s["end"])
        if s is plan["shots"][-1]:
            end = shift(s["end"]) + plan.get("tail", 0.4)
        if until is not None and start >= until:
            break
        src = os.path.join(ROOT, s["src"]) if s.get("src") else find_src(teil, sid)
        if kind == "M" and os.path.exists(os.path.join(ROOT, "maps", f"{sid}.mp4")):
            img, move = os.path.join(ROOT, "maps", f"{sid}.mp4"), "in"
        elif src is None:
            img, move = os.path.join(build, f"{sid}_missing.png"), "in"
            placeholder(sid, img)
        elif kind == "A":
            img, move = os.path.join(build, f"{sid}_print.jpg"), s.get("move_a", "soft")
            archive_frame(src, img, s.get("bw", True))
        else:
            img, move = os.path.join(build, f"{sid}.jpg"), s["move"]
            cleaned_leonardo(src, s.get("blur", []), img)
        shots.append({"img": img, "start": round(start, 3), "end": round(end, 3), "move": move})
        if "xf" in s:
            shots[-1]["xf"] = s["xf"]
    if until is not None:
        shots[-1]["end"] = min(shots[-1]["end"], until)
    total_end = shots[-1]["end"]

    def keep(o):
        return o["start"] < total_end

    overlays = []
    for o in plan.get("overlays", []):
        o = dict(o, start=shift(o["start"]), end=min(shift(o["end"]), total_end))
        if keep(o):
            overlays.append(o)
    for s in plan["shots"]:  # source line under every archive photo
        if s["id"].startswith("A") and s.get("credit"):
            o = {"type": "credit", "start": shift(s["start"]) + 0.3, "end": min(shift(s["end"]), total_end),
                 "title": s["credit"]}
            if keep(o) and o["end"] > o["start"]:
                overlays.append(o)
    mplan = {"audio": voice, "audio_start": 0, "audio_end": total_end, "shots": shots,
             "overlays": overlays, "fade_in": plan.get("fade_in", 1.0), "fade_out": 0.8 if until else 0,
             "ambience": [dict(a, start=shift(a["start"]), end=min(shift(a["end"]), total_end))
                          for a in plan.get("ambience", []) if shift(a["start"]) < total_end],
             "sfx": [dict(x, at=shift(x["at"]), kind=sound(x["kind"])) for x in plan.get("sfx", [])
                     if shift(x["at"]) < total_end]}
    if plan.get("music"):
        mplan["music"] = dict(plan["music"], file=os.path.join(ROOT, plan["music"]["file"]))
    mp = os.path.join(build, "montage_plan.json")
    json.dump(mplan, open(mp, "w"), ensure_ascii=False, indent=1)
    montage.main(mp, out)


if __name__ == "__main__":
    main()
