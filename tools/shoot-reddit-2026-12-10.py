# Screenshots (englisch) für den Reddit-Post vom 10.12.2026
import time, json, re, datetime as dt
from playwright.sync_api import sync_playwright
OUT='/home/claude/work/reddit/'; now=int(time.time()*1000); D=2.77
def init(body, name):
    return f"""localStorage.setItem('tt_lic',JSON.stringify({{trialStart:{now},key:'demo',inst:'x',ok:true,checked:{now}}}));
localStorage.setItem('tt_prefs',JSON.stringify({{name:'{name}',accent:'#3987e5',theme:'dark',lang:'en',body:'{body}',goal:'hyp',wt:{{min:45,eq:'mix',foc:'auto'}}}}));
localStorage.setItem('tt_hints',JSON.stringify({{move:{now},os:'ios',inst:{now},a2hs:{now},bak:{now}}}));localStorage.setItem('tt_lastBackup',JSON.stringify({now}));"""
seed=re.search(r'seed="""(.*?)"""', open('/tmp/ft/test.py').read(), re.S).group(1)
days={}
for s in ['2026-09-08','2026-10-06','2026-11-03','2026-12-01']:
    s0=dt.date.fromisoformat(s)
    for i,(p,sv) in enumerate([(3,2),(3,2),(2,1),(1,0),(1,0)]):
        k=(s0+dt.timedelta(i)).isoformat(); days[k]={'p':p,'s':sv,'e':1 if i<2 else 2}
    for j,e in [(9,3),(12,3),(14,3),(22,2),(25,1),(26,1)]:
        k=(s0+dt.timedelta(j)).isoformat()
        if k<='2026-12-10': days[k]={'p':0,'s':0,'e':e}
cy=json.dumps({'on':True,'col':'#e0567f','len':28,'plen':5,'days':days})
clean="document.querySelectorAll('.toast,.modal-bg,#splash,.lic-ov').forEach(e=>e.remove())"
def open_app(b, body, name):
    c=b.new_context(viewport={'width':390,'height':693},device_scale_factor=D,locale='en-US',color_scheme='dark'); c.add_init_script(init(body,name))
    pg=c.new_page(); pg.goto('http://localhost:8765/app.html'); pg.wait_for_timeout(1800); pg.evaluate(seed); pg.wait_for_timeout(500); pg.evaluate(clean); return pg
def shot(pg,n,wait=900):
    pg.wait_for_load_state('networkidle'); pg.wait_for_timeout(wait); pg.evaluate(clean); pg.screenshot(path=OUT+n+'.png')
with sync_playwright() as p:
    b=p.chromium.launch()
    pg=open_app(b,'m','Alex')
    # 1) Übung eintragen: heute Bankdrücken mit 2 Sätzen, „letztes Mal“ sichtbar
    pg.evaluate("""(()=>{const k=todayKey(); const x=exById('benchbb'); const last=Object.keys(S.days).filter(d=>d<k).sort().reverse().map(d=>S.days[d]).find(d=>d.entries.some(e=>e.exId==='benchbb')); const w=last.entries.find(e=>e.exId==='benchbb').sets[0].w;
      S.days[k]={date:k,entries:[{exId:'benchbb',name:x.name,icon:x.icon,sets:[{w:w,r:10},{w:w,r:9}]}],start:Date.now()-20*60e3}; Store.saveCache(); S.tab='today'; S.day=k; S.ex='benchbb'; render(); scrollTo(0,0)})()""")
    shot(pg,'r1')
    pg.evaluate("S.ex=null; S.tab='progress'; render(); scrollTo(0,0)"); shot(pg,'r2',1500)
    pg.evaluate("S.tab='food'; S.food='bowl'; PREF.foodP=2; savePrefs(); render(); document.querySelector('.fd-facts').scrollIntoView({block:'start'}); scrollBy(0,-160)"); shot(pg,'r3')
    pg2=open_app(b,'f','Lena')
    pg2.evaluate(f"localStorage.setItem('tt_cycle', JSON.stringify({cy})); localStorage.setItem('tt_calmode','cycle')"); pg2.reload(); pg2.wait_for_timeout(2500); pg2.evaluate(clean)
    pg2.evaluate("S.tab='today'; S.calMode='cycle'; S.cal={y:2026,m:11}; render(); document.querySelector('.cy-comp').scrollIntoView({block:'start'}); scrollBy(0,-20)"); shot(pg2,'r4')
    pg2.evaluate("S.tab='today'; S.calMode='cycle'; S.cal={y:2026,m:11}; render(); scrollTo(0,0)"); shot(pg2,'r5')
    b.close()
