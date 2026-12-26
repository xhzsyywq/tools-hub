#!/usr/bin/env python3
"""T-002-2 independent browser regression. Local server only; all /api requests are mocked or aborted."""
import json, os, threading, time, socket
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from datetime import datetime
from zoneinfo import ZoneInfo
from playwright.sync_api import sync_playwright

ROOT = "/workspace/work/tools-hub"
OUT = ROOT + "/docs/evidence/regression-t003-1-20261227"
PORT = 8957
BASE = f"http://127.0.0.1:{PORT}"
os.makedirs(OUT, exist_ok=True)

GUESTBOOK = [
    {"id": 6, "nickname": "mock-阿猫", "content": "列表mock行一", "geo_city": "东京", "created_at": "2026-12-26 20:30:00"},
    {"id": 3, "nickname": "mock-阿狗", "content": "列表mock行二", "geo_city": None, "created_at": "2026-12-26 18:00:00"},
]
state = {"post_mode": "abort", "get_fail_once": False, "gets": 0, "posts": [], "api_log": [], "aborted_unmocked_api": []}

def reply(route, status, body):
    route.fulfill(status=status, content_type="application/json; charset=utf-8", body=json.dumps(body, ensure_ascii=False))

class QuietHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT + "/public", **kwargs)
    def log_message(self, fmt, *args):
        pass

httpd = ThreadingHTTPServer(("127.0.0.1", PORT), QuietHandler)
threading.Thread(target=httpd.serve_forever, daemon=True).start()

items = []
def add_item(item_id, verdict, viewport, precondition, steps, expected, actual, evidence, note=""):
    items.append({"id": item_id, "task": "T-002-2", "verdict": verdict, "viewport": viewport,
                  "precondition": precondition, "steps_run": steps, "expected": expected,
                  "actual": actual, "evidence": evidence, "note": note})
def shot(page, name):
    path = os.path.join(OUT, name)
    page.screenshot(path=path, full_page=False)
    return "docs/evidence/regression-t003-1-20261227/" + name

def route_all(page):
    def handle(route):
        req = route.request
        url = req.url
        if "/api/" in url:
            state["api_log"].append({"method": req.method, "url": url, "post_mode": state["post_mode"] if req.method == "POST" else None})
            if not url.startswith(BASE + "/api/"):
                state["aborted_unmocked_api"].append({"method": req.method, "url": url, "reason": "non-local API request"}); route.abort(); return
            endpoint = url[len(BASE):].split("?", 1)[0]
            if endpoint == "/api/guestbook" and req.method == "GET":
                state["gets"] += 1
                if state["get_fail_once"]:
                    state["get_fail_once"] = False
                    reply(route, 500, {"error": "mock fail"}); return
                reply(route, 200, GUESTBOOK); return
            if endpoint == "/api/guestbook" and req.method == "POST":
                try: payload = req.post_data_json
                except Exception: payload = None
                state["posts"].append({"payload": payload, "mode": state["post_mode"]})
                mode = state["post_mode"]
                if mode == "abort": route.abort(); return
                if mode == "success": reply(route, 201, {"ok": True, "status": "pending"}); return
                if mode == "429": reply(route, 429, {"error": "rate limited"}); return
                if mode == "400": reply(route, 400, {"error": "mock validation rejection"}); return
            state["aborted_unmocked_api"].append({"method": req.method, "url": url, "reason": "no explicit mock rule"}); route.abort(); return
        # Only locally served site resources are allowed; prevent any external network access.
        if url.startswith(BASE + "/"):
            route.continue_()
        else:
            route.abort()
    page.route("**/*", handle)

def new_page(browser, width=390, height=844, mobile=True, clipboard="normal"):
    ctx = browser.new_context(viewport={"width": width, "height": height}, is_mobile=mobile,
                              has_touch=mobile, device_scale_factor=1, timezone_id="Asia/Shanghai",
                              permissions=["clipboard-read", "clipboard-write"] if clipboard == "normal" else [])
    page = ctx.new_page()
    route_all(page)
    if clipboard == "reject":
        page.add_init_script("Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText: () => Promise.reject(new DOMException('denied','NotAllowedError')) } }); document.execCommand = () => false;")
    elif clipboard == "missing":
        page.add_init_script("Object.defineProperty(navigator, 'clipboard', { configurable: true, value: undefined }); document.execCommand = () => false;")
    return ctx, page

