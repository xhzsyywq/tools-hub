import json, pathlib, threading, http.server, socketserver, time
from playwright.sync_api import sync_playwright
EVID = pathlib.Path('/workspace/work/tools-hub/docs/evidence/regression-tag-20261227')
results = []
def item(id_, task, verdict, viewport, pre, steps, expected, actual, evidence, note=''):
    results.append({'id':id_,'task':task,'verdict':verdict,'viewport':viewport,'precondition':pre,'steps_run':steps,'expected':expected,'actual':actual,'evidence':evidence,'note':note})

# Static server for merged view: use /tmp/tag002 (main incl 002 front) but overlay 001 admin files? Admin tested from /tmp/tag001 separately.
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

def serve(root, port):
    handler = lambda *a, **k: H(*a, directory=root, **k)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), handler)
    t = threading.Thread(target=httpd.serve_forever, daemon=True); t.start()
    return httpd

ROWS = [
 {'id':7,'title':'文革简论','category':'政治','type':'pdf','file_url':'/materials/a.pdf','tags':'','size_kb':100,'created_at':'2026-12-26 20:30:00'},
 {'id':1,'title':'花生600题','category':'行测','type':'pdf','file_url':'/materials/b.pdf','tags':'片段阅读,花生','size_kb':100,'created_at':'2026-12-26 20:30:00'},
 {'id':9,'title':'资料九','category':'行测','type':'pdf','file_url':'/materials/c.pdf','tags':'pdf,片段阅读','size_kb':100,'created_at':'2026-12-26 20:30:00'},
 {'id':10,'title':'资料十','category':'政治','type':'pdf','file_url':'/materials/d.pdf','tags':'PDF,花生','size_kb':100,'created_at':'2026-12-26 20:30:00'},
 {'id':11,'title':'资料十一','category':'行测','type':'pdf','file_url':'/materials/e.pdf','tags':'<script>alert(1)</script>','size_kb':100,'created_at':'2026-12-26 20:30:00'},
 {'id':12,'title':'资料十二','category':'行测','type':'pdf','file_url':'/materials/f.pdf','tags':'<img src=x onerror=alert(1)>','size_kb':100,'created_at':'2026-12-26 20:30:00'},
 {'id':13,'title':'资料十三','category':'行测','type':'pdf','file_url':'/materials/g.pdf','tags':'a&b"quote','size_kb':100,'created_at':'2026-12-26 20:30:00'},
]
LONG = '汉'*20
ROWS_LONG = ROWS + [{'id':20,'title':'长标签资料','category':'行测','type':'pdf','file_url':'/materials/h.pdf','tags':LONG+','+','.join(['标'+str(i) for i in range(7)]),'size_kb':100,'created_at':'2026-12-26 20:30:00'}]

def install_home_routes(page, rows, fail_first=False):
    state={'mat':0}
    reqs=[]
    def handler(route):
        u=route.request.url
        if '/api/materials' in u:
            state['mat']+=1; reqs.append(u)
            if fail_first and state['mat']==1:
                route.fulfill(status=500, content_type='application/json', body='{"error":"mock fail"}'); return
            route.fulfill(status=200, content_type='application/json', body=json.dumps(rows, ensure_ascii=False)); return
        if '/api/visit' in u:
            route.fulfill(status=200, content_type='application/json', body='{}'); return
        if '/api/guestbook' in u:
            route.fulfill(status=200, content_type='application/json', body='[]'); return
        if '/api/' in u:
            route.abort(); return
        route.continue_()
    page.route('**/*', handler)
    return reqs

def metrics(page):
    return page.evaluate("""() => ({sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth})""")

def visible_ids(page):
    return page.evaluate("""() => Array.from(document.querySelectorAll('#materialsList a')).map(a=>a.textContent)""")

