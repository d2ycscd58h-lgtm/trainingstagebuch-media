import time, json, re
from playwright.sync_api import sync_playwright
OUT='/home/claude/work/s8/'; now=int(time.time()*1000); D=2.77
init=f"""localStorage.setItem('tt_lic',JSON.stringify({{trialStart:{now},key:'demo',inst:'x',ok:true,checked:{now}}}));
localStorage.setItem('tt_prefs',JSON.stringify({{name:'Alex',accent:'#3987e5',theme:'dark',lang:'de',body:'m',goal:'hyp',wt:{{min:45,eq:'mix',foc:'auto'}}}}));
localStorage.setItem('tt_hints',JSON.stringify({{move:{now},os:'ios',inst:{now},a2hs:{now},bak:{now}}}));localStorage.setItem('tt_lastBackup',JSON.stringify({now}));"""
seed=re.search(r'seed="""(.*?)"""', open('/tmp/ft/test.py').read(), re.S).group(1)
def ctr(pg,sel):
    r=json.loads(pg.evaluate(f"JSON.stringify(document.querySelector({sel!r}).getBoundingClientRect())")); return [round((r['x']+r['width']/2)*D), round((r['y']+r['height']/2)*D)]
taps={}
with sync_playwright() as p:
    b=p.chromium.launch(); c=b.new_context(viewport={'width':390,'height':693},device_scale_factor=D,locale='de-DE',color_scheme='dark'); c.add_init_script(init)
    pg=c.new_page(); pg.goto('http://localhost:8765/app.html'); pg.wait_for_timeout(1800); pg.evaluate(seed); pg.wait_for_timeout(500)
    clean="document.querySelectorAll('.toast').forEach(e=>e.remove())"
    pg.evaluate("S.tab='today'; S.ex=null; render(); scrollTo(0,0)"); pg.wait_for_timeout(400); pg.evaluate(clean)
    pg.screenshot(path=OUT+'t0.png'); taps['t0']=ctr(pg,'[data-act=wt-open]')
    pg.click('[data-act=wt-open]'); pg.wait_for_timeout(700)
    pg.screenshot(path=OUT+'t1.png'); taps['t1']=ctr(pg,'[data-wt=eq][data-v=guided]')
    print('mix', pg.evaluate("WT.plan.list.map(x=>x.name).join(', ')"))
    pg.click('[data-wt=eq][data-v=guided]'); pg.wait_for_timeout(500)
    pg.screenshot(path=OUT+'t2.png'); taps['t2']=ctr(pg,'[data-wt=eq][data-v=free]'); print('guided', pg.evaluate("WT.plan.list.map(x=>x.name).join(', ')"))
    pg.click('[data-wt=eq][data-v=free]'); pg.wait_for_timeout(500)
    pg.screenshot(path=OUT+'t3.png'); taps['t3']=ctr(pg,'[data-wt=eq][data-v=body]'); print('free', pg.evaluate("WT.plan.list.map(x=>x.name).join(', ')"))
    pg.click('[data-wt=eq][data-v=body]'); pg.wait_for_timeout(500)
    pg.screenshot(path=OUT+'t4.png'); print('body', pg.evaluate("WT.plan.list.map(x=>x.name).join(', ')"))
    pg.click('[data-wt=eq][data-v=guided]'); pg.wait_for_timeout(500)
    taps['t5pre']=ctr(pg,'[data-wt=swap][data-i="1"]')
    pg.click('[data-wt=swap][data-i="1"]'); pg.wait_for_timeout(500)
    pg.screenshot(path=OUT+'t5.png'); taps['t5']=ctr(pg,'[data-wt=go]')
    pg.click('[data-wt=go]'); pg.wait_for_timeout(700); pg.evaluate(clean); pg.evaluate("scrollTo(0,0)")
    pg.screenshot(path=OUT+'t6.png')
    first=pg.evaluate("routineById('r_auto').exIds[0]")
    taps['t6']=ctr(pg,f'.rrow[data-id={first}]')
    pg.click(f'.rrow[data-id={first}]'); pg.wait_for_timeout(700); pg.evaluate(clean); pg.evaluate("scrollTo(0,0)")
    pg.screenshot(path=OUT+'t7.png')
    b.close()
print(json.dumps(taps))
