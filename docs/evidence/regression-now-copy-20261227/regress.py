import json, threading, http.server, functools, socketserver, os, sys, time
from playwright.sync_api import sync_playwright

ROOT="/tmp/tools-hub-tested/public"
OUT="/workspace/work/tools-hub/docs/evidence/regression-now-copy-20261227"
os.makedirs(OUT, exist_ok=True)
results={"meta":{},"items":[],"bugs":[],"shots":[]}
def shot(page,name):
    p=os.path.join(OUT,name); page.screenshot(path=p, full_page=False); results["shots"].append(name); return name
def overflow(page):
    return page.evaluate("()=>({sw:document.documentElement.scrollWidth,cw:document.documentElement.clientWidth,bodySw:document.body?document.body.scrollWidth:0})")
def item(id_,verdict,actual,evidence="",note=""):
    results["items"].append({"id":id_,"verdict":verdict,"actual":actual,"evidence":evidence,"note":note})

# start static server on 18727 serving tested public; route intercept in browser for variants
handler=functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
httpd=socketserver.ThreadingTCPServer(("127.0.0.1",18727), handler)
threading.Thread(target=httpd.serve_forever,daemon=True).start()
time.sleep(0.5)
BASE="http://127.0.0.1:18727"

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
    # ---- NOW normal three viewports ----
    for label,w,h in [("375",375,844),("390",390,844),("desktop",1100,900)]:
        ctx=browser.new_context(viewport={"width":w,"height":h})
        pg=ctx.new_page()
        reqs=[]; ext=[]
        pg.on("request", lambda r: (reqs.append(r.url), ext.append(r.url) if (r.url.startswith("http") and "127.0.0.1" not in r.url) else None))
        pg.goto(BASE+"/now.html", wait_until="networkidle")
        pg.wait_for_timeout(600)
        ov=overflow(pg)
        data=pg.evaluate("""()=>({
          title:document.title, h1:document.querySelector('h1')?.textContent,
          updated:document.getElementById('nowUpdated')?.textContent,
          dt:document.getElementById('nowUpdated')?.getAttribute('datetime'),
          sections:[...document.querySelectorAll('[data-now-section]')].map(s=>s.querySelector('[data-now-title]')?.textContent||s.querySelector('h2')?.textContent),
          items:[...document.querySelectorAll('.now-list li')].map(li=>li.textContent),
          footer:document.getElementById('nowFooter')?.textContent,
          scripts:document.querySelectorAll('script').length,
          links:[...document.querySelectorAll('.nav-links a')].map(a=>{const r=a.getBoundingClientRect();return {t:a.textContent.trim(),h:a.getAttribute('href'),w:Math.round(r.width),hh:Math.round(r.height)}}),
          retryH:(()=>{const b=document.querySelector('.now-retry');return b?Math.round(b.getBoundingClientRect().height):null})(),
          meta:document.querySelector('.page-meta')?.textContent
        })""")
        sname=f"N1.11-now-{label}.png"; shot(pg,sname)
        results.setdefault("now_viewports",{})[label]={"overflow":ov,"data":data,"requests":reqs,"external":ext,"shot":sname}
        print(label, ov, data["sections"], len(data["items"]), "ext=",ext)
        ctx.close()
    # N1.2 date missing variant: intercept now.json with empty updated
    ctx=browser.new_context(viewport={"width":390,"height":844}); pg=ctx.new_page()
    def handler_date(route):
        body=json.dumps({"updated":"","sections":[{"id":"doing","title":"正在做的事","items":["只有一句"]}],"footer":"由 Mousa 维护"})
        route.fulfill(status=200, content_type="application/json", body=body)
    pg.route("**/data/now.json", handler_date)
    pg.goto(BASE+"/now.html", wait_until="networkidle"); pg.wait_for_timeout(400)
    dmiss=pg.evaluate("()=>({updated:document.getElementById('nowUpdated')?.textContent,dt:document.getElementById('nowUpdated')?.getAttribute('datetime'),items:[...document.querySelectorAll('.now-list li')].map(e=>e.textContent)})")
    results["date_missing"]=dmiss; print("date_missing",dmiss); ctx.close()
    # N1.8 XSS six samples
    ctx=browser.new_context(viewport={"width":390,"height":844}); pg=ctx.new_page()
    dialogs=[]
    pg.on("dialog", lambda d: (dialogs.append(d.message), d.dismiss()))
    samples=["<script>alert(1)</script>","<img src=x onerror=alert(1)>",'"><svg onload=alert(1)>',"javascript:alert(1)","</div><script>alert(2)</script>",'含引号 " 与 & 符号的普通句',"正常一句对照"]
    xss_body=json.dumps({"updated":"2026-12-27","sections":[{"id":"doing","title":"<script>alert(1)</script>","items":samples}],"footer":"由 Mousa 维护"}, ensure_ascii=False)
    pg.route("**/data/now.json", lambda r: r.fulfill(status=200, content_type="application/json", body=xss_body))
    errs=[]; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(BASE+"/now.html", wait_until="networkidle"); pg.wait_for_timeout(500)
    xss=pg.evaluate("""()=>({scripts:document.querySelectorAll('script').length, imgs:document.querySelectorAll('img').length, svgs:[...document.querySelectorAll('svg')].map(s=>s.getAttribute('onload')), h2:document.querySelector('.now-section h2')?.textContent, items:[...document.querySelectorAll('.now-list li')].map(li=>li.textContent), alertNodes:document.querySelectorAll('[onerror],[onload]').length})""")
    results["xss"]={"samples":samples,"dialogs":dialogs,"pageerrors":errs,"dom":xss}
    shot(pg,"N1.8-xss-390.png"); print("xss",xss,"dialogs",dialogs)
    ctx.close()
    # N1.9 robustness variants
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
        pg.route("**/data/now.json", lambda r,bb=b: r.fulfill(status=200, content_type="application/json", body=bb))
        pg.goto(BASE+"/now.html", wait_until="networkidle"); pg.wait_for_timeout(400)
        v=pg.evaluate("""()=>({bodyText:document.getElementById('nowBody')?.textContent?.slice(0,200), sections:[...document.querySelectorAll('[data-now-section]')].length, items:[...document.querySelectorAll('.now-list li')].map(e=>e.textContent), failed:!!document.querySelector('[data-now-fallback]'), empty:document.querySelector('.now-empty')?.textContent||null})""")
        results["robust"][name]=v; print(name,v)
        if name in ("one_section_empty","empty_file"): shot(pg,f"N1.9-{name}-390.png")
        ctx.close()
    # N1.9/Q2 fail + retry: abort first, then restore
    ctx=browser.new_context(viewport={"width":390,"height":844}); pg=ctx.new_page()
    state={"n":0}
    def flaky(route):
        state["n"]+=1
        if state["n"]==1: route.abort()
        else: route.continue_()
    pg.route("**/data/now.json", flaky)
    pg.goto(BASE+"/now.html", wait_until="networkidle"); pg.wait_for_timeout(500)
    failstate=pg.evaluate("()=>({failed:!!document.querySelector('[data-now-fallback]'), items:document.querySelectorAll('.now-list li').length, retry:document.querySelector('.now-retry')?.textContent})")
    shot(pg,"N1.9-fail-390.png")
    pg.click(".now-retry"); pg.wait_for_timeout(800)
    retrystate=pg.evaluate("()=>({failed:!!document.querySelector('[data-now-fallback]'), items:[...document.querySelectorAll('.now-list li')].map(e=>e.textContent)})")
    results["fail_retry"]={"fail":failstate,"after_retry":retrystate}
    print("fail_retry",failstate,retrystate); ctx.close()
    # N1.12 no-JS
    ctx=browser.new_context(viewport={"width":390,"height":844}, java_script_enabled=False); pg=ctx.new_page()
    pg.goto(BASE+"/now.html", wait_until="domcontentloaded"); pg.wait_for_timeout(300)
    nojs=pg.evaluate("()=>({items:[...document.querySelectorAll('.now-list li')].map(e=>e.textContent), updated:document.getElementById('nowUpdated')?.textContent})")
    results["nojs"]=nojs; print("nojs",nojs); ctx.close()
    # N1.12 keyboard + focus + reduced motion
    ctx=browser.new_context(viewport={"width":390,"height":844}, reduced_motion="reduce"); pg=ctx.new_page()
    pg.goto(BASE+"/now.html", wait_until="networkidle"); pg.wait_for_timeout(400)
    # tab through
    focused=[]
    for i in range(8):
        pg.keyboard.press("Tab"); pg.wait_for_timeout(120)
        focused.append(pg.evaluate("()=>{const a=document.activeElement; const s=a?getComputedStyle(a):null; return a?{tag:a.tagName,text:(a.textContent||'').trim().slice(0,20),href:a.getAttribute&&a.getAttribute('href'),outline:s.outlineStyle+'/'+s.outlineWidth}:null}"))
    rm=pg.evaluate("()=>({behavior:getComputedStyle(document.documentElement).scrollBehavior, trans:getComputedStyle(document.querySelector('.nav-links a')).transitionDuration})")
    results["keyboard"]={"focused":focused,"reduced":rm}; print("kb",focused,rm)
    shot(pg,"N1.12-focus-390.png"); ctx.close()
    # HOME + TOOLS + 404 copy checks, mock APIs
    ctx=browser.new_context(viewport={"width":390,"height":844}); pg=ctx.new_page()
    pg.route("**/api/materials*", lambda r: r.fulfill(status=200, content_type="application/json", body="[]"))
    pg.route("**/api/guestbook*", lambda r: r.fulfill(status=200, content_type="application/json", body="[]"))
    pg.route("**/api/visit*", lambda r: r.fulfill(status=200, content_type="application/json", body="{}"))
    pg.goto(BASE+"/index.html", wait_until="networkidle"); pg.wait_for_timeout(800)
    home=pg.evaluate("""()=>({title:document.title, heroMeta:document.querySelector('.hero-meta')?.textContent, heroSub:document.querySelector('.hero-sub')?.textContent, heroDate:document.getElementById('heroDate')?.textContent, nav:[...document.querySelectorAll('.nav-links a')].map(a=>a.textContent.trim()+'->'+a.getAttribute('href')), matStatus:document.getElementById('matStatus')?.textContent, gbEmpty:document.querySelector('.gb-empty')?.textContent, bodyHasTavern:document.body.textContent.includes('酒馆'), overflow:document.documentElement.scrollWidth-document.documentElement.clientWidth})""")
    results["home"]=home; print("home",home); shot(pg,"C11-home-390.png")
    # tools functional
    pg.goto(BASE+"/tools.html", wait_until="networkidle"); pg.wait_for_timeout(400)
    pg.fill("#wcInput","你好 world")
    pg.fill("#codecMode","base64-encode"); pg.fill("#codecInput","中文")
    pg.fill("#jsonInput",'{"a":1}'); pg.click("#jsonFormatBtn"); pg.wait_for_timeout(300)
    tools=pg.evaluate("()=>({wc:document.getElementById('wcChars')?.textContent, codec:document.getElementById('codecOutput')?.value, json:document.getElementById('jsonOutput')?.value, h1:document.querySelector('h1')?.textContent, overflow:document.documentElement.scrollWidth-document.documentElement.clientWidth})")
    results["tools"]=tools; print("tools",tools); shot(pg,"C12-tools-390.png")
    # 404 (static serve returns 404 file? request nonexistent path via 404.html directly)
    pg.goto(BASE+"/404.html", wait_until="networkidle"); pg.wait_for_timeout(300)
    p404=pg.evaluate("()=>({h1:document.querySelector('h1')?.textContent, p:document.querySelector('main p, .wrap p')?.textContent, links:[...document.querySelectorAll('a')].map(a=>{const r=a.getBoundingClientRect();return {t:a.textContent.trim(),h:a.getAttribute('href'),hh:Math.round(r.height)}})})")
    results["p404"]=p404; print("404",p404); shot(pg,"C10-404-390.png")
    ctx.close()
    # desktop home/tools overflow
    for path,label in [("/index.html","home"),("/tools.html","tools"),("/now.html","now")]:
        ctx=browser.new_context(viewport={"width":1100,"height":900}); pg=ctx.new_page()
        pg.route("**/api/*", lambda r: r.fulfill(status=200, content_type="application/json", body="[]" if "materials" in r.request.url or "guestbook" in r.request.url else "{}"))
        pg.goto(BASE+path, wait_until="networkidle"); pg.wait_for_timeout(600)
        ov=overflow(pg); results.setdefault("desktop_overflow",{})[label]=ov; print("desktop",label,ov)
        shot(pg,f"X1-{label}-desktop.png"); ctx.close()
    # 375 home
    ctx=browser.new_context(viewport={"width":375,"height":844}); pg=ctx.new_page()
    pg.route("**/api/*", lambda r: r.fulfill(status=200, content_type="application/json", body="[]"))
    pg.goto(BASE+"/index.html", wait_until="networkidle"); pg.wait_for_timeout(600)
    results["home375_overflow"]=overflow(pg); shot(pg,"X1-home-375.png"); ctx.close()
    browser.close()
httpd.shutdown()
json.dump(results, open(os.path.join(OUT,"raw-results.json"),"w"), ensure_ascii=False, indent=1)
print("DONE shots:", results["shots"])
