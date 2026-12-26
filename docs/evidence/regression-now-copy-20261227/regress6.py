import json, threading, http.server, functools, socketserver, os, time
from playwright.sync_api import sync_playwright
ROOT="/tmp/tools-hub-tested/public"; OUT="/workspace/work/tools-hub/docs/evidence/regression-now-copy-20261227"
results={}
handler=functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
httpd=socketserver.ThreadingTCPServer(("127.0.0.1",18733), handler); threading.Thread(target=httpd.serve_forever,daemon=True).start(); time.sleep(0.5)
BASE="http://127.0.0.1:18733"
def make_gb(status, body):
    def h(route,request):
        if request.method=="POST": route.fulfill(status=status, content_type="application/json", body=body)
        else: route.fulfill(status=200, content_type="application/json", body="[]")
    return h
def base_routes(pg, gb):
    pg.route("**/api/guestbook*", gb)
    pg.route("**/api/materials*", lambda r,q: r.fulfill(status=200, content_type="application/json", body="[]"))
    pg.route("**/api/visit*", lambda r,q: r.fulfill(status=200, content_type="application/json", body="{}"))
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
    for label,status,body in [("ok200",200,json.dumps({"ok":True})),("rate429",429,json.dumps({"error":"rate limited"})),("err500",500,json.dumps({"error":"boom"}))]:
        ctx=b.new_context(viewport={"width":390,"height":844}); pg=ctx.new_page(); base_routes(pg, make_gb(status,body))
        pg.goto(BASE+"/index.html", wait_until="domcontentloaded"); pg.wait_for_timeout(1000)
        pg.fill("#guestbookNickname","测试访客"); pg.fill("#guestbookContent","你好，这是本地模拟留言")
        cnt=pg.evaluate("()=>document.getElementById('guestbookCount')?.textContent")
        pg.click("#guestbookForm button[type=submit]"); pg.wait_for_timeout(1000)
        st=pg.evaluate("()=>({status:document.getElementById('guestbookStatus')?.textContent, content:document.getElementById('guestbookContent')?.value, count:document.getElementById('guestbookCount')?.textContent})")
        results[label]={"count_before":cnt, **st}; print(label,results[label],flush=True)
        pg.screenshot(path=os.path.join(OUT,f"C6-gb-{label}-390.png")); ctx.close()
    b.close()
httpd.shutdown(); json.dump(results, open(os.path.join(OUT,"raw-results6.json"),"w"), ensure_ascii=False, indent=1); print("DONE6")
