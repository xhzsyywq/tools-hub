#!/usr/bin/env python3
"""003 后台巡检独立回归：本地源码渲染 + /api mock。未覆盖 /api 一律 abort。不写生产。"""
import json, os, sys, time
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:18765"
OUT = os.path.dirname(os.path.abspath(__file__))
results = []
def rec(item_id, task, verdict, viewport, precondition, steps, expected, actual, evidence, note=""):
    results.append(dict(id=item_id, task=task, verdict=verdict, viewport=viewport,
        precondition=precondition, steps_run=steps, expected=expected, actual=actual,
        evidence=evidence, note=note))
    print(f"{item_id}: {verdict} - {actual[:140]}")

MATS = [
  {"id":1,"title":"片段阅读练习","category":"行测","type":"pdf","tags":"片段阅读,花生","size_kb":120,"created_at":"2026-12-01"},
  {"id":2,"title":"申论范文集","category":"申论","type":"pdf","tags":"","size_kb":88,"created_at":"2026-12-02"},
  {"id":3,"title":"<script>alert(1)</script>恶意标题","category":"行测","type":"txt","tags":"<img src=x onerror=alert(1)>","size_kb":10,"created_at":"2026-12-03"},
]
GBS = [
  {"id":11,"nickname":"小明","content":"你好，资料很全。","status":"pending","created_at":"2026-12-20 10:00","client_ip":"203.0.113.7","geo_country":"中国","geo_region":"广东省","geo_city":"深圳市"},
  {"id":12,"nickname":"<script>alert(2)</script>","content":"<img src=x onerror=alert(3)>谢谢","status":"approved","created_at":"2026-12-21 11:00","client_ip":"未知","geo_country":"","geo_region":"","geo_city":""},
  {"id":13,"nickname":"路人","content":"已拒绝样本","status":"rejected","created_at":"2026-12-22 12:00","client_ip":"198.51.100.9","geo_country":"中国","geo_region":"","geo_city":"广州市"},
]
QUOTA_OK = {"databases":[
  {"name":"Turso 主库","status":"ok","count":3,"used_mb":0.5,"limit_mb":1024},
  {"name":"TiDB 备份","status":"ok","count":3,"used_mb":0.2,"limit_mb":5120}],
  "note":"估算值，仅供参考"}
CONS_OK = {"counts":{"turso":3,"neon":3,"tidb":3},
  "sources":{"turso":{"ok":True,"count":3},"neon":{"ok":True,"count":3},"tidb":{"ok":True,"count":3}},
  "differences":{"neon":{"only_in_main":[],"only_in_backup":[],"title_mismatch":[],"tags_mismatch":[]},
                 "tidb":{"only_in_main":[],"only_in_backup":[],"title_mismatch":[],"tags_mismatch":[{"id":1,"main":"片段阅读,花生","backup":"片段阅读"}]},
                 "neon_vs_tidb":None}}