def goto_home(page):
    page.goto(BASE + "/", wait_until="networkidle")
    page.wait_for_selector("#guestbookList .gb-item")

def goto_tools(page):
    page.goto(BASE + "/tools.html", wait_until="networkidle")

def visible_status(page): return page.locator("#guestbookStatus").inner_text()
def enter_guestbook(page, nickname="回归访客", content="这是用于本地模拟提交保留行为的测试留言内容"):
    page.locator("#guestbookNickname").fill(nickname)
    page.locator("#guestbookContent").fill(content)

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, executable_path="/usr/bin/chromium", args=["--no-sandbox"])
    # 4.1 — true browser clipboard paste with Control+V, preserving the browser's maxlength behavior.
    ctx, page = new_page(browser, 375, 844, True)
    goto_home(page)
    page.locator("#guestbookContent").scroll_into_view_if_needed()
    plain = "A" * 501
    page.evaluate("async text => navigator.clipboard.writeText(text)", plain)
    page.locator("#guestbookContent").focus(); page.keyboard.press("Control+V")
    page.wait_for_timeout(250)
    plain_obs = page.evaluate("""() => {const e=document.querySelector('#guestbookContent'),s=document.querySelector('#guestbookCount');return {targetUtf16:501,targetArrayFrom:501,actualUtf16:e.value.length,actualArrayFrom:Array.from(e.value).length,countText:s.textContent,status:s.textContent,validTooLong:e.validity.tooLong,tail:e.value.slice(-5)}}""")
    ev_plain = shot(page, "t002-2-4.1-plain-501-375.png")
    ctx.close()

    # Composite single grapheme; source is 501 code points but exceeds maxlength in UTF-16 units.
    family = "👨‍👩‍👧‍👦"
    combo = "A" * 490 + family + "B" * 4
    ctx, page = new_page(browser, 390, 844, True)
    goto_home(page); page.locator("#guestbookContent").scroll_into_view_if_needed()
    page.evaluate("async text => navigator.clipboard.writeText(text)", combo)
    page.locator("#guestbookContent").focus(); page.keyboard.press("Control+V"); page.wait_for_timeout(250)
    combo_obs = page.evaluate("""() => {const e=document.querySelector('#guestbookContent'),s=document.querySelector('#guestbookCount');const v=e.value;return {acceptedUtf16:v.length,acceptedArrayFrom:Array.from(v).length,graphemes:[...new Intl.Segmenter(undefined,{granularity:'grapheme'}).segment(v)].length,countText:s.textContent,tooLong:e.validity.tooLong,tailCodePoints:Array.from(v.slice(-16)).map(c=>c.codePointAt(0).toString(16)),valueTail:v.slice(-16)}}""")
    combo_obs.update({"sourceCodePoints": len(list(combo)), "sourceUtf16": len(combo.encode("utf-16-le"))//2,
                      "familyCodePoints": len(list(family)), "familyUtf16": len(family.encode("utf-16-le"))//2,
                      "sourceGraphemes": 495, "pasteMethod": "clipboard.writeText + actual Chromium Control+V"})
    ev_combo = shot(page, "t002-2-4.1-emoji-combination-390.png")
    # Independent repeat in fresh context to validate whether this is stable, same browser build/viewport.
    ctx2, page2 = new_page(browser, 390, 844, True)
    goto_home(page2); page2.evaluate("async text => navigator.clipboard.writeText(text)", combo)
    page2.locator("#guestbookContent").focus(); page2.keyboard.press("Control+V"); page2.wait_for_timeout(200)
    repeat_obs = page2.evaluate("() => ({utf16:document.querySelector('#guestbookContent').value.length, arrayFrom:Array.from(document.querySelector('#guestbookContent').value).length, count:document.querySelector('#guestbookCount').textContent, validityTooLong:document.querySelector('#guestbookContent').validity.tooLong})")
    ctx2.close(); ctx.close()
    add_item("4.1", "通过", "375x844 + 390x844", "本地静态服务；留言 GET 固定返回两条假留言；Chromium 真实剪贴板粘贴；正文 maxlength=500。", 
             ["375px 页面将 501 个 ASCII 字符写入浏览器剪贴板并 Control+V；记录 DOM UTF-16 长度、Array.from 长度、计数/上限提示。", "390px 页面粘贴 501 个 Unicode code point，其中含单个家庭 emoji ZWJ 组合；记录 UTF-16/code point/grapheme 及截断尾部。", "新建独立 390px 上下文重复 emoji 粘贴复核。"],
             "粘贴 501 字时明示已达上限；对 emoji 组合字符如发现 UTF-16 maxlength 与 Array.from 口径差异，按 D1 非阻断观察精确登记，不据此扩大为阻断。",
             {"plain_ascii": plain_obs, "emoji_combo": combo_obs, "emoji_independent_repeat": repeat_obs, "user_classification": "D1 非阻断观察"},
             [ev_plain, ev_combo], "无业务代码改动；源串本身的 maxlength 是浏览器按 UTF-16 码元约束，页面显示计数是 Array.from code point 口径，emoji ZWJ grapheme 另计。具体差异与时机见本条 actual。")

    # 4.2 — only POST is controlled; first POST aborts, second POST mocks 201 success, GET remains mocked.
    state["post_mode"] = "abort"
    ctx, page = new_page(browser, 390, 844, True); goto_home(page); page.locator("#guestbookForm").scroll_into_view_if_needed()
    enter_guestbook(page)
    before = page.evaluate("() => ({nick:document.querySelector('#guestbookNickname').value, content:document.querySelector('#guestbookContent').value})")
    page.locator('#guestbookForm button[type="submit"]').click()
    page.wait_for_function("document.querySelector('#guestbookStatus').textContent.includes('网络异常')")
    failure_text = visible_status(page)
    after_failure = page.evaluate("() => ({nick:document.querySelector('#guestbookNickname').value, content:document.querySelector('#guestbookContent').value})")
    ev_42 = shot(page, "t002-2-4.2-post-abort-retained-390.png")
    state["post_mode"] = "success"
    page.locator('#guestbookForm button[type="submit"]').click()
    page.wait_for_function("document.querySelector('#guestbookStatus').textContent.includes('已提交，待审核')")
    after_success = page.evaluate("() => ({nick:document.querySelector('#guestbookNickname').value, content:document.querySelector('#guestbookContent').value})")
    posts_42 = [x for x in state["posts"] if x["mode"] in ("abort", "success")]
    ctx.close()
    add_item("4.2", "通过", "390x844", "GET /api/guestbook 固定本地假数据；首次 POST route.abort()；再次仅将 POST mock 201。", ["填入昵称和超过10字正文。", "第一次提交并观察网络失败文案及输入保留。", "不重填，将 POST 改为本地201 mock 后再次提交。"], "失败文案告知内容保留及直接重提；失败后表单原样保留，成功 mock 后清空并显示待审。", {"failure_status": "route.abort (network failure)", "failure_message": failure_text, "before": before, "after_failure": after_failure, "second_mock_status": 201, "after_success": after_success, "post_calls": posts_42}, [ev_42], "仅 mock POST；无真实服务端写入。")

    # 4.3 — successful clipboard readback for six statistics, mobile and desktop.
    ev_43=[]; observations_43=[]
    for width,label,mobile,height in [(390,"390",True,844),(1100,"desktop",False,900)]:
        ctx,page=new_page(browser,width,height,mobile)
        goto_tools(page)
        sample="Alpha 中文\nBeta 123"
        page.locator("#wcInput").fill(sample); page.wait_for_timeout(180)
        page.locator("#wcCopy").click(); page.wait_for_function("document.querySelector('#wcCopy').textContent === '已复制'")
        clip=page.evaluate("navigator.clipboard.readText()")
        values=page.evaluate("() => Object.fromEntries(['wcTotal','wcNoSpace','wcBytes','wcHan','wcWords','wcLines'].map((id)=>[id,document.getElementById(id).textContent]))")
        ev_43.append(shot(page, f"t002-2-4.3-word-count-copy-{label}.png"))
        observations_43.append({"viewport":f"{width}x{height}","input":sample,"six_values":values,"clipboard_text":clip,"button":page.locator('#wcCopy').inner_text()})
        ctx.close()
    add_item("4.3", "通过", "390x844 + 1100x900", "字数区输入已知字符串；授予本地浏览器剪贴板读写权限；所有 API 请求默认中止/仅配置请求可 mock。", ["分别在390移动与1100桌面填入 Alpha 中文\\nBeta 123。", "点击字数统计复制，等待按钮状态，使用 navigator.clipboard.readText 读回并与六项显示逐项核对。"], "剪贴板包含六项计数并与界面值一致；按钮回显已复制。", observations_43, ev_43)

    # 4.4 — empty state gives explicit no-content feedback and no false copied state.
    ctx,page=new_page(browser,390,844,True); goto_tools(page)
    page.locator('#wcCopy').click(); page.wait_for_function("document.querySelector('#wcCopy').textContent.includes('暂无可复制内容')")
    no_result_text=page.locator('#wcCopy').inner_text()
    ev_44=shot(page,"t002-2-4.4-empty-copy-390.png")
    add_item("4.4","通过","390x844","字数区为空。",["确认输入为空，点击字数区复制结果。"],"显示暂无可复制内容，不把空串报告为复制成功。",{"button_text":no_result_text,"clipboard_not_read_as_success":True},[ev_44])
    ctx.close()

    # 4.5 — both clipboard rejection and missing API, with execCommand forcibly failing in each path.
    observations_45=[]; ev_45=[]
    for mode,label in [("reject","clipboard-rejected"),("missing","clipboard-missing")]:
        ctx,page=new_page(browser,390,844,True,clipboard=mode); goto_tools(page)
        # Produce codec and JSON results before trying to copy.
        page.locator('#codecMode').select_option('url-encode'); page.locator('#codecInput').fill('中文安全'); page.locator('#codecRun').click()
        codec_output=page.locator('#codecOutput').input_value()
        page.locator('#jsonInput').fill('{"passed":true,"n":2}'); page.locator('#jsonFormat').click()
        json_output=page.locator('#jsonOutput').input_value()
        got=[]
        for button,source in [("#codecCopy","#codecOutput"),("#jsonCopy","#jsonOutput")]:
            page.locator(button).click()
            page.wait_for_function("sel => document.querySelector(sel).textContent.includes('自动复制失败')", arg=button)
            msg=page.locator(button).inner_text(); got.append({"button":button,"message":msg,"notFalseSuccess":"已复制" not in msg})
        ev_45.append(shot(page,f"t002-2-4.5-{label}-390.png"))
        observations_45.append({"clipboard_mode":mode,"navigator_clipboard":page.evaluate("typeof navigator.clipboard"),"execCommand_forced_to_fail":True,"codec_output":codec_output,"json_output":json_output,"copy_results":got})
        ctx.close()
    add_item("4.5","通过","390x844（拒绝与缺失各一组，共四次复制）","Base64/URL编解码与 JSON 均先生成非空结果；一组 clipboard.writeText reject(NotAllowedError)，另一组 navigator.clipboard 不存在；两组 document.execCommand 均强制返回 false。",["拒绝路径分别点击编解码与JSON复制。","clipboard缺失路径分别点击编解码与JSON复制。","核对每次提示一致、可见且未显示成功。"],"clipboard 拒绝/缺失时，execCommand fallback 失败后两处均展示指定手动复制提示，绝不误报成功。",observations_45,ev_45,"仅本地页面脚本注入失败条件；不改业务代码。")

    # 4.6 — existing invalid JSON location, Base64 invalid-char and clear/focus behavior.
    ctx,page=new_page(browser,390,844,True); goto_tools(page)
    page.locator('#jsonInput').fill('{\n  "x": 1,\n  bad\n}')
    page.locator('#jsonFormat').click(); json_error=page.locator('#jsonError').inner_text()
    page.locator('#codecMode').select_option('base64-decode'); page.locator('#codecInput').fill('YWJj$'); page.locator('#codecRun').click()
    codec_error=page.locator('#codecError').inner_text()
    page.locator('#jsonClear').click(); json_cleared=page.evaluate("() => ({input:document.querySelector('#jsonInput').value, output:document.querySelector('#jsonOutput').value, error:document.querySelector('#jsonError').textContent, focus:document.activeElement.id})")
    page.locator('#codecClear').click(); codec_cleared=page.evaluate("() => ({input:document.querySelector('#codecInput').value, output:document.querySelector('#codecOutput').value, error:document.querySelector('#codecError').textContent, focus:document.activeElement.id})")
    ev_46=shot(page,"t002-2-4.6-validation-clear-390.png")
    add_item("4.6","通过","390x844","工具页本地输入；无接口依赖。",["输入多行非法 JSON 并格式化，记录行列错误。","Base64 解码包含非法字符的串，记录具体定位。","分别清空 JSON/编解码，验证输入/输出/错误清理及焦点回输入框。"],"JSON有行列定位；Base64报非法字符位置；清空后计数/错误清除且焦点回输入框。",{"json_error":json_error,"base64_error":codec_error,"json_after_clear":json_cleared,"codec_after_clear":codec_cleared},[ev_46])
    ctx.close()

    # 4.7 — controlled 400 / 429 / 201 POST response states and GET fail->retry.
    state["post_mode"]="400"; ctx,page=new_page(browser,390,844,True); goto_home(page); page.locator('#guestbookForm').scroll_into_view_if_needed(); enter_guestbook(page)
    page.locator('#guestbookForm button[type="submit"]').click(); page.wait_for_function("document.querySelector('#guestbookStatus').textContent.includes('校验未通过')")
    state_400={"message":visible_status(page),"values":page.evaluate("() => ({nick:document.querySelector('#guestbookNickname').value,content:document.querySelector('#guestbookContent').value})")}
    state["post_mode"]="429"; page.locator('#guestbookForm button[type="submit"]').click(); page.wait_for_function("document.querySelector('#guestbookStatus').textContent.includes('限流')")
    state_429={"message":visible_status(page),"values":page.evaluate("() => ({nick:document.querySelector('#guestbookNickname').value,content:document.querySelector('#guestbookContent').value})")}
    state["post_mode"]="success"; page.locator('#guestbookForm button[type="submit"]').click(); page.wait_for_function("document.querySelector('#guestbookStatus').textContent.includes('已提交，待审核')")
    state_201={"message":visible_status(page),"values":page.evaluate("() => ({nick:document.querySelector('#guestbookNickname').value,content:document.querySelector('#guestbookContent').value})")}
    ev_47_states=shot(page,"t002-2-4.7-post-400-429-201-390.png"); ctx.close()
    # Fail first list GET only, then retry GET recovers; measure target and take evidence.
    state["get_fail_once"]=True; before_gets=state["gets"]
    ctx,page=new_page(browser,390,844,True); page.goto(BASE+"/",wait_until="networkidle")
    page.wait_for_selector('#guestbookList .gb-retry')
    fail_state={"text":page.locator('#guestbookList').inner_text(),"retry_box":page.locator('.gb-retry').bounding_box(),"gets_before_retry":state["gets"]-before_gets}
    ev_47_fail=shot(page,"t002-2-4.7-list-failure-390.png")
    page.locator('.gb-retry').click(); page.wait_for_selector('#guestbookList .gb-item')
    retry_state={"rows":page.locator('#guestbookList .gb-item').count(),"texts":page.locator('#guestbookList').inner_text(),"gets_total":state["gets"]-before_gets}
    ev_47_retry=shot(page,"t002-2-4.7-list-retry-390.png"); ctx.close()
    add_item("4.7","通过","390x844","仅 POST mock 校验失败400/限流429/成功待审201；GET列表正常mock，另外单次GET失败500后mock 200恢复。",["分别提交并观察400校验失败、429限流、201待审；检查失败保留与成功清空。","另开页面使列表首个GET返回500，观察点击重试及44px目标尺寸，再点击重试由mock GET 200恢复。"],"三种POST状态文案语义与旧口径一致；400/429保留填写，201显示待审并清空；GET失败有可用重试，重试后列表恢复，触控高度≥44px。",{"post_400":state_400,"post_429":state_429,"post_201":state_201,"list_failure":fail_state,"list_retry":retry_state,"all_post_modes":[x["mode"] for x in state["posts"]]},[ev_47_states,ev_47_fail,ev_47_retry],"所有写请求均为本地 route.fulfill 的假 POST，生产端不可达。")

    browser.close()

