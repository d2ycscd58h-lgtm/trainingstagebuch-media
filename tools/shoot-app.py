import sys, json, time
from playwright.sync_api import sync_playwright
APP = "file:///home/claude/d2ycscd58h-lgtm/training-pro/app.html"
OUT = "/home/claude/work/shots/"
now = int(time.time()*1000)
init = f"""
localStorage.setItem('tt_lic', JSON.stringify({{trialStart:{now}, key:'demo', inst:'x', ok:true, checked:{now}}}));
localStorage.setItem('tt_prefs', JSON.stringify({{name:'Alex', accent:'#3987e5', theme:'dark', lang:'de', body:'m', goal:'hyp', mmDays:7}}));
localStorage.setItem('tt_hints', JSON.stringify({{move:{now}, os:'ios', inst:{now}, a2hs:{now}, bak:{now}}}));
localStorage.setItem('tt_lastBackup', JSON.stringify({now}));
localStorage.setItem('tt_badges', JSON.stringify({{}}));
"""
seed = """
(() => {
 const plan = [
  [-6, [['benchbb',[[80,8],[80,8],[82.5,7],[82.5,6]]],['inclinedb',[[30,10],[30,9],[30,8]]],['ropepush',[[25,12],[25,12],[27.5,10]]],['lateral',[[12,14],[12,12],[12,12]]]]],
  [-4, [['latpull',[[65,10],[70,9],[70,8],[70,8]]],['cablerow',[[60,10],[60,10],[65,8]]],['frontpull',[[55,10],[55,10],[55,9]]],['ezcurl',[[30,10],[30,9],[30,8]]],['facepull',[[20,15],[20,15]]]]],
  [-2, [['squat',[[100,8],[100,8],[105,6],[105,6]]],['legpress',[[180,12],[190,10],[190,10]]],['legcurl',[[45,12],[45,12],[50,10]]],['calf',[[80,15],[80,15],[80,14]]]]],
  [-1, [['benchbb',[[82.5,8],[82.5,7],[85,6]]],['ohpdb',[[24,10],[24,9],[24,8]]],['triceps',[[30,12],[30,12],[32.5,10]]]]],
 ];
 plan.forEach(([off, ex]) => { const k = shiftKey(todayKey(), off);
   S.days[k] = {date:k, entries: ex.map(([id, sets]) => { const x = exById(id); return {exId:id, name:x.name, icon:x.icon, sets: sets.map(([w,r]) => ({w, r}))}; }), start: new Date(k+'T18:05').getTime(), end: new Date(k+'T19:10').getTime(), finished: new Date(k+'T19:10').getTime()};
 });
 Store.saveCache && Store.saveCache(); const s={}; computeBadges().filter(b=>b.at).forEach(b=>s[b.id]=1); lsSet('tt_badges',s);
})();
"""
def page_ctx(p):
    b = p.chromium.launch()
    c = b.new_context(viewport={'width':390,'height':693}, device_scale_factor=2.77, locale='de-DE', color_scheme='dark')
    c.add_init_script(init)
    c.route('http*://**', lambda r: r.abort())
    pg = c.new_page()
    pg.goto(APP); pg.wait_for_timeout(1500)
    pg.evaluate(seed)
    pg.evaluate("document.querySelectorAll('#splash,.lic-ov,.modal-bg').forEach(e=>e.remove())")
    return b, pg
if __name__ == '__main__':
    with sync_playwright() as p:
        b, pg = page_ctx(p)
        a=sys.argv[1]
        for name, js in json.loads(open(a[1:]).read() if a.startswith("@") else a):
            pg.evaluate(js); pg.wait_for_timeout(900)
            pg.screenshot(path=OUT+name+'.png')
        b.close()
