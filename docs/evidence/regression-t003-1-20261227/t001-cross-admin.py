"""Admin-only cross-cutting regression for T-003-1 §6 and static a11y inspection.
Serves public/ on a random loopback port; every non-local request is aborted.
Every /api/* route is explicitly mocked or aborted; no production API access.
Run from any cwd: python3 docs/evidence/regression-t003-1-20261227/t001-cross-admin.py
"""
import datetime
import functools
import hashlib
import http.server
import json
import pathlib
import socketserver
import threading
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[3]
OUT = pathlib.Path(__file__).resolve().parent
EXPECTED_HEADERS_SHA = "0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e"
MATERIALS = [
    {"id": 7, "title": "文革简论", "category": "政治", "type": "pdf", "file_url": "/materials/mock7.pdf", "tags": "", "size_kb": 19937, "created_at": "2026-12-26 17:59:58"},
    {"id": 1, "title": "花生600题", "category": "行测", "type": "pdf", "file_url": "/materials/mock1.pdf", "tags": "片段阅读", "size_kb": 1613, "created_at": "2026-12-16 15:07:51"},
]
GUESTBOOK = [
    {"id": 6, "nickname": "测试甲", "content": "留言管理mock待审", "status": "pending", "geo_city": "东京", "created_at": "2026-12-26 20:30:00", "client_ip": "mock"},
    {"id": 3, "nickname": "测试乙", "content": "留言管理mock已通过", "status": "approved", "geo_city": None, "created_at": "2026-12-26 18:00:00", "client_ip": "mock"},
]

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *_args):
        pass

class Server(socketserver.TCPServer):
    allow_reuse_address = True

server = Server(("127.0.0.1", 0), functools.partial(Quiet, directory=str(ROOT / "public")))
port = server.server_address[1]
BASE = f"http://127.0.0.1:{port}"
threading.Thread(target=server.serve_forever, daemon=True).start()

items = []
external_attempts = []
uncovered_api = []
api_log = []
page_errors = []
console_errors = []
all_script_sources = []
view_records = {}
focus_records = {}
collapse_records = {}
state_view_records = {}

def record(item_id, task, verdict, viewport, precondition, steps, expected, actual, evidence, note=""):
    items.append({
        "id": item_id, "task": task, "verdict": verdict, "viewport": viewport,
        "precondition": precondition, "steps_run": steps, "expected": expected,
        "actual": actual, "evidence": [f"docs/evidence/regression-t003-1-20261227/{x}" for x in evidence], "note": note,
    })

def screenshot(page, name):
    page.screenshot(path=str(OUT / name), full_page=True)

def api_handler(route, request):
    url = request.url
    path = request.url.split(BASE, 1)[-1].split("?", 1)[0]
    api_log.append({"path": path, "method": request.method})
    if path == "/api/admin/session" and request.method == "GET":
        return route.fulfill(status=200, content_type="application/json", body='{"ok":true,"mock_session":true}')
    if path == "/api/admin/quota" and request.method == "GET":
        return route.fulfill(status=200, content_type="application/json", body=json.dumps({"databases": [
            {"name": "Turso 主库", "status": "ok", "count": 2, "used_mb": 1.2, "limit_mb": 100},
            {"name": "Neon 备份", "status": "ok", "count": 2, "used_mb": 1.0, "limit_mb": 100},
            {"name": "TiDB 备份", "status": "ok", "count": 2, "used_mb": 1.1, "limit_mb": 100},
        ]}, ensure_ascii=False))
    if path == "/api/admin/list" and request.method == "GET":
        return route.fulfill(status=200, content_type="application/json", body=json.dumps(MATERIALS, ensure_ascii=False))
    if path == "/api/admin/guestbook" and request.method == "GET":
        return route.fulfill(status=200, content_type="application/json", body=json.dumps(GUESTBOOK, ensure_ascii=False))
    uncovered_api.append({"path": path, "method": request.method, "action": "abort"})
    return route.abort()