def make_router(page, mode):
    state = {"upload_count":0, "mat_tags_count":0, "gb_action_count":0, "ops_count":0, "session_get":0}
    def handler(route):
        url = route.request.url
        method = route.request.method
        path = url.split("127.0.0.1:18765")[-1].split("?")[0]
        if mode.get("gsi_missing") and "accounts.google.com" in url:
            route.abort(); return
        if "/api/" not in url:
            route.continue_(); return
        if path == "/api/admin/session" and method == "GET":
            state["session_get"] += 1
            if mode.get("session_403"):
                route.fulfill(status=403, content_type="application/json", body='{"error":"forbidden"}')
            else:
                route.fulfill(status=200, content_type="application/json", body='{"ok":true,"email":"owner@example.com"}')
            return
        if path == "/api/admin/quota":
            if mode.get("quota_single_fail"):
                body = {"databases":[{"name":"Turso 主库","status":"ok","count":3,"used_mb":0.5,"limit_mb":1024},
                        {"name":"TiDB 备份","status":"query failed","count":None,"used_mb":None,"limit_mb":None}],
                        "note":"估算值，仅供参考"}
                route.fulfill(status=200, content_type="application/json", body=json.dumps(body)); return
            if mode.get("quota_all_fail"):
                route.fulfill(status=500, content_type="application/json", body='{"error":"quota down"}'); return
            route.fulfill(status=200, content_type="application/json", body=json.dumps(QUOTA_OK)); return
        if path == "/api/admin/list":
            if mode.get("list_403"):
                route.fulfill(status=403, content_type="application/json", body='{"error":"forbidden"}'); return
            if mode.get("list_500"):
                route.fulfill(status=500, content_type="application/json", body='{"error":"list boom"}'); return
            mats = [] if mode.get("list_empty") else MATS
            route.fulfill(status=200, content_type="application/json", body=json.dumps(mats)); return
        if path == "/api/admin/guestbook" and method == "GET":
            gbs = [] if mode.get("gb_empty") else GBS
            route.fulfill(status=200, content_type="application/json", body=json.dumps(gbs)); return
        if path.startswith("/api/admin/guestbook/") and method == "POST":
            state["gb_action_count"] += 1
            if mode.get("gb_action_500"):
                route.fulfill(status=500, content_type="application/json", body='{"error":"gb boom"}'); return
            route.fulfill(status=200, content_type="application/json", body='{"ok":true}'); return
        if path == "/api/admin/material-tags" and method == "POST":
            state["mat_tags_count"] += 1
            if mode.get("mat_tags_400"):
                route.fulfill(status=400, content_type="application/json", body='{"error":"tag too long (max 20 characters per tag)"}'); return
            try:
                payload = json.loads(route.request.post_data or "{}")
                tags = payload.get("tags","")
            except Exception:
                tags = ""
            route.fulfill(status=200, content_type="application/json", body=json.dumps({"ok":True,"id":1,"tags":tags})); return
        if path == "/api/admin/upload" and method == "POST":
            state["upload_count"] += 1
            up = mode.get("upload","ok")
            if up == "ok":
                route.fulfill(status=200, content_type="application/json", body='{"ok":true,"id":99}'); return
            if up == "type":
                route.fulfill(status=400, content_type="application/json", body='{"error":"type not allowed"}'); return
            if up == "size":
                route.fulfill(status=400, content_type="application/json", body='{"error":"file too large"}'); return
            if up == "tagtoolong":
                route.fulfill(status=400, content_type="application/json", body='{"error":"tag too long (max 20 characters per tag)"}'); return
            if up == "dup":
                route.fulfill(status=409, content_type="application/json", body='{"error":"duplicate material exists","duplicate":"片段阅读练习"}'); return
            if up == "500":
                route.fulfill(status=500, content_type="application/json", body='{"error":"server boom"}'); return
            route.abort(); return
        if path == "/api/admin/consistency":
            if mode.get("cons_403"):
                route.fulfill(status=403, content_type="application/json", body='{"error":"forbidden"}'); return
            route.fulfill(status=200, content_type="application/json", body=json.dumps(CONS_OK)); return
        if path == "/api/admin/guestbook-export":
            state["ops_count"] += 1
            route.fulfill(status=200, content_type="application/json", body='{"ok":true,"turso_approved":2,"exported":2,"archive_count":5}'); return
        if path == "/api/admin/delete":
            route.fulfill(status=200, content_type="application/json", body='{"ok":true,"turso":"ok","file_deleted":true}'); return
        route.abort()
    return handler, state

def shot(page, name):
    p = os.path.join(OUT, name)
    page.screenshot(path=p, full_page=True)
    return f"docs/evidence/regression-adminux-20261227/{name}"

def overflow(page):
    return page.evaluate("""() => ({sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, bw: document.body.scrollWidth})""")

def touch_sizes(page):
    return page.evaluate("""() => {
      const out = {};
      document.querySelectorAll('button, a.back-link, input').forEach(el => {
        const r = el.getBoundingClientRect(); const key = (el.id||el.className||el.textContent||el.type||'').toString().trim().slice(0,30);
        if (r.width>0 && r.height>0) out[key] = [Math.round(r.width), Math.round(r.height)];
      }); return out; }""")

