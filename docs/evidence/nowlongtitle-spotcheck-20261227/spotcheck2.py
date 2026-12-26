import json, threading, http.server, functools, socketserver, os, time
from playwright.sync_api import sync_playwright
NEW="/workspace/work/tools-hub-now-20261227/public"   # 8f94cfa
OLD="/tmp/tools-hub-tested/public"                    # 4439c16 (pre-fix control)
OUT="/workspace/work/tools-hub/docs/evidence/nowlongtitle-spotcheck-20261227"
def serve(root,port):
    h=functools.partial(http.server.SimpleHTTPRequestHandler, directory=root)
    s=socketserver.ThreadingTCPServer(("127.0.0.1",port),h); threading.Thread(target=s.serve_forever,daemon=True).start(); return s
s1=serve(NEW,18751); s2=serve(OLD,18752); time.sleep(0.6)
TOXIC=("Supercalifragilisticexpialidocious"*8)  # one long unbreakable word as section title
def now_json(title):
    return json.dumps({"updated":"2026-12-27","sections":[
      {"id":"doing","title":title,"items":["正在推进手头的小事。"]},
      {"id":"reading","title":"在读","items":["读一本慢慢读的书。"]},
      {"id":"watching","title":"在看","items":["看一部放了很久的片子。"]}]}, ensure_ascii=False)
def routes(pg, nowbody=None):
    pg.route("**/api/guestbook*", lambda r,q: r.fulfill(status=200, content_type="application/json", body="[]"))
    pg.route("**/api/materials*", lambda r,q: r.fulfill(status=200, content_type="application/json", body="[]"))
    pg.route("**/api/visit*", lambda r,q: r.fulfill(status=200, content_type="application/json", body="{}"))
    if nowbody is not None:
        pg.route("**/data/now.json*", lambda r,q: r.fulfill(status=200, content_type="application/json", body=nowbody))
MEAS="""()=>{const d=document.documentElement;const h2=document.querySelector('.now-section h2');
 const sp=h2?h2.querySelector('span'):null; const cs=sp?getComputedStyle(sp):null;
 return {innerWidth:window.innerWidth, scrollWidth:d.scrollWidth, clientWidth:d.clientWidth,
  overflow:Math.max(0,d.scrollWidth-d.clientWidth),
  spanMinWidth:cs?cs.minWidth:null, spanOverflowWrap:cs?cs.overflowWrap:null,
  spanRect:sp?{w:Math.round(sp.getBoundingClientRect().width),right:Math.round(sp.getBoundingClientRect().right)}:null,
  h2Text:h2?h2.textContent.trim().slice(0,60):null}}"""
res={"meta":{"new":"8f94cfa","old":"4439c16","toxic_title_len":len(TOXIC),"method":"local static serve + mock /api + route-injected now.json, independent rerun"},"rows":[]}
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
    def run_now(base,label,w,toxic,shot=None):
        ctx=b.new_context(viewport={"width":w,"height":900}); pg=ctx.new_page()
        routes(pg, now_json(TOXIC if toxic else "正在做的事"))
        pg.goto(base+"/now.html", wait_until="domcontentloaded"); pg.wait_for_timeout(1400)
        m=pg.evaluate(MEAS); m.update({"version":label,"path":"/now.html","width":w,"toxic":toxic})
        res["rows"].append(m); print(label,"now",w,"toxic" if toxic else "normal",m,flush=True)
        if shot: pg.screenshot(path=os.path.join(OUT,shot))
        ctx.close()
    BN="http://127.0.0.1:18751"; BO="http://127.0.0.1:18752"
    for w in (390,375,1100):
        run_now(BN,"8f94cfa",w,True, f"now-toxic-{w}-after.png" if w==390 else None)
    run_now(BO,"4439c16",390,True,"now-toxic-390-before.png")
    for w in (390,1100):
        run_now(BN,"8f94cfa",w,False, f"now-normal-{w}-after.png" if w==390 else None)
    # guestbook wording: static lede + submit success status (mock 200)
    for base,label in ((BN,"8f94cfa"),(BO,"4439c16")):
        ctx=b.new_context(viewport={"width":390,"height":900}); pg=ctx.new_page()
        pg.route("**/api/materials*", lambda r,q: r.fulfill(status=200, content_type="application/json", body="[]"))
        pg.route("**/api/visit*", lambda r,q: r.fulfill(status=200, content_type="application/json", body="{}"))
        def gb(route,request):
            if request.method=="POST": route.fulfill(status=200, content_type="application/json", body='{"ok":true}')
            else: route.fulfill(status=200, content_type="application/json", body="[]")
        pg.route("**/api/guestbook*", gb)
        pg.goto(base+"/index.html", wait_until="domcontentloaded"); pg.wait_for_timeout(1200)
        lede=pg.evaluate("()=>document.querySelector('.gb-form')?.closest('section')?.querySelector('.section-lede')?.textContent || [...document.querySelectorAll('.section-lede')].map(e=>e.textContent).join('|')")
        pg.fill("#guestbookNickname","测试访客"); pg.fill("#guestbookContent","你好，这是本地模拟留言")
        pg.click("#guestbookForm button[type=submit]"); pg.wait_for_timeout(1200)
        st=pg.evaluate("()=>document.getElementById('guestbookStatus')?.textContent")
        row={"version":label,"path":"/index.html","width":390,"lede":lede,"submitStatus":st}
        res["rows"].append(row); print(label,"gb",row,flush=True)
        pg.screenshot(path=os.path.join(OUT,f"gb-{label}-390.png")); ctx.close()
    b.close()
s1.shutdown(); s2.shutdown()
json.dump(res, open(os.path.join(OUT,"results.json"),"w"), ensure_ascii=False, indent=1)
print("DONE")
