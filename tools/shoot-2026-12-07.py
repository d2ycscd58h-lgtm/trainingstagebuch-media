import time, json, base64, re
from playwright.sync_api import sync_playwright
OUT='/home/claude/work/s7/'; now=int(time.time()*1000); D=2.77
init=f"""localStorage.setItem('tt_lic',JSON.stringify({{trialStart:{now},key:'demo',inst:'x',ok:true,checked:{now}}}));
localStorage.setItem('tt_prefs',JSON.stringify({{name:'Alex',accent:'#3987e5',theme:'dark',lang:'de',body:'m',goal:'hyp'}}));
localStorage.setItem('tt_hints',JSON.stringify({{move:{now},os:'ios',inst:{now},a2hs:{now},bak:{now}}}));localStorage.setItem('tt_lastBackup',JSON.stringify({now}));"""
seed=re.search(r'seed="""(.*?)"""', open('/tmp/ft/test.py').read(), re.S).group(1)
with sync_playwright() as p:
    b=p.chromium.launch(); c=b.new_context(viewport={'width':390,'height':693},device_scale_factor=D,locale='de-DE',color_scheme='dark'); c.add_init_script(init)
    pg=c.new_page(); pg.goto('http://localhost:8765/app.html'); pg.wait_for_timeout(1800); pg.evaluate(seed); pg.wait_for_timeout(500)
    pg.evaluate("S.tab='today'; S.ex=null; render(); scrollTo(0,0); document.querySelectorAll('.toast').forEach(e=>e.remove())"); pg.wait_for_timeout(500)
    pg.screenshot(path=OUT+'h0.png')
    r=json.loads(pg.evaluate("JSON.stringify(document.querySelector('[data-act=wr-open]').getBoundingClientRect())")); print('tap', round((r['x']+r['width']/2)*D), round((r['y']+r['height']/2)*D))
    pg.click('[data-act=wr-open]'); pg.wait_for_timeout(1000)
    n=pg.evaluate("WR.sl.length"); print('Folien', n)
    for i in range(n):
        pg.wait_for_timeout(1300); pg.screenshot(path=OUT+f'wr{i}.png')
        if i<n-1: pg.mouse.click(330,400)
    data=pg.evaluate("wrImage(WR.st).then(b=>new Promise(r=>{const f=new FileReader();f.onload=()=>r(f.result);f.readAsDataURL(b)}))")
    open(OUT+'share.png','wb').write(base64.b64decode(data.split(',')[1]))
    b.close()
