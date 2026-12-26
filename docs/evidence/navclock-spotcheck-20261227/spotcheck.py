import json, threading, http.server, functools, socketserver, os, time
from playwright.sync_api import sync_playwright
NEW="/workspace/work/tools-hub-now-20261227/public"   # dabae0b
OLD="/tmp/tools-hub-tested/public"                    # 4439c16
OUT="/workspace/work/tools-hub/docs/evidence/navclock-spotcheck-20261227"
def serve(root,port):
    h=functools.partial(http.server.SimpleHTTPRequestHandler, directory=root)
    s=socketserver.ThreadingTCPServer(("127.0.0.1",port),h); threading.Thread(target=s.serve_forever,daemon=True).start(); return s
s1=serve(NEW,18741); s2=serve(OLD,18742); time.sleep(0.6)
def routes(pg):
    pg.route("**/api/guestbook*", lambda r,q: r.fulfill(status=200, content_type="application/json", body="[]"))
    pg.route("**/api/materials*", lambda r,q: r.fulfill(status=200, content_type="application/json", body="[]"))
    pg.route("**/api/visit*", lambda r,q: r.fulfill(status=200, content_type="application/json", body="{}"))
MEASURE="""()=>{const d=document.documentElement;const nc=document.querySelector('.nav-clock');
 const cs=nc?getComputedStyle(nc):null;
 return {innerWidth:window.innerWidth, scrollWidth:d.scrollWidth, clientWidth:d.clientWidth,
  overflow:Math.max(0,d.scrollWidth-d.clientWidth),
  navClockDisplay:cs?cs.display:null, navClockVisible:nc?(nc.offsetParent!==null||cs.display!=='none'):null,
  gbEmpty:(document.querySelector('.gb-empty')||{}).textContent||null}}"""
res={"meta":{"new":"dabae0b","old":"4439c16","method":"local static serve + mock /api, independent rerun"},"rows":[]}
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
    def run(base,label,path,w,shot=None,js=True):
        ctx=b.new_context(viewport={"width":w,"height":900}, java_script_enabled=js); pg=ctx.new_page(); routes(pg)
        pg.goto(base+path, wait_until="domcontentloaded"); pg.wait_for_timeout(1400)
        m=pg.evaluate(MEASURE); m.update({"version":label,"path":path,"width":w,"js":js})
        res["rows"].append(m); print(label,path,w,"js" if js else "nojs",m,flush=True)
        if shot: pg.screenshot(path=os.path.join(OUT,shot))
        ctx.close(); return m
    BN="http://127.0.0.1:18741"; BO="http://127.0.0.1:18742"
    # core: home 641/768 new vs old control
    run(BN,"dabae0b","/index.html",641,"home-641-after.png")
    run(BN,"dabae0b","/index.html",768,"home-768-after.png")
    run(BO,"4439c16","/index.html",641,"home-641-before.png")
    run(BO,"4439c16","/index.html",768,"home-768-before.png")
    # boundary: 900 hidden / 901 visible (desktop unchanged)
    run(BN,"dabae0b","/index.html",900)
    run(BN,"dabae0b","/index.html",901,"home-901-clock-visible.png")
    run(BN,"dabae0b","/index.html",1100)
    # now page spot (unchanged page, confirm still 0)
    run(BN,"dabae0b","/now.html",641,"now-641-after.png")
    run(BN,"dabae0b","/now.html",768,"now-768-after.png")
    # no-JS static gb-empty text (residue check runtime)
    run(BN,"dabae0b","/index.html",390,js=False)
    run(BO,"4439c16","/index.html",390,js=False)
    b.close()
s1.shutdown(); s2.shutdown()
json.dump(res, open(os.path.join(OUT,"results.json"),"w"), ensure_ascii=False, indent=1)
print("DONE")
