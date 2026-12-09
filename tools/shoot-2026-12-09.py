# Aufnahmen für das Video "Rezepte in der App" (09.12.2026)
import time, json, re
from playwright.sync_api import sync_playwright
OUT='/home/claude/work/s9/'; now=int(time.time()*1000); D=2.77
init=f"""localStorage.setItem('tt_lic',JSON.stringify({{trialStart:{now},key:'demo',inst:'x',ok:true,checked:{now}}}));
localStorage.setItem('tt_prefs',JSON.stringify({{name:'Alex',accent:'#3987e5',theme:'dark',lang:'de',body:'m',goal:'hyp',wt:{{min:45,eq:'mix',foc:'auto'}}}}));
localStorage.setItem('tt_hints',JSON.stringify({{move:{now},os:'ios',inst:{now},a2hs:{now},bak:{now}}}));localStorage.setItem('tt_lastBackup',JSON.stringify({now}));"""
seed=re.search(r'seed="""(.*?)"""', open('/tmp/ft/test.py').read(), re.S).group(1)
def ctr(pg,sel):
    r=json.loads(pg.evaluate(f"JSON.stringify(document.querySelector({sel!r}).getBoundingClientRect())")); return [round((r['x']+r['width']/2)*D), round((r['y']+r['height']/2)*D)]
taps={}
with sync_playwright() as p:
    b=p.chromium.launch(); c=b.new_context(viewport={'width':390,'height':693},device_scale_factor=D,locale='de-DE',color_scheme='dark'); c.add_init_script(init)
    pg=c.new_page(); pg.goto('http://localhost:8765/app.html'); pg.wait_for_timeout(1800); pg.evaluate(seed); pg.wait_for_timeout(500)
    clean="document.querySelectorAll('.toast,.modal-bg').forEach(e=>e.remove())"
    def shot(n, wait=900):
        pg.wait_for_load_state('networkidle'); pg.wait_for_timeout(wait); pg.evaluate(clean)
        pg.evaluate("(()=>{const o=document.querySelector('.fd-pills .on'); if(o){const c=o.parentElement; c.scrollLeft=o.offsetLeft-(c.clientWidth-o.offsetWidth)/2;}})()")
        pg.screenshot(path=OUT+n+'.png')
    pg.evaluate("S.tab='today'; render(); scrollTo(0,0)"); shot('f0'); taps['f0']=ctr(pg,'[data-act=tab][data-tab=food]')
    pg.click('[data-act=tab][data-tab=food]'); shot('f1'); taps['f1']=ctr(pg,'[data-act=fd-filter][data-f=pre]')
    pg.click('[data-act=fd-filter][data-f=pre]'); shot('f2'); taps['f2']=ctr(pg,'[data-act=fd-filter][data-f=post]')
    pg.click('[data-act=fd-filter][data-f=post]'); shot('f3'); taps['f3']=ctr(pg,'[data-act=fd-filter][data-f=prep]')
    pg.click('[data-act=fd-filter][data-f=prep]'); shot('f4'); taps['f4']=ctr(pg,'[data-act=fd-open][data-id=bowl]')
    pg.click('[data-act=fd-open][data-id=bowl]'); pg.evaluate("scrollTo(0,0)"); shot('f5')
    pg.evaluate("document.querySelector('.fd-step').scrollIntoView({block:'start'}); scrollBy(0,-160)"); shot('f6',400)
    taps['f6']=ctr(pg,'[data-act=fd-n][data-k=P][data-d="1"]')
    pg.click('[data-act=fd-n][data-k=P][data-d="1"]'); pg.evaluate("document.querySelector('.fd-step').scrollIntoView({block:'start'}); scrollBy(0,-160)"); shot('f7',400)
    pg.evaluate("S.food='lachs'; render(); document.querySelector('.fd-step').scrollIntoView({block:'start'}); scrollBy(0,-160)"); shot('f8',500)
    taps['f8']=ctr(pg,'[data-act=fd-n][data-k=D][data-d="-1"]')
    pg.click('[data-act=fd-n][data-k=D][data-d="1"]') if pg.evaluate("!document.querySelector('[data-act=fd-n][data-k=D][data-d=\"1\"]').disabled") else None
    pg.evaluate("document.querySelector('.fd-step').scrollIntoView({block:'start'}); scrollBy(0,-160)"); shot('f9',400)
    taps['f9']=ctr(pg,'[data-act=fd-n][data-k=D][data-d="1"]')
    b.close()
print(json.dumps(taps))
