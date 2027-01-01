import re,datetime,subprocess,time,json
from playwright.sync_api import sync_playwright
t=open('/home/claude/work/tour/shoot.py').read()
SEED=re.search(r'SEED="""(.*?)"""',t,re.S).group(1).replace('@Brust-Tag','Oberkörper').replace('@Ruecken-Tag','Rücken & Arme').replace('@Bein-Tag','Beine').replace("S.gyms=[","S.routines.reverse();Object.values(S.days).forEach(d=>{d.routine={benchbb:'r1',latpull:'r2',squat:'r3'}[d.entries[0].exId]});S.gyms=[")
D=datetime.datetime(2027,1,11,17,5);src=open('/home/claude/trainingstagebuch-media/tools/shoot-app.py').read()
init=eval('f"""'+re.search(r'init = f"""(.*?)"""',src,re.S).group(1)+'"""',{'now':int(D.timestamp()*1000)}).replace("lang:'de'","lang:'de',tips:0,bw:80,wt:null,gym:'g1'")
s=subprocess.Popen(['python3','-m','http.server','8947'],cwd='/home/claude/training-pro',stdout=-3,stderr=-3);time.sleep(.6)
try:
  with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':390,'height':693},device_scale_factor=1080/390,locale='de-DE',timezone_id='Europe/Berlin',color_scheme='dark',service_workers='block',has_touch=True,is_mobile=True);c.add_init_script(init);c.route('http*://**',lambda r:r.abort() if 'localhost' not in r.request.url else r.continue_());g=c.new_page();g.clock.install(time=D);g.on('pageerror',lambda e:print('JS',str(e)[:300]))
    g.goto('http://localhost:8947/app.html');g.wait_for_timeout(2500);g.evaluate(SEED);J=g.evaluate;J("document.querySelectorAll('#splash,.lic-ov,.modal-bg').forEach(e=>e.remove())");J("document.querySelector('.rcards').scrollIntoView({block:'center'})");g.wait_for_timeout(600);J("document.querySelectorAll('.toast').forEach(e=>e.remove())")
    g.screenshot(path='r0.png');r=J("(()=>{const e=[...document.querySelectorAll('.rcard')].find(e=>/Beine/.test(e.innerText)),r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height,e.outerHTML.slice(0,300)]})()");print(r)
    J("[...document.querySelectorAll('.rcard')].find(e=>/Beine/.test(e.innerText)).click()");g.wait_for_timeout(900);J("document.querySelectorAll('.toast').forEach(e=>e.remove())");g.screenshot(path='r1.png')
    q=J("(()=>{const e=[...document.querySelectorAll('button')].find(e=>/Routine starten/.test(e.innerText)),r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height]})()");g.evaluate("[...document.querySelectorAll('button')].find(e=>/Routine starten/.test(e.innerText)).click()");g.wait_for_timeout(1200);J("document.querySelectorAll('.toast').forEach(e=>e.remove())");g.screenshot(path='r2.png')
    json.dump([r[:4],q],open('r.json','w'));print(J("[...document.querySelectorAll('[data-act]')].filter(e=>e.offsetParent&&e.getBoundingClientRect().top<693).map(e=>e.dataset.act+':'+e.innerText.slice(0,25).replace(/\\n/g,' ')).join(' | ')"));b.close()
finally:s.kill()
