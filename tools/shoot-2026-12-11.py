# Aufnahmen für das Video "Muskelkarte & Fortschritt" (11.12.2026)
import time, json, re
from playwright.sync_api import sync_playwright
OUT='/home/claude/work/s11/'; now=int(time.time()*1000); D=2.77
init=f"""localStorage.setItem('tt_lic',JSON.stringify({{trialStart:{now},key:'demo',inst:'x',ok:true,checked:{now}}}));
localStorage.setItem('tt_prefs',JSON.stringify({{name:'Alex',accent:'#3987e5',theme:'dark',lang:'de',body:'m',goal:'hyp',mmDays:7,wt:{{min:45,eq:'mix',foc:'auto'}}}}));
localStorage.setItem('tt_hints',JSON.stringify({{move:{now},os:'ios',inst:{now},a2hs:{now},bak:{now}}}));localStorage.setItem('tt_lastBackup',JSON.stringify({now}));"""
seed=re.search(r'seed="""(.*?)"""', open('/tmp/ft/test.py').read(), re.S).group(1)
def box(pg,sel):
    r=json.loads(pg.evaluate(f"JSON.stringify(document.querySelector({sel!r}).getBoundingClientRect())")); return [round((r['x']+r['width']/2)*D), round((r['y']+r['height']/2)*D)]
taps={}
with sync_playwright() as p:
    b=p.chromium.launch(); c=b.new_context(viewport={'width':390,'height':693},device_scale_factor=D,locale='de-DE',color_scheme='dark'); c.add_init_script(init)
    pg=c.new_page(); pg.goto('http://localhost:8765/app.html'); pg.wait_for_timeout(1800); pg.evaluate(seed); pg.wait_for_timeout(500)
    clean="document.querySelectorAll('.toast').forEach(e=>e.remove())"
    def shot(n, wait=800):
        pg.wait_for_load_state('networkidle'); pg.wait_for_timeout(wait); pg.evaluate(clean); pg.screenshot(path=OUT+n+'.png')
    pg.evaluate("document.querySelectorAll('.modal-bg').forEach(e=>e.remove()); S.tab='today'; S.ex=null; render(); scrollTo(0,0)"); shot('m0'); taps['m0']=box(pg,'[data-act=tab][data-tab=progress]')
    pg.click('[data-act=tab][data-tab=progress]'); pg.evaluate("document.querySelector('.mm').scrollIntoView({block:'start'}); scrollBy(0,-60)"); shot('m1')
    taps['m1']=box(pg,'.mm .m[data-m="abs"]')
    pg.evaluate("document.querySelector('.mm-low').scrollIntoView({block:'end'}); scrollBy(0,40)"); shot('m2')
    pg.evaluate("document.querySelector('.mm').scrollIntoView({block:'start'}); scrollBy(0,-60)"); pg.wait_for_timeout(300)
    pg.click('.mm .m[data-m="abs"]'); shot('m3',900); taps['m3']=box(pg,'.modal [data-mm-ex]')
    pg.click('.modal [data-mm-ex]'); shot('m4',900)
    pg.evaluate("S.ex=null; S.tab='progress'; S.prog.ex='benchbb'; S.prog.metric='max'; render(); document.querySelector('#chart').scrollIntoView({block:'center'}); scrollBy(0,-60)"); shot('m5',1200)
    taps['m5']=box(pg,'[data-act=metric][data-m=orm]')
    pg.click('[data-act=metric][data-m=orm]'); pg.evaluate("document.querySelector('#chart').scrollIntoView({block:'center'}); scrollBy(0,-60)"); shot('m6',1000)
    pg.evaluate("document.querySelector('.mm').scrollIntoView({block:'start'}); scrollBy(0,-60)"); pg.wait_for_timeout(300); taps['m7pre']=box(pg,'[data-act=mm-days][data-v="30"]')
    pg.click('[data-act=mm-days][data-v="30"]'); pg.evaluate("document.querySelector('.mm').scrollIntoView({block:'start'}); scrollBy(0,-60)"); shot('m7')
    b.close()
print(json.dumps(taps))
