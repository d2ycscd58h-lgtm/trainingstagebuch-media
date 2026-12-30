import subprocess, math
from PIL import Image, ImageDraw, ImageFont
AW, AH = 540, 960            # App-Bereich
TOP, BOT = 76, 48            # Statusleiste / Home-Balken
W, H, FPS = AW, AH + TOP + BOT, 30
OUT = '/home/claude/training-pro/img/app/demo/'
FB = ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf', 26)
FM = ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf', 22)
S15, DS = '/home/claude/work/s15/', '/tmp/dshot/'
def big(n): return Image.open(S15 + n + '.png').convert('RGB').resize((AW, AH), Image.LANCZOS)
def sm(n): return Image.open(DS + n + '.png').convert('RGB').resize((AW, AH), Image.LANCZOS)
s15 = {n: Image.open(S15 + n + '.png').convert('RGB') for n in ['s0', 's2', 't0', 't1', 't2', 't3', 't4']}
def bar(k, sl=1.0):
    im = s15['s2'].copy(); e = 1 - (1 - max(0, min(1, sl))) ** 3
    im.paste(s15[f't{k}'].crop((0, 1452, 1080, 1745)), (0, 1452 + int((1 - e) * (1920 - 1452))))
    return im.resize((AW, AH), Image.LANCZOS)
IM = {'ex0': big('s0'), 'ex1': big('s2'), 'rest0': bar(0), 'rest1': bar(1), 'rest2': bar(2), 'rest3': bar(3), 'rest4': bar(4)}
for n in ['prog', 'mm', 'home', 'wt', 'pgm', 'food', 'cycle', 'wr0']: IM[n] = sm(n)
for n in ['prog', 'mm']: IM[n] = Image.open('/home/claude/work/s30/neu/' + n + '.png').convert('RGB').resize((AW, AH), Image.LANCZOS)   # aus website-tour-bilder.py
BG = IM['ex0'].getpixel((5, 5))
# 3D-Fenster der echten App, vorher aufnehmen: website-tour-3d.py 78 benchbb bank 1 1.6  und  54 treadmill lauf 0 .3
import json, glob
S30 = '/home/claude/work/s30/'; FILM = {n: [Image.open(f).convert('RGB').resize((AW, AH), Image.LANCZOS) for f in sorted(glob.glob(S30 + n + '/*.jpg'))] for n in ('bank', 'lauf')}
FING = {n: json.load(open(S30 + n + '/finger.json')) for n in FILM}
def film(n, u):
    k = min(len(FILM[n]) - 1, max(0, int(u * FPS + .01))); im = FILM[n][k].copy(); f = FING[n][k]
    if f[0]:
        d = ImageDraw.Draw(im, 'RGBA'); x, y = f[1] * AW / 390, f[2] * AW / 390; d.ellipse((x - 19, y - 19, x + 19, y + 19), fill=(255, 255, 255, 80), outline=(255, 255, 255, 235), width=3)
    return im
# Schritte: (Bild, Dauer, Beschriftung, Markierung, Tipp, Gruppe)
L = (0.061, 0.185, 0.934, 0.325)
st = [('ex0', 0.75, 'Satz in Sekunden eintragen', None, (0.667, 0.576), 'set'), ('ex1', 0.45, None, None, None, 'set'),
      ('barin', 0.35, 'Pause läuft von selbst', None, None, 'set'), ('rest0', 0.55, None, None, None, 'set'), ('rest1', 0.6, None, None, None, 'set'),
      ('rest2', 0.6, None, None, None, 'set'), ('rest3', 0.75, 'Letztes Mal & Ziel im Blick', L, None, 'set'),
      ('rest4', 0.75, None, L, None, 'set')]
st += [('bank', 2.55, 'Übungen in 3D erklärt', None, None, 'bank'), ('lauf', 1.7, None, None, None, 'lauf')]
st += [('prog', 1.6, 'Fortschritt & Rekorde', None, None, 'prog'), ('mm', 1.6, 'Muskelkarte', None, None, 'mm'),
       ('home', 0.8, 'Was trainiere ich heute?', None, (0.5, 0.394), 'wt'), ('wt', 1.6, None, None, None, 'wt'),
       ('pgm', 1.6, 'Fertige Trainingspläne', None, None, 'pgm'), ('food', 1.6, 'Rezepte & Meal-Prep', None, None, 'food'),
       ('cycle', 1.4, 'Trainingskalender', None, None, 'cal'), ('wr0', 1.7, 'Dein Jahresrückblick', None, None, 'wr')]
tl = []; t = 0; cap = None
for n, d, c, hl, tap, g in st:
    cap = c or cap; tl.append(dict(n=n, t0=t, t1=t + d, cap=cap, hl=hl, tap=tap, g=g)); t += d
T = t
def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3
def app_img(s, t):
    if s['n'] == 'barin': return bar(0, (t - s['t0']) / 0.35)
    if s['n'] in FILM: return film(s['n'], t - s['t0'])
    return IM[s['n']]
def group_start(i):
    j = i
    while j > 0 and tl[j - 1]['g'] == tl[i]['g']: j -= 1
    return tl[j]['t0'], (tl[i + 1:] and next((x['t0'] for x in tl[i + 1:] if x['g'] != tl[i]['g']), T)) or T
