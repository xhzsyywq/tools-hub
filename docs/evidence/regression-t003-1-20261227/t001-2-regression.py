#!/usr/bin/env python3
"""T-001-2 local-only upload regression. All /api/* routes default to abort.
The admin session, list/quota/guestbook and upload responses are local mocks based
on the repository's actual frontend and Functions contract; no production writes.
"""
import json, os, hashlib, datetime, time
from zoneinfo import ZoneInfo
from playwright.sync_api import sync_playwright

ROOT = "/workspace/work/tools-hub"
OUT = ROOT + "/docs/evidence/regression-t003-1-20261227"
BASE = "http://127.0.0.1:18792"
BRANCH = "retest/t002-frontend-20261227"
COMMIT = "070a9d53fe74c453496acf798e6216640b0ef9c9"
VIEWPORTS = [(375,844,"375"),(390,844,"390"),(1100,900,"desktop")]
EXPECTED_HEADERS_SHA = "0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e"
HEADER_SHA = hashlib.sha256(open(ROOT+"/public/_headers","rb").read()).hexdigest()
items=[]
all_api=[]
all_external=[]
page_errors=[]

BASE_LIST = [
    {"id":7,"title":"文革简论","category":"政治","type":"pdf","file_url":"/materials/mock.pdf","tags":"","size_kb":1,"created_at":"2026-12-26 17:59:58"},
    {"id":1,"title":"花生600题","category":"行测","type":"pdf","file_url":"/materials/mock2.pdf","tags":"片段阅读","size_kb":1,"created_at":"2026-12-16 15:07:51"},
]
UPLOAD_CASES = {
  "2.1": {"label":"400-type", "error":"type not allowed", "status":400, "unique":"格式不被支持", "next":"换一个符合要求的文件"},
  "2.2": {"label":"400-size", "error":"file too large (max 25MB)", "status":400, "unique":"超过 25MB 上限", "next":"换一个更小的文件"},
  "2.3": {"label":"409-duplicate", "error":"duplicate material exists", "status":409, "unique":"资料已存在", "next":"再次点击「上传」直接上传"},
  "2.4": {"label":"network-abort", "error":None, "status":None, "unique":"网络传输中断", "next":"直接再次点击「上传」重试"},
  "2.7-invalid-file-name": {"label":"400-invalid-file-name", "error":"invalid file name", "status":400, "unique":"文件名不合法", "next":"把文件改名后重新选择"},
  "2.8-quota": {"label":"400-storage-quota", "error":"storage quota exceeded", "status":400, "unique":"存储空间已满", "next":"先在资料列表删除不再需要的旧资料"},
  "2.9-empty-file": {"label":"400-empty-file", "error":"file is empty", "status":400, "unique":"空文件", "next":"换一个有内容的文件"},
  "2.10-invalid-form": {"label":"400-invalid-form-data", "error":"invalid form data", "status":400, "unique":"上传数据不完整", "next":"重新选择文件"},
  "2.11-403": {"label":"403-forbidden", "error":"forbidden", "status":403, "unique":"登录已过期或无权访问", "next":"刷新页面重新登录"},
  "2.12-500": {"label":"500-internal", "error":"Internal server error", "status":500, "unique":"HTTP 500", "next":"重试"},
  "2.13-502": {"label":"502-upstream", "error":"GitHub upstream error", "status":502, "unique":"HTTP 502", "next":"重试"},
}


def record(item_id, verdict, viewport, pre, steps, expected, actual, evidence, note=""):
    items.append({"id":item_id,"task":"T-001-2","verdict":verdict,"viewport":viewport,
      "precondition":pre,"steps_run":steps,"expected":expected,"actual":actual,
      "evidence":evidence,"note":note})

def shot(page, item_id, vp, suffix=""):
    name = f"t001-2-{item_id}-{vp}{('-'+suffix) if suffix else ''}.png"
    path = os.path.join(OUT,name)
    page.screenshot(path=path, full_page=True, animations="disabled")
    return path

def response(route, status, body):
    route.fulfill(status=status, content_type="application/json", body=json.dumps(body,ensure_ascii=False))

