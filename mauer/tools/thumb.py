import sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
sys.path.insert(0, 'tools')
import montage
W, H = 1280, 720
YEL = (255, 214, 0)

def cover(path, w, h, fx=0.5, fy=0.5, z=1.0):
    im = Image.open(path).convert('RGB')
    s = max(w / im.width, h / im.height) * z
    im = im.resize((round(im.width * s) + 1, round(im.height * s) + 1), Image.LANCZOS)
    x = round((im.width - w) * fx); y = round((im.height - h) * fy)
    return im.crop((x, y, x + w, y + h))

def punch(im, c=1.25, s=1.2, b=1.05):
    im = ImageEnhance.Contrast(im).enhance(c)
    im = ImageEnhance.Color(im).enhance(s)
    return ImageEnhance.Brightness(im).enhance(b)

def text(img, xy, s, size, fill, anchor='la', stroke=8):
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(montage.F_BOLD, size)
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0] + 6, xy[1] + 8), s, font=f, fill=(0, 0, 0, 200), anchor=anchor,
                            stroke_width=stroke, stroke_fill=(0, 0, 0, 200))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0))

def grad_left(img, a=230, end=0.6):
    g = Image.new('L', (W, 1))
    for x in range(W):
        g.putpixel((x, 0), int(a * max(0, 1 - x / (W * end))))
    img.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, 255)), (0, 0)) if False else None
    m = g.resize((W, H)); blk = Image.new('RGBA', (W, H), (0, 0, 0, 0)); blk.putalpha(m)
    img.alpha_composite(blk)

