import time, json
from playwright.sync_api import sync_playwright
OUT='/home/claude/work/s5/'; now=int(time.time()*1000); D=2.77
def init(goal): return f"""localStorage.setItem('tt_lic',JSON.stringify({{trialStart:{now},key:'demo',inst:'x',ok:true,checked:{now}}}));
localStorage.setItem('tt_prefs',JSON.stringify({{name:'Alex',accent:'#3987e5',theme:'dark',lang:'de',body:'m',goal:'{goal}'}}));
localStorage.setItem('tt_hints',JSON.stringify({{move:{now},os:'ios',inst:{now},a2hs:{now},bak:{now}}}));localStorage.setItem('tt_lastBackup',JSON.stringify({now}));"""
seed="""(()=>{const k=shiftKey(todayKey(),-3);S.days[k]={date:k,entries:[{exId:'benchbb',name:'x',icon:'bench',sets:[{w:20,r:15,wu:true},{w:90,r:8},{w:90,r:8},{w:80,r:8}]}],start:Date.now()-3*864e5,finished:Date.now()-3*864e5+3600e3};
Store.saveCache();const bs={};computeBadges().forEach(b=>bs[b.id]=1);lsSet('tt_badges',bs);document.querySelectorAll('#splash,.lic-ov,.modal-bg').forEach(e=>e.remove());render();document.querySelector('[data-act=open-ex][data-id=benchbb]').click()})()"""
def ctr(pg,sel):
    r=json.loads(pg.evaluate(f"JSON.stringify(document.querySelector({sel!r}).getBoundingClientRect())")); return [round((r['x']+r['width']/2)*D), round((r['y']+r['height']/2)*D)]
taps={}
with sync_playwright() as p:
    b=p.chromium.launch()
    for goal in ('hyp','keep'):
        c=b.new_context(viewport={'width':390,'height':693},device_scale_factor=D,locale='de-DE',color_scheme='dark'); c.add_init_script(init(goal))
        pg=c.new_page(); pg.goto('http://localhost:8765/app.html'); pg.wait_for_timeout(1800); pg.evaluate(seed); pg.wait_for_timeout(600)
        pg.evaluate("scrollTo(0, document.querySelector('.planhint').getBoundingClientRect().top+scrollY-12)"); pg.wait_for_timeout(400)
        clean="document.querySelectorAll('.toast,.modal-bg').forEach(e=>e.remove())"
        if goal=='hyp':
            pg.screenshot(path=OUT+'s1.png'); taps['s1']=ctr(pg,'[data-act=ok-set][data-i="1"]')
            pg.evaluate(clean); pg.click('[data-act=ok-set][data-i="1"]'); pg.wait_for_timeout(500); pg.evaluate(clean)
            pg.evaluate("scrollTo(0, document.querySelector('.planhint')?document.querySelector('.planhint').getBoundingClientRect().top+scrollY-12:scrollY)"); pg.wait_for_timeout(300)
            pg.screenshot(path=OUT+'s2.png'); taps['s2']=ctr(pg,'[data-in=r][data-i="2"]')
            pg.evaluate(clean); pg.fill('[data-in=r][data-i="2"]','8'); pg.locator('[data-in=r][data-i="2"]').blur(); pg.wait_for_timeout(300); pg.evaluate(clean)
            pg.screenshot(path=OUT+'s3.png')
            # Einstellungen: Trainingsziel
            pg.evaluate("S.ex=null;S.settings=true;render()"); pg.wait_for_timeout(400)
            pg.evaluate("scrollTo(0, document.querySelector('.goal-pick').getBoundingClientRect().top+scrollY-150)"); pg.wait_for_timeout(400)
            pg.screenshot(path=OUT+'g1.png'); taps['g1']=ctr(pg,'[data-v=keep]')
        else:
            pg.screenshot(path=OUT+'k1.png'); taps['k1']=ctr(pg,'[data-act=ok-set][data-i="1"]')
        c.close()
    b.close()
print(json.dumps(taps))
