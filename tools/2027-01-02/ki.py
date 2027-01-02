import json
from playwright.sync_api import sync_playwright
H=open('ki.html').read()
A="**Kabelzug mit zwei Türmen**\nDamit trainierst du fast den ganzen Oberkörper.\n\n1. Häng einen Griff ein, zum Beispiel das Seil.\n2. Stell die Rolle auf die passende Höhe.\n3. Steck den Stift ins Gewicht. Fang leicht an.\n4. Zieh langsam, und lass noch langsamer zurück."
def r(x):
    u=x.request.url.split('?')[0]
    if u.endswith('/app.html'): return x.fulfill(body=H,content_type='text/html; charset=utf-8')
    if u.endswith('/api/ki'):
        if x.request.method=='OPTIONS': return x.fulfill(status=204,headers={'access-control-allow-origin':'*','access-control-allow-headers':'content-type'})
        g.wait_for_timeout(900);return x.fulfill(headers={'access-control-allow-origin':'*'},content_type='application/json',body=json.dumps({'text':A,'uebungen':['Trizepsdrücken am Kabel','Latzug']}))
    x.abort()
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':390,'height':844},locale='de-DE',service_workers='block',device_scale_factor=2.5,color_scheme='dark');c.route('**/*',r);g=c.new_page();g.on('pageerror',lambda e:print('JS',e));g.goto('https://meintrainingstagebuch.com/app.html');g.wait_for_timeout(3000)
    g.evaluate("document.querySelectorAll('.lic-ov').forEach(e=>e.remove());Lic.pro=()=>true;document.documentElement.style.setProperty('--safe-top','50px');document.documentElement.style.setProperty('--safe-bottom','18px');S.tab='today';render()")
    g.click('[data-act=ki-open]');g.click('[data-ki=ok]');g.wait_for_timeout(300);g.set_input_files('.ki-ov [type=file]','chat.jpg');g.wait_for_timeout(700);g.fill('.ki-ov textarea','Was ist das für ein Gerät?');g.wait_for_timeout(200);g.screenshot(path='ki0.png')
    g.evaluate("setTimeout(()=>document.querySelector('[data-ki=los]').click(),0)");g.wait_for_timeout(350);g.screenshot(path='ki1.png');g.wait_for_timeout(1800);g.screenshot(path='ki2.png')
    g.evaluate("document.querySelector('.ki-log').scrollTop=9999");g.wait_for_timeout(200);g.screenshot(path='ki3.png');print(g.evaluate("[Lic.pro(),document.documentElement.dataset.theme]"));b.close()
