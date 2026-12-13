"""YouTube thumbnail: saturated map + Maximinus cut-out + bold two-line text (python3 thumb/make_thumb.py)"""
import math, sys
from PIL import Image, ImageEnhance, ImageDraw, ImageFont, ImageFilter
W, H = 1280, 720
D = 'thumb/'
ANTON = D + 'fonts/Anton-Regular.ttf'

def base_map():
    o = Image.open(D + 'map_bg.png').convert('RGB')          # 1920x1080 still of M5_02
    cw, ch = 1400, 788
    hz = (1143, 272)                                           # Harzhorn in the still
    x0, y0 = int(hz[0] - 0.45 * cw), int(hz[1] - 0.30 * ch)
    x0 = max(0, min(x0, o.width - cw)); y0 = max(0, min(y0, o.height - ch))
    m = o.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.LANCZOS)
    m = ImageEnhance.Color(m).enhance(2.0)
    m = ImageEnhance.Contrast(m).enhance(1.2)
    f = W / cw
    P = lambda x, y: ((x - x0) * f, (y - y0) * f)
    return m, P

def bez(p0, c, p1, n=60):
    return [((1-t)**2*p0[0] + 2*(1-t)*t*c[0] + t*t*p1[0], (1-t)**2*p0[1] + 2*(1-t)*t*c[1] + t*t*p1[1]) for t in [i/n for i in range(n+1)]]

def big_arrow(img, pts, w, col):
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ex, ey = pts[-1]; bx, by = pts[-6]
    ln = math.hypot(ex-bx, ey-by); ux, uy = (ex-bx)/ln, (ey-by)/ln
    L = w * 2.2
    head = [(ex + ux*L*0.6, ey + uy*L*0.6), (ex - ux*L*0.6 - uy*L, ey - uy*L*0.6 + ux*L), (ex - ux*L*0.6 + uy*L, ey - uy*L*0.6 - ux*L)]
    body = pts[:-4]
    for wd, c in ((w + 12, (255, 255, 255, 255)), (w, col)):
        d.line(body, fill=c, width=int(wd), joint='curve')
    d.polygon([(head[0][0]+ux*8, head[0][1]+uy*8), (head[1][0]-uy*9-ux*6, head[1][1]+ux*9-uy*6), (head[2][0]+uy*9-ux*6, head[2][1]-ux*9-uy*6)], fill=(255,255,255,255))
    d.polygon(head, fill=col)
    sh = lay.split()[3].filter(ImageFilter.GaussianBlur(8))
    shadow = Image.new('RGBA', img.size, (0, 0, 0, 150)); shadow.putalpha(sh.point(lambda v: int(v*0.6)))
    img.alpha_composite(shadow, (6, 8)); img.alpha_composite(lay)

def burst(img, c, r, col=(255, 140, 0, 255), col2=(255, 230, 60, 255)):
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for rr, cc, k in ((r*1.12, (255, 255, 255, 255), 0.5), (r, col, 0.5), (r*0.62, col2, 0.45)):
        pts = []
        for i in range(24):
            a = i / 24 * 2 * math.pi
            q = rr if i % 2 == 0 else rr * k
            pts.append((c[0] + q*math.cos(a), c[1] + q*math.sin(a)))
        d.polygon(pts, fill=cc)
    img.alpha_composite(lay)

def swords(img, c, s):
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for sg in (1, -1):
        a = math.radians(45*sg); ux, uy = math.sin(a), -math.cos(a)
        tip = (c[0]+ux*s, c[1]+uy*s); pom = (c[0]-ux*s*0.8, c[1]-uy*s*0.8)
        g = (c[0]-ux*s*0.4, c[1]-uy*s*0.4)
        for wd, col in ((s*0.26, (255,255,255,255)), (s*0.14, (30,30,30,255))):
            d.line([pom, tip], fill=col, width=int(wd))
            d.line([(g[0]-uy*s*0.3, g[1]+ux*s*0.3), (g[0]+uy*s*0.3, g[1]-ux*s*0.3)], fill=col, width=int(wd*0.9))
    img.alpha_composite(lay)

