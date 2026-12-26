"""Online readonly browser inspection: abort all API and all non-GET requests before network."""
import json,pathlib,urllib.parse,datetime
from playwright.sync_api import sync_playwright
O=pathlib.Path(__file__).resolve().parent; result={}
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']); c=b.new_context(viewport={'width':390,'height':844},user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36')
 for name,url in [('home','https://tools.sleepywhale.loc.cc/'),('tools','https://tools.sleepywhale.loc.cc/tools')]:
  p=c.new_page(); reqs=[]; csp=[]; errors=[]
  def route(r,q):
   u=urllib.parse.urlparse(q.url); decision='allow-readonly'
   if q.method!='GET' or u.path.startswith('/api/') or u.netloc!='tools.sleepywhale.loc.cc': decision='abort'
   reqs.append({'method':q.method,'host':u.netloc,'path':u.path,'decision':decision})
   if decision=='abort': return r.abort()
   return r.continue_()
  p.route('**/*',route)
  p.on('console',lambda m: csp.append('CSP阻止Cloudflare Insights外部脚本' if 'static.cloudflareinsights.com' in m.text else 'CSP阻止内联脚本' if 'Executing inline script' in m.text else 'CSP阻止其他资源') if 'Content Security Policy' in m.text else None)
  p.on('pageerror',lambda e: errors.append(str(e)[:200]))
  try:
   resp=p.goto(url,wait_until='networkidle',timeout=30000); p.wait_for_timeout(1000); status=resp.status if resp else None
  except Exception as e: status='navigation error: '+str(e)[:100]
  # CSP messages include no actual script text or query data.
  result[name]={'status':status,'requests':reqs,'csp_messages':csp,'pageerrors':errors}; p.close()
 c.close(); b.close()
(O/'online-browser-readonly.json').write_text(json.dumps({'ts':datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(),'pages':result},ensure_ascii=False,indent=2)+'\n'); print(json.dumps(result,ensure_ascii=False,indent=2))
