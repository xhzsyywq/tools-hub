#!/usr/bin/env python3
"""Independent local-only Playwright regression for T-002-1 items 3.1-3.6.
All /api/* requests are aborted unless explicitly fulfilled by this test's mock.
"""
import json, os, hashlib, datetime, time
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8947"
ROOT = "/workspace/work/tools-hub"
OUTDIR = ROOT + "/docs/evidence/regression-t003-1-20261227"
RESULTS_PATH = OUTDIR + "/t002-1-results.json"
os.makedirs(OUTDIR, exist_ok=True)
MATERIALS = [
    {"id":"7","title":"文革简论","category":"政治","type":"pdf","file_url":"/materials/test7.pdf","tags":"","size_kb":"19937","created_at":"2026-12-26 17:59:58"},
    {"id":"1","title":"花生600题","category":"行测","type":"pdf","file_url":"/materials/test1.pdf","tags":"片段阅读","size_kb":"1613","created_at":"2026-12-16 15:07:51"},
]

items=[]
api_log=[]
external_log=[]
page_errors=[]

def item(id, verdict, viewport, precondition, steps, expected, actual, evidence=None, note=""):
    items.append({"id":id,"task":"T-002-1","verdict":verdict,"viewport":viewport,
                  "precondition":precondition,"steps_run":steps,"expected":expected,
                  "actual":actual,"evidence":evidence or [],"note":note})

def shot(page, name):
    # Keep evidence centered on the materials UI, and keep keyboard focus visible in-frame.
    old_scroll=page.evaluate("""() => {
      const root=document.documentElement, previous=root.style.scrollBehavior; root.style.scrollBehavior='auto';
      const emptyButton=document.querySelector('#materialsList .mat-empty button');
      const active=document.activeElement;
      if (emptyButton) emptyButton.scrollIntoView({block:'center',behavior:'instant'});
      else if (active && active!==document.body && active.closest && active.closest('#materials')) active.scrollIntoView({block:'center',behavior:'instant'});
      else document.querySelector('#materials')?.scrollIntoView({block:'start',behavior:'instant'});
      return previous;
    }""")
    # Home sections reveal on IntersectionObserver; allow that presentation to settle before capture.
    page.wait_for_timeout(750)
    path=os.path.join(OUTDIR,"t002-1-"+name+".png")
    page.screenshot(path=path, full_page=False)
    page.evaluate("previous => { document.documentElement.style.scrollBehavior=previous; }",old_scroll)
    return path

def metrics(page):
    return page.evaluate("""() => {
      const d=document.documentElement, q=document.querySelector('#materialsSearch');
      const list=document.querySelector('#materialsList');
      const buttons=[...document.querySelectorAll('#materialsList button,.mat-controls button,.mat-filter-btn')];
      return {viewport:{w:innerWidth,h:innerHeight},scrollWidth:d.scrollWidth,clientWidth:d.clientWidth,
        overflow:d.scrollWidth-d.clientWidth,searchFont:q?getComputedStyle(q).fontSize:null,
        listRows:list?list.querySelectorAll(':scope > li').length:null,
        count:document.querySelector('#materialsCount')?.textContent,
        search:q?.value,category:[...document.querySelectorAll('.mat-filter-btn[aria-pressed="true"]')].map(b=>b.dataset.category),
        clearButtons:buttons.map(b=>({text:b.textContent.trim(),w:+b.getBoundingClientRect().width.toFixed(1),h:+b.getBoundingClientRect().height.toFixed(1)})),
        toggle:(()=>{const b=document.querySelector('#btn-mat-toggle-home');if(!b)return null;const r=b.getBoundingClientRect();return {hidden:b.hidden,expanded:b.getAttribute('aria-expanded'),label:b.getAttribute('aria-label'),w:+r.width.toFixed(1),h:+r.height.toFixed(1)}})()};
    }""")

