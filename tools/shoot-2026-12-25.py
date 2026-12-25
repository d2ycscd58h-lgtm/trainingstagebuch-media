"""App-Ansichten für das Reel Gym-Abo (25.12.2026): echte App mit Beispieldaten, Übungs-Animation Bild für Bild"""
import re, time, datetime
from playwright.sync_api import sync_playwright
src = open('/home/claude/trainingstagebuch-media/tools/shoot-app.py').read()
T1, T2 = datetime.datetime(2026, 12, 28, 18, 5), datetime.datetime(2026, 12, 30, 18, 5)
init = eval('f"""' + re.search(r'init = f"""(.*?)"""', src, re.S).group(1) + '"""', {'now': int(T1.timestamp() * 1000)})
OUT = '/home/claude/work/s25/'
CLEAN = "document.querySelectorAll('.modal-bg,.bdg-full,.toast,#splash,.lic-ov,.info-bg').forEach(e=>e.remove())"
TAG = "(k,s)=>{const x=exById('legpress');S.days[k]={date:k,entries:[{exId:'legpress',name:x.name,icon:x.icon,sets:s.map(([w,r])=>({w,r}))}]}}"
with sync_playwright() as p:
    b = p.chromium.launch(); c = b.new_context(viewport={'width': 390, 'height': 693}, device_scale_factor=1080 / 390, locale='de-DE', color_scheme='dark')
    c.add_init_script(init); c.route('http*://**', lambda r: r.abort()); g = c.new_page(); g.on('pageerror', lambda e: print('JS', str(e)[:200]))
    g.clock.set_fixed_time(T1); g.goto('file:///home/claude/training-pro/app.html'); g.wait_for_timeout(1500); g.evaluate(CLEAN)
    def ex(name, js):
        g.evaluate(f"(()=>{{const tag={TAG};{js};S.tab='today';S.cal=null;S.ex='legpress';render();scrollTo(0,0)}})()"); g.wait_for_timeout(500); g.evaluate(CLEAN); g.screenshot(path=OUT + name)
    ex('e0.png', "tag('2026-12-28',[[null,null]])"); ex('e1.png', "tag('2026-12-28',[[40,12]])"); ex('e2.png', "tag('2026-12-28',[[40,12],[40,12]])"); ex('e3.png', "tag('2026-12-28',[[40,12],[40,12],[40,11]])")
    # Animation: eigene Uhr, damit jedes Bild genau 1/30 s weiter ist
    g.evaluate("window.__q=[];window.requestAnimationFrame=f=>(__q.push(f),1);window.__step=t=>{const q=__q;__q=[];q.forEach(f=>f(t))};showInfo(exById('legpress'))"); g.wait_for_timeout(2500); g.evaluate("document.querySelector('.info-card [data-x=norm]').click()")
    for i in range(-24, 84):
        g.evaluate(f"__step({2000 + i * 1000 / 30})")
        if i < 0: continue
        g.screenshot(path=f'{OUT}a{i:03d}.jpg', type='jpeg', quality=92)
    g.evaluate(CLEAN); g.clock.set_fixed_time(T2)
    g.evaluate("S.days['2026-12-28'].finished=Date.now()-1.7e8;S.date&&(S.date=todayKey());S.day&&(S.day=todayKey())"); ex('n.png', "")
    print(g.evaluate("[todayKey(),document.querySelector('.target')?.innerText]")); b.close()