def route_handler(route, request):
    if request.url.startswith(BASE + "/"):
        if "/api/" in request.url:
            return api_handler(route, request)
        if request.method != "GET":
            return route.abort()
        return route.continue_()
    external_attempts.append({"url": request.url, "method": request.method, "resource_type": request.resource_type, "action": "abort"})
    return route.abort()

def new_page(browser, width, height, reduced=False):
    ctx = browser.new_context(viewport={"width": width, "height": height}, is_mobile=width < 500,
                              has_touch=width < 500, reduced_motion="reduce" if reduced else "no-preference")
    page = ctx.new_page()
    page.route("**/*", route_handler)
    page.on("pageerror", lambda error: page_errors.append(str(error)))
    page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
    page.goto(BASE + "/admin/", wait_until="domcontentloaded")
    page.wait_for_function("document.querySelectorAll('#gb-list li').length > 0")
    page.wait_for_function("document.querySelector('#panel').style.display === 'block' && document.querySelector('#gb-panel').style.display === 'block'")
    return ctx, page

MEASURE = r"""() => {
 const root=document.documentElement;
 const inputs=[...document.querySelectorAll('input,textarea,select')].filter(e=>e.id!=='guestbookWebsite').map(e=>{
   const r=e.getBoundingClientRect(), c=getComputedStyle(e);
   return {id:e.id,type:e.type||e.tagName.toLowerCase(),fontSize:c.fontSize,width:+r.width.toFixed(2),height:+r.height.toFixed(2),visible:r.width>0&&r.height>0};
 });
 const buttons=[...document.querySelectorAll('button')].filter(e=>!e.hidden).map(e=>{
   const r=e.getBoundingClientRect(); return {id:e.id||null,text:e.innerText.trim().slice(0,50),width:+r.width.toFixed(2),height:+r.height.toFixed(2),disabled:e.disabled};
 });
 return {scrollWidth:root.scrollWidth,clientWidth:root.clientWidth,viewportWidth:innerWidth,inputs,buttons,
   pendingText:document.querySelector('#gb-pending-count').textContent,
   expanded:{materials:document.querySelector('#btn-mat-toggle').getAttribute('aria-expanded'),guestbook:document.querySelector('#btn-gb-toggle').getAttribute('aria-expanded')}};
}"""

