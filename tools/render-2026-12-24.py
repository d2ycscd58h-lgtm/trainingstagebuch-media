"""Reel Heiligabend 24.12.2026. Zeichnet Ebenen einmal, bewegt sie mit OpenCV. python3 render-2026-12-24.py [stills]"""
import subprocess, sys, random, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
F = '/usr/share/fonts/truetype/google-fonts/Poppins-'
MED = '/home/claude/trainingstagebuch-media/incoming/'; S = '/home/claude/work/s24/'
OUT = '/home/claude/work/2026-12-24-heiligabend.mp4'
ORANGE, GREEN, BLUE = (255, 122, 40), (46, 160, 95), (57, 135, 229)
font = lambda w, s: ImageFont.truetype(F + w + '.ttf', s)
ease = lambda t: 1 - (1 - max(0, min(1, t))) ** 3

class Ebene:
    """RGBA-Ebene, nur der belegte Ausschnitt wird gemischt"""
    def __init__(s, im):
        b = im.getchannel('A').getbbox(); a = np.asarray(im.crop(b)); s.x, s.y = b[0], b[1]
        s.a = cv2.merge([a[..., 3]] * 3); s.rgb = cv2.multiply(a[..., :3].copy(), s.a, scale=1 / 255)
    def auf(s, bild, alpha=1.0, dy=0):
        if alpha <= .004: return
        y = s.y + round(dy); h, w = s.a.shape[:2]; y1 = min(H, y + h); h = y1 - y
        z = bild[y:y1, s.x:s.x + w]; A = s.a[:h] if alpha >= .999 else cv2.convertScaleAbs(s.a[:h], alpha=alpha)
        V = s.rgb[:h] if alpha >= .999 else cv2.convertScaleAbs(s.rgb[:h], alpha=alpha)
        z[:] = cv2.add(cv2.multiply(z, cv2.bitwise_not(A), scale=1 / 255), V)

neu = lambda: Image.new('RGBA', (W, H), (0, 0, 0, 0))
def zeilen(d, y, txt, f, fill, sp=10):
    for ln in txt.split('\n'):
        w = d.textlength(ln, font=f); d.text(((W - w) / 2 + 3, y + 4), ln, font=f, fill=(0, 0, 0, 150)); d.text(((W - w) / 2, y), ln, font=f, fill=fill); y += f.size + sp
    return y
def titel(kicker, kcol, txt, sub=None, y=140, groesse=70):
    k = None
    if kicker:
        k = neu(); y = zeilen(ImageDraw.Draw(k), y, kicker, font('Bold', 92), kcol + (255,)) + 24
    t = neu(); d = ImageDraw.Draw(t); e = zeilen(d, y, txt, font('Bold', groesse), (255, 255, 255, 255))
    if sub: zeilen(d, e + 14, sub, font('Medium', 44), (238, 238, 238, 255))
    b = t.getchannel('A').getbbox(); box = neu(); p = 34
    ImageDraw.Draw(box).rounded_rectangle((b[0] - p, b[1] - p, b[2] + p, b[3] + p), 30, fill=(8, 10, 14, 165)); box.alpha_composite(t)
    return (Ebene(k) if k else None), Ebene(box)
def schild(cy, txt, col, groesse=54):
    f = font('Bold', groesse); im = neu(); d = ImageDraw.Draw(im); w = d.textlength(txt, font=f) + 84; h = groesse + 52; x, y = (W - w) / 2, cy - h / 2
    sh = neu(); ImageDraw.Draw(sh).rounded_rectangle((x, y + 10, x + w, y + h + 10), 28, fill=(0, 0, 0, 140)); im = sh.filter(ImageFilter.GaussianBlur(14))
    d = ImageDraw.Draw(im); d.rounded_rectangle((x, y, x + w, y + h), 28, fill=col + (255,)); d.text((x + 42, y + 20 - 4), txt, font=f, fill='white'); return Ebene(im)
def nachweis(wer):
    im = neu(); d = ImageDraw.Draw(im); f = font('Medium', 22); t = f'Foto: {wer} / Unsplash'; d.text(((W - d.textlength(t, font=f)) / 2, H - 58), t, font=f, fill=(255, 255, 255, 185)); return Ebene(im)