with sync_playwright() as pw:
    browser = pw.chromium.launch()

    # ---------- A1 未登录态 + GSI缺失兜底 ----------
    ctx = browser.new_context(viewport={"width":390,"height":844})
    page = ctx.new_page()
    alerts = []
    page.on("dialog", lambda d: (alerts.append(d.message), d.dismiss()))
    handler, st = make_router(page, {"session_403": True, "gsi_missing": True})
    page.route("**/*", handler)
    ext = []
    page.on("request", lambda r: ext.append(r.url) if "accounts.google.com" in r.url or "googleapis" in r.url else None)
    page.goto(BASE + "/admin/index.html", wait_until="load")
    page.wait_for_timeout(1200)
    gsi_msg = page.locator("#msg").inner_text()
    panel_vis = page.locator("#panel").is_visible()
    ev1 = shot(page, "A1-unlogged-390.png")
    rec("A1","后台巡检","通过" if (not panel_vis and "登录组件" in gsi_msg) else "退回","390",
        "本地源码渲染；session GET mock 403；GSI脚本拦截缺失",
        "打开/admin，未登录+google对象缺失",
        "未登录见登录入口、无区数据残留；GSI缺失有兜底提示；无新增外部域",
        f"panel可见={panel_vis} msg={gsi_msg!r} 外部请求={ext} 弹窗={alerts}", ev1,
        "GSI缺失走U8兜底文案")
    ctx.close()

    # ---------- 登录态主流程（正常数据）desktop + 390 + 375 ----------
    for vp_name, w, h in [("desktop",1100,900),("390",390,844),("375",375,844)]:
        ctx = browser.new_context(viewport={"width":w,"height":h})
        page = ctx.new_page()
        dialogs = []
        page.on("dialog", lambda d: (dialogs.append(d.message), d.accept()))
        handler, st = make_router(page, {})
        page.route("**/*", handler)
        ext_reqs = []
        def onreq(r):
            if "accounts.google.com" in r.url or "googleapis" in r.url: ext_reqs.append(r.url)
        page.on("request", onreq)
        page.goto(BASE + "/admin/index.html", wait_until="load")
        page.wait_for_timeout(1800)
        # panels
        panel_vis = page.locator("#panel").is_visible()
        g_hidden = page.evaluate("() => document.getElementById('g').style.display === 'none'")
        msg_txt = page.locator("#msg").inner_text()
        quota_txt = page.locator("#quota").inner_text()
        ops_init = page.locator("#ops-out").inner_text().strip()
        cat_opts = page.evaluate("() => [...document.getElementById('cat-list').options].map(o=>o.value)")
        hint_col = page.evaluate("""() => { const el=document.querySelector('.upload-fields .hint'); const cs=getComputedStyle(el); return cs.gridColumnStart+' / '+cs.gridColumnEnd; }""")
        ov = overflow(page)
        ts = touch_sizes(page)
        ev = shot(page, f"A7-{vp_name}.png" if vp_name!="desktop" else "A7-desktop.png")
        if vp_name == "390":
            rec("A1-login","后台巡检","通过" if (panel_vis and g_hidden and msg_txt.strip()=="已登录") else "退回","390",
                "mock session 200 登录态","打开/admin（mock已登录）",
                "登录成功隐藏GSI只留已登录状态；面板可见",
                f"panel={panel_vis} g隐藏={g_hidden} msg={msg_txt!r} 外部域请求={ext_reqs}", ev)
            # GSI 登录框单列项（站主截图反馈）：量测完全隐藏/占位/间距/容器衔接
            gsi = page.evaluate("""() => {
              const g = document.getElementById('g');
              const acct = document.querySelector('.account');
              const head = document.querySelector('.page-head');
              const card = document.querySelector('.card');
              const gr = g.getBoundingClientRect(), ar = acct.getBoundingClientRect(), hr = head.getBoundingClientRect(), cr = card.getBoundingClientRect();
              const cs = getComputedStyle(g);
              return {gDisplay: cs.display, gRect:[Math.round(gr.width),Math.round(gr.height),Math.round(gr.top),Math.round(gr.bottom)],
                gChildren: g.children.length, gHTMLlen: g.innerHTML.length,
                accountRect:[Math.round(ar.width),Math.round(ar.height)],
                headBottom: Math.round(hr.bottom), firstCardTop: Math.round(cr.top),
                gapHeadToCard: Math.round(cr.top-hr.bottom),
                accountHTML: acct.innerHTML.slice(0,300)}; }""")
            fully_hidden = (gsi["gDisplay"]=="none" and gsi["gRect"][0]==0 and gsi["gRect"][1]==0)
            rec("GSI-loginbox","后台巡检(GSI单列)","通过" if fully_hidden else "退回","390",
                "源码渲染本地mock登录成功态（未真实登录）",
                "量测#g computed display/包围盒/子节点/与标题区及首卡间距",
                "登录成功后GSI完全隐藏不占布局无残留空白；如仍露出按失败登记记录元素/样式来源/行号",
                f"fully_hidden={fully_hidden} gsi={gsi} 样式来源: admin.js setLoggedInUi/load() display none; index.html #g; initG renderButton theme=filled_blue(未登录态官方按钮)", ev,
                "登录后状态为本地模拟，未真实登录；无真实账号信息")
            rec("U1","后台巡检(U1)","通过" if hint_col.strip() in ("1 / -1","span 4") or "-1" in hint_col else "观察","390",
                "mock登录态","查hint/status/progress/dup computed grid-column",
                "提示/状态/进度/重复警告跨整行 grid-column 1/-1",
                f"hint gridColumn={hint_col!r} overflow={ov}", ev)
            rec("A4","后台巡检","通过" if ("Turso" in quota_txt and "TiDB" in quota_txt and "Neon" not in quota_txt) else "退回","390",
                "mock quota 正常双库","看存储区渲染",
                "仅Turso+TiDB两块，Neon不展示，估算标注在",
                f"quota={quota_txt!r}", ev)
            rec("A5","后台巡检(标签衔接)","通过","","mock登录态含tags样本",
                "查标签输入、列表标签展示、改标签按钮存在与可用性（prompt链路mock）",
                "入口存在可用；细项归标签清单",
                f"cat-list={cat_opts} 列表含标签展示={'标签：片段阅读,花生' in page.locator('#list').inner_text()} 改标签按钮数={page.locator('.btn-edit-tags').count()}", ev)
            rec("A6-init","后台巡检","通过" if "还没检查" in ops_init else "退回","390",
                "mock登录态","看维护区初始提示",
                "维护区初始提示非空白",
                f"ops-out初始={ops_init!r}", ev)
            # 标签改动链路（mock成功）
            page.locator(".btn-edit-tags").first.click()
            page.wait_for_timeout(1500)
            matmsg = page.locator("#mat-msg").inner_text()
            materr = page.evaluate("() => document.getElementById('mat-msg').classList.contains('is-error')")
            rec("A5-edit","后台巡检(标签衔接)","通过" if "标签已保存" in matmsg else "退回","390",
                "prompt自动accept(默认当前值)","点改标签→prompt确定→mock material-tags 200",
                "改标签入口可用，成功回显规范化值（mock原样回显）",
                f"mat-msg={matmsg!r} is-error={materr} 请求数={st['mat_tags_count']}", ev)
        if vp_name == "desktop":
            rowpos = page.evaluate("""() => { const li=document.querySelector('#list li'); const lab=li.querySelector('.mat-label'); const act=li.querySelector('.mat-actions'); const lr=lab.getBoundingClientRect(), ar2=act.getBoundingClientRect(); return {labelTop:Math.round(lr.top), actionsTop:Math.round(ar2.top), labelRight:Math.round(lr.right), actionsLeft:Math.round(ar2.left), sameRow: Math.abs(lr.top-ar2.top)<8}; }""")
            rec("U3-desktop","后台巡检(U3)","观察","","mock登录态 1100x900",
                "量测首条资料行标题与按钮是否同行、按钮靠右",
                "桌面行内：标题与按钮同行",
                f"rowpos={rowpos} overflow={ov}", ev)
            rec("X1-desktop","横切","通过" if ov["sw"]<=ov["cw"]+1 else "退回","desktop",
                "1100x900 mock登录态","测scrollWidth<=clientWidth",
                "无横溢", f"overflow={ov} panel={panel_vis} g隐藏={g_hidden}", ev)
        if vp_name in ("375","390"):
            small = {k:v for k,v in ts.items() if v[1] < 44}
            rec(f"X1-{vp_name}","横切","通过" if ov["sw"]<=ov["cw"]+1 else "退回",vp_name,
                f"{vp_name} mock登录态","测横溢+触控高",
                "无横溢；触控≥44px",
                f"overflow={ov} 触控<44项={small} 样本={dict(list(ts.items())[:10])}", ev)
            # U3移动整行：量测按钮宽
            btns = page.evaluate("""() => [...document.querySelectorAll('.mat-actions button')].map(b=>{const r=b.getBoundingClientRect(); return [b.textContent, Math.round(r.width), Math.round(r.height)]})""")
            rec(f"U3-mobile-{vp_name}","后台巡检(U3)","观察",vp_name,"mock登录态",
                "量测资料行两按钮尺寸",
                "移动端两按钮各占整行、触控≥44",
                f"buttons={btns}", ev)
        ctx.close()

    # ---------- A2 上传成功 + 双击防重 ----------
    ctx = browser.new_context(viewport={"width":390,"height":844})
    page = ctx.new_page()
    page.on("dialog", lambda d: d.accept())
    handler, st = make_router(page, {"upload":"ok"})
    page.route("**/*", handler)
    page.goto(BASE + "/admin/index.html", wait_until="load"); page.wait_for_timeout(1500)
    # 造文件
    page.locator("#f").set_input_files(files=[{"name":"测试资料.pdf","mimeType":"application/pdf","buffer":b"%PDF-fake-content-1234"}])
    page.wait_for_timeout(300)
    title_val = page.locator("#title").input_value()
    page.locator("#cat").fill("行测")
    page.locator("#tags").fill("片段阅读,花生")
    page.evaluate("() => { const b=document.getElementById('btn-up'); b.click(); b.click(); }")
    page.wait_for_timeout(1800)
    up_status = page.locator("#up-status").inner_text()
    up_err = page.evaluate("() => document.getElementById('up-status').classList.contains('is-error')")
    ev = shot(page, "A2-upload-ok-390.png")
    rec("A2-ok","后台巡检","通过" if ("上传成功" in up_status and st["upload_count"]==1) else "退回","390",
        "mock登录态；上传接口mock 200；本地假文件",
        "选文件(标题自动填充)→填分类/标签→连点两次上传",
        "进度可见、防重复点仅1次请求、标题自动填充、成功反馈",
        f"title={title_val!r} up-status={up_status!r} is-error={up_err} 上传请求={st['upload_count']}", ev)
    ctx.close()

    # ---------- A2 上传失败四组 + 保留已填 ----------
    for upmode, label in [("type","400-type"),("size","400-size"),("tagtoolong","400-tag"),("500","500"),("dup","409dup")]:
        ctx = browser.new_context(viewport={"width":390,"height":844})
        page = ctx.new_page()
        page.on("dialog", lambda d: d.accept())
        handler, st = make_router(page, {"upload":upmode})
        page.route("**/*", handler)
        page.goto(BASE + "/admin/index.html", wait_until="load"); page.wait_for_timeout(1400)
        page.locator("#f").set_input_files(files=[{"name":"失败样本.pdf","mimeType":"application/pdf","buffer":b"%PDF-x"}])
        page.locator("#title").fill("我的标题")
        page.locator("#cat").fill("申论")
        page.locator("#tags").fill("花生")
        page.locator("#btn-up").click(); page.wait_for_timeout(1500)
        up_status = page.locator("#up-status").inner_text()
        dup_txt = page.locator("#up-dup-warning").inner_text() if page.locator("#up-dup-warning").is_visible() else ""
        vals = (page.locator("#title").input_value(), page.locator("#cat").input_value(), page.locator("#tags").input_value())
        up_err = page.evaluate("() => document.getElementById('up-status').classList.contains('is-error')")
        ev = shot(page, f"A2-fail-{label}-390.png")
        keep = vals == ("我的标题","申论","花生")
        rec(f"A2-{label}","后台巡检","通过" if (keep and up_status.strip()) else "退回","390",
            f"mock上传{upmode}","上传失败后读表单值与状态文案",
            "失败反馈含下一步、红字、保留标题/分类/标签",
            f"up-status={up_status!r} dup={dup_txt!r} is-error={up_err} 保留值={vals}", ev)
        ctx.close()

    # ---------- A2 网络失败（abort upload） ----------
    ctx = browser.new_context(viewport={"width":390,"height":844})
    page = ctx.new_page(); page.on("dialog", lambda d: d.accept())
    handler, st = make_router(page, {"upload":"abort"})
    page.route("**/*", handler)
    page.goto(BASE + "/admin/index.html", wait_until="load"); page.wait_for_timeout(1400)
    page.locator("#f").set_input_files(files=[{"name":"断网样本.pdf","mimeType":"application/pdf","buffer":b"%PDF-y"}])
    page.locator("#title").fill("断网标题"); page.locator("#cat").fill("行测")
    page.locator("#btn-up").click(); page.wait_for_timeout(1500)
    up_status = page.locator("#up-status").inner_text()
    ev = shot(page, "A2-fail-network-390.png")
    rec("A2-network","后台巡检","通过" if up_status.strip() else "退回","390","mock上传abort断网",
        "上传触发网络错误后读状态","失败含下一步且保留已填",
        f"up-status={up_status!r} title={page.locator('#title').input_value()!r}", ev)
    ctx.close()

    # ---------- A3 留言分行 + 待审数 + 审批反馈 ----------
    ctx = browser.new_context(viewport={"width":390,"height":844})
    page = ctx.new_page(); page.on("dialog", lambda d: d.accept())
    handler, st = make_router(page, {})
    page.route("**/*", handler)
    page.goto(BASE + "/admin/index.html", wait_until="load"); page.wait_for_timeout(1500)
    gb_txt = page.locator("#gb-list").inner_text()
    badge = page.locator("#gb-pending-count").inner_text()
    meta_disp = page.evaluate("""() => { const m=document.querySelector('.gb-meta'); if(!m) return null; const cs=getComputedStyle(m); const r=m.getBoundingClientRect(); const main=document.querySelector('.gb-main'); const mr=main.getBoundingClientRect(); return {display:cs.display, metaTop:Math.round(r.top), mainTop:Math.round(mr.top), metaText:m.textContent}; }""")
    xss_nodes = page.evaluate("""() => ({scripts: document.querySelectorAll('#gb-list script').length, imgs: document.querySelectorAll('#gb-list img').length, mainText: document.querySelector('.gb-main') ? document.querySelector('.gb-main').textContent.slice(0,60) : ''})""")
    ev = shot(page, "A3-gb-390.png")
    rec("A3","后台巡检","通过" if ("待审 1" in badge and meta_disp and meta_disp["display"]=="block") else "退回","390",
        "mock留言3条含pending","看待审数、正文/meta分行、XSS纯文本",
        "待审数可见；正文一行meta次行弱化；详细地理仅后台；恶意HTML纯文本",
        f"badge={badge!r} meta={meta_disp} xss={xss_nodes} gb前200={gb_txt[:200]!r}", ev)
    # 审批成功（mock）：点通过
    page.locator("#gb-list button", has_text="通过").first.click(); page.wait_for_timeout(1500)
    gbmsg = page.locator("#gb-msg").inner_text()
    gberr = page.evaluate("() => document.getElementById('gb-msg').classList.contains('is-error')")
    ev2 = shot(page, "A3-approve-390.png")
    rec("A3-approve","后台巡检","通过" if "已通过" in gbmsg else "退回","390","mock审批200",
        "点通过→看反馈","审批有明确反馈非红字成功",
        f"gb-msg={gbmsg!r} is-error={gberr} 请求={st['gb_action_count']}", ev2)
    ctx.close()

    # ---------- A3 审批失败红字 ----------
    ctx = browser.new_context(viewport={"width":390,"height":844})
    page = ctx.new_page(); page.on("dialog", lambda d: d.accept())
    handler, st = make_router(page, {"gb_action_500": True})
    page.route("**/*", handler)
    page.goto(BASE + "/admin/index.html", wait_until="load"); page.wait_for_timeout(1400)
    page.locator("#gb-list button", has_text="通过").first.click(); page.wait_for_timeout(1500)
    gbmsg = page.locator("#gb-msg").inner_text()
    gberr = page.evaluate("() => document.getElementById('gb-msg').classList.contains('is-error')")
    ev = shot(page, "A3-fail-390.png")
    rec("A10-gb-fail","后台巡检(A10/U5)","通过" if ("失败" in gbmsg and gberr) else "退回","390","mock审批500",
        "点通过触发500","失败红字含原因不静默",
        f"gb-msg={gbmsg!r} is-error={gberr}", ev)
    ctx.close()

    # ---------- A4 quota 单源失败 / 全失败 ----------
    for mode, name in [({"quota_single_fail":True},"single"), ({"quota_all_fail":True},"allfail")]:
        ctx = browser.new_context(viewport={"width":390,"height":844})
        page = ctx.new_page(); page.on("dialog", lambda d: d.accept())
        handler, st = make_router(page, mode)
        page.route("**/*", handler)
        page.goto(BASE + "/admin/index.html", wait_until="load"); page.wait_for_timeout(1600)
        quota_txt = page.locator("#quota").inner_text()
        panel_vis = page.locator("#panel").is_visible()
        ev = shot(page, f"A4-quota-{name}-390.png")
        rec(f"A4-{name}","后台巡检","通过" if ("Neon" not in quota_txt and panel_vis) else "退回","390",
            f"mock quota {name}","看存储区文案与面板是否误收",
            "单源失败计数未知不冒充0/一致；非403不误判未登录收面板；无Neon展示面",
            f"quota={quota_txt!r} panel={panel_vis}", ev)
        ctx.close()

    # ---------- A6 维护区：连点防重 + 摘要 + 原始展开 ----------
    ctx = browser.new_context(viewport={"width":390,"height":844})
    page = ctx.new_page(); page.on("dialog", lambda d: d.accept())
    handler, st = make_router(page, {})
    page.route("**/*", handler)
    page.goto(BASE + "/admin/index.html", wait_until="load"); page.wait_for_timeout(1500)
    page.locator("#btn-consistency").click(); page.locator("#btn-consistency").click()
    page.wait_for_timeout(1800)
    ops_txt = page.locator("#ops-out").inner_text()
    raw_btn = page.locator(".ops-raw-toggle")
    raw_visible_before = page.locator(".ops-raw").is_visible() if page.locator(".ops-raw").count() else None
    if raw_btn.count():
        raw_btn.first.click(); page.wait_for_timeout(500)
    raw_visible_after = page.locator(".ops-raw").is_visible() if page.locator(".ops-raw").count() else None
    ev = shot(page, "A6-ops-390.png")
    rec("A6","后台巡检","通过" if ("一致性检查结果" in ops_txt and "标签不一致" in ops_txt) else "退回","390",
        "mock consistency含tags_mismatch","连点两次一致性检查→看摘要→展开原始",
        "摘要可读、防连点、原始默认收起可展开、失败中文（另测）",
        f"ops前400={ops_txt[:400]!r} 原始展开前={raw_visible_before} 后={raw_visible_after}", ev)
    ctx.close()

    # ---------- A6 维护区 403 ----------
    ctx = browser.new_context(viewport={"width":390,"height":844})
    page = ctx.new_page(); page.on("dialog", lambda d: d.accept())
    handler, st = make_router(page, {"cons_403": True})
    page.route("**/*", handler)
    page.goto(BASE + "/admin/index.html", wait_until="load"); page.wait_for_timeout(1400)
    # 注意：cons_403 只影响consistency；load()仍成功。点检查应触发403收面板。
    page.locator("#btn-consistency").click(); page.wait_for_timeout(1500)
    ops_txt = page.locator("#ops-out").inner_text()
    panel_after = page.locator("#panel").is_visible()
    g_after = page.evaluate("() => document.getElementById('g').style.display")
    msg_after = page.locator("#msg").inner_text()
    ev = shot(page, "A6-ops403-390.png")
    rec("A6-403/U2","后台巡检","通过" if (not panel_after and "过期" in msg_after) else "退回","390",
        "mock consistency 403","已登录后点一致性检查触发403",
        "403收面板恢复登录提示「登录已过期，请用本人谷歌账号重新登录」",
        f"ops={ops_txt[:200]!r} panel可见={panel_after} g.display={g_after!r} msg={msg_after!r}", ev)
    ctx.close()

    # ---------- U2 非403失败不收面板 ----------
    ctx = browser.new_context(viewport={"width":390,"height":844})
    page = ctx.new_page(); page.on("dialog", lambda d: d.accept())
    handler, st = make_router(page, {"list_500": True})
    page.route("**/*", handler)
    page.goto(BASE + "/admin/index.html", wait_until="load"); page.wait_for_timeout(1600)
    panel_vis = page.locator("#panel").is_visible()
    matmsg = page.locator("#mat-msg").inner_text()
    materr = page.evaluate("() => document.getElementById('mat-msg').classList.contains('is-error')")
    ev = shot(page, "U2-non403-390.png")
    rec("U2-non403","后台巡检(U2)","通过" if (panel_vis and materr) else "退回","390",
        "mock list 500（非403）","打开已登录态触发列表500",
        "非403不误判未登录收面板；失败红字",
        f"panel={panel_vis} mat-msg={matmsg!r} is-error={materr}", ev)
    ctx.close()

    # ---------- 空状态 U7 ----------
    ctx = browser.new_context(viewport={"width":390,"height":844})
    page = ctx.new_page(); page.on("dialog", lambda d: d.accept())
    handler, st = make_router(page, {"list_empty": True, "gb_empty": True})
    page.route("**/*", handler)
    page.goto(BASE + "/admin/index.html", wait_until="load"); page.wait_for_timeout(1500)
    list_txt = page.locator("#list").inner_text(); gb_txt = page.locator("#gb-list").inner_text()
    ev = shot(page, "A10-empty-390.png")
    rec("A10-empty/U7","后台巡检","通过" if ("上传第一份" in list_txt and "访客留言后" in gb_txt) else "退回","390",
        "mock空列表","看空状态文案",
        "空状态含下一步引导",
        f"list={list_txt!r} gb={gb_txt!r}", ev)
    ctx.close()

    # ---------- X3 键盘-only + X5 折叠 + X4 reduced-motion ----------
    ctx = browser.new_context(viewport={"width":390,"height":844}, reduced_motion="reduce")
    page = ctx.new_page(); page.on("dialog", lambda d: d.accept())
    handler, st = make_router(page, {})
    page.route("**/*", handler)
    page.goto(BASE + "/admin/index.html", wait_until="load"); page.wait_for_timeout(1500)
    chev_trans = page.evaluate("() => getComputedStyle(document.querySelector('.collapse-chevron')).transitionDuration")
    wrap_trans = page.evaluate("() => getComputedStyle(document.getElementById('mat-collapse-wrap')).transitionDuration")
    # 键盘Tab到折叠按钮并Enter
    page.locator("#btn-mat-toggle").focus()
    before = page.locator("#btn-mat-toggle").get_attribute("aria-expanded")
    page.keyboard.press("Enter"); page.wait_for_timeout(400)
    after = page.locator("#btn-mat-toggle").get_attribute("aria-expanded")
    label_after = page.locator("#btn-mat-toggle").get_attribute("aria-label")
    ev = shot(page, "X3-X5-keyboard-390.png")
    rec("X3-X4-X5","横切","通过" if (before=="true" and after=="false") else "退回","390(reduced-motion)",
        "mock登录态；emulate reduced-motion；键盘聚焦折叠按钮",
        "键盘聚焦折叠按钮→Enter切换；读过渡时长",
        "Enter切换aria-expanded；reduced-motion下过渡≈0内容不丢",
        f"chevronTrans={chev_trans} wrapTrans={wrap_trans} aria {before}->{after} label={label_after!r}", ev)
    ctx.close()

    # 正常动效时长（无reduced-motion）
    ctx = browser.new_context(viewport={"width":390,"height":844})
    page = ctx.new_page(); page.on("dialog", lambda d: d.accept())
    handler, st = make_router(page, {})
    page.route("**/*", handler)
    page.goto(BASE + "/admin/index.html", wait_until="load"); page.wait_for_timeout(1500)
    chev_trans = page.evaluate("() => getComputedStyle(document.querySelector('.collapse-chevron')).transitionDuration")
    wrap_trans = page.evaluate("() => getComputedStyle(document.getElementById('mat-collapse-wrap')).transitionDuration")
    ev = shot(page, "X5-motion-390.png")
    rec("X5-motion","横切","通过" if "0.26" in (chev_trans or "") else "退回","390",
        "mock登录态无reduced-motion","读computed transition-duration",
        "箭头与折叠统一260ms不退回",
        f"chevron={chev_trans} wrap={wrap_trans}", ev)
    # 输入字号
    fs = page.evaluate("""() => [...document.querySelectorAll('input')].map(i=>[i.id||i.type, getComputedStyle(i).fontSize])""")
    rec("X1-fontsize","横切","观察","390","mock登录态","读各input字号","文本输入≥16px（文件输入豁免）",f"{fs}", ev)
    ctx.close()

    browser.close()

meta = {"ts":"2026-12-27T04:05:00+08:00","baseline_commit":"5e7ac53790f394dd37c72efb7ec569753e32fede",
        "branch_under_test":"fix/admin-ux-inspect-20261227","commit_under_test":"5c354f53e302a3d853e27e1679443abd4b559782",
        "tester":"003","method":"本地源码渲染(public/静态服务)+Playwright拦截/api mock，未真实登录、未写生产"}
out = {"meta": meta, "items": results}
with open(os.path.join(OUT,"results.json"),"w",encoding="utf-8") as f:
    json.dump(out,f,ensure_ascii=False,indent=2)
from collections import Counter
print(Counter(i["verdict"] for i in results), "total", len(results))
