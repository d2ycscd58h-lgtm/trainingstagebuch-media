import datetime
import time, json, re, sys
from playwright.sync_api import sync_playwright
T1=datetime.datetime(2026,12,15,17,5); now=int(T1.timestamp()*1000); D=540/390; OUT='/home/claude/work/s30/neu/'
init=f"""localStorage.setItem('tt_lic',JSON.stringify({{trialStart:{now},key:'demo',inst:'x',ok:true,checked:{now}}}));
localStorage.setItem('tt_prefs',JSON.stringify({{name:'Alex',accent:'#3987e5',theme:'dark',lang:'de',body:'m',goal:'hyp',restSec:90}}));
localStorage.setItem('tt_hints',JSON.stringify({{move:{now},os:'ios',inst:{now},a2hs:{now},bak:{now}}}));localStorage.setItem('tt_lastBackup',JSON.stringify({now}));"""
seed=re.search(r'seed="""(.*?)"""', open('/tmp/ft/test.py').read(), re.S).group(1)
clean="document.querySelectorAll('.modal-bg,.bdg-full,.toast,#splash,.lic-ov,.info-bg').forEach(e=>e.remove())"
info={}
def shot(pg,name): pg.screenshot(path=OUT+name+'.png'); print('ok',name)
def box(pg,sel):
    r=pg.evaluate("(s=>{const e=document.querySelector(s); if(!e) return null; const r=e.getBoundingClientRect(); return [r.x,r.y,r.width,r.height]})",sel)
    return r and [round(v/390*100,2) if i%2==0 else round(v/693*100,2) for i,v in enumerate(r)]
with sync_playwright() as p:
    b=p.chromium.launch(); c=b.new_context(viewport={'width':390,'height':693},device_scale_factor=D,locale='de-DE',color_scheme='dark',service_workers='block'); c.add_init_script(init)
    pg=c.new_page(); pg.clock.install(time=T1); pg.goto('http://localhost:8863/app.html'); pg.wait_for_timeout(1500); pg.evaluate(seed); pg.wait_for_timeout(800); pg.evaluate(clean)
    # Was trainiere ich heute (today still empty)
    pg.evaluate("S.tab='today'; S.ex=null; render(); scrollTo(0,0)"); pg.wait_for_timeout(300); pg.evaluate(clean); shot(pg,'home')
    info['wtbtn']=box(pg,'[data-act=wt-open]')
    pg.evaluate("S.tab='today'; S.ex='benchbb'; render(); scrollTo(0,0)"); pg.wait_for_timeout(300)
    for i in range(4):
        pg.click('[data-act=add-set]'); pg.wait_for_timeout(250); pg.click(f'[data-in="r"][data-i="{i}"]'); pg.keyboard.type('10'); pg.wait_for_timeout(200); pg.evaluate("document.activeElement.blur();"); pg.evaluate(clean)
    pg.evaluate("Rest.stop()"); pg.wait_for_timeout(300)
    # Fortschritt
    pg.evaluate("S.ex=null; S.tab='progress'; S.prog.ex='benchbb'; S.prog.metric='max'; render(); document.querySelector('#chart').scrollIntoView({block:'center'}); scrollBy(0,-60)"); pg.wait_for_timeout(700); pg.evaluate(clean); shot(pg,'prog')
    try:
        pg.evaluate("document.querySelector('.mm').scrollIntoView({block:'start'}); scrollBy(0,-60)"); pg.wait_for_timeout(500); pg.evaluate(clean); shot(pg,'mm')
    except Exception as e: print('mm fail',e)
    b.close()
json.dump(info,open(OUT+'info.json','w')); print(info)
