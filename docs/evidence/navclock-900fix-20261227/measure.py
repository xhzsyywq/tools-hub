# 002 最小修复复测：641/768px 首页横溢（同 003 regress4.py 口径：本地托管+mock /api/*，scrollWidth-clientWidth）
# 基线（改前，27cf685）：641px sw783 ow142 / 768px sw783 ow15，.nav-clock 210px（日期103+时钟72+padding24+边框/margin）
# 方案A 只藏日期：641px ow 仍 12px（sw653）→ 未达零溢出；改方案B：≤900px 整钟 display:none
import threading, http.server, functools, socketserver, time, json, sys
from playwright.sync_api import sync_playwright
ROOT = sys.argv[1] if len(sys.argv) > 1 else "/workspace/work/tools-hub-now-20261227/public"
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
handler = functools.partial(Q, directory=ROOT)
httpd = socketserver.ThreadingTCPServer(("127.0.0.1", 18744), handler)
threading.Thread(target=httpd.serve_forever, daemon=True).start(); time.sleep(0.5)
def fj(body):
    def h(route, request): route.fulfill(status=200, content_type="application/json", body=body)
    return h
out = {}
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
    for w in (375, 390, 400, 401, 640, 641, 700, 768, 900, 901, 1100):
        ctx = b.new_context(viewport={"width": w, "height": 900}); pg = ctx.new_page(); pg.route("**/api/*", fj("[]"))
        pg.goto("http://127.0.0.1:18744/index.html", wait_until="domcontentloaded"); pg.wait_for_timeout(1000)
        out[f"home-{w}"] = pg.evaluate("""()=>{const c=document.querySelector('.nav-clock');const d=document.querySelector('#navDate');
          return {sw:document.documentElement.scrollWidth,cw:document.documentElement.clientWidth,ow:document.documentElement.scrollWidth-document.documentElement.clientWidth,
          clockDisp:getComputedStyle(c).display,dateDisp:getComputedStyle(d).display,clockW:Math.round(c.getBoundingClientRect().width)}}""")
        ctx.close()
    for w in (641, 768):
        ctx = b.new_context(viewport={"width": w, "height": 900}); pg = ctx.new_page(); pg.route("**/api/*", fj("[]"))
        pg.goto("http://127.0.0.1:18744/now.html", wait_until="domcontentloaded"); pg.wait_for_timeout(800)
        out[f"now-{w}"] = pg.evaluate("()=>({sw:document.documentElement.scrollWidth,cw:document.documentElement.clientWidth,ow:document.documentElement.scrollWidth-document.documentElement.clientWidth})")
        ctx.close()
    b.close()
httpd.shutdown()
print(json.dumps(out, ensure_ascii=False, indent=1))
