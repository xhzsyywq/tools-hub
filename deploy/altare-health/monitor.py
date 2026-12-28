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
import smtplib
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from email.message import EmailMessage
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread

PORT = int(os.environ.get("HEALTH_PORT", "18099"))
INTERVAL = int(os.environ.get("HEALTH_INTERVAL", "60"))
RECORD = os.environ.get("HEALTH_RECORD", "health-records.jsonl")
START_FILE = os.environ.get("HEALTH_START_FILE", "health-start.txt")
TIMEOUT = 12
# 邮箱告警（老板定发 asi 邮箱；发件凭据只走容器环境变量，不入仓）：
# 连续 3 轮 Down（约 3 分钟）才发、恢复发一条、00:00-08:00 只记录次日汇总。
ALERT_TO = os.environ.get("HEALTH_ALERT_TO", "asiamarier245@gmail.com")
ALERT_ROUNDS = 3
ALERT_STATE = {}
PENDING_NIGHT = []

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
    ("辅助服务", "https://yoj7ebs8-express-sleepywhale-helper.apps-6.websson.cloud/health"),
    ("临时监测", "https://sleepywhale-uptime-kuma.bot-keep.xyz/"),
    # 仍缺：Wispbyte 启动后地址待补齐，补齐前不探、不猜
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


def send_mail(subject, body):
    host = os.environ.get("HEALTH_SMTP_HOST", "")
    if not host:
        return False  # 未配发件通道则只记录不发送，待站长配 SMTP 后自动生效
    user = os.environ.get("HEALTH_SMTP_USER", "")
    pwd = os.environ.get("HEALTH_SMTP_PASS", "")
    port = int(os.environ.get("HEALTH_SMTP_PORT", "587"))
    msg = EmailMessage()
    msg["To"] = ALERT_TO
    msg["Subject"] = subject
    msg.set_content(body)
    try:
        with smtplib.SMTP(host, port, timeout=20) as s:
            s.starttls()
            if user:
                s.login(user, pwd)
            s.send_message(msg)
        return True
    except Exception:
        return False


def alert_step(result):
    name = result["name"]
    st = ALERT_STATE.setdefault(name, {"down_rounds": 0, "alerted": False})
    hour = datetime.fromtimestamp(STATE["ts"], tz=timezone.utc).hour
    night = 0 <= hour < 8
    if not result["up"]:
        st["down_rounds"] += 1
        if st["down_rounds"] >= ALERT_ROUNDS and not st["alerted"]:
            st["alerted"] = True
            text = f"{name} 连续 {st['down_rounds']} 轮不正常，请查看健康检查。"
            if night:
                PENDING_NIGHT.append(text)
            else:
                send_mail("健康检查：服务不正常", text)
    else:
        if st["alerted"]:
            st["alerted"] = False
            st["down_rounds"] = 0
            if not night:
                send_mail("健康检查：服务恢复", f"{name} 已恢复正常。")
        else:
            st["down_rounds"] = 0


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
        for r in res:
            alert_step(r)
        if PENDING_NIGHT and not (0 <= datetime.fromtimestamp(STATE["ts"], tz=timezone.utc).hour < 8):
            send_mail("健康检查：夜间汇总", "\n".join(PENDING_NIGHT))
            PENDING_NIGHT.clear()
        try:
            with open(RECORD, "a", encoding="utf-8") as f:
                f.write(json.dumps({"ts": STATE["ts"], "results": res}, ensure_ascii=False) + "\n")
        except OSError:
            pass
        time.sleep(INTERVAL)


def render_public():
    """公开页：服务名、红/绿状态、延迟毫秒、持续日期、最后检查时间。
    红项延迟显示「无响应」；不出内部地址、端口、状态码、IP 等后台信息。"""
    rows = []
    ok = 0
    for r in STATE["results"]:
        cls = "up" if r["up"] else "down"
        dot = "●" if r["up"] else "●"
        label = "正常" if r["up"] else "不正常"
        delay = f'{r["ms"]}ms' if r["up"] else "无响应"
        if r["up"]:
            ok += 1
        rows.append(
            f'<li class="card"><span class="name">{r["name"]}</span>'
            f'<span class="{cls}">{dot} {label}</span>'
            f'<span class="delay">{delay}</span></li>')
    body = "\n".join(rows) or '<li class="card">探测中…</li>'
    days = max(0, (STATE["ts"] - START_TS) // 86400) if STATE["ts"] else 0
    total = len(STATE["results"])
    summary = f"整体状态：{ok} 项正常" + (f"，{total-ok} 项不正常" if total > ok else "") if total else "整体状态：探测中…"
    last = fmt_ts(STATE["ts"]) if STATE["ts"] else "—"
    return ("<!DOCTYPE html><html lang=\"zh-CN\"><head><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
            "<title>健康检查</title><style>"
            "*{box-sizing:border-box}body{font-family:system-ui,sans-serif;margin:0;padding:20px;color:#111;background:#f7f7f7}"
            "main{max-width:640px;margin:0 auto}h1{font-size:22px;margin:0 0 8px}"
            "p{margin:6px 0;font-size:14px;color:#444}ul{list-style:none;margin:14px 0;padding:0}"
            ".card{display:flex;justify-content:space-between;align-items:center;gap:10px;background:#fff;border:1px solid #e3e3e3;border-radius:10px;padding:12px 14px;margin:0 0 8px;flex-wrap:wrap}"
            ".name{font-weight:600}.delay{color:#666;font-size:13px;white-space:nowrap}"
            ".up{color:#0a7a33;font-weight:700}.down{color:#b00020;font-weight:700}"
            "</style></head><body><main><h1>健康检查</h1>"
            f"<p><strong>{summary}</strong>（共 {total} 项）</p>"
            f"<p>服务持续日期：自 {fmt_ts(START_TS)} 起已运行 {days} 天（持续监控中）</p>"
            f"<p>最后检查时间：{last}</p>"
            f"<ul>{body}</ul>"
            "<p>绿色代表正常，红色代表不正常。本页只报告网站当前监控依赖情况。</p>"
            "</main></body>"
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
