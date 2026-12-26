# 002 合流前小修正复测：/now 长英文标题 390px 横溢
# 口径同 003/navclock：本地托管 public/ + Playwright，scrollWidth-clientWidth；并测 h2 与标题 span 几何、换行后高度
# 毒 JSON：首段标题为单串长英文（无空格单词），items 正常；第二段为带空格长英文标题作对照
import threading, http.server, functools, socketserver, time, json, sys
from playwright.sync_api import sync_playwright
ROOT = sys.argv[1] if len(sys.argv) > 1 else "/workspace/work/tools-hub-now-20261227/public"
PORT = 18746
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
handler = functools.partial(Q, directory=ROOT)
httpd = socketserver.ThreadingTCPServer(("127.0.0.1", PORT), handler)
threading.Thread(target=httpd.serve_forever, daemon=True).start(); time.sleep(0.5)
LONG_NOSPACE = "SupercalifragilisticexpialidociousLongEnglishSectionTitleForOverflowProbe"
LONG_SPACES = "A Very Long English Section Title That Keeps Going And Going Without Any Natural Break For The Probe"
poison = json.dumps({"updated":"2026-12-27","footer":"由 Mousa 维护","sections":[
 {"id":"doing","title":LONG_NOSPACE,"items":["探针正文一句。"]},
 {"id":"reading","title":LONG_SPACES,"items":["探针正文一句。"]},
 {"id":"watching","title":"最近的关注","items":["最近在留意一些顺手的小工具和好用的资料，觉得不错就收进站里。"]}]}, ensure_ascii=False)
def fj(body, ct="application/json"):
    def h(route, request): route.fulfill(status=200, content_type=ct, body=body)
    return h
JS = """()=>{const h2s=[...document.querySelectorAll('.now-section h2')].map(h=>{const s=h.querySelector('span');const r=h.getBoundingClientRect();const sr=s?s.getBoundingClientRect():null;return {h2w:Math.round(r.width),h2h:Math.round(r.height),spanW:sr?Math.round(sr.width):null,spanH:sr?Math.round(sr.height):null,scrollW:h.scrollWidth,clientW:h.clientWidth}});return {sw:document.documentElement.scrollWidth,cw:document.documentElement.clientWidth,ow:document.documentElement.scrollWidth-document.documentElement.clientWidth,bodyScrollW:document.body.scrollWidth,h2s}}"""
out = {}
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
    # A) 毒 JSON 长标题 @390 与 @375/@1100
    for w in (390, 375, 1100):
        ctx = b.new_context(viewport={"width": w, "height": 900}); pg = ctx.new_page()
        pg.route("**/data/now.json", fj(poison))
        pg.goto(f"http://127.0.0.1:{PORT}/now.html", wait_until="domcontentloaded"); pg.wait_for_timeout(900)
        out[f"poison-{w}"] = pg.evaluate(JS)
        if w == 390:
            pg.screenshot(path="/workspace/work/tools-hub-now-20261227/docs/evidence/nowlongtitle-fix-20261227/now-fixture-long-title-390.png", full_page=True)
        ctx.close()
    # B) 正常 JSON（真实 now.json）@390 @1100，作短标题不变对照
    for w in (390, 1100):
        ctx = b.new_context(viewport={"width": w, "height": 900}); pg = ctx.new_page()
        pg.goto(f"http://127.0.0.1:{PORT}/now.html", wait_until="domcontentloaded"); pg.wait_for_timeout(900)
        out[f"normal-{w}"] = pg.evaluate(JS)
        if w == 390:
            pg.screenshot(path="/workspace/work/tools-hub-now-20261227/docs/evidence/nowlongtitle-fix-20261227/now-normal-390.png", full_page=True)
        ctx.close()
    b.close()
httpd.shutdown()
print(json.dumps(out, ensure_ascii=False, indent=1))
