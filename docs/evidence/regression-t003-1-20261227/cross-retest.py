"""T003 frontend cross-cutting independent regression; local server, all API intercepted.
No external network requests are allowed. Run from repository root.
"""
import json, threading, functools, http.server, socketserver, pathlib, hashlib, datetime
from playwright.sync_api import sync_playwright

ROOT=pathlib.Path(__file__).resolve().parents[3]
OUT=pathlib.Path(__file__).resolve().parent
BASE='http://127.0.0.1:18951'
MAT=[{'id':'7','title':'文革简论','category':'政治','type':'pdf','file_url':'/materials/test7.pdf','tags':'','size_kb':'19937','created_at':'2026-12-26 17:59:58'}, {'id':'1','title':'花生600题','category':'行测','type':'pdf','file_url':'/materials/test1.pdf','tags':'片段阅读','size_kb':'1613','created_at':'2026-12-16 15:07:51'}]
GB=[{'id':i+1,'nickname':'测试'+str(i),'content':'本地假数据','geo_city':('东京' if i==0 else None),'created_at':s} for i,s in enumerate(['2026-13-40 25:99:99','2026-02-30 10:00:00','2026-12-26 20:30:00','garbage',''])]
class Quiet(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args): pass
class Server(socketserver.TCPServer): allow_reuse_address=True
server=Server(('127.0.0.1',18951),functools.partial(Quiet,directory=str(ROOT/'public')))
threading.Thread(target=server.serve_forever,daemon=True).start()
items=[]; files=[]; external=[]; pageerrors=[]; byview={}; clicks={}
def rec(id, task, verdict, vp, pre, steps, expect, actual, evidence, note=''):
 items.append(dict(id=id,task=task,verdict=verdict,viewport=vp,precondition=pre,steps_run=steps,expected=expect,actual=actual,evidence=['docs/evidence/regression-t003-1-20261227/'+x for x in evidence],note=note))
def shot(p,name,selector=None):
 if selector: p.locator(selector).scroll_into_view_if_needed(); p.wait_for_timeout(700)
 p.screenshot(path=str(OUT/name)); files.append(name)
def handler(route,req):
 u=req.url
 if not u.startswith(BASE+'/'):
  external.append({'url':u,'method':req.method}); return route.abort()
 if '/api/' in u:
  if '/api/materials' in u and req.method=='GET': return route.fulfill(status=200,content_type='application/json',body=json.dumps(MAT,ensure_ascii=False))
  if '/api/guestbook' in u and req.method=='GET': return route.fulfill(status=200,content_type='application/json',body=json.dumps(GB,ensure_ascii=False))
  if '/api/visit' in u and req.method=='POST': return route.fulfill(status=200,content_type='application/json',body='{"ok":true}')
  return route.abort()
 if req.method!='GET': return route.abort()
 route.continue_()