if __name__ == '__main__':
    A = "assets/"
    # T1: collage of four escapes
    t = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    tiles = [(A + 'teil3/L3_02.jpg', .5, .3), (A + 'teil4/L4_20.jpg', .5, .5),
             (A + 'teil5/L5_11.jpg', .5, .5), (A + 'teil7/L7_14.jpg', .5, .35)]
    tw, th = W // 2, H // 2
    for i, (p, fx, fy) in enumerate(tiles):
        t.paste(punch(cover(p, tw - 4, th - 4, fx, fy)).convert('RGBA'), ((i % 2) * tw + 2, (i // 2) * th + 2))
    band = Image.new('RGBA', (W, 250), (0, 0, 0, 175)); t.alpha_composite(band, (0, 235))
    text(t, (W // 2, 300), '5 VERRÜCKTE FLUCHTEN', 96, YEL, 'mm')
    text(t, (W // 2, 410), 'AUS DER DDR', 86, (255, 255, 255), 'mm')
    t.convert('RGB').save('build/thumb/T1_collage.jpg', quality=92)

    # T2: real archive photo 1989, people on the wall
    t = punch(cover(A + 'teil8/screens/A8_03_crop.png', W, H, .5, .2), 1.15, 1.25).convert('RGBA')
    grad_left(t, 210, 0.7)
    text(t, (60, 330), 'ÜBER DIE', 120, (255, 255, 255))
    text(t, (60, 470), 'MAUER!', 150, YEL)
    t.convert('RGB').save('build/thumb/T2_archiv.jpg', quality=92)

    # T3: man at the wall with barbed wire
    t = punch(cover(A + 'teil3/L3_16.jpg', W, H, .05, .35, 1.35), 1.3, 1.1).convert('RGBA')
    grad_left(t, 220, 0.55)
    text(t, (50, 250), 'FLUCHT', 150, YEL)
    text(t, (55, 420), 'AUS DER DDR', 92, (255, 255, 255))
    t.convert('RGB').save('build/thumb/T3_mauer.jpg', quality=92)

    # ---------------- second round
    RED = (230, 30, 30)
    def arrow(img, p0, p1, w=22, col=RED):
        import math
        d = ImageDraw.Draw(img)
        ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0]); hl = w * 2.6
        base = (p1[0] - hl * math.cos(ang), p1[1] - hl * math.sin(ang))
        for ww, c in ((w + 10, (0, 0, 0)), (w, col)):
            d.line([p0, base], fill=c, width=ww)
            k = 1.0 if c == col else 1.25
            pts = [p1, (base[0] + k * hl * .55 * math.cos(ang + 1.57), base[1] + k * hl * .55 * math.sin(ang + 1.57)),
                   (base[0] + k * hl * .55 * math.cos(ang - 1.57), base[1] + k * hl * .55 * math.sin(ang - 1.57))]
            d.polygon(pts, fill=c)

    def vignette(img, a=170):
        m = Image.new('L', (W, H), 0); dd = ImageDraw.Draw(m)
        dd.ellipse([-200, -150, W + 200, H + 150], fill=255)
        m = m.filter(ImageFilter.GaussianBlur(140))
        blk = Image.new('RGBA', (W, H), (0, 0, 0, a)); blk.putalpha(Image.eval(m, lambda v: int(a * (1 - v / 255))))
        img.alpha_composite(blk)

    # T4: car under the barrier
    t = punch(cover(A + 'teil4/L4_20.jpg', W, H, .5, .55, 1.15), 1.3, 1.25).convert('RGBA')
    vignette(t, 200)
    text(t, (W // 2, 120), 'UNTER DER SCHRANKE', 96, (255, 255, 255), 'mm')
    text(t, (W // 2, 230), 'DURCH?!', 120, YEL, 'mm')
    arrow(t, (300, 560), (560, 440))
    t.convert('RGB').save('build/thumb/T4_schranke.jpg', quality=92)

    # T5: real family photo + balloon
    t = punch(cover(A + 'teil7/L7_12.jpg', W, H, .5, .45, 1.1), 1.3, 1.3).convert('RGBA')
    ph = Image.open(A + 'teil7/screens/A7_01_crop.png').convert('RGB'); ph.thumbnail((560, 400))
    ph = punch(ph, 1.2, 1.0, 1.05)
    fr = Image.new('RGBA', (ph.width + 24, ph.height + 24), (245, 240, 228, 255)); fr.paste(ph, (12, 12))
    fr = fr.rotate(4, expand=True, resample=Image.BICUBIC)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh.paste((0, 0, 0, 180), (40, 300, 40 + fr.width, 300 + fr.height))
    t.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    t.alpha_composite(fr, (25, 285))
    text(t, (40, 40), 'MIT DEM BALLON', 92, (255, 255, 255))
    text(t, (40, 150), 'AUS DER DDR', 110, YEL)
    t.convert('RGB').save('build/thumb/T5_ballon_echt.jpg', quality=92)

    # T6: real 1989 photo, close faces
    t = punch(cover(A + 'teil8/screens/A8_05_crop.png', W, H, .5, .3, 1.0), 1.2, 1.3).convert('RGBA')
    vignette(t, 150)
    band = Image.new('RGBA', (W, 170), (200, 20, 20, 235)); t.alpha_composite(band, (0, H - 170))
    text(t, (W // 2, H - 85), 'DIE MAUER IST WEG!', 100, (255, 255, 255), 'mm', 6)
    t.convert('RGB').save('build/thumb/T6_mauerfall.jpg', quality=92)

    # ---------------- third round: dark, cinematic, real archive photos
    import random
    def grade(im, tint=(0.85, 0.95, 1.05), gamma=1.35, c=1.35):
        im = ImageEnhance.Contrast(im.convert('L').convert('RGB')).enhance(c)
        im = im.point(lambda v: int(255 * (v / 255) ** gamma))
        r, g, b = im.split()
        r = r.point(lambda v: min(255, int(v * tint[0]))); g = g.point(lambda v: min(255, int(v * tint[1])))
        b = b.point(lambda v: min(255, int(v * tint[2]) + 6))
        return Image.merge('RGB', (r, g, b))

    def grain(img, amt=14):
        random.seed(1)
        n = Image.effect_noise((W, H), amt).convert('RGB')
        return Image.blend(img.convert('RGB'), Image.composite(n, img.convert('RGB'), Image.new('L', (W, H), 40)), 0.35).convert('RGBA')

    def elegant(img, xy, s, size, fill, spacing=14, anchor='l', font=None):
        f = ImageFont.truetype(font or montage.F_TITLE, size)
        d = ImageDraw.Draw(img)
        total = sum(d.textlength(ch, font=f) for ch in s) + spacing * (len(s) - 1)
        x = xy[0] - (total / 2 if anchor == 'm' else 0)
        sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
        xx = x
        for ch in s:
            sd.text((xx + 3, xy[1] + 4), ch, font=f, fill=(0, 0, 0, 230)); xx += d.textlength(ch, font=f) + spacing
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
        for ch in s:
            d.text((x, xy[1]), ch, font=f, fill=fill); x += d.textlength(ch, font=f) + spacing
        return total

    CREAM = (236, 228, 210)
    def grad_bottom(img, a=245, start=0.35):
        g = Image.new('L', (1, H))
        for y in range(H):
            g.putpixel((0, y), int(a * min(1, max(0, (y / H - start) / (1 - start)) ** 1.2)))
        blk = Image.new('RGBA', (W, H), (4, 6, 10, 0)); blk.putalpha(g.resize((W, H))); img.alpha_composite(blk)

    def dark_thumb(src, out, fx, fy, z, big, small, top='1961 – 1989', gamma=1.75):
        t = grade(cover(src, W, H, fx, fy, z), (0.82, 0.93, 1.04), gamma, 1.4).convert('RGBA')
        vignette(t, 250)
        grad_bottom(t)
        t = grain(t)
        elegant(t, (W // 2, 455), top, 32, (205, 60, 50), 12, 'm')
        elegant(t, (W // 2, 500), big, 120, CREAM, 18, 'm', montage.F_BOLD)
        elegant(t, (W // 2, 640), small, 40, (195, 185, 165), 16, 'm')
        t.convert('RGB').save(out, quality=93)

    dark_thumb(A + 'teil2/A2_05.jpg', 'build/thumb/D1_brandenburger_tor.jpg', .5, .3, 1.05, 'FLUCHT', 'AUS DER DDR')
    dark_thumb(A + 'teil2/screens/A2_04_crop.png', 'build/thumb/D2_ueber_die_mauer.jpg', .6, .25, 1.1, 'GETRENNT', 'DIE VERRÜCKTESTEN FLUCHTEN')
    dark_thumb(A + 'teil3/screens/A3_02_crop.png', 'build/thumb/D3_mauerbau.jpg', .7, .2, 1.05, 'EINGEMAUERT', 'UND TROTZDEM GEFLOHEN')
