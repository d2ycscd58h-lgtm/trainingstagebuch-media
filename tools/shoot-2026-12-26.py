"""App-Ansichten für das Reel Muskelkarte (26.12.2026): echte App, Beispielwoche nur mit Übungen für vorne"""
import re,datetime
from playwright.sync_api import sync_playwright
src=open('/home/claude/trainingstagebuch-media/tools/shoot-app.py').read();T1=datetime.datetime(2026,12,26,18,5)
init=eval('f"""'+re.search(r'init = f"""(.*?)"""',src,re.S).group(1)+'"""',{'now':int(T1.timestamp()*1000)});O='/home/claude/work/s26/'
CL="document.querySelectorAll('.modal-bg,.bdg-full,.toast,#splash,.lic-ov,.info-bg').forEach(e=>e.remove())"
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':390,'height':693},device_scale_factor=1080/390,locale='de-DE',color_scheme='dark');c.add_init_script(init);c.route('http*://**',lambda r:r.abort() if 'localhost' not in r.request.url else r.continue_());g=c.new_page();g.on('pageerror',lambda e:print('JS',str(e)[:200]))
    g.clock.set_fixed_time(T1);g.goto('http://localhost:8861/app.html');g.wait_for_timeout(1500);g.evaluate(CL)
    g.evaluate("""()=>{S.days={};PREF.body='m';const P=[['benchbb',5],['incline',4],['curl',5],['crunch',5]],Q=[['fly',4],['hammercurl',4],['frontraise',4],['legraise',4]];
      [['2026-12-22',P],['2026-12-24',Q],['2026-12-26',P]].forEach(([k,L])=>S.days[k]={date:k,finished:Date.now()-9e6,entries:L.map(([id,n])=>{const x=exById(id);return{exId:id,name:x.name,icon:x.icon,sets:Array.from({length:n},()=>({w:40,r:10}))}})});Lic.pro=()=>true;S.tab='progress';S.ex=null;render()}""")
    g.wait_for_timeout(1500);g.evaluate(CL);print(g.evaluate("(()=>{const e=document.querySelector('.card.mm');scrollTo(0,e.getBoundingClientRect().top+scrollY+48);return document.querySelector('.mm-low').innerText})()"));g.wait_for_timeout(500);g.screenshot(path=O+'karte.png')
    print(g.evaluate("(()=>{const r=e=>{const b=e.getBoundingClientRect();return [b.x,b.y,b.width,b.height].map(v=>Math.round(v*1080/390))};return [r(document.querySelector('.mm-low')),r(document.querySelectorAll('.bodymap')[1])]})()"))
    b1=g.evaluate("(()=>{const s=document.querySelectorAll('.bodymap')[1].getBoundingClientRect();return [s.x+s.width*.60,s.y+s.height*.36]})()");print('Tipp',[round(v*1080/390) for v in b1]);__import__('json').dump({'low':g.evaluate("(()=>{const b=document.querySelector('.mm-low').getBoundingClientRect();return [b.x,b.y,b.width,b.height].map(v=>Math.round(v*1080/390))})()"),'tipp':[round(v*1080/390) for v in b1]},open(O+'pos.json','w'));g.mouse.click(*b1);g.wait_for_timeout(700);g.screenshot(path=O+'tipp.png');b.close()