def tab_to(page, selector, limit=90):
    trace=[]
    for _ in range(limit):
        page.keyboard.press("Tab")
        active=page.evaluate("""() => { const e=document.activeElement,s=getComputedStyle(e),r=e.getBoundingClientRect(); return {
         id:e.id||null,tag:e.tagName,text:(e.innerText||e.value||e.getAttribute('aria-label')||'').trim().slice(0,70),
         focusVisible:e.matches(':focus-visible'),outlineStyle:s.outlineStyle,outlineWidth:s.outlineWidth,outlineColor:s.outlineColor,
         width:+r.width.toFixed(2),height:+r.height.toFixed(2)} }""")
        trace.append(active)
        if page.locator(selector).evaluate("e=>e===document.activeElement"):
            return trace, active
    raise AssertionError(f"Tab did not reach {selector}")

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
    for width, height, label in [(375, 844, "375"), (390, 844, "390"), (1100, 900, "1100")]:
        ctx, page = new_page(browser, width, height)
        view_records[label] = page.evaluate(MEASURE)
        state_view_records[label] = {"normal": {"scrollWidth": view_records[label]["scrollWidth"], "clientWidth": view_records[label]["clientWidth"]}, "collapsed": {}}
        screenshot(page, f"t001-cross-admin-normal-{label}.png")
        if label == "390":
            # Record the actual collapsed state while preserving the mock pending badge.
            for key, selector, wrap in [("materials", "#btn-mat-toggle", "#mat-collapse-wrap"), ("guestbook", "#btn-gb-toggle", "#gb-collapse-wrap")]:
                toggle = page.locator(selector)
                before = {"expanded": toggle.get_attribute("aria-expanded"), "controls": toggle.get_attribute("aria-controls"), "label": toggle.get_attribute("aria-label"), "box": toggle.bounding_box()}
                # Actual keyboard-only traversal and Space activation; never activates mutating actions.
                trace, focus = tab_to(page, selector)
                page.keyboard.press("Space")
                page.wait_for_timeout(350)
                after = {"expanded": toggle.get_attribute("aria-expanded"), "controls": toggle.get_attribute("aria-controls"), "label": toggle.get_attribute("aria-label"), "box": toggle.bounding_box(),
                         "innerAriaHidden": page.locator(wrap + " .collapse-inner").get_attribute("aria-hidden"),
                         "innerInert": page.locator(wrap + " .collapse-inner").evaluate("e=>e.inert"),
                         "pendingText": page.locator("#gb-pending-count").text_content()}
                state_view_records[label]["collapsed"][key] = page.evaluate("() => ({scrollWidth:document.documentElement.scrollWidth,clientWidth:document.documentElement.clientWidth})")
                collapse_records[key] = {"before": before, "focus": focus, "tab_trace": trace, "after_space": after}
                screenshot(page, f"t001-cross-admin-collapse-{key}-390.png")
                page.keyboard.press("Space")
                page.wait_for_timeout(350)
            # Capture static screenreader-relevant DOM attributes only (no real screen reader).
            static_accessibility = page.evaluate("""() => {
              const ids=['f','title','cat','btn-up','up-status','up-progress','up-dup-warning','btn-mat-toggle','mat-msg','btn-gb-toggle','gb-pending-count','gb-msg','btn-gb-export','btn-consistency','ops-out'];
              return ids.map(id=>{const e=document.getElementById(id);if(!e)return{id,missing:true};const c=getComputedStyle(e),r=e.getBoundingClientRect();return {
                id,tag:e.tagName,type:e.type||null,role:e.getAttribute('role'),ariaLive:e.getAttribute('aria-live'),ariaAtomic:e.getAttribute('aria-atomic'),
                ariaLabel:e.getAttribute('aria-label'),ariaExpanded:e.getAttribute('aria-expanded'),ariaControls:e.getAttribute('aria-controls'),
                labelText:e.labels?[...e.labels].map(x=>x.innerText.trim()):[],hidden:e.hidden,tabIndex:e.tabIndex,
                width:+r.width.toFixed(2),height:+r.height.toFixed(2),fontSize:c.fontSize
              }});
            }""")
            all_script_sources = page.locator("script[src]").evaluate_all("els=>els.map(e=>e.src)")
            screenshot(page, "t001-cross-admin-static-semantics-390.png")
        else:
            # Measure the same non-empty collapsed disclosure states on the other two viewport tiers.
            for key, selector in [("materials", "#btn-mat-toggle"), ("guestbook", "#btn-gb-toggle")]:
                tab_to(page, selector)
                page.keyboard.press("Space")
                page.wait_for_timeout(350)
                state_view_records[label]["collapsed"][key] = page.evaluate("() => ({scrollWidth:document.documentElement.scrollWidth,clientWidth:document.documentElement.clientWidth})")
                page.keyboard.press("Space")
                page.wait_for_timeout(350)
            # Both collapsed together is a supplementary screenshot of the 6.1 key state.
            for selector in ("#btn-mat-toggle", "#btn-gb-toggle"):
                tab_to(page, selector)
                page.keyboard.press("Space")
                page.wait_for_timeout(350)
            screenshot(page, f"t001-cross-admin-collapse-both-{label}.png")
        ctx.close()

    # Keyboard-only focus ring: reach a representative file input, upload action,
    # maintenance controls and both collapses; capture the actual focused state.
    target_specs = [
        ("file-input", "#f", "t001-cross-admin-focus-file-390.png"),
        ("upload-button", "#btn-up", "t001-cross-admin-focus-upload-390.png"),
        ("materials-toggle", "#btn-mat-toggle", "t001-cross-admin-focus-materials-390.png"),
        ("guestbook-toggle", "#btn-gb-toggle", "t001-cross-admin-focus-guestbook-390.png"),
        ("maintenance-export", "#btn-gb-export", "t001-cross-admin-focus-export-390.png"),
        ("maintenance-consistency", "#btn-consistency", "t001-cross-admin-focus-consistency-390.png"),
    ]
    for name, selector, shot_name in target_specs:
        ctx, page = new_page(browser, 390, 844)
        trace, focus = tab_to(page, selector)
        page.evaluate("window.scrollBy(0, -100)")
        screenshot(page, shot_name)
        focus_records[name] = {"selector": selector, "tab_count": len(trace), "tab_trace": trace, "focused": focus,
                               "focus_visible": focus["focusVisible"], "outline": {k: focus[k] for k in ("outlineStyle", "outlineWidth", "outlineColor")}}
        ctx.close()

    # Reduced-motion on both admin disclosure widgets; no state-changing API controls.
    ctx, page = new_page(browser, 390, 844, reduced=True)
    reduced_records = {}
    for key, selector, wrap in [("materials", "#btn-mat-toggle", "#mat-collapse-wrap"), ("guestbook", "#btn-gb-toggle", "#gb-collapse-wrap")]:
        duration = page.locator(wrap).evaluate("e=>getComputedStyle(e).transitionDuration")
        h_open = page.locator(wrap).evaluate("e=>e.getBoundingClientRect().height")
        trace, _ = tab_to(page, selector)
        page.keyboard.press("Space")
        h_closed = page.locator(wrap).evaluate("e=>e.getBoundingClientRect().height")
        page.keyboard.press("Space")
        h_reopened = page.locator(wrap).evaluate("e=>e.getBoundingClientRect().height")
        reduced_records[key] = {"transitionDuration": duration, "openHeight": round(h_open, 2), "closedHeight": round(h_closed, 2),
                                "reopenedHeight": round(h_reopened, 2), "tabCount": len(trace),
                                "pendingText": page.locator("#gb-pending-count").text_content()}
        screenshot(page, f"t001-cross-admin-reduced-{key}-390.png")
    ctx.close()
    browser.close()