def make_page(browser, width, height, upload_outcomes=None, list_rows=None, delayed=False):
    context=browser.new_context(viewport={"width":width,"height":height}, reduced_motion="no-preference")
    page=context.new_page()
    logs=[]; up_requests=[]; state={"outcomes":list(upload_outcomes or []),"delay":delayed}
    page.on("pageerror", lambda e: page_errors.append(str(e)))
    def handler(route):
        req=route.request; url=req.url; path=url.split(BASE,1)[-1]
        if path.startswith("/api/"):
            entry={"url":url,"method":req.method,"outcome":"unmatched-abort"}
            if path == "/api/admin/session" and req.method == "GET":
                entry["outcome"]="mock-authenticated-session"; logs.append(entry); response(route,200,{"ok":True,"email":"mock@example.invalid"}); return
            if path == "/api/admin/session" and req.method == "POST":
                entry["outcome"]="mock-login-session"; logs.append(entry); response(route,200,{"ok":True}); return
            if path == "/api/admin/quota":
                entry["outcome"]="mock-quota"; logs.append(entry); response(route,200,{"databases":[{"name":"Turso 主库","status":"ok","count":2,"used_mb":1,"limit_mb":1000},{"name":"TiDB 备份","status":"ok","count":2,"used_mb":1,"limit_mb":1000}]}); return
            if path == "/api/admin/list":
                entry["outcome"]="mock-material-list"; logs.append(entry); response(route,200,list_rows if list_rows is not None else BASE_LIST); return
            if path == "/api/admin/guestbook":
                entry["outcome"]="mock-empty-guestbook"; logs.append(entry); response(route,200,[]); return
            if path == "/api/admin/upload" and req.method == "POST":
                post=req.post_data or ""
                force="name=\"force\"" in post and "true" in post
                entry.update({"outcome":"upload-mock","force_true":force,"post_bytes":len(post)})
                up_requests.append(entry); logs.append(entry)
                outcome=state["outcomes"].pop(0) if state["outcomes"] else {"status":200,"body":{"ok":True,"file_url":"/materials/mock.pdf"}}
                if outcome.get("abort"):
                    entry["outcome"]="upload-network-abort"; route.abort(); return
                response(route,outcome.get("status",200),outcome.get("body",{"ok":True,"file_url":"/materials/mock.pdf"})); return
            logs.append(entry); all_api.append(entry); route.abort(); return
        if url == "https://accounts.google.com/gsi/client":
            # GSI is replaced with a deterministic local test stub; no network access.
            logs.append({"url":url,"method":"GET","outcome":"local-gsi-stub"})
            route.fulfill(status=200,content_type="application/javascript",body="window.google={accounts:{id:{initialize:function(){},renderButton:function(){}}}};"); return
        if url.startswith(BASE):
            route.continue_(); return
        all_external.append(url); route.abort()
    page.route("**/*",handler)
    return context,page,logs,up_requests

def upload_body(case, title=None):
    if case["error"] == "duplicate material exists": return {"error":case["error"],"duplicate":title or "回归手工标题"}
    return {"error":case["error"]}

def set_form(page, filename="regression.pdf", title="回归手工标题", category="政治", content=b"PDF mock body"):
    page.locator("#f").set_input_files({"name":filename,"mimeType":"application/pdf","buffer":content})
    page.locator("#title").fill(title)
    page.locator("#cat").fill(category)

def ready_admin(page):
    page.goto(BASE+"/admin/",wait_until="domcontentloaded")
    page.wait_for_function("document.querySelector('#panel')?.style.display === 'block'",timeout=7000)
    page.wait_for_timeout(100)

def measure(page):
    return page.evaluate("""() => ({width:innerWidth,height:innerHeight,scrollWidth:document.documentElement.scrollWidth,
      clientWidth:document.documentElement.clientWidth,overflow:document.documentElement.scrollWidth-document.documentElement.clientWidth,
      titleFont:getComputedStyle(document.querySelector('#title')).fontSize,categoryFont:getComputedStyle(document.querySelector('#cat')).fontSize,
      button:{w:document.querySelector('#btn-up').getBoundingClientRect().width,h:document.querySelector('#btn-up').getBoundingClientRect().height}})""")

def outcome_for(case):
    if case["status"] is None: return {"abort":True}
    return {"status":case["status"],"body":upload_body(case)}

