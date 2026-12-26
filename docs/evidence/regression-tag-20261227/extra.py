import json, pathlib, threading, http.server, socketserver
from playwright.sync_api import sync_playwright
EVID = pathlib.Path('/workspace/work/tools-hub/docs/evidence/regression-tag-20261227')
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
def serve(root,port):
    h=lambda *a,**k: H(*a,directory=root,**k); s=socketserver.ThreadingTCPServer(('127.0.0.1',port),h); threading.Thread(target=s.serve_forever,daemon=True).start(); return s
ROWS=[{'id':7,'title':'文革简论','category':'政治','type':'pdf','file_url':'/materials/a.pdf','tags':'','size_kb':100,'created_at':'2026-12-26 20:30:00'},{'id':1,'title':'花生600题','category':'行测','type':'pdf','file_url':'/materials/b.pdf','tags':'片段阅读,花生','size_kb':100,'created_at':'2026-12-26 20:30:00'}]
out={}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/opt/manus/playwright/chromium-1234/chrome-linux/chrome')
    httpd=serve('/tmp/tagmerged/public',8793)
    ctx=b.new_context(viewport={'width':390,'height':844}, is_mobile=True, has_touch=True)
    page=ctx.new_page()
    def handler(route):
        u=route.request.url
        if '/api/materials' in u: route.fulfill(status=200,content_type='application/json',body=json.dumps(ROWS,ensure_ascii=False)); return
        if '/api/visit' in u: route.fulfill(status=200,content_type='application/json',body='{}'); return
        if '/api/guestbook' in u: route.fulfill(status=200,content_type='application/json',body='[]'); return
        if '/api/' in u: route.abort(); return
        route.continue_()
    page.route('**/*',handler)
    page.goto('http://127.0.0.1:8793/',wait_until='networkidle'); page.wait_for_timeout(600)
    # collapse toggle: find materials toggle button
    tog=page.evaluate("""() => { const els=Array.from(document.querySelectorAll('.collapse-toggle')); return els.map(e=>({id:e.id, expanded:e.getAttribute('aria-expanded'), controls:e.getAttribute('aria-controls'), label:e.getAttribute('aria-label'), w:Math.round(e.getBoundingClientRect().width), h:Math.round(e.getBoundingClientRect().height)})); }""")
    out['collapse_initial']=tog
    # click first visible toggle (materials)
    btn=page.locator('.collapse-toggle').first
    if btn.is_visible():
        btn.click(); page.wait_for_timeout(400)
        out['collapse_after_collapse']=page.evaluate("""() => { const e=document.querySelector('.collapse-toggle'); return e? e.getAttribute('aria-expanded'):null }""")
        btn.click(); page.wait_for_timeout(400)
        out['collapse_after_expand']=page.evaluate("""() => { const e=document.querySelector('.collapse-toggle'); return e? e.getAttribute('aria-expanded'):null }""")
        # filter auto-expand: collapse then click tag 花生 (tag area outside collapse? click chip/tag) - tag btn is in controls always visible
        btn.click(); page.wait_for_timeout(350)
        page.get_by_role('button',name='花生',exact=True).first.click(); page.wait_for_timeout(400)
        out['collapse_after_filter']=page.evaluate("""() => { const e=document.querySelector('.collapse-toggle'); return e? e.getAttribute('aria-expanded'):null }""")
    page.screenshot(path=str(EVID/'6-collapse-390.png'))
    # gaps between tag buttons
    gaps=page.evaluate("""() => { const btns=Array.from(document.querySelectorAll('.mat-tag-btn')); if(btns.length<2) return null; const cs=getComputedStyle(document.querySelector('.mat-tag-filters')); return {gap:cs.gap, rowGap:cs.rowGap, colGap:cs.columnGap}; }""")
    out['tag_gaps']=gaps
    # selected second channel: check class + aria + computed (border-style/weight)
    sel=page.evaluate("""() => { const b=document.querySelector('.mat-tag-btn.active'); if(!b) return null; const s=getComputedStyle(b); return {text:b.textContent, pressed:b.getAttribute('aria-pressed'), borderStyle:s.borderStyle, fontWeight:s.fontWeight, bg:s.backgroundColor}; }""")
    out['selected_style']=sel
    ctx.close(); httpd.shutdown()
    # admin keyboard: focus tags input
    httpd2=serve('/tmp/tagmerged/public',8794)
    ctx=b.new_context(viewport={'width':390,'height':844}, is_mobile=True, has_touch=True)
    page=ctx.new_page()
    def h2(route):
        u=route.request.url
        if '/api/admin/session' in u: route.fulfill(status=200,content_type='application/json',body='{"ok":true}'); return
        if '/api/admin/quota' in u: route.fulfill(status=200,content_type='application/json',body=json.dumps({'databases':[{'name':'Turso 主库','status':'ok','count':1,'used_mb':1,'limit_mb':5120}]})); return
        if '/api/admin/list' in u: route.fulfill(status=200,content_type='application/json',body=json.dumps(ROWS,ensure_ascii=False)); return
        if '/api/admin/guestbook' in u: route.fulfill(status=200,content_type='application/json',body='[]'); return
        if '/api/' in u: route.abort(); return
        route.continue_()
    page.route('**/*',h2)
    page.goto('http://127.0.0.1:8794/admin/',wait_until='networkidle'); page.wait_for_timeout(800)
    page.locator('#tags').focus()
    out['admin_tags_focus']=page.evaluate("""() => document.activeElement && document.activeElement.id""")
    out['admin_tags_font']=page.evaluate("""() => getComputedStyle(document.getElementById('tags')).fontSize""")
    out['admin_tags_hint']=page.locator('#tags').evaluate("e=>e.closest('label')?.parentElement?.querySelector('.hint')?.textContent || document.querySelector('.hint')?.textContent")
    # quota fields (6.7): ensure no Neon text in quota area
    out['quota_text']=page.locator('#quota').inner_text() if page.locator('#quota').count() else ''
    out['edit_tags_btn_h']=page.locator('.btn-edit-tags').first.bounding_box() if page.locator('.btn-edit-tags').count() else None
    ctx.close(); httpd2.shutdown(); b.close()
print(json.dumps(out,ensure_ascii=False,indent=1))
pathlib.Path('/tmp/tagtest/extra-results.json').write_text(json.dumps(out,ensure_ascii=False,indent=1))
