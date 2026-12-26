"""003 independent retest of PR #2 (frontend). Local-only: intercepts /api/* with fake data.
Never writes to production. Screenshots -> docs/evidence/retest-pr2-20261227/"""
import json, os
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8943"
OUTDIR = "/workspace/work/tools-hub/docs/evidence/retest-pr2-20261227"
RESULTS = {}

MATERIALS = [
    {"id":"7","title":"文革简论","category":"政治","type":"pdf","file_url":"/materials/test7.pdf","tags":"","size_kb":"19937","created_at":"2026-12-26 17:59:58"},
    {"id":"1","title":"花生600题","category":"行测","type":"pdf","file_url":"/materials/test1.pdf","tags":"片段阅读","size_kb":"1613","created_at":"2026-12-16 15:07:51"},
]
# fake guestbook: first row has city, second city null; created_at is UTC text
GUESTBOOK = [
    {"id":6,"nickname":"阿猫","content":"第一条留言测试内容 <b>纯文本</b>","geo_city":"东京","created_at":"2026-12-26 20:30:00"},
    {"id":3,"nickname":"阿狗","content":"第二条","geo_city":None,"created_at":"2026-12-26 18:00:00"},
]
GUESTBOOK_FAIL = None  # toggled per-context

def make_handler(gb_mode):
    def handle(route, req):
        url = req.url
        if "/api/materials" in url:
            route.fulfill(status=200, content_type="application/json", body=json.dumps(MATERIALS, ensure_ascii=False))
        elif "/api/guestbook" in url and req.method == "GET":
            if gb_mode == "fail":
                route.fulfill(status=500, content_type="application/json", body='{"error":"mock fail"}')
            else:
                route.fulfill(status=200, content_type="application/json", body=json.dumps(GUESTBOOK, ensure_ascii=False))
        elif "/api/visit" in url:
            route.fulfill(status=200, content_type="application/json", body='{"ok":true}')
        else:
            route.continue_()
    return handle

MEASURE_JS = r"""
() => {
  const doc = document.documentElement;
  const res = { vw: window.innerWidth, docW: doc.scrollWidth, clientW: doc.clientWidth,
    overflow: doc.scrollWidth - doc.clientWidth, small: [], inputs: [], errors: [] };
  const els = document.querySelectorAll('a,button,input,textarea,select,[role="button"]');
  els.forEach(el => {
    const r = el.getBoundingClientRect();
    if (r.width === 0 || r.height === 0) return;
    const st = getComputedStyle(el);
    if (st.display === 'none' || st.visibility === 'hidden') return;
    if (r.height < 43.5 || r.width < 43.5) {
      // width<44 only counts for small/icon buttons; inline text links wide enough in height pass via height check below
      res.small.push({tag: el.tagName, id: el.id || '', cls: (el.className||'').toString().slice(0,40),
        w: Math.round(r.width*10)/10, h: Math.round(r.height*10)/10,
        text: (el.textContent||el.getAttribute('aria-label')||'').trim().slice(0,30)});
    }
  });
  document.querySelectorAll('input,textarea,select').forEach(el => {
    const st = getComputedStyle(el);
    if (st.display==='none') return;
    res.inputs.push({id: el.id, fs: parseFloat(st.fontSize)});
  });
  return res;
}
"""

