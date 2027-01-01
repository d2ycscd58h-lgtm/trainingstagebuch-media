import re,datetime,subprocess,time
from playwright.sync_api import sync_playwright
D=datetime.datetime(2027,1,1,17,5);src=open('/home/claude/trainingstagebuch-media/tools/shoot-app.py').read()
init=eval('f"""'+re.search(r'init = f"""(.*?)"""',src,re.S).group(1)+'"""',{'now':int(D.timestamp()*1000)}).replace("localStorage.setItem('tt_prefs'","localStorage.getItem('tt_prefs')||localStorage.setItem('tt_prefs'")
s=subprocess.Popen(['python3','-m','http.server','8955'],cwd='/home/claude/training-pro',stdout=-3,stderr=-3);time.sleep(.6)
SEED="n=>{for(let i=0;i<n;i++){const k=shiftKey(todayKey(),-i*2);S.days[k]={date:k,entries:[{exId:'benchbb',name:'Bank',icon:'benchbb',sets:[{w:80,r:8}]}]}}Store.saveCache();const s={};computeBadges().filter(b=>b.at).forEach(b=>s[b.id]=1);lsSet('tt_badges',s);S.ex=null;S.settings=false;S.tab='today';render()}"
try:
  with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':375,'height':812},device_scale_factor=1.3,locale='de-DE',timezone_id='Europe/Berlin',color_scheme='dark',service_workers='block',has_touch=True,is_mobile=True);c.add_init_script(init);c.route('http*://**',lambda r:r.abort() if 'localhost' not in r.request.url else r.continue_())
    def neu(t):
        g=c.new_page();g.clock.install(time=t);g.on('pageerror',lambda e:print('JS',str(e)[:300]));g.goto('http://localhost:8955/app.html');g.wait_for_timeout(2200);g.evaluate("document.querySelectorAll('#splash,.lic-ov,.modal-bg').forEach(e=>e.remove())");return g
    g=neu(D);V=lambda:g.evaluate("[tipsOn(),document.body.classList.contains('notips'),[...document.querySelectorAll('#main .tipx')].filter(e=>e.offsetParent).length,!!document.querySelector('[data-hint=tips]'),lsGet('tt_nutz').n]")
    print('0 Tage',V());g.evaluate(SEED,4);print('4 Tage',V());g.evaluate(SEED,5);print('5 Tage',V());g.click('[data-hint=tips]');print('nach OK',V())
    g.evaluate("S.settings=true;render()");g.click('[data-act=tips][data-v="1"]');print('Schalter an',V());g.screenshot(path='e1.png');g.click('[data-act=tips][data-v="0"]');print('aus',V())
    g.click('[data-act=tour]');g.wait_for_timeout(1500);print('Video',g.evaluate("(()=>{const v=document.querySelector('.tour-box video');return [v.currentSrc,v.readyState,v.error&&v.error.code,v.videoWidth,!!document.querySelector('.tour-err')]})()"));g.screenshot(path='e2.png');g.click('.tour-box [data-close]');print('zu',g.evaluate("!document.querySelector('.tour-bg')"))
    g.evaluate("S.settings=false;S.tab='history';render()");H=lambda:g.evaluate("[...document.querySelectorAll('.cathead')].map(e=>e.innerText.replace(/\\s+/g,' ')+(e.classList.contains('open')?' +':' -')).join(' | ')+' Karten '+document.querySelectorAll('.hday').length")
    print(H());g.click('.hist-j');print(H());g.click('.hist-m.in');print(H());g.click('.hday [data-act=open-day]');print(H());g.click('.hist-m');print(H())
    for i in range(1,9): g.close();g=neu(D+datetime.timedelta(days=i))
    print('Tag 9',V());b.close()
finally:s.kill()