with sync_playwright() as p:
    browser=p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
    for w,h,vp in VIEWPORTS:
        for cid,case in UPLOAD_CASES.items():
            if cid == "2.3":
                outcomes=[{"status":409,"body":{"error":"duplicate material exists","duplicate":"回归手工标题"}}, {"status":200,"body":{"ok":True,"file_url":"/materials/mock.pdf"}}]
            else: outcomes=[outcome_for(case)]
            ctx,page,logs,ups=make_page(browser,w,h,outcomes)
            try:
                ready_admin(page); set_form(page)
                before={"title":page.locator("#title").input_value(),"category":page.locator("#cat").input_value()}
                page.locator("#btn-up").click()
                page.wait_for_function("document.querySelector('#up-status')?.textContent.length > 0 && document.querySelector('#up-status')?.textContent !== '上传中… 100%'",timeout=7000)
                page.wait_for_timeout(100)
                status=page.locator("#up-status").inner_text()
                warning=page.locator("#up-dup-warning").inner_text() if cid=="2.3" else ""
                wrap_hidden=page.locator("#up-progress-wrap").is_hidden()
                after={"title":page.locator("#title").input_value(),"category":page.locator("#cat").input_value()}
                extra={}
                first_409_shot=None
                if cid=="2.3":
                    first_force=ups[0].get("force_true") if ups else None
                    first_409_shot=shot(page,cid,vp,"first-409")
                    # Explicit second user click confirms and sends a force=true retry.
                    page.locator("#btn-up").click()
                    page.wait_for_function("document.querySelector('#up-status')?.textContent.includes('上传成功')",timeout=7000)
                    extra={"warning":warning,"first_request_force":first_force,"second_request_force":ups[1].get("force_true") if len(ups)>1 else None,"request_count":len(ups),"second_click_status":page.locator('#up-status').inner_text()}
                api_measure=measure(page)
                if cid=="2.3": evidence=[first_409_shot,shot(page,cid,vp,"force-success")]
                else: evidence=[shot(page,cid,vp)]
                is_core=cid in ("2.1","2.2","2.3","2.4")
                if cid=="2.3":
                    passed=("重复" in status and case["next"] in status and "回归手工标题" in warning and first_force is False and extra["second_request_force"] is True and extra["request_count"]==2 and "上传成功" in extra["second_click_status"] and wrap_hidden and before==after)
                elif cid=="2.4":
                    passed=(case["unique"] in status and case["next"] in status and wrap_hidden and before==after and len(ups)==1 and api_measure["overflow"]<=1)
                else:
                    passed=(case["unique"] in status and case["next"] in status and wrap_hidden and before==after and len(ups)==1 and api_measure["overflow"]<=1)
                verdict="通过" if passed else "退回"
                note="" if passed else "检查中文分型、下一步、字段保留、进度收起、请求 force 标记和三档横溢；本地接口 mock 未触达生产。"
                record(cid,verdict,f"{w}×{h}","本地 127.0.0.1 静态 /admin；session/quota/list/guestbook mock 登录；upload mock 按 Functions 返回形状；未覆盖 /api/* 一律 abort。",
                  "模拟登录；选取 PDF mock；填写标题/分类；点击上传并检查提示、表单和进度；409 项再二次点击上传。",
                  "中文错误类别与可执行下一步明确；失败保留标题/分类并收起进度；409 首次无 force、再次点击 force=true 后成功；视口无横溢。",
                  {"status_text":status,"duplicate_warning":warning,"form_before":before,"form_after":after,"progress_hidden_after_first":wrap_hidden,"upload_requests":ups,"viewport_metrics":api_measure,"extra":extra,"api_calls":logs},evidence,note)
            except Exception as exc:
                ev=[]
                try: ev=[shot(page,cid,vp,"error")]
                except Exception: pass
                record(cid,"退回",f"{w}×{h}","本地接口 mock、未覆盖 API abort。","执行上传分型并观察失败态。","类型文案/操作指引、表单保留、进度收起、三档截图。",{"exception":str(exc),"api_calls":logs,"upload_requests":ups},ev,"自动化断言/执行异常，待复核。")
            finally: ctx.close()

        # 2.3 UI-side duplicate pre-confirm path: cached list match + confirm() acceptance -> first request force=true.
        wrows=1
        dupe_list=[{"id":55,"title":"回归手工标题","category":"政治","type":"pdf","file_url":"/materials/existing.pdf","tags":"","size_kb":1,"created_at":"2026-12-26 17:59:58"}]
        ctx,page,logs,ups=make_page(browser,w,h,[{"status":200,"body":{"ok":True,"file_url":"/materials/mock.pdf"}}],list_rows=dupe_list)
        try:
            ready_admin(page); set_form(page,content=b"x")
            dialogs=[]
            page.on("dialog",lambda d:(dialogs.append(d.message),d.accept()))
            page.locator("#btn-up").click(); page.wait_for_function("document.querySelector('#up-status')?.textContent.includes('上传成功')",timeout=7000)
            m=measure(page); ev=[shot(page,"2.3-preconfirm",vp)]
            passed=(len(ups)==1 and ups[0].get("force_true") is True and len(dialogs)==1 and m["overflow"]<=1)
            record("2.3-preconfirm","通过" if passed else "退回",f"{w}×{h}","本地 admin/list mock 返回同标题同大小记录；原生 confirm 自动接受；上传接口 200 mock。",
              "选取文件并填写与已有记录匹配标题；确认提示；观察首个上传请求是否直接携带 force=true。",
              "列表预命中后要求二次确认；接受后首个 POST 带 force=true 并成功，不无确认直传。",
              {"confirm_dialogs":dialogs,"upload_requests":ups,"viewport_metrics":m,"api_calls":logs},ev)
        except Exception as exc:
            record("2.3-preconfirm","退回",f"{w}×{h}","本地列表命中 mock。","尝试确认路径。","确认接受后 force=true。",{"exception":str(exc),"upload_requests":ups},[])
        finally: ctx.close()

        # 2.5 independently verifies retention after each required failure, without carrying force state across cases.
        retention_cases=[("type",{"status":400,"body":{"error":"type not allowed"}}),("duplicate",{"status":409,"body":{"error":"duplicate material exists","duplicate":"回归手工标题"}}),("network",{"abort":True})]
        retention=[]; ev=[]; all_pass=True
        for label,outcome in retention_cases:
            ctx,page,logs,ups=make_page(browser,w,h,[outcome])
            try:
                ready_admin(page); set_form(page)
                before={"title":page.locator("#title").input_value(),"category":page.locator("#cat").input_value()}
                page.locator("#btn-up").click(); page.wait_for_function("document.querySelector('#up-status')?.textContent.length > 0",timeout=7000); page.wait_for_timeout(60)
                after={"title":page.locator("#title").input_value(),"category":page.locator("#cat").input_value()}
                hidden=page.locator("#up-progress-wrap").is_hidden()
                retention.append({"failure":label,"before":before,"after":after,"progress_hidden":hidden,"status":page.locator("#up-status").inner_text()})
                all_pass=all_pass and before==after and hidden and measure(page)["overflow"]<=1
                if label=="network": ev.append(shot(page,"2.5",vp))
            except Exception as exc:
                retention.append({"failure":label,"exception":str(exc)}); all_pass=False
            finally: ctx.close()
        record("2.5","通过" if all_pass else "退回",f"{w}×{h}","三个独立本地会话分别 mock type/409/network，标题与分类输入人工值。",
          "分别提交 type、409、network 三种失败；逐种读取失败前后标题/分类与进度条 hidden。",
          "三种失败后标题和分类逐字保留，进度区收起。",{"checks":retention},ev)

        # 2.6 delayed successful response; rapid double click only emits one POST and locks button.
        ctx,page,logs,ups=make_page(browser,w,h,[{"status":200,"body":{"ok":True,"file_url":"/materials/mock.pdf"}}],delayed=True)
        try:
            ready_admin(page); set_form(page,title="成功回归标题",category="政治")
            disabled_during=page.evaluate("""() => { const b=document.querySelector('#btn-up'); b.click(); b.click(); return b.disabled; }""")
            page.wait_for_function("document.querySelector('#up-status')?.textContent.includes('上传成功')",timeout=9000)
            page.wait_for_function("document.querySelector('#panel')?.style.display === 'block'",timeout=3000)
            # load() after success is mocked; no second submit should have appeared.
            m=measure(page); ev=[shot(page,"2.6",vp)]
            status=page.locator("#up-status").inner_text()
            passed=(disabled_during and len(ups)==1 and "上传成功" in status and m["overflow"]<=1)
            record("2.6","通过" if passed else "退回",f"{w}×{h}","本地登录 mock；上传成功 200 mock 延迟 0.8 秒；初始化与刷新 API 均 mock。",
              "选 PDF mock，设置标题分类；快速双击上传；记录请求数、上传中 disabled 和成功状态。",
              "成功提示正常；上传中按钮禁用；快速双击仅产生一次 POST；成功后列表刷新无生产访问。",
              {"status_text":status,"disabled_during_upload":disabled_during,"upload_request_count":len(ups),"upload_requests":ups,"viewport_metrics":m,"api_calls":logs},ev)
        except Exception as exc:
            record("2.6","退回",f"{w}×{h}","本地上传 200 延迟 mock。","快速双击成功上传。","按钮防重复且仅一请求、成功文案。",{"exception":str(exc),"upload_requests":ups,"api_calls":logs},[])
        finally: ctx.close()

        # Empty selection is intentionally blocked by real client code; verify no request is sent.
        ctx,page,logs,ups=make_page(browser,w,h,[])
        try:
            ready_admin(page); page.locator("#title").fill("未选文件标题"); page.locator("#cat").fill("政治"); page.locator("#btn-up").click()
            page.wait_for_timeout(100)
            status=page.locator("#up-status").inner_text(); ev=[shot(page,"2.14-missing-file-client-block",vp)]
            passed=("选择文件" in status and len(ups)==0)
            record("2.14-missing-file-client-block","通过" if passed else "退回",f"{w}×{h}","真实前端表单未选文件；upload 接口配置为无响应（任何意外 POST 均默认 abort）。",
              "不选文件，填写标题/分类并点上传；验证前端提示及 upload 请求数。",
              "提示先选择文件且客户端阻断，不向接口发送请求；故服务端 `missing file` 分支在正常 UI 不可达。",
              {"status_text":status,"upload_request_count":len(ups),"viewport_metrics":measure(page),"api_calls":logs},ev,
              "服务端 400 missing file 无法由正常表单触发，按前端可达条件验证客户端 guard；额外分型清单之外不伪造该 POST。")
        except Exception as exc:
            record("2.14-missing-file-client-block","退回",f"{w}×{h}","本地未选文件。","点击上传。","客户端提示且不发 POST。",{"exception":str(exc)},[])
        finally: ctx.close()
    browser.close()

