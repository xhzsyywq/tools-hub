#!/usr/bin/env python3
"""补探针：matEditTags 失败着色（BUG-A10-1复现）+ A8文案抽验。本地mock。"""
import json, os
from playwright.sync_api import sync_playwright
BASE="http://127.0.0.1:18765"; OUT=os.path.dirname(os.path.abspath(__file__))
MATS=[{"id":1,"title":"片段阅读练习","category":"行测","type":"pdf","tags":"片段阅读,花生","size_kb":120,"created_at":"2026-12-01"}]
GBS=[{"id":11,"nickname":"小明","content":"你好","status":"pending","created_at":"2026-12-20","client_ip":"1.2.3.4","geo_country":"中国","geo_region":"","geo_city":"深圳市"}]
QUOTA={"databases":[{"name":"Turso 主库","status":"ok","count":1,"used_mb":0.5,"limit_mb":1024},{"name":"TiDB 备份","status":"ok","count":1,"used_mb":0.2,"limit_mb":5120}],"note":"估算值，仅供参考"}
def handler(route):
    url=route.request.url; path=url.split("127.0.0.1:18765")[-1].split("?")[0]; method=route.request.method
    if "/api/" not in url: route.continue_(); return
    if path=="/api/admin/session": route.fulfill(status=200,content_type="application/json",body='{"ok":true}'); return
    if path=="/api/admin/quota": route.fulfill(status=200,content_type="application/json",body=json.dumps(QUOTA)); return
    if path=="/api/admin/list": route.fulfill(status=200,content_type="application/json",body=json.dumps(MATS)); return
    if path=="/api/admin/guestbook": route.fulfill(status=200,content_type="application/json",body=json.dumps(GBS)); return
    if path=="/api/admin/material-tags": route.fulfill(status=400,content_type="application/json",body='{"error":"tag too long (max 20 characters per tag)"}'); return
    route.abort()
with sync_playwright() as pw:
    b=pw.chromium.launch()
    ctx=b.new_context(viewport={"width":390,"height":844}); page=ctx.new_page()
    page.on("dialog", lambda d: d.accept())
    page.route("**/*", handler)
    page.goto(BASE+"/admin/index.html", wait_until="load"); page.wait_for_timeout(1500)
    page.locator(".btn-edit-tags").first.click(); page.wait_for_timeout(1200)
    msg=page.locator("#mat-msg").inner_text()
    iserr=page.evaluate("() => document.getElementById('mat-msg').classList.contains('is-error')")
    color=page.evaluate("() => getComputedStyle(document.getElementById('mat-msg')).color")
    print("matEditTags fail:", repr(msg), "is-error=", iserr, "color=", color)
    page.screenshot(path=os.path.join(OUT,"BUG-A10-1-matedittags-fail-390.png"), full_page=True)
    # A8 文案：收集后台可见主提示
    texts=page.evaluate("""() => ({hint:[...document.querySelectorAll('.hint')].map(e=>e.textContent), msg:document.getElementById('msg').textContent, opsInit:document.getElementById('ops-out').textContent})""")
    print("A8:", json.dumps(texts, ensure_ascii=False)[:1200])
    ctx.close(); b.close()
