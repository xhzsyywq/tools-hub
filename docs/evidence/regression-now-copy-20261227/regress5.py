import json, threading, http.server, functools, socketserver, os, time
from playwright.sync_api import sync_playwright
ROOT="/tmp/tools-hub-tested/public"; OUT="/workspace/work/tools-hub/docs/evidence/regression-now-copy-20261227"
results={}
handler=functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
httpd=socketserver.ThreadingTCPServer(("127.0.0.1",18732), handler); threading.Thread(target=httpd.serve_forever,daemon=True).start(); time.sleep(0.5)
BASE="http://127.0.0.1:18732"
ROWS=json.dumps([{"id":1,"title":"片段阅读练习","category":"语文","tags":"片段阅读,花生","size":1024,"created_at":"2026-12-27"},{"id":2,"title":"图形推理题","category":"行测","tags":"图形","size":2048,"created_at":"2026-12-27"}],ensure_ascii=False)
def h_materials(route,request): route.fulfill(status=200, content_type="application/json", body=ROWS)
def h_gb_empty(route,request): route.fulfill(status=200, content_type="application/json", body="[]")
def h_visit(route,request): route.fulfill(status=200, content_type="application/json", body="{}")
def h_gb_post(route,request):
    route.fulfill(status=200, content_type="application/json", body=json.dumps({"ok":True}))
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
    ctx=b.new_context(viewport={"width":390,"height":844}); pg=ctx.new_page()
    pg.route("**/api/materials*", h_materials); pg.route("**/api/guestbook*", h_gb_empty); pg.route("**/api/visit*", h_visit)
    pg.goto(BASE+"/index.html", wait_until="domcontentloaded"); pg.wait_for_timeout(1500)
    home=pg.evaluate("""()=>({titles:[...document.querySelectorAll('.type-name')].map(e=>e.textContent.trim()), status:document.querySelector('.status-line .mono')?.textContent, toggles:[...document.querySelectorAll('.collapse-toggle')].map(b=>({id:b.id,exp:b.getAttribute('aria-expanded'),hidden:b.hidden,rect:(()=>{const r=b.getBoundingClientRect();return [Math.round(r.width),Math.round(r.height)]})()}))})""")
    results["home_rows"]=home; print("home_rows",home,flush=True)
    # search filter
    try:
        inp=pg.query_selector("#matSearch") or pg.query_selector("input[type=search]")
        results["search_selector"]= inp.evaluate("e=>e.id||e.outerHTML.slice(0,80)") if inp else None
        if inp:
            inp.fill("图形"); pg.wait_for_timeout(600)
            results["after_search"]=pg.evaluate("()=>({titles:[...document.querySelectorAll('.type-name')].map(e=>e.textContent.trim())})")
            print("after_search",results["after_search"],flush=True)
            inp.fill("不存在的词xyz"); pg.wait_for_timeout(600)
            results["search_nomatch"]=pg.evaluate("()=>({text:document.querySelector('#materialsList')?.textContent?.slice(0,160), clearBtn:!!document.querySelector('.mat-clear')})")
            print("nomatch",results["search_nomatch"],flush=True)
            cb=pg.query_selector(".mat-clear")
            if cb: cb.click(); pg.wait_for_timeout(600); results["after_clear"]=pg.evaluate("()=>({titles:[...document.querySelectorAll('.type-name')].map(e=>e.textContent.trim())})"); print("after_clear",results["after_clear"],flush=True)
    except Exception as e: results["search_err"]=str(e)[:300]
    # fold toggle click if visible
    try:
        pg.evaluate("document.getElementById('btn-mat-toggle-home')?.scrollIntoView()"); pg.wait_for_timeout(300)
        before=pg.evaluate("()=>{const b=document.getElementById('btn-mat-toggle-home');return {exp:b.getAttribute('aria-expanded'),hidden:b.hidden}}")
        if not before["hidden"]:
            pg.click("#btn-mat-toggle-home"); pg.wait_for_timeout(700)
            after=pg.evaluate("()=>{const b=document.getElementById('btn-mat-toggle-home');return {exp:b.getAttribute('aria-expanded'),label:b.getAttribute('aria-label')}}")
            results["fold"]={"before":before,"after":after}; print("fold",results["fold"],flush=True)
            pg.click("#btn-mat-toggle-home"); pg.wait_for_timeout(500)
            results["fold"]["after2"]=pg.evaluate("()=>{const b=document.getElementById('btn-mat-toggle-home');return {exp:b.getAttribute('aria-expanded')}}")
    except Exception as e: results["fold_err"]=str(e)[:300]
    pg.screenshot(path=os.path.join(OUT,"C6-home-rows-390.png"))
    ctx.close()
    # tools button heights
    ctx=b.new_context(viewport={"width":390,"height":844}); pg=ctx.new_page()
    pg.goto(BASE+"/tools.html", wait_until="domcontentloaded"); pg.wait_for_timeout(500)
    results["tools_btns"]=pg.evaluate("()=>[...document.querySelectorAll('button')].map(b=>{const r=b.getBoundingClientRect();return {id:b.id,t:b.textContent.trim(),h:Math.round(r.height),w:Math.round(r.width)}})")
    print("tools_btns",results["tools_btns"],flush=True); ctx.close()
    # guestbook submit mock (intercept POST, no real write)
    ctx=b.new_context(viewport={"width":390,"height":844}); pg=ctx.new_page()
    pg.route("**/api/guestbook", h_gb_post)  # POST submit (exact, registered after GET? order: last wins for matching)
    pg.route("**/api/materials*", h_materials); pg.route("**/api/visit*", h_visit)
    # GET guestbook list handler: re-register specific GET via route with predicate not available; use fetch mock instead: intercept all guestbook and branch by method
    def gb_all(route,request):
        if request.method=="POST": route.fulfill(status=200, content_type="application/json", body=json.dumps({"ok":True}))
        else: route.fulfill(status=200, content_type="application/json", body="[]")
    pg.route("**/api/guestbook*", gb_all)
    pg.goto(BASE+"/index.html", wait_until="domcontentloaded"); pg.wait_for_timeout(1200)
    try:
        pg.fill("#gbName","测试访客"); pg.fill("#gbMsg","你好，这是本地模拟留言")
        pg.wait_for_timeout(200)
        cnt=pg.evaluate("()=>document.getElementById('gbCount')?.textContent")
        pg.click("#gbSubmit"); pg.wait_for_timeout(900)
        results["gb_submit"]={"count_before":cnt,"status":pg.evaluate("()=>document.getElementById('gbStatus')?.textContent")}
        print("gb_submit",results["gb_submit"],flush=True)
    except Exception as e: results["gb_err"]=str(e)[:400]
    ctx.close(); b.close()
httpd.shutdown(); json.dump(results, open(os.path.join(OUT,"raw-results5.json"),"w"), ensure_ascii=False, indent=1); print("DONE5")