def text(img, lines, x, ybot):
    d = ImageDraw.Draw(img)
    y = ybot
    for t, size, col in reversed(lines):
        f = ImageFont.truetype(ANTON, size)
        bb = d.textbbox((0, 0), t, font=f, stroke_width=0)
        h = bb[3] - bb[1]
        y -= h + 14
        sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
        sd.text((x - bb[0] + 6, y - bb[1] + 8), t, font=f, fill=(0, 0, 0, 200), stroke_width=10, stroke_fill=(0, 0, 0, 200))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
        d.text((x - bb[0], y - bb[1]), t, font=f, fill=col, stroke_width=8, stroke_fill=(10, 10, 10))

def badge(img, t, x, y, size=46, bg=(200, 20, 20)):
    d = ImageDraw.Draw(img); f = ImageFont.truetype(ANTON, size)
    bb = d.textbbox((0, 0), t, font=f)
    pad = 14
    d.rounded_rectangle([x, y, x + bb[2]-bb[0] + 2*pad, y + bb[3]-bb[1] + 2*pad], radius=10, fill=bg + (255,), outline=(255,255,255), width=4)
    d.text((x + pad - bb[0], y + pad - bb[1]), t, font=f, fill=(255, 255, 255))

def portrait(img, scale, xr, yb):
    p = Image.open(D + 'maximinus_cut.png').convert('RGBA')
    p = p.crop(p.getbbox())
    p = p.resize((int(p.width*scale), int(p.height*scale)), Image.LANCZOS)
    p = ImageEnhance.Contrast(p).enhance(1.1)
    # warm rim light / dark outer glow so he pops off the map
    a = p.split()[3]
    glow = Image.new('RGBA', p.size, (0, 0, 0, 0)); glow.putalpha(a.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v*0.85)))
    x, y = xr - p.width, yb - p.height
    img.alpha_composite(glow, (x, y)); img.alpha_composite(p, (x, y))

def make(out, lines, scale=0.82, tag='235 n. Chr.'):
    m, P = base_map()
    hz0 = P(1143, 272); hx, hy = int(hz0[0]), int(hz0[1])
    m.paste(m.crop((hx + 15, hy - 125, hx + 190, hy - 60)), (hx + 15, hy - 62))   # hide the map's own HARZHORN label
    img = m.convert('RGBA')
    vign = Image.new('L', (W, H), 0); ImageDraw.Draw(vign).rectangle([0, int(H*0.55), W, H], fill=170)
    dark = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dark.putalpha(vign.filter(ImageFilter.GaussianBlur(90)))
    img.alpha_composite(dark)
    mainz = P(660, 1037); hz = P(1143, 272)
    big_arrow(img, bez((mainz[0]-60, H+30), (mainz[0]+40, hz[1]+150), (hz[0]-28, hz[1]+28)), 30, (220, 25, 25, 255))
    burst(img, hz, 62)
    swords(img, hz, 40)
    portrait(img, scale, W + 30, H)
    badge(img, 'HARZHORN', int(hz[0]) - 95, int(hz[1]) - 125, size=40, bg=(20, 20, 20))
    badge(img, tag, 34, 30)
    text(img, lines, 40, H - 26)
    img.convert('RGB').save(out, quality=95)
    print(out)

if __name__ == '__main__':
    make(D + 'thumb_A.jpg', [('DIE VERGESSENE', 96, (255, 255, 255)), ('SCHLACHT', 132, (255, 214, 0))])
    make(D + 'thumb_B.jpg', [('ROM TIEF IN', 96, (255, 255, 255)), ('GERMANIEN?!', 128, (255, 214, 0))])
    make(D + 'thumb_C.jpg', [('SCHLACHT, DIE ES', 84, (255, 255, 255)), ('NICHT GEBEN DURFTE', 100, (255, 214, 0))], scale=0.78)