def frame_app(t):
    i = max(k for k, s in enumerate(tl) if s['t0'] <= t); s = tl[i]
    im = app_img(s, t).copy()
    # sanftes Heranzoomen in jeder Gruppe -> immer Bewegung
    g0, g1 = group_start(i); p = (t - g0) / max(0.1, g1 - g0); z = 1 if s['g'] in FILM else 1 + 0.045 * p
    if z > 1.001:
        w2, h2 = int(AW / z), int(AH / z); im = im.crop(((AW - w2) // 2, (AH - h2) // 2, (AW - w2) // 2 + w2, (AH - h2) // 2 + h2)).resize((AW, AH), Image.BILINEAR)
    # kurzer Überblendeffekt innerhalb einer Gruppe
    if i > 0 and tl[i - 1]['g'] == s['g'] and tl[i - 1]['n'] != s['n'] and t - s['t0'] < 0.12 and s['n'] != 'barin':
        pass
    d = ImageDraw.Draw(im, 'RGBA')
    if s['hl']:
        x0, y0, x1, y1 = s['hl']; j = i
        while j > 0 and tl[j - 1]['hl']: j -= 1
        a = ease((t - tl[j]['t0'] - 0.1) / 0.25)
        d.rounded_rectangle((x0 * AW, y0 * AH, x1 * AW, y1 * AH), 12, outline=(255, 122, 40, int(255 * a)), width=4)
    if s['tap']:
        q = (t - (s['t1'] - 0.55)) / 0.55
        if 0 <= q <= 1:
            r = 14 + 22 * q; cx, cy = s['tap'][0] * AW, s['tap'][1] * AH
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255, int(160 * (1 - q))))
    return im, i
def chrome(app):
    im = Image.new('RGB', (W, H), BG); im.paste(app, (0, TOP)); d = ImageDraw.Draw(im)
    d.text((44, 24), '9:41', font=FM, fill='white')
    d.rounded_rectangle((W / 2 - 62, 14, W / 2 + 62, 50), 18, fill=(0, 0, 0))
    x = W - 46; d.rounded_rectangle((x - 30, 27, x, 41), 4, outline=(255, 255, 255), width=2); d.rectangle((x - 27, 30, x - 6, 38), fill='white'); d.rectangle((x + 2, 31, x + 4, 37), fill='white')
    for k, hh in enumerate([5, 8, 11, 14]): d.rectangle((x - 82 + k * 8, 41 - hh, x - 77 + k * 8, 41), fill='white')
    d.rounded_rectangle((W / 2 - 70, H - 20, W / 2 + 70, H - 14), 3, fill=(235, 235, 240))
    return im
def pill(im, txt, a):
    if a <= 0 or not txt: return im
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    tw = d.textlength(txt, font=FB); bw, bh = tw + 38, 50; x0 = (W - bw) / 2; y0 = TOP + AH - 0.095 * AH - bh + (1 - a) * 10
    d.rounded_rectangle((x0, y0 + 6, x0 + bw, y0 + bh + 6), 25, fill=(0, 0, 0, 100))
    d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), 25, fill=(57, 135, 229, 255))
    d.text(((W - tw) / 2, y0 + 8), txt, font=FB, fill='white')
    ov.putalpha(ov.split()[3].point(lambda v: int(v * a))); im = im.convert('RGBA'); im.alpha_composite(ov); return im.convert('RGB')
def frame(t):
    app, i = frame_app(t); s = tl[i]
    # Wechsel zwischen Funktionen: schnelles Schieben nach links
    if i > 0 and tl[i - 1]['g'] != s['g'] and t - s['t0'] < 0.28:
        p = ease((t - s['t0']) / 0.28); prev, _ = frame_app(s['t0'] - 0.001)
        cv = Image.new('RGB', (AW, AH), BG); off = int(AW * p); cv.paste(prev, (-off, 0)); cv.paste(app, (AW - off, 0)); app = cv
    im = chrome(app)
    ci = i
    while ci > 0 and tl[ci - 1]['cap'] == s['cap']: ci -= 1
    nxt = next((x for x in tl[i + 1:] if x['cap'] != s['cap']), None)
    a = 1 if ci == 0 else ease((t - tl[ci]['t0'] - 0.1) / 0.2)
    if nxt: a *= 1 - ease((t - (nxt['t0'] - 0.15)) / 0.15)
    return pill(im, s['cap'], a)
f0 = frame(0.0)
if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1:
        ts = [float(x) for x in sys.argv[1:]]
        sh = Image.new('RGB', (180 * len(ts), int(180 * H / W)))
        for k, tt in enumerate(ts): sh.paste(frame(tt).resize((180, int(180 * H / W))), (k * 180, 0))
        sh.save('/tmp/tour_sheet.png'); print('T', round(T, 2), 'W,H', W, H)
    else:
        f0.save(OUT + 'tour.jpg', quality=82)
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '26', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT + 'tour.mp4'], stdin=subprocess.PIPE)
        n = int(T * FPS)
        for k in range(n):
            fr = frame(k / FPS)
            if k / FPS > T - 0.25: fr = Image.blend(fr, f0, ease((k / FPS - (T - 0.25)) / 0.25))
            p.stdin.write(fr.tobytes())
        p.stdin.close(); p.wait(); print('T', round(T, 2))