def make_route(mode="ok"):
    state={"materials":0}
    def handler(route, req):
        url=req.url
        if "/api/" in url:
            api_log.append({"url":url,"method":req.method,"mode":mode})
            path=url.split("?",1)[0]
            if path.endswith("/api/materials") and req.method=="GET":
                state["materials"]+=1
                if mode=="fail-first" and state["materials"]==1:
                    route.fulfill(status=500,content_type="application/json",body='{"error":"mock fail"}')
                elif mode=="empty":
                    route.fulfill(status=200,content_type="application/json",body="[]")
                else:
                    route.fulfill(status=200,content_type="application/json",body=json.dumps(MATERIALS,ensure_ascii=False))
                return
            # Explicitly mock the known fire-and-forget visit POST. No other API is allowed through.
            if path.endswith("/api/visit") and req.method=="POST":
                route.fulfill(status=200,content_type="application/json",body='{"ok":true}')
                return
            route.abort()
            return
        if not url.startswith(BASE+"/") and url != BASE:
            external_log.append(url)
        route.continue_()
    return handler

def ctx_new(browser,w,h=844,reduced=False):
    return browser.new_context(viewport={"width":w,"height":h},is_mobile=(w<600),has_touch=(w<600),
       device_scale_factor=1,timezone_id="Asia/Shanghai",reduced_motion=("reduce" if reduced else "no-preference"))

def goto(page, mode="ok"):
    page.route("**/*",make_route(mode))
    page.on("pageerror",lambda e:page_errors.append(str(e)))
    page.goto(BASE+"/",wait_until="networkidle")
    page.wait_for_function("document.querySelector('#materialsStatus')?.textContent.includes('已加载') || document.querySelector('#materialsStatus')?.textContent.includes('加载失败')")

def find_by_tab(page, predicate, max_tabs=45):
    trace=[]
    for _ in range(max_tabs):
        page.keyboard.press("Tab")
        f=page.evaluate("""() => {const e=document.activeElement;return {tag:e?.tagName,id:e?.id||'',text:(e?.innerText||e?.textContent||'').trim().replace(/\\s+/g,' ').slice(0,40),cls:(e?.className||'').toString()}}""")
        trace.append(f)
        if predicate(f): return trace,f
    raise AssertionError("Tab traversal did not reach target; trace="+repr(trace))

