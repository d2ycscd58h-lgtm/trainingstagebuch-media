"""Echte App: Übungsfenster Bankdrücken in 3D, Finger dreht die Figur. Bild für Bild mit angehaltener Uhr."""
import os,re,datetime,subprocess,time,json,sys,math
from playwright.sync_api import sync_playwright
N=int(sys.argv[1]);UEB,ZIEL,FING,VOR=sys.argv[2],sys.argv[3],int(sys.argv[4]),float(sys.argv[5]);src=open('/home/claude/trainingstagebuch-media/tools/shoot-app.py').read();T1=datetime.datetime(2026,12,29,17,5)
init=eval('f"""'+re.search(r'init = f"""(.*?)"""',src,re.S).group(1)+'"""',{'now':int(T1.timestamp()*1000)}).replace("lang:'de'","lang:'"+os.environ.get('LOC','de')[:2]+"'")
s=subprocess.Popen(['python3','-m','http.server','8861'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,cwd='/home/claude/training-pro');time.sleep(.6)
UHR="""(()=>{let t=0,q=[],id=1;const o=performance.now.bind(performance);window.__an=0;const r=window.requestAnimationFrame.bind(window);performance.now=()=>window.__an?t:o();window.requestAnimationFrame=f=>window.__an?(q.push([++id,f]),id):r(f);window.__los=()=>{t=o();window.__an=1};window.__schritt=d=>{t+=d;const x=q;q=[];x.forEach(([,f])=>f(t))}})()"""
P=[];H=int(os.environ.get('HOEHE','693'))
try:
  with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader']);c=b.new_context(viewport={'width':390,'height':H},device_scale_factor=1080/390,locale=os.environ.get('LOC','de-DE'),color_scheme='dark',service_workers='block');c.add_init_script(init);c.add_init_script(UHR);c.route('http*://**',lambda r:r.abort() if 'localhost' not in r.request.url else r.continue_());g=c.new_page();g.on('pageerror',lambda e:print('JS',str(e)[:200]))
    g.goto('http://localhost:8861/app.html');g.wait_for_timeout(1500);g.evaluate("document.querySelectorAll('.modal-bg,.bdg-full,.toast,#splash,.lic-ov').forEach(e=>e.remove());showInfo(exById('"+UEB+"'))");g.wait_for_timeout(4000);g.evaluate("document.querySelectorAll('.toast').forEach(e=>e.remove());__los()");g.wait_for_timeout(200)
    r=g.evaluate("(()=>{const r=document.querySelector('.xa-st.d3').getBoundingClientRect();return [r.x,r.y,r.width,r.height]})()");print(r)
    a=time.time()
    for _ in range(int(VOR*30)): g.evaluate("__schritt(33.333)")
    for i in range(N):
        u=i/30;d0,d1=.3,N/30-.25;on=FING and d0<=u<d1
        w=min(1,max(0,(u-d0)/(d1-d0)));w=w*w*(3-2*w);x=r[0]+r[2]*(.84-.68*w);y=r[1]+r[3]*(.62-.10*math.sin(w*3.14))
        if on and not(P and P[-1][0]): g.mouse.move(x,y);g.mouse.down()
        elif on: g.mouse.move(x,y)
        elif P and P[-1][0]: g.mouse.up()
        P.append([int(on),x,y]);g.evaluate("__schritt(33.333)");g.screenshot(path=f'{ZIEL}/{i:03d}.jpg',type='jpeg',quality=93)
    print('s/Bild',(time.time()-a)/N);json.dump(P,open(ZIEL+'/finger.json','w'));b.close()
finally: s.kill()
