import sys
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
sys.path.insert(0, 'tools')
from thumb import text, punch, W, H, YEL
A = 'assets/thumb/'

def fit(path, box, cx, cy=None):
    im = Image.open(path).convert('RGB').crop(box)
    s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = round((im.width - W) * cx); y = round((im.height - H) * (cy if cy is not None else .5))
    return im.crop((x, y, x + W, y + H))

def finish(im, c=1.18, s=1.15):
    im = punch(im, c, s, 1.0)
    return im.filter(ImageFilter.UnsharpMask(radius=2, percent=90, threshold=2)).convert('RGBA')

def darken_side(img, side='left', a=200, frac=0.5):
    g = Image.new('L', (W, 1))
    for x in range(W):
        u = x / W if side == 'left' else 1 - x / W
        g.putpixel((x, 0), int(a * max(0, 1 - u / frac) ** 1.3))
    blk = Image.new('RGBA', (W, H), (0, 0, 0, 0)); blk.putalpha(g.resize((W, H))); img.alpha_composite(blk)

# 1) hidden girl
t = finish(fit(A + 'versteckt.jpg', (0, 100, 1344, 665), .62), 1.15, 1.1)
darken_side(t, 'left', 170, .35)
text(t, (40, 560), 'VERSTECKT!', 150, YEL, 'la', 10)
t.convert('RGB').save('build/thumb/K1_versteckt.jpg', quality=93)

# 2) child at the wall
src = Image.open(A + 'kind_mauer.jpg').convert('RGB')
patch = src.crop((1100, 345, 1160, 405)).convert('L').convert('RGB').filter(ImageFilter.GaussianBlur(4))
src.paste(patch, (1100, 345)); src.save('/tmp/claude-0/s/943656554153/scratchpad/kind_fix.jpg')
t = finish(fit('/tmp/claude-0/s/943656554153/scratchpad/kind_fix.jpg', (0, 66, 1344, 711), .0), 1.2, 1.05)
darken_side(t, 'left', 190, .38)
text(t, (30, 250), 'GEFANGEN', 92, (255, 255, 255), 'la', 8)
text(t, (34, 365), 'HINTER DER', 56, YEL, 'la', 6)
text(t, (30, 435), 'MAUER', 112, YEL, 'la', 8)
t.convert('RGB').save('build/thumb/K2_gefangen.jpg', quality=93)

# 3) balloon, basket cropped away
t = finish(fit(A + 'ballon.jpg', (300, 170, 1044, 590), .5, .5), 1.2, 1.2)
text(t, (W // 2, 30), 'IM BALLON', 110, (255, 255, 255), 'ma', 9)
text(t, (W // 2, 590), 'ÜBER DIE GRENZE?!', 96, YEL, 'ma', 9)
t.convert('RGB').save('build/thumb/K3_ballon.jpg', quality=93)
