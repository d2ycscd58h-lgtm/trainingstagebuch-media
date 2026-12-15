import subprocess, math, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
F = '/usr/share/fonts/truetype/google-fonts/Poppins-'
MED = '/home/claude/trainingstagebuch-media/incoming/'
SH = '/home/claude/work/shots/'
OUT = '/home/claude/work/2026-12-15-beintag.mp4'

def font(w, s): return ImageFont.truetype(F + w + '.ttf', s)
def ease(t): t = max(0, min(1, t)); return 1 - (1 - t) ** 3

def cover(path, scale=1.0, fx=0.5, fy=0.5, dark=0.0):
    im = Image.open(path).convert('RGB')
    r = max(W / im.width, H / im.height) * scale
    im = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
    x = int((im.width - W) * fx); y = int((im.height - H) * fy)
    im = im.crop((x, y, x + W, y + H))
    if dark: im = Image.blend(im, Image.new('RGB', (W, H), 'black'), dark)
    return im

def grad_top(im, h=760, a=200):
    g = Image.new('L', (1, h))
    for y in range(h): g.putpixel((0, y), int(a * (1 - y / h) ** 1.4))
    im.paste(Image.new('RGB', (W, h), 'black'), (0, 0), g.resize((W, h)))

def grad_bot(im, h=700, a=220):
    g = Image.new('L', (1, h))
    for y in range(h): g.putpixel((0, y), int(a * (y / h) ** 1.4))
    im.paste(Image.new('RGB', (W, h), 'black'), (0, H - h), g.resize((W, h)))

def text_c(d, y, txt, f, fill, shadow=True, sp=10):
    lines = txt.split('\n')
    for ln in lines:
        w = d.textlength(ln, font=f)
        if shadow:
            d.text(((W - w) / 2 + 3, y + 4), ln, font=f, fill=(0, 0, 0, 150))
        d.text(((W - w) / 2, y), ln, font=f, fill=fill)
        y += f.size + sp
    return y

def credit(im, who):
    if not who: return
    d = ImageDraw.Draw(im, 'RGBA'); f = font('Medium', 22)
    t = f'Foto: {who} / Unsplash'; w = d.textlength(t, font=f)
    d.text(((W - w) / 2, H - 58), t, font=f, fill=(255, 255, 255, 170))

def pill(im, cy, txt, color=(57, 135, 229), alpha=1.0, size=56):
    if alpha <= 0: return
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    f = font('Bold', size); lines = txt.split('\n')
    tw = max(d.textlength(l, font=f) for l in lines); lh = size + 8
    bw, bh = tw + 80, lh * len(lines) + 44
    x0, y0 = (W - bw) / 2, cy - bh / 2 + (1 - alpha) * 30
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x0, y0 + 10, x0 + bw, y0 + bh + 10), 26, fill=(0, 0, 0, 120))
    layer.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), 26, fill=color + (255,))
    y = y0 + 20
    for l in lines:
        w = d.textlength(l, font=f); d.text(((W - w) / 2, y - 4), l, font=f, fill='white'); y += lh
    a = layer.split()[3].point(lambda v: int(v * alpha)); layer.putalpha(a)
    im.paste(layer, (0, 0), layer)

def outro(dur=3.0):
    icon = Image.open(MED + 'icon.png').convert('RGBA').resize((230, 230), Image.LANCZOS)
    m = Image.new('L', icon.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 229, 229), 52, fill=255)
    icon.putalpha(m)
    bg = Image.new('RGB', (W, H), (11, 13, 18)); glow = Image.new('RGB', (W, H), (11, 13, 18))
    ImageDraw.Draw(glow).ellipse((W / 2 - 380, 640, W / 2 + 380, 1400), fill=(30, 85, 170))
    bg = glow.filter(ImageFilter.GaussianBlur(120))
    def fr(t):
        im = bg.copy().convert('RGBA'); a = ease(t / 0.4)
        s = 0.85 + 0.15 * a; ic = icon.resize((int(230 * s), int(230 * s)), Image.LANCZOS)
        ic.putalpha(ic.split()[3].point(lambda v: int(v * a)))
        im.alpha_composite(ic, (int((W - ic.width) / 2), int(760 - ic.height / 2)))
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov); b = ease((t - 0.25) / 0.4)
        y = text_c(d, 930 + (1 - b) * 30, 'Jetzt in der App', font('Bold', 66), (255, 255, 255, 255), False)
        y = text_c(d, y + 16, 'meintrainingstagebuch.com', font('Bold', 46), (110, 170, 255, 255), False)
        text_c(d, y + 14, 'App 7 Tage gratis · kein Abo', font('Medium', 38), (205, 210, 220, 255), False)
        ov.putalpha(ov.split()[3].point(lambda v: int(v * b))); im.alpha_composite(ov)
        return im.convert('RGB')
    return dur, fr


