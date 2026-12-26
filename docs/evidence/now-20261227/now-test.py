import json, threading, http.server, functools, time
from playwright.sync_api import sync_playwright

PORT=18741
handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory="/workspace/work/tools-hub-now-20261227/public")
srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), handler)
t = threading.Thread(target=srv.serve_forever, daemon=True); t.start()
time.sleep(0.5)
base=f"http://127.0.0.1:{PORT}"
results={}
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
    for name,w,h in [("375",375,844),("390",390,844),("desktop",1100,900)]:
        pg=b.new_page(viewport={"width":w,"height":h})
        pg.goto(base+"/now.html", wait_until="networkidle")
        pg.wait_for_timeout(400)
        m=pg.evaluate("""()=>{
          const de=document.documentElement;
          const links=[...document.querySelectorAll('.nav-links a')].map(a=>({t:a.textContent.trim(),h:a.getAttribute('href'),w:Math.round(a.getBoundingClientRect().width),hh:Math.round(a.getBoundingClientRect().height)}));
          const items=[...document.querySelectorAll('.now-list li')].map(li=>li.textContent.trim());
          return {sw:de.scrollWidth,cw:de.clientWidth,overflow:de.scrollWidth-de.clientWidth,
            title:document.title, h1:document.querySelector('h1')?.textContent,
            updated:document.getElementById('nowUpdated')?.textContent,
            dt:document.getElementById('nowUpdated')?.getAttribute('datetime'),
            sections:[...document.querySelectorAll('.now-section h2 span')].map(s=>s.textContent.trim()),
            items, links, footer:document.getElementById('nowFooter')?.textContent,
            scripts:document.querySelectorAll('script').length,
            ext:[...document.querySelectorAll('link[href^="http"],script[src^="http"]')].length};
        }""")
        pg.screenshot(path=f"/workspace/work/tools-hub-now-20261227/docs/evidence/now-20261227/now-{name}.png", full_page=True)
        results[name]=m
        pg.close()
    # home nav + sitemap reachability
    pg=b.new_page(viewport={"width":390,"height":844})
    pg.goto(base+"/", wait_until="networkidle"); pg.wait_for_timeout(300)
    results["home_nav"]=pg.evaluate("""()=>[...document.querySelectorAll('.nav-links a')].map(a=>a.textContent.trim()+'->'+a.getAttribute('href'))""")
    pg.screenshot(path="/workspace/work/tools-hub-now-20261227/docs/evidence/now-20261227/home-nav-390.png")
    pg.close()
    # XSS probe: serve poisoned JSON via route
    pg=b.new_page(viewport={"width":390,"height":844})
    poison={"updated":"2026-12-27","footer":"由 Mousa 维护","sections":[{"id":"doing","title":"<script>alert(1)</script>","items":["<img src=x onerror=alert(1)>","正常一句"],"note":"<b>x</b>"}]}
    pg.route("**/data/now.json", lambda r: r.fulfill(status=200, content_type="application/json", body=json.dumps(poison, ensure_ascii=False)))
    pg.on("dialog", lambda d: d.dismiss())
    pg.goto(base+"/now.html", wait_until="networkidle"); pg.wait_for_timeout(500)
    results["xss"]=pg.evaluate("""()=>({scripts:document.querySelectorAll('script').length, imgs:document.querySelectorAll('img').length, b:document.querySelectorAll('b').length, texts:[...document.querySelectorAll('.now-list li')].map(li=>li.textContent), h2:document.querySelector('.now-section h2 span')?.textContent})""")
    pg.screenshot(path="/workspace/work/tools-hub-now-20261227/docs/evidence/now-20261227/now-xss-390.png", full_page=True)
    pg.close()
    # JS-off fallback
    ctx=b.new_context(java_script_enabled=False)
    pg=ctx.new_page(); pg.goto(base+"/now.html"); pg.wait_for_timeout(300)
    results["nojs"]=pg.evaluate("""()=>({items:[...document.querySelectorAll('.now-list li')].map(li=>li.textContent.trim()), sw:document.documentElement.scrollWidth, cw:document.documentElement.clientWidth})""")
    pg.close(); ctx.close()
    # reduced motion + keyboard
    pg=b.new_page(viewport={"width":390,"height":844}, reduced_motion="reduce")
    pg.goto(base+"/now.html", wait_until="networkidle"); pg.wait_for_timeout(300)
    results["reduced"]=pg.evaluate("""()=>{const cs=getComputedStyle(document.documentElement); return {behavior:cs.scrollBehavior}}""")
    pg.keyboard.press("Tab"); pg.wait_for_timeout(150)
    results["focus"]=pg.evaluate("""()=>({tag:document.activeElement?.tagName, txt:(document.activeElement?.textContent||'').trim().slice(0,20), outline:getComputedStyle(document.activeElement).outlineStyle})""")
    pg.close()
    b.close()
srv.shutdown()
print(json.dumps(results, ensure_ascii=False, indent=1))
open("/workspace/work/tools-hub-now-20261227/docs/evidence/now-20261227/results.json","w",encoding="utf-8").write(json.dumps(results,ensure_ascii=False,indent=1))