# Leichter Schneefall über den Fotos: Bewegung ab dem ersten Bild
R = random.Random(24)
FL = [(R.random() * W, R.random() * (H + 80), 60 + 170 * z, 2 + 5.5 * z * z, R.random() * 6.3, 10 + 26 * z, .35 + .5 * z) for z in [R.random() for _ in range(80)]]
def schnee(bild, T):
    m = np.zeros((H, W), np.uint8)
    for x, y, v, r, ph, amp, a in FL:
        X = x + amp * math.sin(T * .9 + ph); Y = (y + v * T) % (H + 80) - 40
        cv2.circle(m, (int(X * 16), int(Y * 16)), int(r * 16), int(255 * a), -1, cv2.LINE_AA, 4)
    m = cv2.GaussianBlur(m, (0, 0), 1.6); cv2.add(bild, cv2.merge([m] * 3), dst=bild)

def foto(datei, wer, tit, dur, zoom=(1.0, 1.08), fx=.5, fy=.5, sofort=False, weich=(), dunkel=.0):
    im = Image.open(MED + datei).convert('RGB')
    for b in weich:
        m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle(b, 40, fill=255); im.paste(im.filter(ImageFilter.GaussianBlur(26)), (0, 0), m.filter(ImageFilter.GaussianBlur(14)))
    r = max(W / im.width, H / im.height) * max(zoom); a = np.asarray(im.resize((math.ceil(im.width * r), math.ceil(im.height * r)), Image.LANCZOS))
    g = np.zeros((H, W, 3), np.uint8); g[:760] = (np.linspace(1, 0, 760) ** 1.4 * 165).astype(np.uint8)[:, None, None]; g[-500:] = np.maximum(g[-500:], (np.linspace(0, 1, 500) ** 1.4 * 150).astype(np.uint8)[:, None, None])
    if dunkel: a = cv2.convertScaleAbs(a, alpha=1 - dunkel)
    inv = cv2.bitwise_not(g); k, t2 = tit; nw = nachweis(wer)
    def fr(t, T):
        s = (zoom[0] + (zoom[1] - zoom[0]) * t / dur) / max(zoom); w, h = W / s, H / s; ox, oy = (a.shape[1] - w) * fx, (a.shape[0] - h) * fy
        b = cv2.warpAffine(a, np.float32([[1 / s, 0, ox], [0, 1 / s, oy]]), (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
        b = cv2.multiply(b, inv, scale=1 / 255); schnee(b, T)
        if k: e = 1 if sofort else ease(t / .3); k.auf(b, e, (1 - e) * 36)
        e = 1 if sofort else ease((t - .12) / .32); t2.auf(b, e, (1 - e) * 36); nw.auf(b); return b
    return dur, fr
def ansicht(datei, sch, dur, zoom=(1.0, 1.05), mitte=(.5, .5), tipp=None, nach=None):
    a = np.asarray(Image.open(S + datei).convert('RGB').resize((W, H))); n = np.asarray(Image.open(S + nach[0]).convert('RGB').resize((W, H))) if nach else None
    def fr(t, T):
        q = a
        if nach and t >= nach[1]: q = n if t >= nach[1] + .2 else cv2.addWeighted(a, 1 - (t - nach[1]) / .2, n, (t - nach[1]) / .2, 0)
        s = zoom[0] + (zoom[1] - zoom[0]) * ease(t / dur); ox, oy = (W - W / s) * mitte[0], (H - H / s) * mitte[1]
        b = cv2.warpAffine(q, np.float32([[1 / s, 0, ox], [0, 1 / s, oy]]), (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
        if tipp and 0 <= t - tipp[2] <= .55:
            p = (t - tipp[2]) / .55; l = b.copy(); cv2.circle(l, (int((tipp[0] - ox) * s), int((tipp[1] - oy) * s)), int(34 + 60 * p), (255, 255, 255), -1, cv2.LINE_AA); cv2.addWeighted(l, .5 * (1 - p), b, 1 - .5 * (1 - p), 0, dst=b)
        for e, ab in sch: v = ease((t - ab) / .28); e.auf(b, v, (1 - v) * 30)
        return b
    return dur, fr
def ende(dur):
    g = Image.new('RGB', (W // 4, H // 4), (11, 13, 18)); ImageDraw.Draw(g).ellipse((W / 8 - 95, 160, W / 8 + 95, 350), fill=(30, 85, 170)); bg = np.asarray(g.filter(ImageFilter.GaussianBlur(30)).resize((W, H), Image.BICUBIC))
    ic = Image.open(MED + 'icon.png').convert('RGBA').resize((230, 230), Image.LANCZOS); m = Image.new('L', (920, 920), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 919, 919), 208, fill=255); ic.putalpha(m.resize((230, 230), Image.LANCZOS))
    i = neu(); i.alpha_composite(ic, ((W - 230) // 2, 560)); i = Ebene(i); t2 = neu(); d = ImageDraw.Draw(t2)
    y = zeilen(d, 850, 'Frohe Weihnachten', font('Bold', 88), (255, 255, 255, 255)); y = zeilen(d, y + 22, 'meintrainingstagebuch.com', font('Bold', 50), (120, 178, 255, 255)); zeilen(d, y + 12, 'Kostenlos starten · kein Abo', font('Medium', 42), (215, 220, 230, 255)); t2 = Ebene(t2)
    def fr(t, T):
        b = bg.copy(); schnee(b, T); e = ease(t / .35); i.auf(b, e, (1 - e) * 24); e = ease((t - .15) / .35); t2.auf(b, e, (1 - e) * 30); return b
    return dur, fr

scenes = [
    foto('p_wh_socks.jpg', 'Rosie Kerr', titel('POV', ORANGE, 'Heiligabend. Und du\ndenkst ans Training.', y=120), 2.7, (1.0, 1.09), fy=1, sofort=True),
    foto('p_wh_dinner.jpg', 'T (@tanyabarrow)', titel(None, ORANGE, 'Ein paar Tage Pause\nkosten dich\nkeine Muskeln.', y=190), 2.3, (1.12, 1.04), fy=1, weich=[(960, 1080, 1330, 2080), (1360, 960, 1690, 1990), (440, 1700, 960, 2010)]),
    ansicht('cal0.png', [(schild(1590, '12 Trainings im Dezember', BLUE), .2)], 2.0, (1.05, 1.0), (.5, .35)),
    ansicht('cal0.png', [(schild(1590, 'Am 28. geht’s weiter', GREEN), .85)], 1.9, (1.0, 1.12), (.0, .6), tipp=(136, 1162, .35), nach=('cal1.png', .7)),
    ansicht('ex.png', [(schild(1712, 'Letztes Mal + nächstes Ziel', BLUE), .2)], 2.2, (1.0, 1.07), (.5, .55)),
    foto('p_wh_candles.jpg', 'Bernd Dittrich', titel(None, ORANGE, 'Muskeln wachsen\nin der Pause.', 'Schick das jemandem, der\nheute ans Gym denkt', y=1120, groesse=78), 2.5, (1.0, 1.08), fy=1),
    ende(2.5)]
XF = .2; ST = [sum(d for d, _ in scenes[:i]) for i in range(len(scenes))]; N = round(sum(d for d, _ in scenes) * FPS)
def bild(n):
    T = n / FPS; i = max(k for k in range(len(ST)) if ST[k] <= T + 1e-6); dur, fr = scenes[i]; t = T - ST[i]; b = fr(t, T)
    if i + 1 < len(scenes) and t > dur - XF: a = (t - (dur - XF)) / XF; b = cv2.addWeighted(b, 1 - a, scenes[i + 1][1](0, T), a, 0)
    return b
if len(sys.argv) > 1:
    o = Image.new('RGB', (8 * 300, 533)); 
    for j, T in enumerate((0, 3.9, 6.6, 7.5, 8.6, 10.6, 12.9, 15.6)): o.paste(Image.fromarray(bild(round(T * FPS))).resize((296, 526)), (j * 300, 0))
    o.save('/tmp/shots/st24.png'); sys.exit()
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=stereo', '-shortest', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for n in range(N): p.stdin.write(bild(n).tobytes())
p.stdin.close(); print('fertig', N / FPS, 's', p.wait())