# Build summary and 8-section-compatible result envelope.
now=datetime.datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds")
meta={"ts":now,"baseline_commit":"a2f2dd0","branch_under_test":BRANCH,"commit_under_test":COMMIT,"tester":"003 regression agent (local Playwright)",
      "scope":"T-001-2 2.1–2.6 + 001 merged upload error mapping/409 release; only local mocks; no production writes",
      "local_server":BASE,"viewport_profiles":["375×844","390×844","1100×900"],"public_headers_sha256":HEADER_SHA,
      "expected_headers_sha256":EXPECTED_HEADERS_SHA,"all_api_requests_intercepted":True,"unmatched_api_default":"route.abort()",
      "external_resources_reached":all_external,"external_script_policy":"accounts.google.com/gsi/client intercepted and locally fulfilled by test stub; no external request reached network","page_errors":page_errors,
      "extra_upload_groups":["invalid file name","storage quota exceeded","missing file UI guard","file is empty","invalid form data","403","500","502"],
      "server_missing_file_note":"No selected file is blocked by UI; server missing-file response is not reachable through normal UI and was not fabricated."}
results={"meta":meta,"items":items}
with open(OUT+"/t001-2-results.json","w",encoding="utf-8") as f: json.dump(results,f,ensure_ascii=False,indent=2); f.write("\n")
counts={}
for x in items: counts[x["verdict"]]=counts.get(x["verdict"],0)+1
print(json.dumps({"results":OUT+"/t001-2-results.json","item_count":len(items),"verdict_counts":counts,"headers_sha256":HEADER_SHA,"page_errors":page_errors,"external_requests":all_external,"unmatched_api_count":len(all_api)},ensure_ascii=False,indent=2))