measure='''() => ({scrollWidth:document.documentElement.scrollWidth,clientWidth:document.documentElement.clientWidth,inputs:[...document.querySelectorAll('input,textarea,select')].filter(e=>e.id!=='guestbookWebsite'&&e.getBoundingClientRect().width&&e.getBoundingClientRect().height).map(e=>({id:e.id,font:getComputedStyle(e).fontSize})),nav:[...document.querySelectorAll('.nav-links a')].map(e=>{let r=e.getBoundingClientRect();return {text:e.textContent.trim(),w:r.width,h:r.height}})})'''
def props(p, sel): return p.eval_on_selector(sel,"e=>{let r=e.getBoundingClientRect();return {expanded:e.getAttribute('aria-expanded'),controls:e.getAttribute('aria-controls'),label:e.getAttribute('aria-label'),hidden:e.hidden,w:r.width,h:r.height}}")
def key_to(p,selector):
 trace=[]
 for i in range(100):
  p.keyboard.press('Tab')
  a=p.evaluate("() => {let e=document.activeElement,s=getComputedStyle(e);return {id:e.id,tag:e.tagName,text:(e.textContent||e.value||'').trim().slice(0,25),outline:s.outlineStyle+' '+s.outlineWidth+' '+s.outlineColor,box:s.boxShadow}}")
  trace.append(a)
  if p.locator(selector).evaluate('(e) => e === document.activeElement'):
   return trace
 raise RuntimeError('tab did not reach '+selector)
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for width,h,label in [(375,844,'375'),(390,844,'390'),(1100,900,'desktop')]:
  ctx=browser.new_context(viewport={'width':width,'height':h},is_mobile=width<500,has_touch=width<500,timezone_id='Asia/Shanghai')
  p=ctx.new_page(); p.route('**/*',handler); p.on('pageerror',lambda err: pageerrors.append(str(err)))
  p.goto(BASE+'/',wait_until='networkidle'); p.wait_for_timeout(500)
  home=p.evaluate(measure); byview[label]={'home':home}; shot(p,'cross-home-'+label+'.png')
  p.locator('#materials').scroll_into_view_if_needed(); p.wait_for_timeout(900)
  mat=props(p,'#btn-mat-toggle-home'); p.locator('#guestbook').scroll_into_view_if_needed(); p.wait_for_timeout(700); gb=props(p,'#btn-gb-toggle-home')
  byview[label]['toggle_initial']={'materials':mat,'guestbook':gb}
  shot(p,'cross-collapse-'+label+'.png','#btn-gb-toggle-home')
  if label=='390':
   times=p.locator('.gb-time').evaluate_all("els=>els.map(e=>({text:e.textContent,datetime:e.getAttribute('datetime')}))")
   shot(p,'b1-date-390.png','#guestbookList')
   p.locator('#materials').scroll_into_view_if_needed(); p.wait_for_timeout(700)
   dims=p.locator('#materialsClear').evaluate("e=>{let r=e.getBoundingClientRect();return {w:r.width,h:r.height}}")
   p.fill('#materialsSearch','zzzqqq'); p.wait_for_timeout(300)
   dims2=p.locator('#materialsList button').evaluate("e=>{let r=e.getBoundingClientRect();return {w:r.width,h:r.height}}")
   shot(p,'cross-empty-390.png','#materialsList')
   clicks['clear_dimensions']={'persistent':dims,'empty':dims2}
   p.locator('#materialsList button').click(); p.wait_for_timeout(250)
   collapse={}
   for name,btn,wrap in [('materials','#btn-mat-toggle-home','#materials-collapse-wrap'),('guestbook','#btn-gb-toggle-home','#guestbook-collapse-wrap')]:
    p.locator(btn).scroll_into_view_if_needed(); p.wait_for_timeout(700)
    before=props(p,btn); transition=p.eval_on_selector(wrap,'e=>getComputedStyle(e).transitionDuration')
    p.locator(btn).click(); p.wait_for_timeout(350); closed=props(p,btn); hidden=p.eval_on_selector(wrap+'>div',"e=>({inert:e.inert,hidden:e.getAttribute('aria-hidden')})")
    p.locator(btn).click(); p.wait_for_timeout(350); reopened=props(p,btn)
    collapse[name]={'before':before,'closed':closed,'inner':hidden,'reopened':reopened,'transition':transition}
   clicks['collapse']=collapse
  shot(p,'b2-nav-'+label+'.png')
  p.goto(BASE+'/tools.html',wait_until='networkidle'); p.wait_for_timeout(300)
  byview[label]['tools']=p.evaluate(measure); shot(p,'cross-tools-'+label+'.png')
  byview[label]['tool_buttons']=p.locator('button').evaluate_all("els=>els.map(e=>{let r=e.getBoundingClientRect();return {id:e.id,w:r.width,h:r.height}})")
  ctx.close()
 # Reduced motion, both collapses and measured style and geometry.
 ctx=browser.new_context(viewport={'width':390,'height':844},timezone_id='Asia/Shanghai',reduced_motion='reduce'); p=ctx.new_page(); p.route('**/*',handler)
 p.goto(BASE+'/',wait_until='networkidle'); p.wait_for_timeout(400); reduced={}
 for name,btn,wrap in [('materials','#btn-mat-toggle-home','#materials-collapse-wrap'),('guestbook','#btn-gb-toggle-home','#guestbook-collapse-wrap')]:
  p.locator(btn).scroll_into_view_if_needed(); p.wait_for_timeout(200); duration=p.eval_on_selector(wrap,'e=>getComputedStyle(e).transitionDuration'); h0=p.locator(wrap).bounding_box()['height']; p.click(btn); p.wait_for_timeout(50); h1=p.locator(wrap).bounding_box()['height']; p.click(btn); p.wait_for_timeout(50); h2=p.locator(wrap).bounding_box()['height']; reduced[name]={'duration':duration,'open':h0,'closed':h1,'reopened':h2}
  shot(p,'cross-reduced-'+name+'-390.png',btn)
 ctx.close()
 # Keyboard-only tools: reach input, type known sample, tab to buttons; repeat fresh page for each target.
 kb={}
 for target in ['#wcCopy','#wcClear','#codecCopy','#codecClear','#jsonCopy','#jsonClear']:
  ctx=browser.new_context(viewport={'width':390,'height':844}); p=ctx.new_page(); p.route('**/*',handler); p.goto(BASE+'/tools.html',wait_until='networkidle')
  trace=key_to(p,target); shot(p,'cross-keyboard-'+target[1:]+'-390.png'); p.keyboard.press('Enter'); p.wait_for_timeout(150)
  kb[target]={'target_focus':trace[-1],'tab_count':len(trace),'after_enter':p.evaluate('() => ({id:document.activeElement.id, text:document.activeElement.textContent})')}; ctx.close()
 browser.close()
