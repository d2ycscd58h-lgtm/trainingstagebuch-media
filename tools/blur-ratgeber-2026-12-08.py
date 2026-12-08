# Ratgeber-Titelbilder: Markenzeichen weichzeichnen, in zwei Größen speichern
from PIL import Image, ImageDraw, ImageFilter
import sys
SRC = '/home/claude/trainingstagebuch-media/incoming/'; DST = '/home/claude/training-pro/img/ratgeber/'
def ell(d, c, r, fill=255): d.ellipse([c[0]-r[0], c[1]-r[1], c[0]+r[0], c[1]+r[1]], fill=fill)
def fix(name, rects=(), shapes=None, rad=8):
    im = Image.open(SRC + name + '.jpg').convert('RGB')
    m = Image.new('L', im.size, 0); d = ImageDraw.Draw(m)
    for r in rects: d.rectangle(r, fill=255)
    if shapes: shapes(d)
    m = m.filter(ImageFilter.GaussianBlur(4))
    im = Image.composite(im.filter(ImageFilter.GaussianBlur(rad)), im, m)
    for w in (1400, 800):
        x = im.copy(); x.thumbnail((w, 2000)); x.save(f'{DST}{name}-{w}.jpg', quality=80, optimize=True, progressive=True)
    # Vorschaubild für soziale Netzwerke 1200x630
    W, H = im.size; t = 1200 / 630
    if W / H > t: nw = int(H * t); box = ((W - nw) // 2, 0, (W - nw) // 2 + nw, H)
    else: nh = int(W / t); box = (0, (H - nh) // 2, W, (H - nh) // 2 + nh)
    im.crop(box).resize((1200, 630), Image.LANCZOS).save(f'{DST}{name}-og.jpg', quality=80, optimize=True)
def deload(d):
    ell(d, (300, 330), (205, 235))
    d.polygon([(300, 265), (505, 320), (480, 440), (275, 405)], fill=0)
    ell(d, (780, 560), (195, 215))
    d.polygon([(755, 515), (1000, 560), (1000, 730), (770, 700)], fill=0)
fix('g_deload', shapes=deload, rad=11)
fix('g_rest', rects=[(725, 565, 865, 665)], rad=9)
fix('g_vol', rects=[(1040, 180, 1400, 470), (0, 850, 330, 933), (270, 735, 460, 795), (80, 40, 210, 105)], rad=10)
fix('g_ss', rects=[(835, 340, 920, 410)], rad=9)
fix('g_drop', rects=[(1150, 310, 1400, 410)], rad=9)
for n in ('g_rpe', 'g_wu', 'g_recomp'): fix(n)
