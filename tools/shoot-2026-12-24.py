"""App-Ansichten für das Reel Heiligabend (24.12.2026): Beispieldaten, echte App"""
import re, time
from playwright.sync_api import sync_playwright
src = open('/home/claude/trainingstagebuch-media/tools/shoot-app.py').read()
init = eval('f"""' + re.search(r'init = f"""(.*?)"""', src, re.S).group(1) + '"""', {'now': int(time.time() * 1000)})
OUT = '/home/claude/work/s24/'
SEED = """(()=>{
 const B=[['benchbb',[[80,10],[80,9],[82.5,8],[82.5,7]]],['inclinedb',[[30,10],[30,9],[30,8]]],['ropepush',[[25,12],[25,12],[27.5,10]]]],
 R=[['latpull',[[65,10],[70,9],[70,8]]],['cablerow',[[60,10],[60,10],[65,8]]],['ezcurl',[[30,10],[30,9]]]],
 L=[['squat',[[100,8],[100,8],[105,6]]],['legpress',[[180,12],[190,10]]],['calf',[[80,15],[80,15]]]];
 [[1,B],[3,R],[5,L],[8,B],[10,R],[12,L],[14,B],[16,R],[18,L],[21,B],[22,R],[23,L]].forEach(([d,ex],n)=>{const k='2026-12-'+String(d).padStart(2,'0');
  S.days[k]={date:k,entries:ex.map(([id,s])=>{const x=exById(id);return{exId:id,name:x.name,icon:x.icon,sets:s.map(([w,r])=>({w:id==='benchbb'?w+(d-21)/20*5|0||w:w,r}))}}),start:new Date(k+'T18:05').getTime(),end:new Date(k+'T19:10').getTime(),finished:new Date(k+'T19:10').getTime()}});
 for(const [d,w] of [[1,75],[8,77.5],[14,80],[21,82.5]]){const k='2026-12-'+String(d).padStart(2,'0');S.days[k].entries[0].sets=[{w,r:9},{w,r:9},{w,r:8},{w,r:7}]}
 S.routines=[{id:'r1',name:'Push',exIds:['benchbb','inclinedb','ropepush']},{id:'r2',name:'Pull',exIds:['latpull','cablerow','ezcurl']}];
 const s={};Store.saveCache();computeBadges().filter(b=>b.at).forEach(b=>s[b.id]=1);lsSet('tt_badges',s)})()"""
CLEAN = "document.querySelectorAll('.modal-bg,.bdg-full,.toast,#splash,.lic-ov,.info-bg').forEach(e=>e.remove())"
with sync_playwright() as p:
    b = p.chromium.launch(); c = b.new_context(viewport={'width': 390, 'height': 693}, device_scale_factor=1080 / 390, locale='de-DE', color_scheme='dark')
    c.add_init_script(init); c.route('http*://**', lambda r: r.abort()); g = c.new_page(); g.on('pageerror', lambda e: print('JS', str(e)[:200]))
    g.goto('file:///home/claude/training-pro/app.html'); g.wait_for_timeout(1500); g.evaluate(SEED); g.evaluate(CLEAN)
    g.evaluate("S.tab='today';S.ex=null;S.cal={y:2026,m:11};render();scrollTo(0,0)"); g.wait_for_timeout(600); g.evaluate(CLEAN); g.screenshot(path=OUT + 'cal0.png')
    cell = "[...document.querySelectorAll('.cal-cell')].find(e=>e.querySelector('.cal-d')&&e.querySelector('.cal-d').textContent.trim()==='28')"
    print('28.12.', g.evaluate(f"(()=>{{const r={cell}.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2].map(v=>Math.round(v*1080/390))}})()"))
    g.evaluate(cell + '.click()'); g.wait_for_timeout(600); g.screenshot(path=OUT + 'form.png'); g.evaluate(CLEAN)
    g.evaluate("S.plan['2026-12-28']={r:'r1',g:'Brust',t:'18:00'};Store.saveCache();S.cal={y:2026,m:11};render();scrollTo(0,0)"); g.wait_for_timeout(500); g.evaluate(CLEAN); g.screenshot(path=OUT + 'cal1.png')
    g.evaluate("S.cal=null;S.ex='benchbb';render();scrollTo(0,0)"); g.wait_for_timeout(700); g.evaluate(CLEAN); g.screenshot(path=OUT + 'ex.png')
    print(g.evaluate("document.documentElement.scrollWidth")); b.close()