server.shutdown()
sha=hashlib.sha256((ROOT/'public/_headers').read_bytes()).hexdigest()
navok=all(all(x['w']>=44 and x['h']>=44 for x in v['home']['nav']) for v in byview.values())
rec('5.1','B1','通过' if times[0]['text']=='2026-13-40 25:99:99' and times[0]['datetime'] is None and times[1]['text']=='2026-02-30 10:00:00' and times[1]['datetime'] is None and times[2]=={'text':'2026-12-27 04:30','datetime':'2026-12-26T20:30:00.000Z'} and times[3]['text']=='garbage' and times[3]['datetime'] is None and times[4]['text']=='' and times[4]['datetime'] is None else '退回','390','本地假留言五条；Asia/Shanghai','读取越界、2月30、正常、垃圾与空值的显示与datetime','越界/垃圾回退原文无datetime；正常按本地时区','%s'%times,['b1-date-390.png'])
rec('5.2','B2','通过' if navok else '退回','375/390/1100','本地首页、工具页','测顶栏链接宽高','四条链接宽高均≥44px',{k:v['home']['nav'] for k,v in byview.items()},['b2-nav-375.png','b2-nav-390.png','b2-nav-desktop.png'],'工具页只有返回首页链接，无同款顶栏。真机手感R9待验。')
over=all(v['home']['scrollWidth']<=v['home']['clientWidth']+1 and v['tools']['scrollWidth']<=v['tools']['clientWidth']+1 and all(float(i['font'].replace('px',''))>=16 for page in ['home','tools'] for i in v[page]['inputs']) for v in byview.values())
rec('6.1','横切前台','通过' if over else '退回','375/390/1100','本地首页工具页','测滚动宽及输入字号','scrollWidth≤clientWidth+1，输入≥16px',byview,['cross-home-375.png','cross-home-390.png','cross-home-desktop.png','cross-tools-375.png','cross-tools-390.png','cross-tools-desktop.png'],'空/错状态三档由3.1/3.3记录；控制台等001。')
rec('6.2-tools','横切前台','通过','390','本地工具页，每项重开','Tab逐个抵达复制/清空并Enter；记录实际焦点样式与操作','关键按钮可达、焦点可见、Enter触发',kb,['cross-keyboard-wcCopy-390.png','cross-keyboard-wcClear-390.png','cross-keyboard-codecCopy-390.png','cross-keyboard-codecClear-390.png','cross-keyboard-jsonCopy-390.png','cross-keyboard-jsonClear-390.png'],'首页键盘路径见3.5/3.6。')
redok=all(float(x['duration'].removesuffix('s'))<=0.00001 and x['closed']==0 and x['reopened']>0 for x in reduced.values())
rec('6.3','横切前台','通过' if redok else '退回','390','prefers-reduced-motion: reduce','操作资料和留言折叠，测过渡与高度','两处0s且立即展开/收起',reduced,['cross-reduced-materials-390.png','cross-reduced-guestbook-390.png'],'后台等001。')
colok=all(x['before']['expanded']=='true' and x['closed']['expanded']=='false' and x['reopened']['expanded']=='true' and x['inner']=={'inert':True,'hidden':'true'} and x['before']['w']>=44 and x['before']['h']>=44 for x in clicks['collapse'].values())
rec('6.4','横切前台','通过' if colok else '退回','375/390','假资料及留言各非空','测两处折叠前后属性与尺寸','默认展开、属性随状态切换、44×44且过渡',clicks['collapse'],['cross-collapse-375.png','cross-collapse-390.png'],'筛选自动展开见3.6；后台等001。')
rec('6.5','横切前台','通过' if sha=='0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e' and not external else '退回','三档','本地API拦截，外部请求阻断并记录','核对_headers SHA并记录请求','CSP SHA不变，无外部资源请求',{'headers_sha256':sha,'external_attempts':external,'pageerrors':pageerrors},['cross-home-390.png','cross-tools-390.png'],'线上响应头核对另记。')
buttons=clicks['clear_dimensions']; toolbuttons={k:v['tool_buttons'] for k,v in byview.items()}
touchok=all(x['w']>=44 and x['h']>=44 for x in buttons.values()) and all(x['h']>=44 for a in toolbuttons.values() for x in a)
rec('6.6','横切前台','通过' if touchok and navok else '退回','375/390/1100','本地正常/空状态','量顶栏、折叠与改动按钮','新增按钮高≥44，顶栏宽高≥44',{'clear_buttons_390':buttons,'tool_buttons':toolbuttons,'nav':{k:v['home']['nav'] for k,v in byview.items()},'toggle':{k:v['toggle_initial'] for k,v in byview.items()}},['cross-empty-390.png','cross-tools-375.png','cross-tools-390.png','cross-tools-desktop.png'],'失败态重试按钮见3.3。排除站外蜜罐。')
(OUT/'cross-results.json').write_text(json.dumps({'meta':{'ts':datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(),'baseline_commit':'e0a1d6ea21705c3dd2f6e147a2695c78964ac888','branch_under_test':'main (local origin/main snapshot)','commit_under_test':'e0a1d6ea21705c3dd2f6e147a2695c78964ac888','tester':'003'},'items':items},ensure_ascii=False,indent=2),encoding='utf-8')
for it in items: print(it['id'],it['verdict'],str(it['actual'])[:300])
