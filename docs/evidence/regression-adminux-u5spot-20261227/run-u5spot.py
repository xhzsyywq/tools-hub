#!/usr/bin/env python3
"""003 U5 小修定向抽验：matEditTags 改走 setStatusMsg。
本地 mock（假邮箱 owner@example.com 从不真实登录），不采信 001 自测。
依次测：失败标红 -> 进行中清红 -> 成功清红；文案与旧版 5c354f5 逐字比对。
"""
import json, os, threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from playwright.sync_api import sync_playwright

OUT = os.path.dirname(os.path.abspath(__file__))
DOCROOT = "/workspace/work/adminux-undertest/public"
STATE = {"mode": "fail400", "delay": 0}

# ---- 本地 mock API 服务（与被测静态页同源，避免跨源）----
class H(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=DOCROOT, **kw)
    def log_message(self, *a):
        pass
    def _json(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        p = self.path.split("?")[0]
        if p == "/api/admin/session":
            self._json(200, {"ok": True, "email": "owner@example.com"}); return
        if p == "/api/admin/quota":
            self._json(200, {"databases": [
                {"name": "Turso 主库", "status": "ok", "count": 1, "used_mb": 0.5, "limit_mb": 1024},
                {"name": "TiDB 备份", "status": "ok", "count": 1, "used_mb": 0.2, "limit_mb": 5120}],
                "note": "估算值，仅供参考"}); return
        if p == "/api/admin/list":
            self._json(200, [{"id": 1, "title": "片段阅读练习", "category": "行测", "type": "pdf",
                              "tags": "片段阅读,花生", "size_kb": 120, "created_at": "2026-12-01"}]); return
        if p == "/api/admin/guestbook":
            self._json(200, []); return
        super().do_GET()
    def do_POST(self):
        p = self.path.split("?")[0]
        length = int(self.headers.get("Content-Length") or 0)
        if length:
            self.rfile.read(length)
        if p == "/api/admin/material-tags":
            if STATE["delay"]:
                threading.Event().wait(STATE["delay"])
            if STATE["mode"] == "fail400":
                self._json(400, {"error": "tag too long (max 20 characters per tag)"}); return
            self._json(200, {"ok": True, "id": 1, "tags": "花生"}); return
        self._json(404, {"error": "not found"})

srv = ThreadingHTTPServer(("127.0.0.1", 18767), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = "http://127.0.0.1:18767"

def snap(page):
    return page.evaluate("""() => {
      const el = document.getElementById('mat-msg');
      const cs = getComputedStyle(el);
      return {text: el.textContent, isError: el.classList.contains('is-error'), color: cs.color};
    }""")

results = []
def check(name, ok, detail):
    results.append({"check": name, "pass": bool(ok), "detail": detail})
    print(("PASS " if ok else "FAIL ") + name + " :: " + json.dumps(detail, ensure_ascii=False))

with sync_playwright() as pw:
    b = pw.chromium.launch()
    ctx = b.new_context(viewport={"width": 390, "height": 844})
    page = ctx.new_page()
    page.on("dialog", lambda d: d.accept("花生"))
    page.goto(BASE + "/admin/index.html", wait_until="load")
    page.wait_for_timeout(1500)

    # 1) 失败标红（mock 400 tag too long）
    STATE.update(mode="fail400", delay=0)
    page.locator(".btn-edit-tags").first.click()
    page.wait_for_timeout(1200)
    s1 = snap(page)
    page.screenshot(path=os.path.join(OUT, "U5-fail-red-390.png"), full_page=True)
    exp_fail = "保存标签失败：有标签超过 20 字，本次未保存。请把超长标签删短后重新提交；标题、分类和标签已保留。"
    check("失败标红 is-error+浅红色", s1["isError"] is True and s1["color"] == "rgb(245, 196, 182)", s1)
    check("失败文案与旧版逐字一致", s1["text"] == exp_fail, {"got": s1["text"], "expected": exp_fail})

    # 2) 进行中清红：慢速成功响应，点击后在请求在途时读状态
    STATE.update(mode="ok", delay=1.2)
    page.locator(".btn-edit-tags").first.click()
    page.wait_for_timeout(500)
    s2 = snap(page)
    page.screenshot(path=os.path.join(OUT, "U5-pending-clear-390.png"), full_page=True)
    check("进行中清旧红字", s2["isError"] is False and s2["color"] == "rgb(224, 180, 94)" and s2["text"] == "保存标签中…", s2)

    # 3) 成功清红 + 成功文案
    page.wait_for_timeout(2000)
    s3 = snap(page)
    page.screenshot(path=os.path.join(OUT, "U5-success-clear-390.png"), full_page=True)
    check("成功清旧红字", s3["isError"] is False and s3["color"] == "rgb(224, 180, 94)", s3)
    check("成功文案不变（标签已保存：花生）", s3["text"] == "标签已保存：花生", s3)

    # 4) 无效 ID 分支标红（直接调用页面函数，本地 mock 无真实数据）
    page.evaluate("() => matEditTags({id: 0, title: 'x', tags: ''}, null)")
    page.wait_for_timeout(300)
    s4 = snap(page)
    check("无效ID分支标红+文案不变", s4["isError"] is True and s4["color"] == "rgb(245, 196, 182)" and s4["text"] == "操作失败：无效的资料 ID", s4)
    ctx.close(); b.close()

srv.shutdown()
summary = {"total": len(results), "passed": sum(1 for r in results if r["pass"]),
           "failed": sum(1 for r in results if not r["pass"]), "checks": results}
with open(os.path.join(OUT, "results.json"), "w", encoding="utf-8") as f:
    json.dump(summary, f, ensure_ascii=False, indent=2)
print("SUMMARY", summary["passed"], "/", summary["total"])
