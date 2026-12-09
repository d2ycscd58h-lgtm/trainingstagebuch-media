# Aufnahmen für das Video "Zyklus eintragen" (10.12.2026)
import time, json, re, datetime as dt
from playwright.sync_api import sync_playwright
OUT='/home/claude/work/s10/'; now=int(time.time()*1000); D=2.77
init=f"""localStorage.setItem('tt_lic',JSON.stringify({{trialStart:{now},key:'demo',inst:'x',ok:true,checked:{now}}}));
localStorage.setItem('tt_prefs',JSON.stringify({{name:'Lena',accent:'#3987e5',theme:'dark',lang:'de',body:'f',goal:'hyp',wt:{{min:45,eq:'mix',foc:'auto'}}}}));
localStorage.setItem('tt_hints',JSON.stringify({{move:{now},os:'ios',inst:{now},a2hs:{now},bak:{now}}}));localStorage.setItem('tt_lastBackup',JSON.stringify({now}));"""
seed=re.search(r'seed="""(.*?)"""', open('/tmp/ft/test.py').read(), re.S).group(1)
# Beispielzyklen: Periode alle 28 Tage, 5 Tage lang
days={}
for s in ['2026-09-08','2026-10-06','2026-11-03','2026-12-01']:
    s0=dt.date.fromisoformat(s)
    for i,(p,sv) in enumerate([(3,2),(3,2),(2,1),(1,0),(1,0)]):
        k=(s0+dt.timedelta(i)).isoformat(); days[k]={'p':p,'s':sv,'e':1 if i<2 else 2}
        if i<2: days[k]['sy']=['cramp','tired'] if i==0 else ['cramp','back']
    for j,e in [(9,3),(12,3),(14,3),(22,2),(25,1),(26,1)]:
        k=(s0+dt.timedelta(j)).isoformat()
        if k<='2026-12-09': days[k]={'p':0,'s':1 if j>=25 else 0,'e':e,**({'sy':['tired','crave']} if j>=25 else {})}
cy=json.dumps({'on':True,'col':'#e0567f','len':28,'plen':5,'days':days})
def ctr(pg,sel):
    r=json.loads(pg.evaluate(f"JSON.stringify(document.querySelector({sel!r}).getBoundingClientRect())")); return [round((r['x']+r['width']/2)*D), round((r['y']+r['height']/2)*D)]
taps={}
with sync_playwright() as p:
    b=p.chromium.launch(); c=b.new_context(viewport={'width':390,'height':693},device_scale_factor=D,locale='de-DE',color_scheme='dark'); c.add_init_script(init)
    pg=c.new_page(); pg.goto('http://localhost:8765/app.html'); pg.wait_for_timeout(1800); pg.evaluate(seed); pg.wait_for_timeout(500)
    clean="document.querySelectorAll('.toast').forEach(e=>e.remove())"
    def shot(n, wait=700):
        pg.wait_for_timeout(wait); pg.evaluate(clean); pg.screenshot(path=OUT+n+'.png')
    # c0: Kalender ohne Zyklus, mit Hinweis "Neu: Zykluskalender"
    pg.evaluate("localStorage.removeItem('tt_cy_promo_x'); S.tab='today'; S.cal={y:2026,m:11}; render(); scrollTo(0,0)")
    pg.evaluate("(document.querySelector('.cy-promo')||document.body).scrollIntoView({block:'center'})"); shot('c0'); taps['c0']=ctr(pg,'.cy-promo [data-act=cy-setup]')
    # Zyklusdaten laden
    pg.evaluate(f"localStorage.setItem('tt_cycle', JSON.stringify({cy})); localStorage.setItem('tt_calmode','cycle')"); pg.reload(); pg.wait_for_timeout(2500); pg.evaluate("document.querySelectorAll('.modal-bg').forEach(e=>e.remove())")
    pg.evaluate("S.tab='today'; S.cal=null; render(); scrollTo(0,0)")
    el=pg.query_selector('.cy-today'); el.scroll_into_view_if_needed(); pg.evaluate("scrollBy(0,-120)"); shot('c1'); taps['c1']=ctr(pg,'.cy-today')
    pg.evaluate("S.calMode='cycle'; S.cal={y:2026,m:11}; render(); scrollTo(0,0)"); pg.evaluate("document.querySelectorAll('.modal-bg').forEach(e=>e.remove())"); shot('c2'); taps['c2']=ctr(pg,'.cal-cell[data-k="2026-12-02"]')
    pg.click('.cal-cell[data-k="2026-12-02"]'); shot('c3',900)
    pg.click('.modal [data-r="0"], .modal .btn:not(.primary)') if pg.query_selector('.modal .btn:not(.primary)') else pg.evaluate("document.querySelectorAll('.modal-bg').forEach(e=>e.remove())")
    pg.wait_for_timeout(500); pg.evaluate("document.querySelectorAll('.modal-bg').forEach(e=>e.remove())")
    pg.click('.cal-cell[data-k="2026-12-09"]'); pg.wait_for_timeout(800)
    pg.click('.cy-seg[data-f="e"] [data-v="3"]'); shot('c4',500); taps['c4']=ctr(pg,'.cy-seg[data-f="e"] [data-v="3"]')
    pg.evaluate("document.querySelectorAll('.modal-bg').forEach(e=>e.remove())")
    pg.evaluate("S.calMode='cycle'; S.cal={y:2026,m:11}; render(); document.querySelector('.cy-comp').scrollIntoView({block:'start'}); scrollBy(0,-20)"); shot('c5')
    pg.evaluate("scrollBy(0,520)"); shot('c6')
    pg.evaluate("[...document.querySelectorAll('.cy-comp .small.muted')].pop().scrollIntoView({block:'start'}); scrollBy(0,-30)"); shot('c8')
    # Prognose: zukünftiger Tag
    pg.evaluate("scrollTo(0,0)"); pg.wait_for_timeout(300); taps['c7pre']=ctr(pg,'.cal-cell[data-k="2026-12-11"]')
    pg.click('.cal-cell[data-k="2026-12-11"]'); shot('c7',900)
    b.close()
print(json.dumps(taps))