ORANGE, GREEN, BLUE = (255, 122, 40), (60, 200, 120), (57, 135, 229)
S16 = '/home/claude/work/s16/'
HOOK = 'POV: Du merkst, dass du\nseit Wochen keine\nBeine trainiert hast'
BG = (11, 13, 18)
def load(n): return Image.open(S16 + n + '.png').convert('RGB')
MM, HOME, WT = load('mm30'), load('home'), load('wt')
LEGS = (110, 945, 1000, 1425)
PLAN = (950 - 900, 1150, 1050, 1490)
def cam(img, z, cx, cy, px, py):
    M = np.float32([[z, 0, px - z * cx], [0, z, py - z * cy]])
    return Image.fromarray(cv2.warpAffine(np.asarray(img), M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=BG))
def lerp(a, b, p): return a + (b - a) * p
def hook_panel(im, a):
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    g = Image.new('L', (1, 560))
    for y in range(560): g.putpixel((0, y), 255 if y < 470 else int(255 * (1 - (y - 470) / 90)))
    ov.paste(Image.new('RGBA', (W, 560), BG + (255,)), (0, 0), g.resize((W, 560)))
    d = ImageDraw.Draw(ov)
    text_c(d, 110 + (1 - a) * 30, HOOK, font('Bold', 70), (255, 255, 255, 255), True, 12)
    ov.putalpha(ov.split()[3].point(lambda v: int(v * a)))
    im = im.convert('RGBA'); im.alpha_composite(ov); return im.convert('RGB')
def hl(src, box, a, col=ORANGE):
    if a <= 0: return
    d = ImageDraw.Draw(src, 'RGBA'); g = 14 * (1 - a)
    d.rounded_rectangle((box[0] - g, box[1] - g, box[2] + g, box[3] + g), 28, outline=col + (int(255 * a),), width=9)
def main(dur=7.9):
    def fr(t):
        if t < 3.4:
            src = MM.copy(); hl(src, LEGS, ease((t - 1.3) / 0.35))
            p = ease(t / 3.4); z = lerp(1.0, 1.1, p)
            im = cam(src, z, 555, 1000, 540, lerp(1240, 1150, p))
            im = hook_panel(im, 1 - ease((t - 3.1) / 0.3))
            if t >= 1.6: pill(im, 1760, 'Die Muskelkarte zeigt’s sofort', ORANGE, ease((t - 1.6) / 0.3) * (1 - ease((t - 3.15) / 0.25)))
        elif t < 4.6:
            src = HOME.copy(); q = (t - 4.0) / 0.55
            if 0 <= q <= 1:
                d = ImageDraw.Draw(src, 'RGBA'); r = 34 + 46 * q
                d.ellipse((540 - r, 756 - r, 540 + r, 756 + r), fill=(255, 255, 255, int(130 * (1 - q))))
            k = ease((t - 3.4) / 0.3)
            im = cam(src, 1.0, 540, 960, 540 + (1 - k) * W, 960)
            if t < 3.7:
                prev = cam(MM, 1.1, 555, 1000, 540 - k * W, 1150); im = Image.composite(im, prev, Image.new('L', (W, H), 0).point(lambda v: 0)) if False else im
                im2 = Image.new('RGB', (W, H), BG); im2.paste(prev, (0, 0)); m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).rectangle((int((1 - k) * W), 0, W, H), fill=255); im2.paste(im, (0, 0), m); im = im2
            pill(im, 1560, 'Was trainiere ich heute?', BLUE, ease((t - 3.55) / 0.25))
        else:
            src = WT.copy(); hl(src, PLAN, ease((t - 5.2) / 0.35), GREEN)
            p = ease((t - 4.6) / 3.3); im = cam(src, lerp(1.0, 1.08, p), 540, 1300, 540, lerp(1300, 1250, p))
            if t < 4.85: im = Image.blend(cam(HOME, 1.0, 540, 960, 540, 960), im, ease((t - 4.6) / 0.25))
            if t >= 5.4: pill(im, 1760, 'Die App plant Beine direkt ein', GREEN, ease((t - 5.4) / 0.3))
        return im
    return dur, fr
scenes = [main(7.9), outro(2.6)]
XF = 0.2
proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                         '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=stereo', '-shortest',
                         '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', OUT],
                        stdin=subprocess.PIPE)
total = 0
for i, (dur, fr) in enumerate(scenes):
    n = int(round(dur * FPS))
    for k in range(n):
        t = k / FPS; img = fr(t)
        if i + 1 < len(scenes) and t > dur - XF:
            a = (t - (dur - XF)) / XF; img = Image.blend(img, scenes[i + 1][1](0), a)
        proc.stdin.write(img.tobytes())
    total += dur
proc.stdin.close(); proc.wait()
print('done', round(total, 1), 's')
