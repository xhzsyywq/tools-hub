#!/usr/bin/env python3
"""GSI 登录框单列补拍：未登录/登录成功(mock) 三档。登录后状态为本地模拟，未真实登录。"""
import json, os
from playwright.sync_api import sync_playwright
BASE = "http://127.0.0.1:18765"
OUT = os.path.dirname(os.path.abspath(__file__))
MATS = [{"id":1,"title":"片段阅读练习","category":"行测","type":"pdf","tags":"片段阅读,花生","size_kb":120,"created_at":"2026-12-01"}]
GBS = [{"id":11,"nickname":"小明","content":"你好，资料很全。","status":"pending","created_at":"2026-12-20 10:00","client_ip":"203.0.113.7","geo_country":"中国","geo_region":"广东省","geo_city":"深圳市"}]
QUOTA = {"databases":[{"name":"Turso 主库","status":"ok","count":1,"used_mb":0.5,"limit_mb":1024},{"name":"TiDB 备份","status":"ok","count":1,"used_mb":0.2,"limit_mb":5120}],"note":"估算值，仅供参考"}
def make(page, logged_in):
    def handler(route):
        url = route.request.url; path = url.split("127.0.0.1:18765")[-1].split("?")[0]; method = route.request.method
        if "/api/" not in url:
            route.continue_(); return
        if path == "/api/admin/session":
            if logged_in: route.fulfill(status=200, content_type="application/json", body='{"ok":true,"email":"owner@example.com"}')
            else: route.fulfill(status=403, content_type="application/json", body='{"error":"forbidden"}')
            return
        if path == "/api/admin/quota": route.fulfill(status=200, content_type="application/json", body=json.dumps(QUOTA)); return
        if path == "/api/admin/list": route.fulfill(status=200, content_type="application/json", body=json.dumps(MATS)); return
        if path == "/api/admin/guestbook": route.fulfill(status=200, content_type="application/json", body=json.dumps(GBS)); return
        route.abort()
    return handler
with sync_playwright() as pw:
    b = pw.chromium.launch()
    for name, w, h, logged in [
        ("GSI-unlogged-375",375,844,False),("GSI-unlogged-390",390,844,False),("GSI-unlogged-desktop",1100,900,False),
        ("GSI-loggedin-375",375,844,True),("GSI-loggedin-desktop",1100,900,True)]:
        ctx = b.new_context(viewport={"width":w,"height":h})
        page = ctx.new_page(); page.on("dialog", lambda d: d.accept())
        page.route("**/*", make(page, logged))
        page.goto(BASE+"/admin/index.html", wait_until="load"); page.wait_for_timeout(2200)
        info = page.evaluate("""() => { const g=document.getElementById('g'); const r=g.getBoundingClientRect(); const cs=getComputedStyle(g); const acct=document.querySelector('.account').getBoundingClientRect(); const head=document.querySelector('.page-head').getBoundingClientRect(); const card=document.querySelector('.card'); const cr=card?card.getBoundingClientRect():null; const inner=g.querySelector('iframe,div,button'); const ir=inner?inner.getBoundingClientRect():null; return {display:cs.display, rect:[Math.round(r.width),Math.round(r.height)], children:g.children.length, htmlLen:g.innerHTML.length, innerTag: inner?inner.tagName:null, innerRect: ir?[Math.round(ir.width),Math.round(ir.height)]:null, acctH:Math.round(acct.height), gap: cr?Math.round(cr.top-head.bottom):null, msg:document.getElementById('msg').textContent}; }""")
        print(name, info)
        page.screenshot(path=os.path.join(OUT, name+".png"), full_page=True)
        ctx.close()
    b.close()
print("done")
