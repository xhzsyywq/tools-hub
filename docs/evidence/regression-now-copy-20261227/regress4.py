import json, threading, http.server, functools, socketserver, os, time
from playwright.sync_api import sync_playwright
OUT="/workspace/work/tools-hub/docs/evidence/regression-now-copy-20261227"
results={"shots":[]}
def shot(pg,name): pg.screenshot(path=os.path.join(OUT,name)); results["shots"].append(name)
def serve(root,port):
    handler=functools.partial(http.server.SimpleHTTPRequestHandler, directory=root)
    httpd=socketserver.ThreadingTCPServer(("127.0.0.1",port), handler); threading.Thread(target=httpd.serve_forever,daemon=True).start(); time.sleep(0.4); return httpd
def fj(body):
    def h(route, request): route.fulfill(status=200, content_type="application/json", body=body)
    return h
def overflow_detail(pg):
    return pg.evaluate("""()=>{const cw=document.documentElement.clientWidth; const els=[...document.querySelectorAll('body *')].map(e=>{const r=e.getBoundingClientRect();return {tag:e.tagName,id:e.id||'',cls:(e.className&&e.className.baseVal!==undefined?'svg':String(e.className||'')).slice(0,60),right:Math.round(r.right),left:Math.round(r.left),w:Math.round(r.width),txt:(e.textContent||'').trim().slice(0,30)}}).filter(x=>x.right>cw+1).sort((a,b)=>b.right-a.right).slice(0,12); return {sw:document.documentElement.scrollWidth,cw:cw,overflow:document.documentElement.scrollWidth-cw,bodySw:document.body.scrollWidth,top:els}}""")