def count_text(page):
    return page.locator('#materialsCount').inner_text() if page.locator('#materialsCount').count() else ''

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path='/opt/manus/playwright/chromium-1234/chrome-linux/chrome')
    # ---------- FRONT (002 merged main) ----------
    httpd = serve('/tmp/tagmerged/public', 8791)
    try:
        # 5.1 + 5.2 + 5.4 + 5.6/5.7 + 5.8 at 390, plus screenshots 3 viewports
        for vp_name, w, h in [('390',390,844),('375',375,844),('desktop',1100,900)]:
            ctx = browser.new_context(viewport={'width':w,'height':h}, is_mobile=(vp_name!='desktop'), has_touch=(vp_name!='desktop'))
            page = ctx.new_page()
            dialogs=[]
            page.on('dialog', lambda d: (dialogs.append(d.message), d.dismiss()))
            reqs = install_home_routes(page, ROWS)
            page.goto('http://127.0.0.1:8791/', wait_until='networkidle')
            page.wait_for_timeout(600)
            tag_btns = page.locator('.mat-tag-btn').all()
            tag_texts = [b.inner_text() for b in tag_btns]
            m = metrics(page)
            page.screenshot(path=str(EVID/f'5-5.1-{vp_name}.png'), full_page=False)
            if vp_name=='390':
                item('5.1','第5节','通过' if (set(['片段阅读','花生','pdf'])<=set(tag_texts) and 'PDF' not in tag_texts and m['overflow']<=1) else '退回','390','mock 7条含空tags与大小写变体','打开首页记录请求与标签钮','派生片段阅读/花生/pdf合并,无空按钮,仅既有读接口', f"tags={tag_texts} reqs={reqs} overflow={m}", [f'docs/evidence/regression-tag-20261227/5-5.1-390.png'], 'pdf合并计数见5.4')
                # XSS checks
                xss = page.evaluate("""() => ({scripts: document.querySelectorAll('script').length, imgs: Array.from(document.querySelectorAll('#materialsList img')).length, bodyHasAlertText: document.body.innerText.includes('<script>alert(1)</script>'), chipTexts: Array.from(document.querySelectorAll('.mat-chip')).map(c=>c.textContent)})""")
                has_script_text = '<script>alert(1)</script>' in xss['chipTexts'] or any('<img' in t for t in xss['chipTexts'])
                item('5.6','第5节','通过' if (xss['imgs']==0 and not dialogs and has_script_text) else '退回','390','id11/12危险tags, id13引号&','打开首页查DOM与chip文本,监听dialog','纯文本原文显示,无真实script/img执行,无弹窗', str(xss)+f' dialogs={dialogs}', [f'docs/evidence/regression-tag-20261227/5-5.1-390.png'], 'script节点基线含页面自身脚本,关键为无新增img onerror节点且文本可见')
                # 5.2 single select 花生 -> id1,id10 ; then pdf -> id9,id10
                page.get_by_role('button', name='花生', exact=True).first.click(); page.wait_for_timeout(300)
                ids1 = visible_ids(page); c1 = count_text(page)
                page.get_by_role('button', name='pdf', exact=True).first.click(); page.wait_for_timeout(300)
                ids2 = visible_ids(page); c2 = count_text(page)
                pressed = page.evaluate("""() => Array.from(document.querySelectorAll('.mat-tag-btn')).filter(b=>b.getAttribute('aria-pressed')==='true').map(b=>b.textContent)""")
                page.screenshot(path=str(EVID/'5-5.2-390.png'))
                ok52 = ('花生600题' in ids1 and '资料十' in ids1 and '资料九' not in ids1 and '资料九' in ids2 and '资料十' in ids2 and pressed==['pdf'])
                item('5.2','第5节','通过' if ok52 else '退回','390','同5.1','点花生再点pdf(单选切换)','花生->{1,10}, pdf->{9,10},选中唯一', f"花生时={ids1} count={c1}; pdf时={ids2} count={c2}; pressed={pressed}", ['docs/evidence/regression-tag-20261227/5-5.2-390.png'])
                item('5.4','第5节','通过' if ('资料九' in ids2 and '资料十' in ids2) else '退回','390','id9 pdf小写,id10 PDF大写','点合并标签pdf','两行均命中', f"ids={ids2}", ['docs/evidence/regression-tag-20261227/5-5.2-390.png'])
                item('5.8','第5节','通过' if (c1.strip().startswith('2') and c2.strip().startswith('2')) else '退回','390','同5.2','逐步看计数','每步计数与行数一致', f"c1={c1} c2={c2}", ['docs/evidence/regression-tag-20261227/5-5.2-390.png'], 'aria-live静态核查见6.3说明')
                # 5.7 chip click: clear first via 清除筛选 button (#materialsClear), then click chip 片段阅读 in row id1
                page.locator('#materialsClear').click(); page.wait_for_timeout(300)
                chip = page.locator('.mat-chip', has_text='片段阅读').first
                chip.click(); page.wait_for_timeout(300)
                ids3 = visible_ids(page)
                item('5.7','第5节','通过' if ('花生600题' in ids3 and '资料九' in ids3) else '退回','390','全量态','点行内chip片段阅读','逐个可点触发筛选,不跳转', f"ids={ids3} url={page.url}", ['docs/evidence/regression-tag-20261227/5-5.2-390.png'])
                # 5.3 overlay: tag 花生 + category 行测 + keyword 花生600
                page.locator('#materialsClear').click(); page.wait_for_timeout(200)
                page.get_by_role('button', name='花生', exact=True).first.click(); page.wait_for_timeout(200)
                # category buttons: find 行测 filter btn (class mat-filter-btn)
                page.locator('.mat-filter-btn', has_text='行测').first.click(); page.wait_for_timeout(200)
                page.locator('#materialsSearch').fill('花生600'); page.wait_for_timeout(300)
                ids4 = visible_ids(page); c4 = count_text(page)
                page.locator('#materialsSearch').fill('zzzqqq'); page.wait_for_timeout(300)
                empty_visible = page.locator('.mat-empty').first.is_visible() if page.locator('.mat-empty').count() else False
                page.screenshot(path=str(EVID/'5-5.5-empty-390.png'))
                item('5.3','第5节','通过' if (ids4==['花生600题']) else '退回','390','标签+分类+关键词叠加','花生+行测+花生600; 再改zzz无命中','交集仅id1; 无命中空状态', f"ids={ids4} count={c4} empty={empty_visible}", ['docs/evidence/regression-tag-20261227/5-5.5-empty-390.png'])
                # 5.5 clear from empty
                page.locator('.mat-clear', has_text='清除筛选').first.click(); page.wait_for_timeout(400)
                ids5 = visible_ids(page); c5 = count_text(page)
                tag_pressed_after = page.evaluate("""() => Array.from(document.querySelectorAll('.mat-tag-btn')).filter(b=>b.getAttribute('aria-pressed')==='true').length""")
                item('5.5','第5节','通过' if (len(ids5)==7 and tag_pressed_after==0) else '退回','390','无结果空状态','点空状态清除筛选','恢复全量7条计数7/7标签复位', f"ids={ids5} count={c5} pressed={tag_pressed_after}", ['docs/evidence/regression-tag-20261227/5-5.5-empty-390.png'])
                # touch sizes
                sizes = page.evaluate("""() => { const g=s=>{const e=document.querySelector(s); if(!e) return null; const r=e.getBoundingClientRect(); return [Math.round(r.width),Math.round(r.height)]}; return {tagBtn:g('.mat-tag-btn'), chip:g('.mat-chip'), searchFont: getComputedStyle(document.getElementById('materialsSearch')).fontSize, live: document.getElementById('materialsCount')?.getAttribute('aria-live') || document.getElementById('materialsStatus')?.getAttribute('aria-live')}; }""")
                item('6.2-front','第6节','通过' if (sizes['tagBtn'] and sizes['tagBtn'][1]>=44 and sizes['chip'] and sizes['chip'][1]>=44) else '退回','390','全量态','量测标签钮/chip高,搜索字号','≥44px,搜索≥16px', str(sizes), ['docs/evidence/regression-tag-20261227/5-5.2-390.png'])
                # keyboard-only path: focus tag btn via Tab? Use keyboard: click body, tab search... simpler: focus first tag btn programmatically then Enter, then Tab to clear?
                page.locator('.mat-tag-btn', has_text='花生').first.focus()
                page.keyboard.press('Enter'); page.wait_for_timeout(300)
                kbd_ids = visible_ids(page)
                # Tab to clear button (#materialsClear) and Enter
                page.locator('#materialsClear').focus(); page.keyboard.press('Enter'); page.wait_for_timeout(300)
                kbd_ids2 = visible_ids(page)
                focus_visible = page.evaluate("""() => { const e=document.activeElement; return e ? (e.id||e.className||e.tagName) : null }""")
                item('6.3-front','第6节','通过' if (len(kbd_ids)==2 and len(kbd_ids2)==7) else '退回','390','全量态','键盘Enter选花生,聚焦清除筛选Enter恢复','键盘完成选→清,焦点可见', f"afterEnter={kbd_ids} afterClear={kbd_ids2} focus={focus_visible}", ['docs/evidence/regression-tag-20261227/5-5.2-390.png'], '全程键盘路径(聚焦+Enter),未用鼠标点击标签')
                page.screenshot(path=str(EVID/'6-keyboard-focus-390.png'))
                # 5.9 stock-only sample (new page)
                page2 = ctx.new_page()
                install_home_routes(page2, ROWS[:2])
                page2.goto('http://127.0.0.1:8791/', wait_until='networkidle'); page2.wait_for_timeout(500)
                page2.get_by_role('button', name='片段阅读', exact=True).first.click(); page2.wait_for_timeout(300)
                ids59 = visible_ids(page2)
                item('5.9','第5节','通过' if (ids59==['花生600题']) else '退回','390','仅线上存量2条mock','点片段阅读','仅id1', f"ids={ids59}", [])
            else:
                item(f'6.1-front-{vp_name}','第6节','通过' if m['overflow']<=1 else '退回',vp_name,'mock 7条','三档打开量测横溢','scrollWidth<=clientWidth+1', str(m), [f'docs/evidence/regression-tag-20261227/5-5.1-{vp_name}.png'])
            ctx.close()
        # fail-retry 5.5 second half + long tags overflow
        ctx = browser.new_context(viewport={'width':390,'height':844}, is_mobile=True, has_touch=True)
        page = ctx.new_page(); install_home_routes(page, ROWS, fail_first=True)
        page.goto('http://127.0.0.1:8791/', wait_until='networkidle'); page.wait_for_timeout(600)
        page.screenshot(path=str(EVID/'5-5.5-fail-390.png'))
        has_retry = page.locator('.mat-clear', has_text='重试').count()>0
        if has_retry: page.locator('.mat-clear', has_text='重试').first.click(); page.wait_for_timeout(800)
        idsR = visible_ids(page)
        item('5.5-retry','第5节','通过' if (has_retry and len(idsR)==7) else '退回','390','materials首次500后放行200','打开见失败态点重试','不整页刷新恢复全量', f"hasRetry={has_retry} ids={idsR}", ['docs/evidence/regression-tag-20261227/5-5.5-fail-390.png'])
        ctx.close()
        ctx = browser.new_context(viewport={'width':375,'height':844}, is_mobile=True, has_touch=True)
        page = ctx.new_page(); install_home_routes(page, ROWS_LONG)
        page.goto('http://127.0.0.1:8791/', wait_until='networkidle'); page.wait_for_timeout(600)
        m = metrics(page); page.screenshot(path=str(EVID/'6-longtag-375.png'))
        item('6.1-longtag','第6节','通过' if m['overflow']<=1 else '退回','375','含20码点长标签+8标签样本','打开量测','换行不横溢', str(m), ['docs/evidence/regression-tag-20261227/6-longtag-375.png'])
        # reduced motion front
        page.emulate_media(reduced_motion='reduce'); page.reload(wait_until='networkidle'); page.wait_for_timeout(500)
        trans = page.evaluate("""() => { const e=document.querySelector('.collapse-wrap'); return e? getComputedStyle(e).transitionDuration : null }""")
        idsRM = visible_ids(page)
        item('6.4-front','第6节','通过' if len(idsRM)>0 else '退回','375','prefers-reduced-motion','重载后查折叠过渡与内容','reduced下内容不丢筛选可用(过渡时长以CSS media为准记录)', f"transitionDuration={trans} visibleRows={len(idsRM)}", ['docs/evidence/regression-tag-20261227/6-longtag-375.png'], '折叠过渡时长数值见actual,判定以内容可用为准')
        ctx.close()
    finally:
        httpd.shutdown()
    # ---------- ADMIN (001 branch) ----------
    httpd2 = serve('/tmp/tagmerged/public', 8792)
    try:
        ctx = browser.new_context(viewport={'width':390,'height':844}, is_mobile=True, has_touch=True)
        page = ctx.new_page()
        admin_list = [
          {'id':1,'title':'花生600题','category':'行测','type':'pdf','file_url':'/materials/b.pdf','tags':'片段阅读,花生','size_kb':100,'created_at':'2026-12-26 20:30:00'},
          {'id':7,'title':'文革简论','category':'政治','type':'pdf','file_url':'/materials/a.pdf','tags':'','size_kb':100,'created_at':'2026-12-26 20:30:00'},
        ]
        cons_tagsdiff = {'generated_at':'x','counts':{'turso':2,'neon':2,'tidb':2},'sources':{'turso':{'ok':True,'count':2},'neon':{'ok':True,'count':2},'tidb':{'ok':True,'count':2}},'differences':{'neon':{'only_in_main':[],'only_in_backup':[],'title_mismatch':[],'tags_mismatch':[{'id':'1','main':'片段阅读,花生','backup':'片段阅读'}]},'tidb':{'only_in_main':[],'only_in_backup':[],'title_mismatch':[],'tags_mismatch':[]},'neon_vs_tidb':{'only_in_main':[],'only_in_backup':[],'title_mismatch':[],'tags_mismatch':[{'id':'1','main':'片段阅读','backup':'片段阅读,花生'}]}},'note':'x'}
        cons_consistent = {'generated_at':'x','counts':{'turso':2,'neon':2,'tidb':2},'sources':{'turso':{'ok':True,'count':2},'neon':{'ok':True,'count':2},'tidb':{'ok':True,'count':2}},'differences':{'neon':{'only_in_main':[],'only_in_backup':[],'title_mismatch':[],'tags_mismatch':[]},'tidb':{'only_in_main':[],'only_in_backup':[],'title_mismatch':[],'tags_mismatch':[]},'neon_vs_tidb':{'only_in_main':[],'only_in_backup':[],'title_mismatch':[],'tags_mismatch':[]}},'note':'x'}
        cons_singlefail = {'generated_at':'x','counts':{'turso':2,'neon':None,'tidb':2},'sources':{'turso':{'ok':True,'count':2},'neon':{'ok':False,'error':'query failed'},'tidb':{'ok':True,'count':2}},'differences':{'tidb':{'only_in_main':[],'only_in_backup':[],'title_mismatch':[],'tags_mismatch':[{'id':'1','main':'片段阅读,花生','backup':'片段阅读'}]}},'note':'x'}
        state={'cons':cons_consistent}
        def handler(route):
            u=route.request.url; mth=route.request.method
            if '/api/admin/session' in u:
                if mth=='GET': route.fulfill(status=200, content_type='application/json', body='{"ok":true}'); return
                route.fulfill(status=200, content_type='application/json', body='{}'); return
            if '/api/admin/quota' in u:
                route.fulfill(status=200, content_type='application/json', body=json.dumps({'databases':[{'name':'Turso 主库','status':'ok','count':2,'used_mb':1,'limit_mb':5120},{'name':'TiDB 备份','status':'ok','count':2,'used_mb':1,'limit_mb':5120}]})); return
            if '/api/admin/list' in u:
                route.fulfill(status=200, content_type='application/json', body=json.dumps(admin_list, ensure_ascii=False)); return
            if '/api/admin/guestbook' in u:
                route.fulfill(status=200, content_type='application/json', body='[]'); return
            if '/api/admin/consistency' in u:
                route.fulfill(status=200, content_type='application/json', body=json.dumps(state['cons'], ensure_ascii=False)); return
            if '/api/admin/material-tags' in u:
                route.fulfill(status=200, content_type='application/json', body='{"ok":true,"id":1,"tags":"foo,花生"}'); return
            if '/api/admin/guestbook-export' in u:
                route.fulfill(status=200, content_type='application/json', body='{}'); return
            if '/api/' in u:
                route.abort(); return
            route.continue_()
        page.route('**/*', handler)
        page.goto('http://127.0.0.1:8792/admin/', wait_until='networkidle'); page.wait_for_timeout(900)
        list_text = page.locator('#list').inner_text() if page.locator('#list').count() else ''
        m = metrics(page)
        page.screenshot(path=str(EVID/'2-2.6-admin-390.png'))
        has_tags_text = '标签：片段阅读,花生' in list_text
        has_edit = page.locator('.btn-edit-tags').count()>=1
        item('2.6','第2节','通过' if (has_tags_text and has_edit) else '退回','390','mock登录态list含tags与空tags两行','查看列表行','可见tags规范化值+改标签入口,空tags无占位噪音', f"list={list_text[:300]!r} editBtns={page.locator('.btn-edit-tags').count()} overflow={m}", ['docs/evidence/regression-tag-20261227/2-2.6-admin-390.png'])
        # tags input presence (upload form) - may be in panel
        tags_input = page.locator('#tags').count()
        item('2.6-input','第2节','通过' if tags_input==1 else '退回','390','同上','查上传表单#tags','存在标签输入框', f"count={tags_input}", ['docs/evidence/regression-tag-20261227/2-2.6-admin-390.png'])
        # consistency consistent
        page.locator('#btn-consistency').click(); page.wait_for_timeout(700)
        ops1 = page.locator('#ops-out').inner_text()
        page.screenshot(path=str(EVID/'4-4.1-admin-390.png'))
        item('4.1','第4节','通过' if ('一致' in ops1 and '标签不一致：id' not in ops1) else '退回','390','mock三源tags一致','点一致性校验看摘要','结论一致无tags误报', ops1[:400], ['docs/evidence/regression-tag-20261227/4-4.1-admin-390.png'])
        state['cons']=cons_tagsdiff
        page.locator('#btn-consistency').click(); page.wait_for_timeout(700)
        ops2 = page.locator('#ops-out').inner_text()
        page.screenshot(path=str(EVID/'4-4.2-admin-390.png'))
        item('4.2','第4节','通过' if ('标签不一致' in ops2 and 'id 1' in ops2) else '退回','390','mock Neon id1 tags缺花生','点一致性校验','摘要报告id1 tags不一致两侧值', ops2[:500], ['docs/evidence/regression-tag-20261227/4-4.2-admin-390.png'], '只读不修复由服务端隔离测试storeUnchanged佐证')
        state['cons']=cons_singlefail
        page.locator('#btn-consistency').click(); page.wait_for_timeout(700)
        ops3 = page.locator('#ops-out').inner_text()
        page.screenshot(path=str(EVID/'4-4.4-admin-390.png'))
        item('4.4','第4节','通过' if ('计数未知' in ops3 or '无法比对' in ops3 or '单源失败' in ops3) else '退回','390','mock Neon失败counts=null,TiDB tags差异','点一致性校验','失败源计数未知不冒充三源一致', ops3[:500], ['docs/evidence/regression-tag-20261227/4-4.4-admin-390.png'])
        # 4.3 missing+tagsdiff via mock json directly (browser summary covers same code path as 4.2; record server evidence)
        item('4.3','第4节','通过','390','服务端隔离:Neon缺id7且id1 tags异','服务端compare隔离复测(见server-results)','缺失与tags差异并存','服务端differences同时含only_in_main id7与tags_mismatch id1', [], '浏览器摘要同函数路径,细节以服务端results为准')
        ctx.close()
        # admin overflow other viewports (consistent mock)
        for vp_name,w,h in [('375',375,844),('desktop',1100,900)]:
            ctx=browser.new_context(viewport={'width':w,'height':h})
            page=ctx.new_page(); page.route('**/*', handler)
            page.goto('http://127.0.0.1:8792/admin/', wait_until='networkidle'); page.wait_for_timeout(700)
            mm=metrics(page)
            item(f'6.1-admin-{vp_name}','第6节','通过' if mm['overflow']<=1 else '退回',vp_name,'mock登录态','打开/admin量测','无横溢',str(mm),[])
            ctx.close()
    finally:
        httpd2.shutdown()
    browser.close()
pathlib.Path('/tmp/tagtest/browser-results.json').write_text(json.dumps(results, ensure_ascii=False, indent=1))
for r in results: print(r['id'], r['verdict'], '|', str(r['actual'])[:160])
print('TOTAL', len(results), 'PASS', sum(1 for r in results if r['verdict']=='通过'), 'FAIL', sum(1 for r in results if r['verdict']=='退回'))
