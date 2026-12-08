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
if 'food' not in sys.argv: fix('g_deload', shapes=deload, rad=11)
if 'food' not in sys.argv: fix('g_rest', rects=[(725, 565, 865, 665)], rad=9)
if 'food' not in sys.argv: fix('g_vol', rects=[(1040, 180, 1400, 470), (0, 850, 330, 933), (270, 735, 460, 795), (80, 40, 210, 105)], rad=10)
if 'food' not in sys.argv: fix('g_ss', rects=[(835, 340, 920, 410)], rad=9)
if 'food' not in sys.argv: fix('g_drop', rects=[(1150, 310, 1400, 410)], rad=9)
if 'food' not in sys.argv:
  for n in ('g_rpe', 'g_wu', 'g_recomp'): fix(n)

# Ernährungsbereich (08.12.2026): Markenzeichen und Schriftzüge weichzeichnen
DST = '/home/claude/training-pro/img/ernaehrung/'
import os; os.makedirs(DST, exist_ok=True)
# f_bowl ersetzt (passendes Foto ohne Markenzeichen, 08.12.2026); altes Bild als f1_bowl
fix('f_bowl')  # Quelle: f3_bowl_b, Ausschnitt (150,300,1400,1000)
fix('f_hub', rects=[(545, 395, 820, 560), (0, 165, 255, 375), (0, 455, 300, 610)], rad=12)
for n in ('f_chili', 'f_oats', 'f_curry', 'f_bolo', 'f_lachs', 'f_pancake', 'f_salat', 'f_eggs', 'f_burrito', 'f_guide', 'f_muscle', 'f_diet'): fix(n)

# Schnelle Rezepte (08.12.2026): Schriftzug am Reibengriff weichzeichnen
if 'quick' in sys.argv or 'food' in sys.argv:
    fix('q_hub', rects=[(1110, 455, 1290, 580)], rad=10)
    # q_wrap: Quelle q_wrap_a, Ausschnitt (60,200,860,760)
    for n in ('q_shake', 'q_skyr', 'q_toast', 'q_wrap', 'q_egg', 'q_pasta', 'q_quark', 'q_porr'): fix(n)

# Weitere Trainingsrezepte (08.12.2026): keine Markenzeichen, nur verkleinern
# r_lachs = r_lachs_a Ausschnitt (150,380,1150,934), r_pot = r_pot_b Ausschnitt (0,250,1400,934)
if 'quick2' in sys.argv or 'food' in sys.argv:
    for n in ('r_rice', 'r_pot', 'r_curry', 'r_kakao', 'r_omel', 'r_greek', 'r_smoothie', 'r_lachs'): fix(n)

# Snacks vor dem Training (08.12.2026); s_griess = s_griess_b Ausschnitt (0,1040,1400,1700)
if 'quick3' in sys.argv or 'food' in sys.argv:
    for n in ('s_balls', 's_apple', 's_griess'): fix(n)