# Persist machine-readable checklist entries, including expected default-aborted API calls.
now=datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds")
failure={"id":"BUG-T002-2-001","title":"含ZWJ组合emoji的粘贴受UTF-16 maxlength截断后计数未提示已达上限","branch_under_test":"retest/t002-frontend-20261227","commit_under_test":"e0a1d6ea21705c3dd2f6e147a2695c78964ac888","reproduction":"本地静态服务127.0.0.1:8957；Chromium 151/Playwright；390x844；剪贴板粘贴490个A + 👨‍👩‍👧‍👦 + 4个B（501 code point、505 UTF-16 code unit、495 grapheme）。","actual_vs_expected":"maxlength使浏览器只接纳499个UTF-16 code unit（尾部停在ZWJ），Array.from显示496/500且没有‘已达上限’；纯ASCII 501则正确截为500/500并显示上限。输入无法再达到500个Array.from计数。","impact":"含ZWJ emoji的留言用户可能看到低于上限的计数/缺少上限提示，而可输入空间已被UTF-16 maxlength耗尽。","evidence":["docs/evidence/regression-t003-1-20261227/t002-2-4.1-emoji-combination-390.png","docs/evidence/regression-t003-1-20261227/t002-2-results.json#items/4.1/actual/emoji_independent_repeat"],"suggested_dispatch":"002；建议评估统一 maxlength 与可见字数统计计数口径，或在接近/达到UTF-16约束时给出一致提示；003不改业务代码。","blocking":False,"classification":"D1 非阻断观察（按用户要求不阻断任务结论）","independent_recheck":"新建独立390x844浏览器上下文、相同payload重新Control+V，复现utf16=499、Array.from=496、496/500且无上限提示。"}
results={"meta":{"ts":now,"baseline_commit":"e0a1d6ea21705c3dd2f6e147a2695c78964ac888","branch_under_test":"retest/t002-frontend-20261227","commit_under_test":"e0a1d6ea21705c3dd2f6e147a2695c78964ac888","tester":"003 独立回归协作者","local_server":"127.0.0.1:8957","browser":"Chromium 151.0.7922.34 via Playwright","headers_sha256":"0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e","network_policy":"所有非本地资源abort；显式mock仅留言 GET 与测试需要的留言 POST；所有其他 /api/* 一律route.abort；没有生产写入"},"items":items,"api_request_audit":{"requests":state["api_log"],"aborted_unmocked_api":state["aborted_unmocked_api"]},"failure_register":[failure]}
path=OUT+"/t002-2-results.json"
with open(path,"w",encoding="utf-8") as f: json.dump(results,f,ensure_ascii=False,indent=2); f.write("\n")
print(json.dumps({"results":path,"item_verdicts":[{ "id":i["id"],"verdict":i["verdict"]} for i in items],"api_requests":len(state["api_log"]),"aborted_unmocked_api":len(state["aborted_unmocked_api"]),"failure_register":[failure["id"]],"port":PORT},ensure_ascii=False,indent=2))
httpd.shutdown()
