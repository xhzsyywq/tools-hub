"""Keyboard-only front-end tools test against local static files; no production writes."""
import pathlib, threading, functools, http.server, socketserver, json
from playwright.sync_api import sync_playwright
R=pathlib.Path(__file__).resolve().parents[3]; O=pathlib.Path(__file__).resolve().parent
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a): pass
class S(socketserver.TCPServer): allow_reuse_address=True
s=S(('127.0.0.1',18952),functools.partial(H,directory=str(R/'public'))); threading.Thread(target=s.serve_forever,daemon=True).start()
def route(r,q):
 if not q.url.startswith('http://127.0.0.1:18952/') or '/api/' in q.url or q.method!='GET': return r.abort()
 return r.continue_()
def tab_to(p,sel):
 trace=[]
 for _ in range(100):
  p.keyboard.press('Tab'); trace.append(p.evaluate("() => document.activeElement.id||document.activeElement.tagName"))
  if p.locator(sel).evaluate('(e)=>e===document.activeElement'): return trace
 raise Exception('not reachable: '+sel)
def focus_style(p):
 return p.evaluate("() => {let e=document.activeElement,s=getComputedStyle(e);return {id:e.id,outline:s.outlineStyle+' '+s.outlineWidth,shadow:s.boxShadow}}")
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']); results={}
 for name,inputid,text,runid,copyid,clearid in [('wc','wcInput','Hello keyboard',None,'wcCopy','wcClear'),('codec','codecInput','Hello keyboard','codecRun','codecCopy','codecClear'),('json','jsonInput','{"key":1}','jsonFormat','jsonCopy','jsonClear')]:
  c=b.new_context(viewport={'width':390,'height':844}); c.add_init_script("Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText: async v => {window.__copied=v}}})")
  p=c.new_page(); p.route('**/*',route); p.goto('http://127.0.0.1:18952/tools.html',wait_until='networkidle')
  trace={'input':tab_to(p,'#'+inputid)}; p.keyboard.insert_text(text); p.wait_for_timeout(250)
  if runid: trace['run']=tab_to(p,'#'+runid); p.keyboard.press('Enter'); p.wait_for_timeout(150)
  trace['copy']=tab_to(p,'#'+copyid); style_copy=focus_style(p); p.screenshot(path=str(O/('cross-keyboard-'+name+'-copy-390.png')))
  p.keyboard.press('Enter'); p.wait_for_timeout(100); copied=p.evaluate('() => window.__copied || null'); feedback=p.locator('#'+copyid).inner_text()
  trace['clear']=tab_to(p,'#'+clearid); style_clear=focus_style(p); p.screenshot(path=str(O/('cross-keyboard-'+name+'-clear-390.png')))
  p.keyboard.press('Enter'); p.wait_for_timeout(350); after={'input':p.locator('#'+inputid).input_value(),'focus':p.evaluate('() => document.activeElement.id')}
  if name=='wc': after.update({'total':p.locator('#wcTotal').inner_text(),'lines':p.locator('#wcLines').inner_text()}); expected='总字符数：14\n去空格字符数：13\nUTF-8 字节数：14\n中文字符数：0\n英文单词数：2\n行数：1'
  elif name=='codec': after.update({'output':p.locator('#codecOutput').input_value(),'error':p.locator('#codecError').inner_text()}); expected='SGVsbG8ga2V5Ym9hcmQ='
  else: after.update({'output':p.locator('#jsonOutput').input_value(),'error':p.locator('#jsonError').inner_text()}); expected='{\n  "key": 1\n}'
  ok=copied==expected and feedback=='已复制' and not after['input'] and after['focus']==inputid and all(not after.get(x) for x in ['output','error'])
  if name=='wc': ok=ok and after['total']=='0' and after['lines']=='0'
  results[name]={'pass':ok,'trace':trace,'copy_focus':style_copy,'clear_focus':style_clear,'copied':copied,'expected_copy':expected,'feedback':feedback,'after_clear':after}; c.close()
 b.close()
s.shutdown()
(O/'keyboard-results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n'); print(json.dumps(results,ensure_ascii=False,indent=2))
