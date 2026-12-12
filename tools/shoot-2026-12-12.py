# Aufnahmen für das Geschichte-Video "Ben" (12.12.2026): Ben nutzt die App seit 31.10., Bankdrücken 60 -> 65 kg
import time, json, datetime as dt
from playwright.sync_api import sync_playwright
OUT='/home/claude/work/s12/'; now=int(time.time()*1000); D=2.77
init=f"""localStorage.setItem('tt_lic',JSON.stringify({{trialStart:{now},key:'demo',inst:'x',ok:true,checked:{now}}}));
localStorage.setItem('tt_prefs',JSON.stringify({{name:'Ben',accent:'#3987e5',theme:'dark',lang:'de',body:'m',goal:'hyp',wt:{{min:45,eq:'mix',foc:'auto'}}}}));
localStorage.setItem('tt_hints',JSON.stringify({{move:{now},os:'ios',inst:{now},a2hs:{now},bak:{now}}}));localStorage.setItem('tt_lastBackup',JSON.stringify({now}));"""
# Bankdrücken-Verlauf: Wiederholungen steigen, ab 12 Wdh. +2,5 kg (Regel der App)
bench=[(60,[8,8,7]),(60,[9,8,8]),(60,[10,9,8]),(60,[11,10,9]),(60,[12,11,10]),(62.5,[8,8,7]),(62.5,[9,8,8]),(62.5,[10,9,9]),(62.5,[11,10,9]),(62.5,[12,11,10]),(62.5,[12,12,11])]
start=dt.date(2026,10,31); gaps=[0,4,3,4,3,4,3,4,3,4,4]
days={}; d=start
for i,(w,reps) in enumerate(bench):
    d=d+dt.timedelta(gaps[i]) if i else start
    days[d.isoformat()]=[('benchbb',[(w,r) for r in reps]),('inclinedb',[(20+ (2 if i>5 else 0),10),(20+(2 if i>5 else 0),9)]),('triceps',[(25,12),(25,11)])]
days['2026-12-12']=[('benchbb',[(65,8)])]
seed=json.dumps({k:[[e,s] for e,s in v] for k,v in days.items()})
with sync_playwright() as p:
    b=p.chromium.launch(); c=b.new_context(viewport={'width':390,'height':693},device_scale_factor=D,locale='de-DE',color_scheme='dark'); c.add_init_script(init)
    pg=c.new_page(); pg.goto('http://localhost:8765/app.html'); pg.wait_for_timeout(1800)
    pg.evaluate("""(D)=>{S.days={}; for(const [k,list] of Object.entries(D)){ S.days[k]={date:k,entries:list.map(([id,sets])=>{const x=exById(id)||{name:id,icon:''}; return {exId:id,name:x.name,icon:x.icon,sets:sets.map(([w,r])=>({w,r}))};})}; } S.days['2026-12-12'].start=Date.now()-12*60e3; Store.saveCache();}""", json.loads(seed))
    pg.wait_for_timeout(300); pg.evaluate("document.querySelectorAll('.modal-bg,.toast').forEach(e=>e.remove())")
    def shot(n,w=800): pg.wait_for_load_state('networkidle'); pg.wait_for_timeout(w); pg.evaluate("document.querySelectorAll('.toast,.modal-bg').forEach(e=>e.remove())"); pg.screenshot(path=OUT+n+'.png')
    pg.evaluate("S.tab='today'; S.day='2026-12-12'; S.ex=null; render(); scrollTo(0,0)"); shot('t0')
    pg.evaluate("S.ex='benchbb'; render(); scrollTo(0,0)"); shot('t1')
    pg.evaluate("S.ex=null; S.tab='progress'; S.prog.ex='benchbb'; S.prog.metric='max'; render(); document.querySelector('#chart').scrollIntoView({block:'center'}); scrollBy(0,-60)"); shot('t2',1200)
    b.close()
