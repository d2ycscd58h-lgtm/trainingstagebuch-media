import sys,subprocess,time,base64,cv2,numpy as np
from playwright.sync_api import sync_playwright
def seite(fn,port):
    s=subprocess.Popen(['python3','-m','http.server',str(port)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,cwd='/home/claude/work/j1v');time.sleep(.6)
    try:
        with sync_playwright() as p:
            b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader']);g=b.new_page();g.on('pageerror',lambda e:print('FEHLER',str(e)[:900]));g.on('console',lambda m:'GPU' in m.text or print('JS',m.text[:500]));g.goto(f'http://localhost:{port}/film.html');print(g.evaluate('los') if len(sys.argv)>3 and sys.argv[3]=='ids' else (g.evaluate('los') and ''));fn(g);b.close()
    finally: s.kill()
bild=lambda u:cv2.imdecode(np.frombuffer(base64.b64decode(u.split(',')[1]),np.uint8),1)