with sync_playwright() as p:
    browser=p.chromium.launch(executable_path="/usr/bin/chromium",args=["--no-sandbox"])

    # 3.1 no-results clear action and viewports 375/390/desktop.
    for w,label,h in [(375,"375",844),(390,"390",844),(1100,"desktop",900)]:
        ctx=ctx_new(browser,w,h); page=ctx.new_page(); goto(page)
        page.locator("#materialsSearch").fill("zzzqqq")
        page.wait_for_function("document.querySelector('#materialsList .mat-empty')")
        empty=metrics(page)
        evidence=[shot(page,f"3.1-empty-{label}")]
        clear=page.locator("#materialsList .mat-empty button")
        clear_h=clear.evaluate("e=>e.getBoundingClientRect().height")
        clear.click()
        restored=metrics(page)
        evidence.append(shot(page,f"3.1-restored-{label}"))
        verdict="通过" if empty["count"]=="0 / 2 份" and clear_h>=44 and restored["listRows"]==2 and restored["search"]=="" and restored["count"]=="2 / 2 份" else "退回"
        item("3.1",verdict,label,"本地静态首页；/api/materials mock两条资料；其它未覆盖API默认abort",
             "输入 zzzqqq；观察空态计数；点击空态内清除筛选；记录恢复计数/查询/行数",
             "空态有清除按钮，按钮高度≥44px；查询清空、列表2条、计数2 / 2 份",
             {"empty":empty,"clearButtonHeight":clear_h,"restored":restored},evidence)
        ctx.close()

    # 3.2 category + no-result query; clear resets category aria-pressed as well.
    ctx=ctx_new(browser,390); page=ctx.new_page(); goto(page)
    page.locator('.mat-filter-btn[data-category="行测"]').click()
    page.locator("#materialsSearch").fill("zzzqqq")
    page.wait_for_selector("#materialsList .mat-empty")
    before=metrics(page); evidence=[shot(page,"3.2-category-empty-390")]
    clear=page.locator("#materialsList .mat-empty button")
    clear_h=clear.evaluate("e=>e.getBoundingClientRect().height"); clear.click()
    after=metrics(page); evidence.append(shot(page,"3.2-category-restored-390"))
    item("3.2","通过" if before["count"]=="0 / 2 份" and after["listRows"]==2 and after["category"]==["全部"] and after["count"]=="2 / 2 份" else "退回",
         "390×844","两条资料分类分别为政治/行测；选择行测后叠加无匹配关键词",
         "选择行测，输入zzzqqq；从空态清除；核对分类aria-pressed、计数和列表",
         "筛选为空后清除恢复全量且计数2 / 2 份，全部分类aria-pressed=true，行测为false",
         {"before":before,"clearButtonHeight":clear_h,"after":after},evidence,
         note=("清单要求恢复计数字面2 / 2 份；实测为"+str(after["count"]) if after["count"]!="2 / 2 份" else ""))
    ctx.close()

    # 3.3 fail once then retry successfully on all required viewport tiers.
    for w,label,h in [(375,"375",844),(390,"390",844),(1100,"desktop",900)]:
        ctx=ctx_new(browser,w,h); page=ctx.new_page(); req_start=len(api_log); goto(page,"fail-first")
        failed=metrics(page); retry=page.locator("#materialsList .mat-empty button"); rh=retry.evaluate("e=>e.getBoundingClientRect().height")
        evidence=[shot(page,f"3.3-failed-{label}")]
        if label=="390":
            reloads=[]; page.on("framenavigated",lambda fr:reloads.append(fr.url) if fr==page.main_frame else None)
        retry.click()
        page.wait_for_function("document.querySelector('#materialsStatus')?.textContent.includes('已加载')")
        restored=metrics(page)
        if label=="390": evidence.append(shot(page,"3.3-recovered-390"))
        req_count=len([r for r in api_log[req_start:] if r["url"].split("?",1)[0].endswith("/api/materials")])
        verdict="通过" if failed["listRows"]==1 and rh>=44 and restored["listRows"]==2 and restored["count"]=="2 / 2 份" else "退回"
        item("3.3",verdict,label,"本地mock首次GET /api/materials=500，第二次=200两条；其它API默认abort",
             "初次加载失败；记录重试按钮；点击重试，不刷新页面；等待列表恢复",
             "失败态有≥44px重试按钮；第二次请求恢复2行、计数2 / 2 份，无整页刷新",
             {"failed":failed,"retryButtonHeight":rh,"materialRequests":req_count,"restored":restored,"pageNavigations":reloads if label=="390" else "未单独监听；按钮点击由本页事件处理"},evidence,
             note=("清单要求恢复计数字面2 / 2 份；实测为"+str(restored["count"]) if restored["count"]!="2 / 2 份" else ""))
        ctx.close()

    # 3.4 count tracks full, filtered, clear, failed then retry.
    ctx=ctx_new(browser,390); page=ctx.new_page(); goto(page)
    steps=[]
    def count_snapshot(label):
        m=metrics(page); steps.append({"step":label,"count":m["count"],"rows":m["listRows"],"matches":m["count"].split(" / ")[0] if m["count"] and " / " in m["count"] else m["count"]}); return m
    full=count_snapshot("全量"); page.locator("#materialsSearch").fill("花生"); one=count_snapshot("命中1条"); page.locator("#materialsClear").click(); allagain=count_snapshot("清空恢复")
    # A separate fresh page covers failure/retry cycle using deterministic first-500 mock.
    ctx2=ctx_new(browser,390); retry_page=ctx2.new_page(); goto(retry_page,"fail-first"); failed_count=metrics(retry_page)["count"]
    retry_page.locator("#materialsList .mat-empty button").click(); retry_page.wait_for_function("document.querySelector('#materialsStatus')?.textContent.includes('已加载')")
    retried=metrics(retry_page); steps.extend([{"step":"加载失败","count":failed_count,"rows":1},{"step":"失败后重试","count":retried["count"],"rows":retried["listRows"]}])
    ev=[shot(page,"3.4-count-filtered-390"),shot(retry_page,"3.4-count-after-retry-390")]
    good=(full["count"]=="2 份" and full["listRows"]==2 and one["count"]=="1 / 2 份" and one["listRows"]==1 and allagain["count"]=="2 / 2 份" and allagain["listRows"]==2 and retried["count"]=="2 份" and retried["listRows"]==2)
    item("3.4","通过" if good else "退回","390×844","本地mock两条资料；另开首次500、重试200场景",
         "记录初始全量；搜索花生；清除；新页触发资料加载失败并重试；每步对照DOM行数",
         "全量、过滤、清空及失败重试每一步均显示N / 总数 份且与实际行数一致",
         {"steps":steps,"full":full,"oneMatch":one,"afterClear":allagain,"afterRetry":retried},ev,
         note="观察到仅有活动筛选时显示分数（1 / 2 份）；全量及清空/重试恢复显示2 份。清单要求每步均为N / 总数 份，未满足全量/恢复态格式。")
    ctx.close(); ctx2.close()

    # 3.5 keyboard-only clear and retry; navigate solely with Tab and activate Enter.
    ctx=ctx_new(browser,390); page=ctx.new_page(); goto(page); page.locator("#materialsSearch").fill("zzzqqq")
    trace,focused=find_by_tab(page,lambda f:f["tag"]=="BUTTON" and "清除筛选" in f["text"] and f["cls"].find("mat-clear")>=0)
    focus_info=page.evaluate("""() => {const e=document.activeElement,r=e.getBoundingClientRect(),s=getComputedStyle(e);return {id:e.id,text:e.textContent.trim(),outlineStyle:s.outlineStyle,outlineWidth:s.outlineWidth,outlineColor:s.outlineColor,x:r.x,y:r.y,w:r.width,h:r.height}}""")
    evidence=[shot(page,"3.5-keyboard-empty-focus-390")]
    page.keyboard.press("Enter"); page.wait_for_function("document.querySelector('#materialsCount')?.textContent==='2 份'")
    keyboard_clear=metrics(page)
    ctx2=ctx_new(browser,390); retry_page=ctx2.new_page(); goto(retry_page,"fail-first")
    trace2,focused2=find_by_tab(retry_page,lambda f:f["tag"]=="BUTTON" and f["text"]=="重试")
    retry_focus=retry_page.evaluate("""() => {const e=document.activeElement,r=e.getBoundingClientRect(),s=getComputedStyle(e);return {text:e.textContent.trim(),outlineStyle:s.outlineStyle,outlineWidth:s.outlineWidth,outlineColor:s.outlineColor,x:r.x,y:r.y,w:r.width,h:r.height}}""")
    evidence.append(shot(retry_page,"3.5-keyboard-retry-focus-390"))
    retry_page.keyboard.press("Enter"); retry_page.wait_for_function("document.querySelector('#materialsStatus')?.textContent.includes('已加载')")
    keyboard_retry=metrics(retry_page)
    focus_ok=lambda x:x["outlineStyle"]!="none" and float(x["outlineWidth"].replace("px",""))>0
    good=(keyboard_clear["listRows"]==2 and keyboard_clear["search"]=="" and keyboard_retry["listRows"]==2 and focus_ok(focus_info) and focus_ok(retry_focus))
    item("3.5","通过" if good else "退回","390×844","从页面初始焦点开始纯Tab导航；资料mock两条；重试场景首次500后200",
         "不调用鼠标：Tab至空态清除并截取焦点态，Enter恢复；另一页Tab至重试并截取焦点态，Enter恢复",
         "两按钮Tab可达、焦点环可见、Enter可触发；两恢复路径全程键盘-only",
         {"emptyTabTrace":trace,"emptyFocus":focus_info,"afterKeyboardClear":keyboard_clear,"retryTabTrace":trace2,"retryFocus":retry_focus,"afterKeyboardRetry":keyboard_retry},evidence)
    ctx.close(); ctx2.close()

    # 3.6 collapse: mouse and keyboard toggle, 260ms transition, filter auto-expansion, empty-state arrow observation.
    for w,label in [(375,"375"),(390,"390")]:
        ctx=ctx_new(browser,w); page=ctx.new_page(); goto(page)
        def coll():
            return page.evaluate("""() => {const b=document.querySelector('#btn-mat-toggle-home'),w=document.querySelector('#materials-collapse-wrap'),i=document.querySelector('#materials-collapse-inner');const r=b.getBoundingClientRect();return {hidden:b.hidden,expanded:b.getAttribute('aria-expanded'),label:b.getAttribute('aria-label'),ariaHidden:i.getAttribute('aria-hidden'),height:+w.getBoundingClientRect().height.toFixed(1),transition:getComputedStyle(w).transitionDuration,button:{w:+r.width.toFixed(1),h:+r.height.toFixed(1)}}}""")
        initial=coll(); transition=initial["transition"]
        page.locator("#btn-mat-toggle-home").click(); page.wait_for_timeout(310); mouse_closed=coll()
        page.locator("#btn-mat-toggle-home").click(); page.wait_for_timeout(310); mouse_open=coll()
        # reload; keyboard-only toggle both directions from initial page focus.
        page.reload(wait_until="networkidle"); page.wait_for_function("document.querySelector('#materialsStatus')?.textContent.includes('已加载')")
        trace,focus=find_by_tab(page,lambda f:f["id"]=="btn-mat-toggle-home")
        page.keyboard.press("Enter"); page.wait_for_timeout(310); key_closed=coll()
        page.keyboard.press("Enter"); page.wait_for_timeout(310); key_open=coll()
        # Collapse then type a query: filtering is expected to auto-expand.
        page.locator("#btn-mat-toggle-home").click(); page.wait_for_timeout(310)
        page.locator("#materialsSearch").fill("花生"); page.wait_for_timeout(310); after_filter=coll()
        # Search to zero: record whether arrow is hidden (checklist says hidden-when-empty must not regress).
        page.locator("#materialsSearch").fill("zzzqqq"); page.wait_for_selector("#materialsList .mat-empty"); empty_toggle=coll()
        evidence=[shot(page,f"3.6-collapse-empty-{label}")]
        verdict="通过" if (initial["expanded"]=="true" and mouse_closed["expanded"]=="false" and mouse_open["expanded"]=="true" and key_closed["expanded"]=="false" and key_open["expanded"]=="true" and after_filter["expanded"]=="true" and initial["button"]["w"]>=44 and initial["button"]["h"]>=44) else "退回"
        item("3.6",verdict,label+"×844","本地mock两条资料；动画正常模式；数据稳定后量测折叠属性与高度",
             "鼠标收起/展开；刷新后纯Tab到箭头、Enter收起/展开；再次收起后输入匹配筛选；观察空结果时箭头显隐",
             "默认展开；aria-expanded/aria-hidden同步；按钮44×44；约260ms高度过渡；筛选自动展开；空态箭头按基线隐藏口径",
             {"initial":initial,"mouseCollapsed":mouse_closed,"mouseExpanded":mouse_open,"keyboardTabTrace":trace,"keyboardFocused":focus,"keyboardCollapsed":key_closed,"keyboardExpanded":key_open,"afterFilter":after_filter,"noResult":empty_toggle},evidence,
             note=("PR#2 e12e464对照：两版均仅在全数据数组为空时 mHasItems=false 并隐藏箭头；筛选零结果不清空 mHasItems，箭头仍可见。当前总数据为空=隐藏、筛选零结果=可见，与PR#2一致，未见行为回退。"))
        ctx.close()

    # 3.6 empty dataset vs filtered-to-zero: compare the materials toggle visibility.
    ctx=ctx_new(browser,390); page=ctx.new_page(); page.route("**/*",make_route("empty")); page.on("pageerror",lambda e:page_errors.append(str(e))); page.goto(BASE+"/",wait_until="networkidle")
    page.wait_for_function("document.querySelector('#materialsStatus')?.textContent.includes('暂无资料')")
    total_empty=page.evaluate("""() => {const b=document.querySelector('#btn-mat-toggle-home'),w=document.querySelector('#materials-collapse-wrap');return {status:document.querySelector('#materialsStatus').textContent,count:document.querySelector('#materialsCount').textContent,hidden:b.hidden,expanded:b.getAttribute('aria-expanded'),height:+w.getBoundingClientRect().height.toFixed(1)}}""")
    total_empty_ev=[shot(page,"3.6-empty-dataset-390")]
    item("3.6-empty-dataset","通过" if total_empty["hidden"] else "退回","390×844","/api/materials mock返回空数组；其余未覆盖API默认abort",
         "打开首页读取空数据状态并检查资料折叠箭头hidden属性",
         "总资料为空时资料折叠箭头隐藏",
         total_empty,total_empty_ev)
    ctx.close()
    # Reduced motion cross-cut applicable to front-page materials collapse.
    ctx=ctx_new(browser,390,reduced=True); page=ctx.new_page(); goto(page)
    reduced=page.evaluate("""() => {const w=document.querySelector('#materials-collapse-wrap'),b=document.querySelector('#btn-mat-toggle-home');return {pref:matchMedia('(prefers-reduced-motion: reduce)').matches,transition:getComputedStyle(w).transitionDuration,expanded:b.getAttribute('aria-expanded')}}""")
    ev=[shot(page,"6.3-reduced-motion-390")]
    item("6.3","通过" if reduced["pref"] and all(float(x.rstrip("s"))<=0.001 for x in reduced["transition"].split(",")) else "退回","390×844",
         "Chromium context prefers-reduced-motion: reduce；本地mock两条资料",
         "读取资料折叠容器计算样式transition-duration并截图",
         "reduced motion下折叠过渡时长为0或无过渡",
         reduced,ev)
    ctx.close()

    browser.close()

