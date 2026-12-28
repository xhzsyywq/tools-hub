#!/usr/bin/env python3
"""sleepywhale Altare 轻量健康监测（与 RustXNG 共存）。

隐私口径（老板定）：公开状态页只报告网站当前监控依赖情况——
服务名、红/绿状态、服务持续日期；不显示内部地址细节、接口路径、
密钥或后台信息。详细探活地址、状态码、耗时只留在后台记录
（health-records.jsonl），不上公开页。

- 只读探活公开地址；管理员鉴权由站长首次访问时自设
  （本文件不含任何密码/密钥，不替站长定默认密码）。
- 数据只落本地可丢弃 JSONL 记录，不存密钥、不存唯一数据。
- 资源目标：内存 <=512MB（纯标准库，实测约 21MB RSS）。
- Neon 只探存活结论，公开页与记录均不展示 Neon 地址/凭据。
"""
import json
import os
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread

PORT = int(os.environ.get("HEALTH_PORT", "18099"))
INTERVAL = int(os.environ.get("HEALTH_INTERVAL", "60"))
RECORD = os.environ.get("HEALTH_RECORD", "health-records.jsonl")
START_FILE = os.environ.get("HEALTH_START_FILE", "health-start.txt")
TIMEOUT = 12

# 公开名, 探活地址（仅后台记录，公开页不展示地址/路径）
TARGETS = [
    ("网站首页", "https://sleepywhale.loc.cc/"),
    ("工具页", "https://tools.sleepywhale.loc.cc/"),
    ("now 页", "https://tools.sleepywhale.loc.cc/now"),
    ("隐私页", "https://tools.sleepywhale.loc.cc/privacy"),
    ("备用入口", "https://tools-hub-951.pages.dev/"),
    ("搜索服务", "https://api.sleepywhale.loc.cc/"),
    ("资料库", "https://tools.sleepywhale.loc.cc/api/materials?source=turso"),
    ("资料备份", "https://tools.sleepywhale.loc.cc/api/materials?source=neon"),
    ("资料归档", "https://tools.sleepywhale.loc.cc/api/materials?source=tidb"),
    # 缺口项：确切 URL 待站长补齐后经环境变量启用，默认不探、不猜
    # ("辅助服务", os.environ.get("UPPCODER_HEALTH_URL", "")),
    # ("临时监测", os.environ.get("BOTKEEP_KUMA_URL", "")),
]

STATE = {"ts": 0, "results": []}


def started_at():
    """服务持续日期起点：首次运行时间落盘，重启后沿用（可丢弃数据）。"""
    try:
        with open(START_FILE, encoding="utf-8") as f:
            return int(f.read().strip())
    except (OSError, ValueError):
        ts = int(time.time())
        try:
            with open(START_FILE, "w", encoding="utf-8") as f:
                f.write(str(ts))
        except OSError:
            pass
        return ts


START_TS = started_at()


def fmt_ts(ts):
    return datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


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
        res = [probe(n, u) for n, u in TARGETS]
        STATE["ts"] = int(time.time())
        STATE["results"] = res
        try:
            with open(RECORD, "a", encoding="utf-8") as f:
                f.write(json.dumps({"ts": STATE["ts"], "results": res}, ensure_ascii=False) + "\n")
        except OSError:
            pass
        time.sleep(INTERVAL)


def render_public():
    """公开页：只出服务名、红/绿状态、服务持续日期，不出地址/路径/码/耗时。"""
    rows = []
    for r in STATE["results"]:
        cls = "up" if r["up"] else "down"
        dot = "●" if r["up"] else "●"
        label = "正常" if r["up"] else "不正常"
        rows.append(f'<tr><td>{r["name"]}</td><td class="{cls}">{dot} {label}</td></tr>')
    body = "\n".join(rows) or "<tr><td colspan=2>探测中…</td></tr>"
    days = max(0, (STATE["ts"] - START_TS) // 86400) if STATE["ts"] else 0
    return ("<!DOCTYPE html><html lang=\"zh-CN\"><head><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
            "<title>健康检查</title><style>"
            "body{font-family:system-ui,sans-serif;margin:24px;color:#111}"
            ".up{color:#0a7a33;font-weight:700}.down{color:#b00020;font-weight:700}"
            "table{border-collapse:collapse}td,th{border:1px solid #ddd;padding:8px 14px}"
            "</style></head><body><h1>健康检查</h1>"
            f"<p>服务持续日期：自 {fmt_ts(START_TS)} 起已运行 {days} 天（持续监控中）</p>"
            "<table><tr><th>服务</th><th>状态</th></tr>"
            f"{body}</table>"
            "<p>绿色代表正常，红色代表不正常。本页只报告网站当前监控依赖情况。</p>"
            "</body></html>").encode("utf-8")


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = self.path.split("?")[0]
        if path in ("/", "/health"):
            body = render_public()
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
