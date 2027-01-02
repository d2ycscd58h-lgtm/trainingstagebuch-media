import sys,subprocess,os,time
from playwright.sync_api import sync_playwright
from plan import ST,M
def seite(fn,port):
    s=subprocess.Popen(['python3','-m','http.server',str(port)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,cwd='/home/claude/work/j2');time.sleep(.6)
    try:
        with sync_playwright() as p:
            b=p.chromium.launch();g=b.new_page(viewport={'width':1080,'height':1920});g.on('pageerror',lambda e:print('FEHLER',str(e)[:600]));g.goto(f'http://localhost:{port}/film.html');g.evaluate('([s,m])=>plan(s,m).then(()=>1)',[ST,M]);fn(g);b.close()
    finally: s.kill()
