import subprocess, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
F = '/usr/share/fonts/truetype/google-fonts/Poppins-'
MED = '/home/claude/trainingstagebuch-media/incoming/'
SH = '/home/claude/work/shots/'
OUT = '/home/claude/work/2026-12-02-update.mp4'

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

# ---------- scenes: each returns function(t_local) -> RGB image ----------
def photo_title(path, who, kicker, kcol, title, sub=None, fy=0.4, zoom=(1.0, 1.08), dur=2.0):
    def fr(t):
        p = t / dur; im = cover(path, zoom[0] + (zoom[1] - zoom[0]) * p, 0.5, fy)
        grad_top(im); grad_bot(im, 600, 170); im = im.convert('RGBA')
        d = ImageDraw.Draw(im)
        a = ease(t / 0.35)
        y = 150
        if kicker:
            kf = font('Bold', 92)
            ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
            yk = text_c(od, y + (1 - a) * 40, kicker, kf, kcol + (255,))
            ov.putalpha(ov.split()[3].point(lambda v: int(v * a))); im.alpha_composite(ov); y = yk + 6
        b = ease((t - 0.2) / 0.35)
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        yt = text_c(od, y + (1 - b) * 40, title, font('Bold', 70), (255, 255, 255, 255))
        if sub: text_c(od, yt + 14, sub, font('Medium', 46), (235, 235, 235, 255))
        ov.putalpha(ov.split()[3].point(lambda v: int(v * b))); im.alpha_composite(ov)
        im = im.convert('RGB'); credit(im, who); return im
    return dur, fr

def screen(path, callout, dur, cy=1590, pan=(0.0, 0.0), zoom=(1.0, 1.04), tap=None, color=(57, 135, 229)):
    base = Image.open(path).convert('RGB')
    def fr(t):
        p = t / dur; z = zoom[0] + (zoom[1] - zoom[0]) * ease(p)
        im = base.resize((int(W * z), int(H * z)), Image.LANCZOS)
        ox = int((im.width - W) / 2); oy = int((im.height - H) * (0.5 + pan[0] + (pan[1] - pan[0]) * ease(p)))
        oy = max(0, min(im.height - H, oy)); im = im.crop((ox, oy, ox + W, oy + H))
        if tap and tap[2] <= t <= tap[2] + 0.6:
            d = ImageDraw.Draw(im, 'RGBA'); q = (t - tap[2]) / 0.6; r = 30 + 40 * q
            d.ellipse((tap[0] - r, tap[1] - r, tap[0] + r, tap[1] + r), fill=(255, 255, 255, int(110 * (1 - q))))
        if callout: pill(im, cy, callout, color, ease((t - 0.25) / 0.3))
        return im
    return dur, fr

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
        y = text_c(d, 930 + (1 - b) * 30, 'Jetzt ist alles drin', font('Bold', 66), (255, 255, 255, 255), False)
        y = text_c(d, y + 16, 'meintrainingstagebuch.com', font('Bold', 46), (110, 170, 255, 255), False)
        text_c(d, y + 14, '7 Tage gratis testen · kein Abo', font('Medium', 38), (205, 210, 220, 255), False)
        ov.putalpha(ov.split()[3].point(lambda v: int(v * b))); im.alpha_composite(ov)
        return im.convert('RGB')
    return dur, fr

ORANGE, GREEN, BLUE = (255, 122, 40), (60, 200, 120), (80, 160, 255)
scenes = [
    photo_title(MED + 'p_hook.jpg', 'S. A. Rajpoot', 'NEUES UPDATE', ORANGE, '3 neue Features\nin meiner Gym-App', 'Nr. 3 lieben alle\nStrong- und Hevy-Nutzer', fy=0.35, dur=2.4),
    photo_title(MED + 'p_lat.jpg', 'R. Mamdouh', '1 · MUSKELKARTE', BLUE, 'Welchen Muskel\nvernachlässigst du?', fy=0.3, dur=1.9),
    screen(SH + 'prog_m.png', 'Grün = gut trainiert\nBlau = zu wenig', 2.6, cy=1640, pan=(-0.5, -0.45), zoom=(1.0, 1.06)),
    screen(SH + 'prog_f.png', 'Als Mann, Frau\noder Divers', 1.9, cy=1640, pan=(-0.5, -0.45), zoom=(1.03, 1.08)),
    photo_title(MED + 'p_frau.jpg', 'T. Raye', '2 · FERTIGE PLÄNE', GREEN, 'Kein Plan, was\ndu trainieren sollst?', fy=0.4, dur=1.9),
    screen(SH + 'pgm_list.png', 'Push/Pull/Beine, 5×5,\nPo & Beine …', 2.3, cy=1640, pan=(0, 0), zoom=(1.0, 1.04), tap=(540, 1500, 1.6)),
    screen(SH + 'pgm_card.png', 'Die App sagt dir,\nwas heute dran ist', 2.2, cy=1430, pan=(-0.5, -0.5), zoom=(1.0, 1.05), tap=(450, 1008, 1.3)),
    photo_title(MED + 'p_hook.jpg', 'S. A. Rajpoot', '3 · UMSTEIGEN', ORANGE, 'Du nutzt Strong\noder Hevy?', 'Nimm deinen ganzen\nVerlauf einfach mit', fy=0.6, zoom=(1.12, 1.2), dur=2.1),
    screen(SH + 'history_imp.png', 'CSV exportieren\n& hier importieren', 2.0, cy=480, pan=(0, 0), zoom=(1.0, 1.03), tap=(540, 1383, 1.2)),
    screen(SH + 'import_dlg.png', '267 Trainings übernommen\nin Sekunden', 2.3, cy=1010, pan=(0, 0), zoom=(1.0, 1.0), tap=(771, 1764, 1.5), color=(34, 160, 90)),
    outro(3.0),
]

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
