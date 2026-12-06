import time, json
from playwright.sync_api import sync_playwright
OUT='/home/claude/work/s6/'; now=int(time.time()*1000); D=2.77
init=f"""localStorage.setItem('tt_lic',JSON.stringify({{trialStart:{now},key:'demo',inst:'x',ok:true,checked:{now}}}));
localStorage.setItem('tt_prefs',JSON.stringify({{name:'Alex',accent:'#3987e5',theme:'dark',lang:'de',body:'m',goal:'hyp',gym:'g1'}}));
localStorage.setItem('tt_hints',JSON.stringify({{move:{now},os:'ios',inst:{now},a2hs:{now},bak:{now}}}));localStorage.setItem('tt_lastBackup',JSON.stringify({now}));"""
seed="""(()=>{S.gyms=[{id:'g1',name:'Fitnessstudio Mitte',eq:'mix'},{id:'g2',name:'Zuhause',eq:'body'}];
const a=shiftKey(todayKey(),-4), b=shiftKey(todayKey(),-2);
S.days[a]={date:a,gym:'g1',entries:[{exId:'legpress',name:'x',icon:'legpress',sets:[{w:140,r:10},{w:140,r:10},{w:140,r:9}]},{exId:'hacksquat',name:'x',icon:'hacksquat',sets:[{w:80,r:10},{w:80,r:9}]}],start:Date.now()-4*864e5,finished:Date.now()-4*864e5+3600e3};
S.days[b]={date:b,gym:'g1',entries:[{exId:'curl',name:'x',icon:'curl',sets:[{w:14,r:10},{w:14,r:10,r2:8},{w:14,r:9,r2:8}]}],start:Date.now()-2*864e5,finished:Date.now()-2*864e5+3600e3};
S.routines=[{id:'r1',name:'Beine',exIds:['squat','legpress','legcurl']}];
Store.saveCache();const bs={};computeBadges().forEach(x=>bs[x.id]=1);lsSet('tt_badges',bs);document.querySelectorAll('#splash,.lic-ov,.modal-bg').forEach(e=>e.remove());render();})()"""
clean="document.querySelectorAll('.toast').forEach(e=>e.remove())"
def ctr(pg,sel):
    r=json.loads(pg.evaluate(f"JSON.stringify(document.querySelector({sel!r}).getBoundingClientRect())")); return [round((r['x']+r['width']/2)*D), round((r['y']+r['height']/2)*D)]
taps={}
with sync_playwright() as p:
    b=p.chromium.launch(); c=b.new_context(viewport={'width':390,'height':693},device_scale_factor=D,locale='de-DE',color_scheme='dark'); c.add_init_script(init)
    pg=c.new_page(); pg.goto('http://localhost:8765/app.html'); pg.wait_for_timeout(1800); pg.evaluate(seed); pg.wait_for_timeout(500)
    # 1) Beinpresse mit Tausch-Knopf
    pg.evaluate("S.ex='legpress'; prefillSets(S.day,'legpress'); render(); scrollTo(0,0)"); pg.wait_for_timeout(500); pg.evaluate(clean)
    pg.screenshot(path=OUT+'w1.png'); taps['w1']=ctr(pg,'[data-act=ex-swap]')
    # 2) Tausch-Dialog
    pg.click('[data-act=ex-swap]'); pg.wait_for_timeout(500)
    pg.screenshot(path=OUT+'w2.png'); taps['w2']=ctr(pg,'.sw-pick[data-id=hacksquat]')
    pg.click('.sw-pick[data-id=hacksquat]'); pg.wait_for_timeout(600); pg.evaluate(clean)
    pg.evaluate("scrollTo(0,0)"); pg.wait_for_timeout(200); pg.screenshot(path=OUT+'w3.png')
    # 3) Kurzhantel-Curls links/rechts
    pg.evaluate("S.ex='curl'; render();"); pg.wait_for_timeout(300)
    pg.evaluate("(()=>{const e=getEntry(S.day,'curl',true); e.sets=[{w:14,r:10},{w:14,r:10,r2:9},{w:14,r:null}]; render(); })()"); pg.wait_for_timeout(300)
    pg.evaluate("scrollTo(0, document.querySelector('table.sets').getBoundingClientRect().top+scrollY-260)"); pg.wait_for_timeout(300); pg.evaluate(clean)
    pg.screenshot(path=OUT+'l1.png'); taps['l1']=ctr(pg,'[data-in=w][data-i="2"]')
    # tippen: L eintragen -> R übernimmt
    pg.click('[data-in=r][data-i="2"]'); pg.keyboard.type('10'); pg.wait_for_timeout(200); pg.locator('[data-in=r][data-i="2"]').blur(); pg.wait_for_timeout(200); pg.evaluate(clean)
    pg.screenshot(path=OUT+'l2.png')
    # 4) Satzmenü mit RPE
    pg.click('.setno >> nth=1'); pg.wait_for_timeout(300); pg.click('.modal [data-rpe="9"]'); pg.wait_for_timeout(300)
    pg.screenshot(path=OUT+'r1.png'); taps['r1']=ctr(pg,'.modal [data-rpe="9"]')
    pg.mouse.click(10,10); pg.wait_for_timeout(300)
    # 5) Studio wechseln
    pg.evaluate("S.ex=null; S.tab='today'; render(); scrollTo(0,0)"); pg.wait_for_timeout(400); pg.evaluate(clean)
    pg.screenshot(path=OUT+'g0.png'); taps['g0']=ctr(pg,'.gymchip')
    pg.click('.gymchip'); pg.wait_for_timeout(400)
    pg.screenshot(path=OUT+'g1.png'); taps['g1']=ctr(pg,'.modal [data-g=g2]')
    c.close(); b.close()
print(json.dumps(taps))
