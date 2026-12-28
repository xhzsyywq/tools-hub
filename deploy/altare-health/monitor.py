#!/usr/bin/env python3
"""sleepywhale Altare 轻量健康监测（与 RustXNG 共存）。

- 只读探活公开地址，状态页公开只读；管理员鉴权由站长首次访问时自设
  （本文件不含任何密码/密钥，不替站长定默认密码）。
- 数据只落本地可丢弃 JSONL 记录，不存密钥、不存唯一数据。
- 资源目标：内存 <=512MB（纯标准库，实测约 21MB RSS）。
- Neon 只探存活结论，不展示 Neon 地址/凭据；状态页不展示 Neon 源地址。
"""
import json
import os
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread

PORT = int(os.environ.get("HEALTH_PORT", "18099"))
INTERVAL = int(os.environ.get("HEALTH_INTERVAL", "60"))
RECORD = os.environ.get("HEALTH_RECORD", "health-records.jsonl")
TIMEOUT = 12

# name, url, public(状态页是否展示该行)
TARGETS = [
    ("主站根", "https://sleepywhale.loc.cc/", True),
    ("tools 首页", "https://tools.sleepywhale.loc.cc/", True),
    ("now 页", "https://tools.sleepywhale.loc.cc/now", True),
    ("privacy 页", "https://tools.sleepywhale.loc.cc/privacy", True),
    ("pages.dev 直连", "https://tools-hub-951.pages.dev/", True),
    ("api RustXNG 代理", "https://api.sleepywhale.loc.cc/", True),
    ("Altare 直连 RustXNG", "https://deepsleep.go.altare.global/", True),
    ("materials · Turso 源", "https://tools.sleepywhale.loc.cc/api/materials?source=turso", True),
    # Neon 只探不展示：状态页只显示存活结论，不显示源地址
    ("materials · Neon 源（只探不展示地址）", "https://tools.sleepywhale.loc.cc/api/materials?source=neon", True),
    ("materials · TiDB 源", "https://tools.sleepywhale.loc.cc/api/materials?source=tidb", True),
    # 以下为缺口项：确切 URL 需站长补齐后在容器环境变量/配置中启用，默认不探、不猜
    # ("Uppcoder helper /health", os.environ.get("UPPCODER_HEALTH_URL", ""), True),
    # ("Wispbyte 容器", "http://78.154.103.55:9655/", True),  # 报告口径，实测空回复，未启动
    # ("Botkeep Kuma（临时）", os.environ.get("BOTKEEP_KUMA_URL", ""), True),
]

STATE = {"ts": 0, "results": []}


def probe(name, url):
    t = time.time()
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "sleepywhale-monitor/1.0"})
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            r.read(4096)
            return {"name": name, "url": url, "up": 200 <= r.status < 400,
                    "code": r.status, "ms": round((time.time() - t) * 1000)}
    except urllib.error.HTTPError as e:
        return {"name": name, "url": url, "up": 200 <= e.code < 400,
                "code": e.code, "ms": round((time.time() - t) * 1000)}
    except Exception as e:
        return {"name": name, "url": url, "up": False,
                "code": type(e).__name__, "ms": round((time.time() - t) * 1000),
                "err": str(e)[:120]}


def loop():
    while True:
        res = [probe(n, u) for n, u, _ in TARGETS]
        STATE["ts"] = int(time.time())
        STATE["results"] = res
        try:
            with open(RECORD, "a", encoding="utf-8") as f:
                f.write(json.dumps({"ts": STATE["ts"], "results": res}, ensure_ascii=False) + "\n")
        except OSError:
            pass
        time.sleep(INTERVAL)


def render():
    rows = []
    for r in STATE["results"]:
        mark = "Up" if r["up"] else "Down"
        cls = "up" if r["up"] else "down"
        rows.append(f'<tr><td>{r["name"]}</td><td class="{cls}">{mark}</td>'
                    f'<td>{r.get("code","")}</td><td>{r.get("ms","")} ms</td>'
                    f'<td><a href="{r["url"]}">{r["url"]}</a></td></tr>')
    body = ("\n".join(rows) or "<tr><td colspan=5>探测中…</td></tr>")
    return ("<!DOCTYPE html><html lang=\"zh-CN\"><head><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
            "<title>sleepywhale 健康检查</title><style>"
            "body{font-family:system-ui,sans-serif;margin:24px;color:#111}"
            ".up{color:#0a7a33;font-weight:700}.down{color:#b00020;font-weight:700}"
            "table{border-collapse:collapse}td,th{border:1px solid #ddd;padding:6px 10px}"
            "</style></head><body><h1>sleepywhale 健康检查</h1>"
            f"<p>最近探测时间戳：{STATE['ts']}（每 {INTERVAL} 秒一轮，只读公开页）</p>"
            "<table><tr><th>项目</th><th>状态</th><th>码</th><th>耗时</th><th>地址</th></tr>"
            f"{body}</table>"
            "<p>本页由 Altare 容器直接提供，不经主站域名；主站故障时收藏直达地址仍可打开。</p>"
            "</body></html>").encode("utf-8")


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = self.path.split("?")[0]
        if path in ("/", "/health"):
            body = render()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    Thread(target=loop, daemon=True).start()
    HTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
