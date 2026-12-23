# Website-Fotos: Markennamen unkenntlich machen und in den Größen 1400 / 800 / og (1200x630) ablegen
import cv2, numpy as np, glob, os, sys
SRC = '/home/claude/trainingstagebuch-media/incoming/'; OUT = '/home/claude/training-pro/img/foto/'; os.makedirs(OUT, exist_ok=True)
# Vielecke in einem 900 px breiten Raster; s = Stärke
R = {
 'c_pl': [([(345,325),(375,250),(470,215),(590,205),(705,230),(700,285),(590,270),(480,280),(400,345),(360,350)],24), ([(450,480),(560,505),(650,500),(740,450),(780,390),(825,400),(815,470),(740,540),(600,565),(450,550)],24), ([(100,318),(135,310),(185,365),(180,420),(135,445),(108,425),(140,395),(135,360)],12)],
 'c_wd': [([(30,330),(110,275),(145,290),(120,345),(45,410)],14), ([(95,580),(200,545),(265,470),(330,480),(330,560),(300,600),(95,600)],18), ([(335,215),(350,130),(420,75),(500,80),(520,120),(455,110),(400,130),(365,190),(375,270),(345,260)],14), ([(520,150),(575,150),(595,250),(560,340),(470,380),(400,365),(400,320),(470,330),(525,270)],14), ([(795,0),(900,0),(900,75),(830,70)],14), ([(795,220),(900,250),(900,300),(820,290)],14)],
 'calc': [([(300,300),(300,250),(330,195),(395,165),(440,165),(440,215),(385,215),(350,255),(350,300),(385,345),(330,365)],14)],
 'pl_fb2': [([(380,318),(440,318),(450,352),(395,360)],10), ([(497,238),(545,240),(552,275),(505,275)],10), ([(285,0),(375,10),(375,65),(290,50)],14)],
 'pl_ppl': [([(765,165),(850,160),(835,400),(765,405)],20), ([(620,540),(705,545),(760,600),(625,600)],14)],
 'g_bench': [([(278,0),(372,0),(368,62),(280,62)],14), ([(415,425),(445,395),(490,400),(470,430),(500,440),(540,455),(530,495),(490,515),(430,490)],10), ([(540,520),(600,500),(610,600),(545,600)],12)],
 'pl_5x5': [([(0,170),(100,160),(110,215),(0,225)],14), ([(20,385),(120,390),(110,440),(25,435)],14)],
 'pl_ul': [([(790,205),(900,205),(900,285),(790,285)],14), ([(598,370),(635,370),(635,430),(600,430)],8), ([(515,540),(560,545),(560,590),(515,590)],8), ([(640,520),(675,520),(675,558),(640,558)],8)],
}
for p in sorted(glob.glob(SRC + 'u_*.jpg')):
    k = os.path.basename(p)[2:-4]
    if k.endswith('-og'): continue
    im = cv2.imread(p); f = im.shape[1] / 900
    if k == 'a_plan':  # heller Schriftzug auf schwarzer Matte: auffüllen statt weichzeichnen
        m = np.zeros(im.shape[:2], np.uint8); cv2.fillPoly(m, [np.int32(np.array([(130,250),(170,220),(300,265),(425,335),(410,375),(280,330)]) * f)], 255)
        g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); m = cv2.dilate(((g > 95) & (m > 0)).astype(np.uint8) * 255, np.ones((15, 15), np.uint8)); im = cv2.inpaint(im, m, 9, cv2.INPAINT_TELEA)
        n = np.random.default_rng(1).normal(0, 5, im.shape[:2] + (1,)); a = cv2.GaussianBlur(m, (0, 0), 3)[..., None] / 255; im = np.clip(im + n * a, 0, 255).astype(np.uint8)
    for pts, s in R.get(k, []):
        m = np.zeros(im.shape[:2], np.uint8); cv2.fillPoly(m, [np.int32(np.array(pts) * f)], 255); a = cv2.GaussianBlur(m, (0, 0), 6)[..., None] / 255
        im = (im * (1 - a) + cv2.GaussianBlur(im, (0, 0), s) * a).astype(np.uint8)
    def save(img, name, q): cv2.imwrite(OUT + name, img, [cv2.IMWRITE_JPEG_QUALITY, q, cv2.IMWRITE_JPEG_PROGRESSIVE, 1, cv2.IMWRITE_JPEG_OPTIMIZE, 1])
    h, w = im.shape[:2]; rs = lambda W: cv2.resize(im, (W, round(h * W / w)), interpolation=cv2.INTER_AREA)
    save(rs(1400), k + '-1400.jpg', 74); save(rs(800), k + '-800.jpg', 74)
    ch = min(h, round(w * 630 / 1200)); y = (h - ch) // 2; save(cv2.resize(im[y:y + ch], (1200, 630), interpolation=cv2.INTER_AREA), k + '-og.jpg', 78)