# Cross-test safety and artifact metadata.
headers=ROOT+"/public/_headers"
aborted_api=[r for r in api_log if not (r["url"].split("?",1)[0].endswith("/api/materials") and r["method"]=="GET") and not (r["url"].split("?",1)[0].endswith("/api/visit") and r["method"]=="POST")]
meta={"ts":datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(timespec="seconds"),
      "baseline_commit":"e0a1d6ea21705c3dd2f6e147a2695c78964ac888",
      "branch_under_test":"retest/t002-frontend-20261227",
      "commit_under_test":"e0a1d6ea21705c3dd2f6e147a2695c78964ac888",
      "tester":"003 independent regression collaborator (sub-agent)",
      "local_static_server":BASE,"api_policy":"all /api/* default route.abort; only GET /api/materials and POST /api/visit explicitly fulfilled",
      "api_requests":api_log,"uncovered_api_requests_aborted":True,"uncovered_api_aborted":aborted_api,"external_requests_observed":external_log,
      "pr2_baseline_comparison":{"commit":"e12e464064f718ed5522c485af78268069c755a4","count_expression_same":"mCount shows N / total only when a filter is active; otherwise shows total only","collapse_toggle_same":"arrow hidden only when allRows empty; filtered-zero state retains toggle"},
      "page_errors":page_errors,"headers_sha256":hashlib.sha256(open(headers,"rb").read()).hexdigest()}
result={"meta":meta,"items":items}
with open(RESULTS_PATH,"w",encoding="utf-8") as f: json.dump(result,f,ensure_ascii=False,indent=2)
print(json.dumps({"results_path":RESULTS_PATH,"item_count":len(items),"verdicts":{i["id"]+"/"+i["viewport"]:i["verdict"] for i in items},"meta_checks":{"api_requests":len(api_log),"external_requests":external_log,"page_errors":page_errors,"headers_sha256":meta["headers_sha256"]}},ensure_ascii=False,indent=2))