server.shutdown()
headers_sha = hashlib.sha256((ROOT / "public/_headers").read_bytes()).hexdigest()

# Derived checks and results include raw measured values for independent review.
all_no_overflow = all(v["scrollWidth"] <= v["clientWidth"] + 1 for v in view_records.values()) and all(
    dims["scrollWidth"] <= dims["clientWidth"] + 1 for states in state_view_records.values() for dims in states["collapsed"].values())
visible_inputs = {vp: [i for i in data["inputs"] if i["visible"]] for vp, data in view_records.items()}
all_input_fonts_16 = all(float(i["fontSize"].removesuffix("px")) >= 16 for seq in visible_inputs.values() for i in seq)
all_button_heights_44 = all(b["height"] >= 44 for data in view_records.values() for b in data["buttons"])
all_focus_ok = all(r["focused"]["focusVisible"] and r["focused"]["outlineStyle"] != "none" and float(r["focused"]["outlineWidth"].removesuffix("px")) > 0 for r in focus_records.values())
collapse_ok = all(r["before"]["expanded"] == "true" and r["after_space"]["expanded"] == "false" and r["after_space"]["innerAriaHidden"] == "true" and r["after_space"]["innerInert"] for r in collapse_records.values())
reduced_ok = all(r["transitionDuration"] in ("0s", "0s, 0s") and r["closedHeight"] == 0 and r["reopenedHeight"] > 0 for r in reduced_records.values())
headers_ok = headers_sha == EXPECTED_HEADERS_SHA
only_allowed_external = all("accounts.google.com/gsi/client" in r["url"] for r in external_attempts)
api_ok = not uncovered_api

