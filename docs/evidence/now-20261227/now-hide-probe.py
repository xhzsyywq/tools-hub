import json, threading, http.server, functools, time
from playwright.sync_api import sync_playwright
PORT=18743
handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory="/workspace/work/tools-hub-now-20261227/public")
srv=http.server.ThreadingHTTPServer(("127.0.0.1",PORT),handler)
threading.Thread(target=srv.serve_forever,daemon=True).start(); time.sleep(0.4)
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path="/usr/bin/chromium",args=["--no-sandbox"])
    pg=b.new_page(viewport={"width":390,"height":844})
    data={"updated":"2026-12-27","footer":"由 Mousa 维护","sections":[{"id":"doing","title":"正在做的事","items":["只有这一句"],"note":"待补"},{"id":"reading","title":"在读的书","items":[],"note":"待补书名"}]}
    pg.route("**/data/now.json", lambda r: r.fulfill(status=200, content_type="application/json", body=json.dumps(data,ensure_ascii=False)))
    pg.goto(f"http://127.0.0.1:{PORT}/now.html",wait_until="networkidle"); pg.wait_for_timeout(400)
    print(pg.evaluate("""()=>({titles:[...document.querySelectorAll('.now-section h2 span')].map(s=>s.textContent), body:document.getElementById('nowBody').innerText})"""))
    b.close()
srv.shutdown()