# tested on 18730, baseline on 18731
h1=serve("/tmp/tools-hub-tested/public",18730); h2=serve("/tmp/tools-hub-base/public",18731); time.sleep(0.5)
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
    # tools functional correct IDs
    ctx=b.new_context(viewport={"width":390,"height":844}); pg=ctx.new_page(); pg.route("**/api/*", fj("[]"))
    pg.goto("http://127.0.0.1:18730/tools.html", wait_until="domcontentloaded"); pg.wait_for_timeout(600)
    pg.fill("#wcInput","你好 world")
    pg.select_option("#codecMode","base64-encode"); pg.fill("#codecInput","中文"); pg.click("#codecRun"); pg.wait_for_timeout(200)
    pg.fill("#jsonInput",'{"a":1}'); pg.click("#jsonFormat"); pg.wait_for_timeout(300)
    fmt=pg.evaluate("()=>document.getElementById('jsonOutput')?.value")
    pg.fill("#jsonInput",'{bad'); pg.click("#jsonFormat"); pg.wait_for_timeout(300)
    err1=pg.evaluate("()=>document.getElementById('jsonError')?.textContent")
    pg.click("#jsonClear"); pg.wait_for_timeout(200)
    cleared=pg.evaluate("()=>({inp:document.getElementById('jsonInput')?.value,out:document.getElementById('jsonOutput')?.value,err:document.getElementById('jsonError')?.textContent})")
    pg.fill("#jsonInput",'{"a":1}'); pg.click("#jsonMinify"); pg.wait_for_timeout(200)
    mini=pg.evaluate("()=>document.getElementById('jsonOutput')?.value")
    tools=pg.evaluate("()=>({wcTotal:document.getElementById('wcTotal')?.textContent,wcBytes:document.getElementById('wcBytes')?.textContent,codec:document.getElementById('codecOutput')?.value,h1:document.querySelector('h1')?.textContent,overflow:document.documentElement.scrollWidth-document.documentElement.clientWidth})")
    results["tools"]={**tools,"json_fmt":fmt,"json_error":err1,"after_clear":cleared,"json_minify":mini}; print("tools",results["tools"],flush=True); shot(pg,"C12-tools-390.png")
    pg.goto("http://127.0.0.1:18730/404.html", wait_until="domcontentloaded"); pg.wait_for_timeout(400)
    results["p404"]=pg.evaluate("()=>({h1:document.querySelector('h1')?.textContent,links:[...document.querySelectorAll('a')].map(a=>{const r=a.getBoundingClientRect();return {t:a.textContent.trim(),h:a.getAttribute('href'),hh:Math.round(r.height)}}),ps:[...document.querySelectorAll('p')].map(p=>p.textContent)})")
    print("404",results["p404"],flush=True); shot(pg,"C10-404-390.png"); ctx.close()
    # supplementary 641/768 tested vs baseline, home + now
    results["supp"]={}
    for ver,base in [("tested","http://127.0.0.1:18730"),("baseline","http://127.0.0.1:18731")]:
        for w in (641,768):
            for path,label in [("/index.html","home"),("/now.html","now")]:
                if ver=="baseline" and label=="now": continue
                ctx=b.new_context(viewport={"width":w,"height":900}); pg=ctx.new_page(); pg.route("**/api/*", fj("[]"))
                pg.goto(base+path, wait_until="domcontentloaded"); pg.wait_for_timeout(1000)
                d=overflow_detail(pg); results["supp"][f"{ver}-{label}-{w}"]=d
                print(ver,label,w,d,flush=True)
                shot(pg,f"X1supp-{ver}-{label}-{w}.png"); ctx.close()
    # also original 3 viewports home/tools desktop + 375 home + folds (tested)
    for path,label in [("/index.html","home"),("/tools.html","tools")]:
        ctx=b.new_context(viewport={"width":1100,"height":900}); pg=ctx.new_page(); pg.route("**/api/*", fj("[]"))
        pg.goto("http://127.0.0.1:18730"+path, wait_until="domcontentloaded"); pg.wait_for_timeout(900)
        results.setdefault("desktop_overflow",{})[label]=overflow_detail(pg); print("desktop",label,results["desktop_overflow"][label]["overflow"],flush=True); shot(pg,f"X1-{label}-desktop.png"); ctx.close()
    ctx=b.new_context(viewport={"width":375,"height":844}); pg=ctx.new_page(); pg.route("**/api/*", fj("[]"))
    pg.goto("http://127.0.0.1:18730/index.html", wait_until="domcontentloaded"); pg.wait_for_timeout(900)
    results["home375"]=overflow_detail(pg); print("home375",results["home375"],flush=True); shot(pg,"X1-home-375.png")
    results["folds_home"]=pg.evaluate("""()=>[...document.querySelectorAll('.collapse-toggle')].map(b=>({id:b.id,exp:b.getAttribute('aria-expanded'),controls:b.getAttribute('aria-controls'),hidden:b.hidden,rect:(()=>{const r=b.getBoundingClientRect();return [Math.round(r.width),Math.round(r.height)]})()}))""")
    print("folds",results["folds_home"],flush=True)
    # try expand/collapse click on materials toggle (may be hidden when collapsed logic)
    try:
        vis=pg.evaluate("()=>{const b=document.getElementById('btn-mat-toggle-home');return b?{hidden:b.hidden,rect:(()=>{const r=b.getBoundingClientRect();return [r.width,r.height]})()}:null}")
        results["mat_toggle_vis"]=vis
        if vis and not vis["hidden"]:
            pg.click("#btn-mat-toggle-home"); pg.wait_for_timeout(600)
            results["fold_after"]=pg.evaluate("()=>{const b=document.getElementById('btn-mat-toggle-home');return {exp:b.getAttribute('aria-expanded'),label:b.getAttribute('aria-label')}}")
            print("fold_after",results["fold_after"],flush=True)
    except Exception as e: results["fold_after"]="err "+str(e)[:300]
    ctx.close()
    b.close()
h1.shutdown(); h2.shutdown()
json.dump(results, open(os.path.join(OUT,"raw-results4.json"),"w"), ensure_ascii=False, indent=1); print("DONE4",results["shots"])