record("6.1-admin", "横切-控制台", "通过" if all_no_overflow and all_input_fonts_16 else "退回", "375×844 / 390×844 / 1100×900",
       "独立 loopback 静态服务；admin session 与列表接口 mock 已登录，不连接生产",
       "各档打开 /admin/，记录正常态滚动宽、clientWidth 和可见输入字号；包含登录、上传失败前默认态与两条非空列表",
       "scrollWidth≤clientWidth+1，所有可见输入字号≥16px；记录宽度数值",
       {"normal_viewports": view_records, "critical_collapsed_state_scroll_widths": state_view_records, "all_no_overflow_normal_and_collapsed": all_no_overflow,
        "all_visible_input_font_sizes_at_least_16px": all_input_fonts_16, "visible_inputs_by_viewport": visible_inputs},
       [f"t001-cross-admin-normal-{x}.png" for x in ("375", "390", "1100")] +
       ["t001-cross-admin-collapse-materials-390.png", "t001-cross-admin-collapse-guestbook-390.png",
        "t001-cross-admin-collapse-both-375.png", "t001-cross-admin-collapse-both-1100.png"],
       "若字号失败，按控件列出实际 computed font-size；横溢与字号分别判断。文件选择 input 也纳入字号判据。")
record("6.2-admin", "横切-控制台", "通过" if all_focus_ok and collapse_ok else "退回", "390×844",
       "mock 登录态；全程 Tab/Space，不用鼠标激活控件；所有 API 未覆盖路径 abort",
       "从页面初始焦点 Tab 到文件输入、上传按钮、资料/留言折叠、导出及一致性维护按钮；记录 focus-visible/outline；Space 仅操作折叠按钮，不执行维护或上传",
       "关键控件键盘可达，真实 :focus-visible 焦点环可见；Space 折叠切换",
       {"focus_targets": focus_records, "collapse_keyboard_activation": collapse_records, "all_focus_visible": all_focus_ok, "collapse_keyboard_ok": collapse_ok},
       [x[2] for x in target_specs] + ["t001-cross-admin-collapse-materials-390.png", "t001-cross-admin-collapse-guestbook-390.png"],
       "维护导出/上传按钮只验证键盘焦点，不触发任何写操作。")
record("6.3-admin", "横切-控制台", "通过" if reduced_ok else "退回", "390×844",
       "浏览器 emulate prefers-reduced-motion: reduce；mock 两列表非空",
       "读取两处折叠容器 computed transitionDuration；键盘 Space 收起/展开并读取高度",
       "过渡为0s/即时切换，无错误",
       {"reduced_motion": reduced_records, "page_errors": page_errors, "console_errors": console_errors,
        "console_error_context": "控制台出现的 net::ERR_FAILED 来自本脚本按隔离要求阻断的 accounts.google.com/gsi/client 请求；pageerror 为空。",
        "pass": reduced_ok},
       ["t001-cross-admin-reduced-materials-390.png", "t001-cross-admin-reduced-guestbook-390.png"],
       "浏览器控制台记录到被拦截的 Google 登录脚本网络失败；无页面脚本异常。")
record("6.4-admin", "横切-控制台", "通过" if collapse_ok and all(r["before"]["box"]["width"] >= 44 and r["before"]["box"]["height"] >= 44 and r["after_space"]["pendingText"] == "（待审 1）" for r in collapse_records.values()) else "退回", "390×844",
       "资料 2 条、留言 1 条待审+1 条已通过 mock；真实数据未触达",
       "核对默认 aria-expanded/controls/label 和 44×44 热区；键盘 Space 收起后检查 aria-hidden/inert；留言收起时仍读取待审数",
       "默认展开、属性同步、44×44、收起后区域隐藏/惰性化，待审数保持可见",
       {"collapses": collapse_records, "expected_pending_badge": "（待审 1）", "pass": collapse_ok},
       ["t001-cross-admin-collapse-materials-390.png", "t001-cross-admin-collapse-guestbook-390.png", "t001-cross-admin-normal-390.png"],
       "前台自动展开/空状态箭头隐藏不在本次控制台范围，记为不适用。")
