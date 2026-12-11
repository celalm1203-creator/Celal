from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W, H = 1280, 720
ANTON = 'assets/fonts/Anton-Regular.ttf'
RED = (214, 32, 32); WHITE = (245, 242, 236); GOLD = (255, 196, 64)

def load(path, box):
    im = Image.open(path).convert('RGB').crop(box)
    s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = (im.width - W) // 2; y = (im.height - H) // 2
    im = im.crop((x, y, x + W, y + H))
    im = ImageEnhance.Contrast(im).enhance(1.12)
    return im.filter(ImageFilter.UnsharpMask(2, 70, 2)).convert('RGBA')

def word(img, xy, s, size, fill, anchor='la', glow=None):
    f = ImageFont.truetype(ANTON, size)
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    d.text((xy[0], xy[1] + 6), s, font=f, fill=(0, 0, 0, 220), anchor=anchor)
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    if glow:
        g = Image.new('RGBA', img.size, (0, 0, 0, 0))
        ImageDraw.Draw(g).text(xy, s, font=f, fill=glow, anchor=anchor)
        img.alpha_composite(g.filter(ImageFilter.GaussianBlur(18)))
    ImageDraw.Draw(img).text(xy, s, font=f, fill=fill, anchor=anchor)
    return ImageDraw.Draw(img).textbbox(xy, s, font=f, anchor=anchor)

# 1) crack in the wall
t = load('assets/thumb/riss.jpg', (0, 0, 1344, 768))
b = word(t, (W // 2, 36), 'DER AUSWEG', 150, WHITE, 'ma', glow=(255, 170, 60, 140))
ImageDraw.Draw(t).rectangle([W // 2 - 110, b[3] + 22, W // 2 + 110, b[3] + 32], fill=RED)
t.convert('RGB').save('build/thumb/S1_ausweg.jpg', quality=94)

# 2) searchlight, tiny man
t = load('assets/thumb/scheinwerfer.jpg', (0, 50, 1344, 724))
b = word(t, (60, 120), 'UNMÖGLICH', 170, WHITE)
word(t, (b[2] + 8, 120), '?', 170, RED)
ImageDraw.Draw(t).rectangle([64, b[3] + 26, 300, b[3] + 38], fill=RED)
t.convert('RGB').save('build/thumb/S2_unmoeglich.jpg', quality=94)