def shot(page, name):
    page.screenshot(path=os.path.join(OUTDIR, name), full_page=False)

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])

    # ---------- HOME / TOOLS / 404 at 375 / 390 / desktop, normal motion ----------
    for width, label, mobile in [(375,"375",True),(390,"390",True),(1100,"desktop",False)]:
        ctx = browser.new_context(viewport={"width": width, "height": 844 if mobile else 900},
                                  is_mobile=mobile, has_touch=mobile, device_scale_factor=1,
                                  timezone_id="Asia/Shanghai")
        page = ctx.new_page()
        page.route("**/*", make_handler("ok"))
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(BASE + "/", wait_until="networkidle")
        page.wait_for_timeout(700)
        m = page.evaluate(MEASURE_JS)
        m["pageerrors"] = errors
        m["gbTimes"] = page.evaluate("() => [...document.querySelectorAll('.gb-time')].map(e=>({t:e.textContent, dt:e.getAttribute('datetime')}))")
        m["gbCity"] = page.evaluate("() => { const c=document.querySelector('.gb-city'); if(!c) return null; const s=getComputedStyle(c); return {text:c.textContent, fs:s.fontSize, color:s.color}; }")
        m["matLinks"] = page.evaluate("() => [...document.querySelectorAll('a.type-name')].map(a=>{const r=a.getBoundingClientRect(); return {text:a.textContent.trim().slice(0,20), w:Math.round(r.width*10)/10, h:Math.round(r.height*10)/10};})")
        m["matToggle"] = page.evaluate("() => { const b=document.getElementById('btn-mat-toggle-home'); if(!b) return null; const r=b.getBoundingClientRect(); return {hidden:b.hidden, expanded:b.getAttribute('aria-expanded'), w:Math.round(r.width*10)/10, h:Math.round(r.height*10)/10}; }")
        m["gbToggle"] = page.evaluate("() => { const b=document.getElementById('btn-gb-toggle-home'); if(!b) return null; const r=b.getBoundingClientRect(); return {hidden:b.hidden, expanded:b.getAttribute('aria-expanded'), w:Math.round(r.width*10)/10, h:Math.round(r.height*10)/10}; }")
        RESULTS[f"home-{label}"] = m
        shot(page, f"home-{label}.png")
        # scroll to guestbook for a second shot at mobile sizes
        if mobile:
            page.evaluate("() => document.getElementById('guestbookList')?.scrollIntoView({block:'center'})")
            page.wait_for_timeout(400)
            shot(page, f"home-{label}-guestbook.png")

        page.goto(BASE + "/tools.html", wait_until="networkidle")
        page.wait_for_timeout(400)
        mt = page.evaluate(MEASURE_JS)
        mt["pageerrors"] = errors
        RESULTS[f"tools-{label}"] = mt
        shot(page, f"tools-{label}.png")

        page.goto(BASE + "/404.html", wait_until="networkidle")
        page.wait_for_timeout(300)
        m4 = page.evaluate(MEASURE_JS)
        m4["pageerrors"] = errors
        m4["featherSvg"] = page.evaluate("() => !!document.querySelector('.feather svg')")
        m4["featherText"] = page.evaluate("() => document.querySelector('.feather')?.textContent?.trim()")
        m4["links"] = page.evaluate("() => [...document.querySelectorAll('.actions a')].map(a=>a.getAttribute('href'))")
        m4["title"] = page.title()
        RESULTS[f"404-{label}"] = m4
        shot(page, f"404-{label}.png")
        ctx.close()

    # ---------- Guestbook time under 3 timezones (fake data via interception) ----------
    for tz, label in [("Asia/Shanghai","shanghai"),("America/New_York","newyork"),("UTC","utc")]:
        ctx = browser.new_context(viewport={"width":390,"height":844}, is_mobile=True, has_touch=True, timezone_id=tz)
        page = ctx.new_page()
        page.route("**/*", make_handler("ok"))
        page.goto(BASE + "/", wait_until="networkidle")
        page.wait_for_timeout(600)
        RESULTS[f"time-{label}"] = page.evaluate("() => [...document.querySelectorAll('.gb-time')].map(e=>({t:e.textContent, dt:e.getAttribute('datetime')}))")
        RESULTS[f"time-{label}-tz"] = page.evaluate("() => Intl.DateTimeFormat().resolvedOptions().timeZone")
        if label=="shanghai":
            page.evaluate("() => document.getElementById('guestbookList')?.scrollIntoView({block:'center'})")
            page.wait_for_timeout(400)
            shot(page, "guestbook-time-shanghai.png")
        ctx.close()

    # ---------- Guestbook retry 44px (forced load failure) ----------
    ctx = browser.new_context(viewport={"width":390,"height":844}, is_mobile=True, has_touch=True, timezone_id="Asia/Shanghai")
    page = ctx.new_page()
    page.route("**/*", make_handler("fail"))
    page.goto(BASE + "/", wait_until="networkidle")
    page.wait_for_timeout(700)
    RESULTS["gb-retry"] = page.evaluate("""() => { const b=document.querySelector('.gb-retry'); if(!b) return null;
      const r=b.getBoundingClientRect(); return {text:b.textContent.trim(), w:Math.round(r.width*10)/10, h:Math.round(r.height*10)/10}; }""")
    RESULTS["gb-retry-list-text"] = page.evaluate("() => document.getElementById('guestbookList')?.textContent?.trim().slice(0,80)")
    page.evaluate("() => document.getElementById('guestbookList')?.scrollIntoView({block:'center'})")
    page.wait_for_timeout(300)
    shot(page, "guestbook-retry-390.png")
    ctx.close()

    # ---------- Tools clear behavior (wc debounce cancel, codec/json error clear, base64) ----------
    ctx = browser.new_context(viewport={"width":390,"height":844}, is_mobile=True, has_touch=True, timezone_id="Asia/Shanghai")
    page = ctx.new_page()
    page.route("**/*", make_handler("ok"))
    page.goto(BASE + "/tools.html", wait_until="networkidle")
    page.wait_for_timeout(300)
    # word count: type then clear immediately (within 120ms debounce window) and check no rebound
    page.fill("#wcInput", "你好 world 这是一段测试文本")
    page.wait_for_timeout(200)  # let debounce fire once so counts non-zero
    RESULTS["wc-before"] = page.evaluate("() => document.getElementById('wcTotal').textContent")
    # type more then clear fast (before debounce fires) to test cancel
    page.type("#wcInput", "追加")
    page.click("#wcClear")
    RESULTS["wc-immediate"] = page.evaluate("() => ({v:document.getElementById('wcInput').value, total:document.getElementById('wcTotal').textContent, lines:document.getElementById('wcLines').textContent})")
    page.wait_for_timeout(600)
    RESULTS["wc-after600ms"] = page.evaluate("() => ({v:document.getElementById('wcInput').value, total:document.getElementById('wcTotal').textContent})")
    # codec: invalid base64 -> error, then clear -> error gone, outputs empty
    page.fill("#codecInput", "中文")
    page.select_option("#codecMode", "base64-encode")
    page.click("#codecRun")
    page.wait_for_timeout(150)
    RESULTS["codec-encode-zh"] = page.evaluate("() => document.getElementById('codecOutput').value")
    page.fill("#codecInput", "!!!bad")
    page.select_option("#codecMode", "base64-decode")
    page.click("#codecRun")
    page.wait_for_timeout(150)
    RESULTS["codec-error-before-clear"] = page.evaluate("() => document.getElementById('codecError').textContent")
    page.click("#codecClear")
    page.wait_for_timeout(150)
    RESULTS["codec-after-clear"] = page.evaluate("() => ({i:document.getElementById('codecInput').value, o:document.getElementById('codecOutput').value, e:document.getElementById('codecError').textContent})")
    # json: invalid -> error, then clear
    page.fill("#jsonInput", "{bad json")
    page.click("#jsonFormat")
    page.wait_for_timeout(150)
    RESULTS["json-error-before-clear"] = page.evaluate("() => document.getElementById('jsonError').textContent")
    page.click("#jsonClear")
    page.wait_for_timeout(150)
    RESULTS["json-after-clear"] = page.evaluate("() => ({i:document.getElementById('jsonInput').value, o:document.getElementById('jsonOutput').value, e:document.getElementById('jsonError').textContent})")
    # json valid still works
    page.fill("#jsonInput", '{"a":1}')
    page.click("#jsonFormat")
    page.wait_for_timeout(150)
    RESULTS["json-valid-output"] = page.evaluate("() => document.getElementById('jsonOutput').value")
    shot(page, "tools-clear-390.png")
    ctx.close()

    # ---------- Collapse animation: mid-transition height (normal motion) ----------
    ctx = browser.new_context(viewport={"width":1100,"height":900}, timezone_id="Asia/Shanghai")
    page = ctx.new_page()
    page.route("**/*", make_handler("ok"))
    page.goto(BASE + "/", wait_until="networkidle")
    page.wait_for_timeout(700)
    def wrap_h(sel):
        return page.evaluate(f"() => {{ const e=document.querySelector('{sel}'); if(!e) return null; return Math.round(e.getBoundingClientRect().height*10)/10; }}")
    RESULTS["collapse-normal"] = {}
    for name, btn, wrap in [("materials","#btn-mat-toggle-home","#materials-collapse-wrap"),
                            ("guestbook","#btn-gb-toggle-home","#guestbook-collapse-wrap")]:
        h0 = wrap_h(wrap)
        page.click(btn)
        page.wait_for_timeout(80)
        h_mid = wrap_h(wrap)
        page.wait_for_timeout(450)
        h1 = wrap_h(wrap)
        expanded1 = page.evaluate(f"() => document.querySelector('{btn}').getAttribute('aria-expanded')")
        page.click(btn)
        page.wait_for_timeout(450)
        h2 = wrap_h(wrap)
        RESULTS["collapse-normal"][name] = {"h_open":h0,"h_mid80ms":h_mid,"h_closed":h1,"expanded_after_close":expanded1,"h_reopened":h2}
    ctx.close()

    # ---------- Reduced motion: no transition, content visible, collapse instant ----------
    ctx = browser.new_context(viewport={"width":390,"height":844}, is_mobile=True, has_touch=True,
                              timezone_id="Asia/Shanghai", reduced_motion="reduce")
    page = ctx.new_page()
    page.route("**/*", make_handler("ok"))
    page.goto(BASE + "/", wait_until="networkidle")
    page.wait_for_timeout(700)
    m = page.evaluate(MEASURE_JS)
    RESULTS["reduced-home-390"] = m
    RESULTS["reduced-transition"] = page.evaluate("""() => { const e=document.getElementById('materials-collapse-wrap');
      return e ? getComputedStyle(e).transitionDuration : null; }""")
    RESULTS["reduced-reveal-opacity"] = page.evaluate("() => [...document.querySelectorAll('.reveal')].slice(0,3).map(e=>getComputedStyle(e).opacity)")
    # instant collapse: click then immediate height (no mid value expected; after short wait fully 0)
    h0 = page.evaluate("() => Math.round(document.getElementById('materials-collapse-wrap').getBoundingClientRect().height*10)/10")
    page.click("#btn-mat-toggle-home")
    page.wait_for_timeout(60)
    h60 = page.evaluate("() => Math.round(document.getElementById('materials-collapse-wrap').getBoundingClientRect().height*10)/10")
    RESULTS["reduced-collapse"] = {"h_open":h0,"h_after60ms":h60}
    shot(page, "home-390-reduced-motion.png")
    # tools + 404 under reduced motion: overflow only
    page.goto(BASE + "/tools.html", wait_until="networkidle"); page.wait_for_timeout(300)
    RESULTS["reduced-tools-390"] = page.evaluate(MEASURE_JS)
    page.goto(BASE + "/404.html", wait_until="networkidle"); page.wait_for_timeout(300)
    RESULTS["reduced-404-390"] = page.evaluate(MEASURE_JS)
    ctx.close()

    browser.close()

with open("/workspace/retest-003/results.json","w",encoding="utf-8") as f:
    json.dump(RESULTS,f,ensure_ascii=False,indent=2)
print(json.dumps(RESULTS,ensure_ascii=False,indent=2)[:12000])
print("DONE shots in", OUTDIR)
