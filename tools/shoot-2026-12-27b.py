"""App-Ansichten für das Reel 'Zwischen den Jahren' (27.12.2026), Beispieldaten"""
import re,datetime,json
from playwright.sync_api import sync_playwright
src=open('/home/claude/trainingstagebuch-media/tools/shoot-app.py').read();T1=datetime.datetime(2026,12,27,17,5)
init=eval('f"""'+re.search(r'init = f"""(.*?)"""',src,re.S).group(1)+'"""',{'now':int(T1.timestamp()*1000)});O='/home/claude/work/s27b/'
CL="document.querySelectorAll('.modal-bg,.bdg-full,.toast,#splash,.lic-ov,.info-bg').forEach(e=>e.remove())"
SEED="""()=>{S.days={};const B=[['benchbb',[[60,10],[60,9],[60,8]]],['fly',[[15,12],[15,11],[15,10]]],['ropepush',[[20,12],[20,12],[22.5,10]]]],R=[['latpull',[[55,10],[55,10],[60,8]]],['cablerow',[[50,10],[50,10],[55,8]]],['curl',[[12,10],[12,10],[12,9]]]],L=[['squat',[[60,10],[60,10],[60,9]]],['legpress',[[120,12],[130,10],[130,10]]],['legcurl',[[35,12],[35,12],[40,10]]]];
 [['2026-12-01',B],['2026-12-03',R],['2026-12-05',L],['2026-12-08',B],['2026-12-10',R],['2026-12-12',L],['2026-12-14',B],['2026-12-16',R],['2026-12-18',L],['2026-12-20',B],['2026-12-22',R],['2026-12-23',B]].forEach(([k,P])=>S.days[k]={date:k,start:new Date(k+'T18:05').getTime(),end:new Date(k+'T19:08').getTime(),finished:new Date(k+'T19:08').getTime(),entries:P.map(([id,s])=>{const x=exById(id);return{exId:id,name:x.name,icon:x.icon,sets:s.map(([w,r])=>({w,r}))}})});Lic.pro=()=>true;S.ex=null;render()}"""
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':390,'height':693},device_scale_factor=1080/390,locale='de-DE',color_scheme='dark');c.add_init_script(init);c.route('http*://**',lambda r:r.abort() if 'localhost' not in r.request.url else r.continue_());g=c.new_page();g.on('pageerror',lambda e:print('JS',str(e)[:200]))
    g.clock.set_fixed_time(T1);g.goto('http://localhost:8861/app.html');g.wait_for_timeout(1500);g.evaluate(CL);g.evaluate(SEED);g.wait_for_timeout(500)
    def s(n): g.wait_for_timeout(700);g.evaluate(CL);g.screenshot(path=O+n+'.png')
    s('heute');g.evaluate("S.tab='history';render()");s('verlauf');P={'bein':g.evaluate("(()=>{const b=[...document.querySelectorAll('[data-act]')].find(e=>e.textContent.includes('18.12.')).getBoundingClientRect();return [b.x,b.y,b.width,b.height].map(v=>Math.round(v*1080/390))})()")};g.evaluate("scrollBy(0,420)");s('verlauf2')
    print(g.evaluate("[...document.querySelectorAll('[data-act]')].map(e=>e.dataset.act).filter((v,i,a)=>a.indexOf(v)===i).join(' ')"))
    g.evaluate("S.tab='today';S.day=todayKey();scrollTo(0,0);render()");g.wait_for_timeout(300);print(g.evaluate("[...document.querySelectorAll('[data-act]')].map(e=>e.dataset.act).filter((v,i,a)=>a.indexOf(v)===i).join(' ')"));g.evaluate("scrollBy(0,500)");s('heute2')
    g.evaluate("scrollTo(0,0);S.ex='squat';render()");s('squat');P['ziel']=g.evaluate("(()=>{const b=document.querySelector('.target').getBoundingClientRect();return [b.x,b.y,b.width,b.height].map(v=>Math.round(v*1080/390))})()");json.dump(P,open(O+'pos.json','w'));print(P);b.close()
