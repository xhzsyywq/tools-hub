import json, threading, http.server, functools, socketserver, os, time
from playwright.sync_api import sync_playwright
ROOT="/tmp/tools-hub-tested/public"
OUT="/workspace/work/tools-hub/docs/evidence/regression-now-copy-20261227"
results={"shots":[]}
def shot(page,name):
    p=os.path.join(OUT,name); page.screenshot(path=p, full_page=False); results["shots"].append(name); return name
def overflow(page):
    return page.evaluate("()=>({sw:document.documentElement.scrollWidth,cw:document.documentElement.clientWidth,bodySw:document.body?document.body.scrollWidth:0})")
handler=functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
httpd=socketserver.ThreadingTCPServer(("127.0.0.1",18728), handler)
threading.Thread(target=httpd.serve_forever,daemon=True).start(); time.sleep(0.5)
BASE="http://127.0.0.1:18728"
def fulfill_json(body_str, status=200):
    def h(route, request):
        route.fulfill(status=status, content_type="application/json", body=body_str)
    return h
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
    variants={
      "missing_fields": {"updated":"2026-12-27"},
      "empty_sections": {"updated":"2026-12-27","sections":[],"footer":"由 Mousa 维护"},
      "bad_items": {"updated":"2026-12-27","sections":[{"id":"doing","title":"正在做的事","items":[123,None,{"a":1},"","只有这句是真的"]}],"footer":"由 Mousa 维护"},
      "empty_file": "",
      "all_empty_items": {"updated":"2026-12-27","sections":[{"id":"doing","title":"正在做的事","items":[]},{"id":"reading","title":"在读的书","items":[""]}],"footer":"由 Mousa 维护"},
      "one_section_empty": {"updated":"2026-12-27","sections":[{"id":"doing","title":"正在做的事","items":["有内容的一句"]},{"id":"reading","title":"在读的书","items":[]},{"id":"watching","title":"最近的关注","items":["另一句"]}],"footer":"由 Mousa 维护"},
    }
    results["robust"]={}
    for name,body in variants.items():
        ctx=browser.new_context(viewport={"width":390,"height":844}); pg=ctx.new_page()
        b = body if isinstance(body,str) else json.dumps(body, ensure_ascii=False)
        pg.route("**/data/now.json", fulfill_json(b))
        pg.goto(BASE+"/now.html", wait_until="domcontentloaded"); pg.wait_for_timeout(600)
        v=pg.evaluate("""()=>({bodyText:document.getElementById('nowBody')?.textContent?.slice(0,200), sections:[...document.querySelectorAll('[data-now-section]')].length, items:[...document.querySelectorAll('.now-list li')].map(e=>e.textContent), failed:!!document.querySelector('[data-now-fallback]'), empty:document.querySelector('.now-empty')?.textContent||null})""")
        results["robust"][name]=v; print(name,v, flush=True)
        if name in ("one_section_empty","empty_file"): shot(pg,f"N1.9-{name}-390.png")
        ctx.close()
    # fail + retry
    ctx=browser.new_context(viewport={"width":390,"height":844}); pg=ctx.new_page()
    state={"n":0}
    def flaky(route, request):
        state["n"]+=1
        if state["n"]==1: route.abort()
        else: route.continue_()
    pg.route("**/data/now.json", flaky)
    pg.goto(BASE+"/now.html", wait_until="domcontentloaded"); pg.wait_for_timeout(700)
    failstate=pg.evaluate("()=>({failed:!!document.querySelector('[data-now-fallback]'), items:document.querySelectorAll('.now-list li').length, retry:document.querySelector('.now-retry')?.textContent, retryH:(()=>{const b=document.querySelector('.now-retry');return b?Math.round(b.getBoundingClientRect().height):null})()})")
    shot(pg,"N1.9-fail-390.png")
    pg.click(".now-retry"); pg.wait_for_timeout(900)
    retrystate=pg.evaluate("()=>({failed:!!document.querySelector('[data-now-fallback]'), items:[...document.querySelectorAll('.now-list li')].map(e=>e.textContent)})")
    results["fail_retry"]={"fail":failstate,"after_retry":retrystate,"requests":state["n"]}
    print("fail_retry",failstate,retrystate, flush=True); ctx.close()
    # no-JS
    ctx=browser.new_context(viewport={"width":390,"height":844}, java_script_enabled=False); pg=ctx.new_page()
    pg.goto(BASE+"/now.html", wait_until="domcontentloaded"); pg.wait_for_timeout(300)
    nojs=pg.evaluate("()=>({items:[...document.querySelectorAll('.now-list li')].map(e=>e.textContent), updated:document.getElementById('nowUpdated')?.textContent})")
    results["nojs"]=nojs; print("nojs",nojs, flush=True); ctx.close()
    # keyboard + reduced
    ctx=browser.new_context(viewport={"width":390,"height":844}, reduced_motion="reduce"); pg=ctx.new_page()
    pg.goto(BASE+"/now.html", wait_until="domcontentloaded"); pg.wait_for_timeout(700)
    focused=[]
    for i in range(8):
        pg.keyboard.press("Tab"); pg.wait_for_timeout(150)
        focused.append(pg.evaluate("()=>{const a=document.activeElement; const s=a?getComputedStyle(a):null; return a?{tag:a.tagName,text:(a.textContent||'').trim().slice(0,24),href:a.getAttribute&&a.getAttribute('href'),outline:s.outlineStyle+'/'+s.outlineWidth}:null}"))
    rm=pg.evaluate("()=>({behavior:getComputedStyle(document.documentElement).scrollBehavior, trans:getComputedStyle(document.querySelector('.nav-links a')).transitionDuration, items:document.querySelectorAll('.now-list li').length})")
    results["keyboard"]={"focused":focused,"reduced":rm}; print("kb",focused,rm, flush=True)
    shot(pg,"N1.12-focus-390.png"); ctx.close()
    # HOME / TOOLS / 404
    ctx=browser.new_context(viewport={"width":390,"height":844}); pg=ctx.new_page()
    pg.route("**/api/materials*", fulfill_json("[]"))
    pg.route("**/api/guestbook*", fulfill_json("[]"))
    pg.route("**/api/visit*", fulfill_json("{}"))
    pg.goto(BASE+"/index.html", wait_until="domcontentloaded"); pg.wait_for_timeout(1200)
    home=pg.evaluate("""()=>({title:document.title, heroMeta:document.querySelector('.hero-meta')?.textContent, heroSub:document.querySelector('.hero-sub')?.textContent, heroDate:document.getElementById('heroDate')?.textContent, nav:[...document.querySelectorAll('.nav-links a')].map(a=>a.textContent.trim()+'->'+a.getAttribute('href')), matStatus:document.getElementById('matStatus')?.textContent, gbEmpty:document.querySelector('.gb-empty')?.textContent, bodyHasTavern:document.body.textContent.includes('酒馆'), overflow:document.documentElement.scrollWidth-document.documentElement.clientWidth})""")
    results["home"]=home; print("home",home, flush=True); shot(pg,"C11-home-390.png")
    pg.goto(BASE+"/tools.html", wait_until="domcontentloaded"); pg.wait_for_timeout(600)
    pg.fill("#wcInput","你好 world")
    pg.fill("#codecMode","base64-encode"); pg.fill("#codecInput","中文")
    pg.fill("#jsonInput",'{"a":1}'); pg.click("#jsonFormatBtn"); pg.wait_for_timeout(400)
    tools=pg.evaluate("()=>({wc:document.getElementById('wcChars')?.textContent, codec:document.getElementById('codecOutput')?.value, json:document.getElementById('jsonOutput')?.value, h1:document.querySelector('h1')?.textContent, overflow:document.documentElement.scrollWidth-document.documentElement.clientWidth})")
    results["tools"]=tools; print("tools",tools, flush=True); shot(pg,"C12-tools-390.png")
    pg.goto(BASE+"/404.html", wait_until="domcontentloaded"); pg.wait_for_timeout(400)
    p404=pg.evaluate("()=>({h1:document.querySelector('h1')?.textContent, links:[...document.querySelectorAll('a')].map(a=>{const r=a.getBoundingClientRect();return {t:a.textContent.trim(),h:a.getAttribute('href'),hh:Math.round(r.height)}}), ps:[...document.querySelectorAll('p')].map(p=>p.textContent)})")
    results["p404"]=p404; print("404",p404, flush=True); shot(pg,"C10-404-390.png")
    ctx.close()
    for path,label in [("/index.html","home"),("/tools.html","tools"),("/now.html","now")]:
        ctx=browser.new_context(viewport={"width":1100,"height":900}); pg=ctx.new_page()
        pg.route("**/api/*", fulfill_json("{}"))
        pg.goto(BASE+path, wait_until="domcontentloaded"); pg.wait_for_timeout(900)
        ov=overflow(pg); results.setdefault("desktop_overflow",{})[label]=ov; print("desktop",label,ov, flush=True)
        shot(pg,f"X1-{label}-desktop.png"); ctx.close()
    ctx=browser.new_context(viewport={"width":375,"height":844}); pg=ctx.new_page()
    pg.route("**/api/*", fulfill_json("[]"))
    pg.goto(BASE+"/index.html", wait_until="domcontentloaded"); pg.wait_for_timeout(900)
    results["home375_overflow"]=overflow(pg); print("home375",results["home375_overflow"],flush=True); shot(pg,"X1-home-375.png"); ctx.close()
    # fold check on home (materials/guestbook collapse toggles exist)
    ctx=browser.new_context(viewport={"width":390,"height":844}); pg=ctx.new_page()
    pg.route("**/api/*", fulfill_json("[]"))
    pg.goto(BASE+"/index.html", wait_until="domcontentloaded"); pg.wait_for_timeout(900)
    folds=pg.evaluate("""()=>[...document.querySelectorAll('.collapse-toggle')].map(b=>({id:b.id,exp:b.getAttribute('aria-expanded'),controls:b.getAttribute('aria-controls'),hidden:b.hidden,rect:(()=>{const r=b.getBoundingClientRect();return [Math.round(r.width),Math.round(r.height)]})()}))""")
    results["folds_home"]=folds; print("folds",folds,flush=True); ctx.close()
    browser.close()
httpd.shutdown()
json.dump(results, open(os.path.join(OUT,"raw-results2.json"),"w"), ensure_ascii=False, indent=1)
print("DONE2", results["shots"])
