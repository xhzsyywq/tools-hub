import json, pathlib, threading, http.server, socketserver
from playwright.sync_api import sync_playwright
EVID = pathlib.Path('/workspace/work/tools-hub/docs/evidence/regression-tag-20261227')
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
def serve(root,port):
    h=lambda *a,**k: H(*a,directory=root,**k); s=socketserver.ThreadingTCPServer(('127.0.0.1',port),h); threading.Thread(target=s.serve_forever,daemon=True).start(); return s
ROWS=[{'id':7,'title':'文革简论','category':'政治','type':'pdf','file_url':'/materials/a.pdf','tags':'','size_kb':100,'created_at':'2026-12-26 20:30:00'},{'id':1,'title':'花生600题','category':'行测','type':'pdf','file_url':'/materials/b.pdf','tags':'片段阅读,花生','size_kb':100,'created_at':'2026-12-26 20:30:00'},{'id':9,'title':'资料九','category':'行测','type':'pdf','file_url':'/materials/c.pdf','tags':'pdf,片段阅读','size_kb':100,'created_at':'2026-12-26 20:30:00'},{'id':10,'title':'资料十','category':'政治','type':'pdf','file_url':'/materials/d.pdf','tags':'PDF,花生','size_kb':100,'created_at':'2026-12-26 20:30:00'}]
out={}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/opt/manus/playwright/chromium-1234/chrome-linux/chrome')
    httpd=serve('/tmp/tagmerged/public',8795)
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
    page.goto('http://127.0.0.1:8795/',wait_until='networkidle'); page.wait_for_timeout(600)
    page.locator('#materialsTagWrap').scroll_into_view_if_needed(); page.wait_for_timeout(300)
    page.screenshot(path=str(EVID/'5-5.1-tags-390.png'))
    page.get_by_role('button',name='花生',exact=True).first.click(); page.wait_for_timeout(300)
    page.locator('#materialsList').scroll_into_view_if_needed(); page.wait_for_timeout(200)
    page.screenshot(path=str(EVID/'5-5.2-filtered-390.png'))
    page.locator('#materialsSearch').fill('zzzqqq'); page.wait_for_timeout(300)
    page.locator('#materialsList').scroll_into_view_if_needed(); page.wait_for_timeout(200)
    page.screenshot(path=str(EVID/'5-5.5-empty2-390.png'))
    ctx.close(); httpd.shutdown()
    # admin list scroll + prompt edit
    httpd2=serve('/tmp/tagmerged/public',8796)
    ctx=b.new_context(viewport={'width':390,'height':844}, is_mobile=True, has_touch=True)
    page=ctx.new_page()
    calls={'tags_post':None}
    def h2(route):
        u=route.request.url; m=route.request.method
        if '/api/admin/session' in u: route.fulfill(status=200,content_type='application/json',body='{"ok":true}'); return
        if '/api/admin/quota' in u: route.fulfill(status=200,content_type='application/json',body=json.dumps({'databases':[{'name':'Turso 主库','status':'ok','count':4,'used_mb':1,'limit_mb':5120},{'name':'TiDB 备份','status':'ok','count':4,'used_mb':1,'limit_mb':5120}]})); return
        if '/api/admin/list' in u: route.fulfill(status=200,content_type='application/json',body=json.dumps(ROWS,ensure_ascii=False)); return
        if '/api/admin/guestbook' in u: route.fulfill(status=200,content_type='application/json',body='[]'); return
        if '/api/admin/material-tags' in u:
            calls['tags_post']=route.request.post_data
            route.fulfill(status=200,content_type='application/json',body='{"ok":true,"id":1,"tags":"foo,花生"}'); return
        if '/api/' in u: route.abort(); return
        route.continue_()
    page.route('**/*',h2)
    def on_dialog(d):
        out['prompt_message']=d.message; out['prompt_default']=d.default_value
        d.accept('Foo，FOO,花生')
    page.on('dialog', on_dialog)
    page.goto('http://127.0.0.1:8796/admin/',wait_until='networkidle'); page.wait_for_timeout(900)
    page.locator('#list').scroll_into_view_if_needed(); page.wait_for_timeout(300)
    page.screenshot(path=str(EVID/'2-2.6-list-390.png'))
    page.locator('.btn-edit-tags').first.click(); page.wait_for_timeout(900)
    out['tags_post_body']=calls['tags_post']
    out['mat_msg']=page.locator('#mat-msg').inner_text() if page.locator('#mat-msg').count() else ''
    page.screenshot(path=str(EVID/'2-2.6-editprompt-390.png'))
    ctx.close(); httpd2.shutdown(); b.close()
print(json.dumps(out,ensure_ascii=False,indent=1))
pathlib.Path('/tmp/tagtest/retake-results.json').write_text(json.dumps(out,ensure_ascii=False,indent=1))