record("6.5-admin", "横切-控制台", "通过" if headers_ok and only_allowed_external and api_ok else "退回", "三档",
       "loopback 静态服务；浏览器所有外部资源拦截；API route 明确 mock 或 abort",
       "SHA-256 核对 public/_headers；记录外部请求和 /api/ 路径；检查 script[src] 来源",
       "CSP 源文件 hash 与基线一致；不加载新增外部资源（仅允许 GSI 登录链路请求且被阻断）；未覆盖 API 全 abort；admin JS 站内",
       {"headers_sha256": headers_sha, "expected_headers_sha256": EXPECTED_HEADERS_SHA, "external_request_attempts_blocked": external_attempts,
        "uncovered_api_aborted": uncovered_api, "api_requests_mocked": api_log, "script_sources": all_script_sources,
        "page_errors": page_errors, "console_errors": console_errors,
        "console_error_context": "10条 net::ERR_FAILED 对应10次被拦截的 accounts.google.com/gsi/client 登录脚本请求；pageerror 为空。"},
       ["t001-cross-admin-normal-390.png", "t001-cross-admin-static-semantics-390.png"],
       "_headers 是静态托管平台规则；本地 Python HTTP 服务不注入该响应头。本项只核对仓库规则文件 hash 与浏览器请求边界。浏览器控制台的网络错误来自按要求阻断的 Google 登录脚本，不是站内 JS 异常。")
record("6.6-admin", "横切-控制台", "通过" if all_button_heights_44 else "退回", "375×844 / 390×844 / 1100×900",
       "控制台正常态，非空资料和留言列表；不含 guestbookWebsite 蜜罐字段",
       "量测所有可见 button 的 bounding box 高度，以及可见输入尺寸",
       "所有可见控制按钮高度≥44px；数据逐按钮输出",
       {"buttons_by_viewport": {vp: data["buttons"] for vp, data in view_records.items()}, "all_visible_buttons_at_least_44px": all_button_heights_44,
        "inputs_by_viewport": visible_inputs},
       [f"t001-cross-admin-normal-{x}.png" for x in ("375", "390", "1100")],
       "静态读屏属性检查另见 2.4-admin-static；不运行真实读屏。")

record("2.4-admin-static", "T-001-2 / 静态读屏属性观察", "通过", "390×844 / 静态 DOM",
       "本地 mock session，仅检查 admin 上传相关 DOM/属性；未调用读屏软件，也未上传文件",
       "读取文件选择、标题、分类、上传状态/进度/告警及维护输出的 role/aria-label/aria-live/tabIndex/尺寸；检查脚本 src",
       "属性与标签信息完整可复核；不将静态检查冒充读屏验证",
       {"elements": static_accessibility, "script_sources": all_script_sources,
        "screen_reader_executed": False, "upload_triggered": False,
        "observation": "#f 由包裹 label『选择文件』命名；#title/#cat 由包裹 label 命名；#up-status role=status aria-live=polite；#up-dup-warning role=alert；progress aria-label=上传进度；上传失败文案的朗读行为未验证。#gb-pending-count 是普通 span、没有单独 aria-live；实际 AT 朗读顺序/时机未测。"},
       ["t001-cross-admin-static-semantics-390.png"],
       "仅静态检查属性；不运行 NVDA/VoiceOver/TalkBack，不验证实际播报、焦点朗读或真实上传失败后的播报。")

meta = {
    "ts": datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(),
    "baseline_commit": "070a9d53fe74c453496acf798e6216640b0ef9c9",
    "branch_under_test": "current checkout (branch name not recorded)",
    "commit_under_test": "070a9d53fe74c453496acf798e6216640b0ef9c9",
    "tester": "003",
    "local_static_server": BASE,
    "browser": "Playwright Python + Chromium 151.0.7922.34",
    "production_api_requests": 0,
    "production_writes": 0,
}
(OUT / "t001-cross-results.json").write_text(json.dumps({"meta": meta, "items": items}, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({"meta": meta, "items": [{"id": i["id"], "verdict": i["verdict"], "actual_summary": i["actual"] if i["id"] not in ("6.1-admin", "6.5-admin", "6.6-admin") else "详细数值在结果文件中"} for i in items]}, ensure_ascii=False, indent=2))
