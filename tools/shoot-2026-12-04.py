import time
from playwright.sync_api import sync_playwright
OUT='/home/claude/work/shots/'; B='http://localhost:8765'
now=int(time.time()*1000)
init=f"""
localStorage.setItem('tt_lic', JSON.stringify({{trialStart:{now}, key:'demo', inst:'x', ok:true, checked:{now}}}));
localStorage.setItem('tt_prefs', JSON.stringify({{name:'Alex', accent:'#3987e5', theme:'dark', lang:'de', body:'m', goal:'hyp', mmDays:7}}));
localStorage.setItem('tt_hints', JSON.stringify({{move:{now}, os:'ios', inst:{now}, a2hs:{now}, bak:{now}}}));
localStorage.setItem('tt_lastBackup', JSON.stringify({now}));
"""
IMG={'1623874514711-0f321325f318':'web-gym','1734630341082-0fec0e10126c':'web-lexikon','1689514226761-336eaf77e311':'web-rechner'}
def route(r):
    u=r.request.url
    if 'localhost' in u: return r.continue_()
    for k,v in IMG.items():
        if k in u: return r.fulfill(path=f'/home/claude/trainingstagebuch-media/incoming/{v}.jpg',content_type='image/jpeg')
    r.abort()
with sync_playwright() as p:
    b=p.chromium.launch()
    c=b.new_context(viewport={'width':390,'height':693},device_scale_factor=2.77,locale='de-DE',color_scheme='dark')
    c.route('**/*',route); c.add_init_script(init)
    pg=c.new_page()
    # Website: 5x5-Plan
    pg.goto(B+'/trainingsplaene/5x5-trainingsplan.html');pg.wait_for_timeout(600)
    pg.evaluate("document.querySelectorAll('.rv').forEach(e=>e.classList.add('in'))")
    def at(sel,off=90):
        pg.evaluate(f"scrollTo(0,document.querySelector({sel!r}).getBoundingClientRect().top+scrollY-{off})");pg.wait_for_timeout(700)
    at('.week',175); pg.screenshot(path=OUT+'w_top.png')
    at('h3.pday',125); pg.screenshot(path=OUT+'w_table.png')
    at('.cta',140); pg.screenshot(path=OUT+'w_cta.png')
    print('cta btn', pg.evaluate("JSON.stringify(document.querySelector('.cta .btn').getBoundingClientRect())"))
    # Rechner
    pg.goto(B+'/rechner/protein-rechner.html');pg.wait_for_timeout(500)
    at('.calc',130); pg.screenshot(path=OUT+'w_protein.png')
    # App per Deep-Link
    pg.goto(B+'/app.html?programm=5x5');pg.wait_for_timeout(4500);pg.evaluate("document.querySelectorAll('#splash').forEach(e=>e.remove())");pg.wait_for_timeout(300)
    pg.screenshot(path=OUT+'a_modal.png')
    print('ok btn', pg.evaluate("JSON.stringify(document.querySelector('.modal [data-r=\"1\"]').getBoundingClientRect())"))
    pg.click('.modal [data-r="1"]');pg.wait_for_timeout(1500)
    pg.evaluate("document.querySelectorAll('.toast').forEach(e=>e.remove())")
    pg.screenshot(path=OUT+'a_home.png')
    b.close()
