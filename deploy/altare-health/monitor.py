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
import shutil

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


def fmt_duration(seconds):
    """持续时长：不足一天只显示时分秒，满一天带天数。"""
    seconds = max(0, int(seconds))
    d, rem = divmod(seconds, 86400)
    h, rem = divmod(rem, 3600)
    m, sec = divmod(rem, 60)
    core = f"{h}小时{m}分{sec}秒"
    return f"{d}天{core}" if d else core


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
        prev_results = STATE["results"]
        STATE["ts"] = int(time.time())
        for r in res:
            prev = next((x for x in prev_results if x["name"] == r["name"]), None)
            # 同状态续算、状态翻转重置：绿项累计正常时长，红项从变红起算
            if prev and prev.get("up") == r["up"] and "since" in prev:
                r["since"] = prev["since"]
            else:
                r["since"] = STATE["ts"]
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


def _pct(used, total):
    return round(used * 100.0 / total, 1) if total else None


# 容器配额口径（Altare free-container：CPU 125%、内存 4GiB、磁盘 15GiB）
CPU_QUOTA_CORES = float(os.environ.get("HEALTH_CPU_QUOTA_CORES", "1.25"))
MEM_QUOTA = int(os.environ.get("HEALTH_MEM_QUOTA_BYTES", str(4 * 1024 ** 3)))
DISK_QUOTA = int(os.environ.get("HEALTH_DISK_QUOTA_BYTES", str(15 * 1024 ** 3)))
_CPU_SAMPLE = {"usage": None, "ts": None, "pct": None, "source": None}


def _read_text(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read().strip()
    except OSError:
        return None


def _cgroup_dirs():
    """按 /proc/self/cgroup 找本容器 cgroup 目录（v2 与 v1），再兜底根目录。"""
    dirs = []
    text = _read_text("/proc/self/cgroup") or ""
    for line in text.splitlines():
        parts = line.split(":", 2)
        if len(parts) != 3:
            continue
        controllers, path = parts[1], parts[2]
        if controllers == "":
            dirs.append("/sys/fs/cgroup" + path)
        else:
            for c in controllers.split(","):
                dirs.append(f"/sys/fs/cgroup/{c}" + path)
    dirs += ["/sys/fs/cgroup", "/sys/fs/cgroup/cpuacct", "/sys/fs/cgroup/memory"]
    seen, out = set(), []
    for d in dirs:
        if d not in seen:
            seen.add(d)
            out.append(d)
    return out


def _cpu_usage_usec():
    """容器累计 CPU 微秒：优先 cgroup v2 cpu.stat / v1 cpuacct.usage，
    读不到则合计容器内进程 /proc/*/stat 的 utime+stime（PID 命名空间内即本容器）。"""
    for d in _cgroup_dirs():
        stat = _read_text(d + "/cpu.stat")
        if stat:
            for line in stat.splitlines():
                k, _, v = line.partition(" ")
                if k == "usage_usec":
                    return int(v), "cgroup"
        usage = _read_text(d + "/cpuacct.usage")
        if usage and usage.isdigit():
            return int(usage) // 1000, "cgroup"
    try:
        ticks = os.sysconf("SC_CLK_TCK")
        total = 0
        found = False
        for pid in os.listdir("/proc"):
            if not pid.isdigit():
                continue
            stat = _read_text(f"/proc/{pid}/stat")
            if not stat:
                continue
            # comm 可能含空格/括号，取最后一个 ) 之后字段：utime=14, stime=15
            fields = stat[stat.rfind(")") + 2:].split()
            total += int(fields[11]) + int(fields[12])
            found = True
        if found:
            return total * 1000000 // ticks, "进程合计"
    except (OSError, ValueError, IndexError):
        pass
    return None, None


def _cpu_quota_cores():
    for d in _cgroup_dirs():
        cpu_max = _read_text(d + "/cpu.max")
        if cpu_max:
            parts = cpu_max.split()
            if len(parts) == 2 and parts[0].isdigit() and int(parts[1]) > 0:
                return int(parts[0]) / int(parts[1])
            return CPU_QUOTA_CORES
        quota = _read_text(d + "/cpu.cfs_quota_us")
        period = _read_text(d + "/cpu.cfs_period_us")
        if quota and period and int(quota) > 0 and int(period) > 0:
            return int(quota) / int(period)
    return CPU_QUOTA_CORES


def _cpu_pct():
    usage, source = _cpu_usage_usec()
    if usage is None:
        return None, None
    now = time.time()
    prev_u, prev_ts = _CPU_SAMPLE["usage"], _CPU_SAMPLE["ts"]
    if prev_u is None or prev_ts is None or now - prev_ts < 0.2:
        # 首次/间隔太短：短采样一次再算，避免拿累计值冒充使用率
        time.sleep(0.5)
        usage2, source2 = _cpu_usage_usec()
        if usage2 is None:
            return None, None
        prev_u, prev_ts, usage, source, now = usage, now, usage2, source2, time.time()
    elapsed = now - prev_ts
    pct = None
    if elapsed > 0 and usage >= prev_u:
        pct = round((usage - prev_u) / (elapsed * 1000000 * _cpu_quota_cores()) * 100.0, 1)
    _CPU_SAMPLE.update({"usage": usage, "ts": now, "pct": pct, "source": source})
    return pct, source


def _mem_pct():
    for d in _cgroup_dirs():
        current = _read_text(d + "/memory.current")
        if current and current.isdigit():
            limit = _read_text(d + "/memory.max")
            total = int(limit) if limit and limit.isdigit() else MEM_QUOTA
            return _pct(int(current), total), "cgroup"
        usage = _read_text(d + "/memory.usage_in_bytes")
        if usage and usage.isdigit():
            limit = _read_text(d + "/memory.limit_in_bytes")
            total = int(limit) if limit and limit.isdigit() and int(limit) < MEM_QUOTA * 16 else MEM_QUOTA
            return _pct(int(usage), total), "cgroup"
    try:
        total_rss_kb = 0
        found = False
        for pid in os.listdir("/proc"):
            if not pid.isdigit():
                continue
            status = _read_text(f"/proc/{pid}/status")
            if not status:
                continue
            for line in status.splitlines():
                if line.startswith("VmRSS:"):
                    total_rss_kb += int(line.split()[1])
                    found = True
        if found:
            return _pct(total_rss_kb * 1024, MEM_QUOTA), "进程合计"
    except (OSError, ValueError, IndexError):
        pass
    return None, None


def _disk_pct():
    try:
        total = 0
        for root, dirs, files in os.walk(os.getcwd()):
            dirs[:] = [d for d in dirs if not os.path.islink(os.path.join(root, d))]
            for name in files:
                try:
                    total += os.path.getsize(os.path.join(root, name))
                except OSError:
                    pass
        return _pct(total, DISK_QUOTA), "容器目录"
    except OSError:
        return None, None


def server_status():
    """服务器状态（公开口径）：容器真实用量（cgroup 优先，进程合计兜底），
    分母为容器配额；读不到显示不可用，绝不用宿主机 load/meminfo/根盘冒充。"""
    cpu, cpu_src = _cpu_pct()
    mem_pct, mem_src = _mem_pct()
    disk_pct, disk_src = _disk_pct()

    def alive(port_env, default):
        try:
            import socket
            port = int(os.environ.get(port_env, str(default)))
            with socket.create_connection(("127.0.0.1", port), timeout=2):
                return True
        except Exception:
            return False

    procs = [
        ("搜索服务", alive("RUSTXNG_UPSTREAM_PORT", 8080)),
        ("健康监测", True),
        ("反代转发", alive("PROXY_PORT", 25834)),
    ]
    sources = "、".join(s for s in (cpu_src, mem_src, disk_src) if s)
    return cpu, mem_pct, disk_pct, procs, sources


def _bar(label, pct):
    if pct is None:
        return (f'<div class="metric"><span>{label}</span>'
                f'<strong>—（口径不可用）</strong></div>')
    cls = "down" if pct > 85 else "up"
    note = "（偏高）" if pct > 85 else ""
    w = max(0.0, min(100.0, pct))
    return (f'<div class="metric"><span>{label}</span><strong class="{cls}">{pct:.1f}%{note}</strong>'
            f'<span class="track"><span class="fill {cls}" style="width:{w:.1f}%"></span></span></div>')


def render_public():
    """公开页：顶部结论、异常置顶卡片、右侧服务器状态；60 秒自动刷新。
    红项延迟显示「无响应」；不出内部地址、端口、状态码、IP 等后台信息。"""
    results = sorted(STATE["results"], key=lambda r: (r["up"], r["name"]))
    ok = sum(1 for r in STATE["results"] if r["up"])
    total = len(STATE["results"])
    rows = []
    for r in results:
        cls = "up" if r["up"] else "down"
        dot = "●" if r["up"] else "●"
        label = "正常" if r["up"] else "不正常"
        delay = f'{r["ms"]}ms' if r["up"] else "无响应"
        since_ts = int(r.get("since", STATE["ts"]))
        since = fmt_duration(STATE["ts"] - since_ts)
        last = fmt_ts(STATE["ts"]) if STATE["ts"] else "—"
        rows.append(
            f'<li class="card"><span class="name">{r["name"]}</span>'
            f'<span class="{cls}">{dot} {label}</span>'
            f'<span class="delay">延迟 {delay}</span>'
            f'<span class="meta">{"已持续正常" if r["up"] else "已持续不正常"}：<span class="dur" data-since="{since_ts}">{since}</span></span>'
            f'<span class="meta">最后检查：{last}</span></li>')
    body = "\n".join(rows) or '<li class="card">探测中…</li>'
    days = max(0, (STATE["ts"] - START_TS) // 86400) if STATE["ts"] else 0
    if not total:
        headline, hcls = "探测中…", ""
    elif ok == total:
        headline, hcls = f"全部正常 {ok}/{total}", "up"
    else:
        headline, hcls = f"{total-ok} 项异常", "down"
    last_top = fmt_ts(STATE["ts"]) if STATE["ts"] else "—"
    cpu, mem_pct, disk_pct, procs, usage_sources = server_status()
    proc_rows = "".join(
        f'<div class="proc"><span>{n}</span><strong class="{"up" if a else "down"}">{"运行中" if a else "已停止"}</strong></div>'
        for n, a in procs)
    return ("<!DOCTYPE html><html lang=\"zh-CN\"><head><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
            "<meta http-equiv=\"refresh\" content=\"60\">"
            "<title>健康检查</title><style>"
            "*{box-sizing:border-box}body{font-family:system-ui,sans-serif;margin:0;padding:20px;color:#111;background:#f7f7f7}"
            ".layout{display:flex;gap:18px;max-width:980px;margin:0 auto;align-items:flex-start}"
            ".left{flex:1.4;min-width:0}.right{flex:1;min-width:240px;background:#fff;border:1px solid #e3e3e3;border-radius:12px;padding:16px}"
            "@media(max-width:760px){.layout{flex-direction:column}.right{width:100%}}"
            "h1{font-size:22px;margin:0 0 8px}.headline{font-size:26px;font-weight:800;margin:6px 0}"
            "p{margin:6px 0;font-size:14px;color:#444}ul{list-style:none;margin:14px 0;padding:0}"
            ".card{display:flex;justify-content:space-between;align-items:center;gap:8px;background:#fff;border:1px solid #e3e3e3;border-radius:10px;padding:12px 14px;margin:0 0 8px;flex-wrap:wrap}"
            ".name{font-weight:600}.delay,.meta{color:#666;font-size:13px;white-space:nowrap}"
            ".up{color:#0a7a33;font-weight:700}.down{color:#b00020;font-weight:700}"
            ".metric{margin:12px 0}.metric span:first-child{display:block;font-size:14px;margin-bottom:4px}"
            ".track{display:block;height:8px;background:#eee;border-radius:99px;overflow:hidden;margin-top:4px}"
            ".fill{display:block;height:100%}.fill.up{background:#0a7a33}.fill.down{background:#b00020}"
            ".proc{display:flex;justify-content:space-between;padding:8px 0;border-top:1px solid #eee;font-size:14px}"
            ".foot{font-size:12px;color:#888}"
            "</style></head><body><main class=\"layout\">"
            f'<section class="left"><h1>健康检查</h1><p class="headline {hcls}">{headline}</p>'
            f'<p>服务持续日期：自 {fmt_ts(START_TS)} 起已运行 <span class="dur" data-since="{START_TS}">{fmt_duration(STATE["ts"] - START_TS)}</span>（持续监控中）</p>'
            f"<p>最后检查时间：{last_top}</p>"
            '<p><a href="https://tools.sleepywhale.loc.cc" style="color:#0a7a33;font-size:14px">返回主站</a></p>'
            f"<ul>{body}</ul>"
            '<p class="foot">每分钟检查一次，这里只显示状态，不含内部信息。 <a href="https://tools.sleepywhale.loc.cc" style="color:#0a7a33">返回主站</a></p></section>'
            f'<aside class="right"><h2>服务器状态</h2><p>容器已运行：<span class="dur" data-since="{START_TS}">{fmt_duration(STATE["ts"] - START_TS)}</span>（自 {fmt_ts(START_TS)}）</p>'
            f'{_bar("CPU 使用率", cpu)}{_bar("内存使用率", mem_pct)}{_bar("磁盘使用率", disk_pct)}'
            f'<p class="foot">用量为容器配额口径（{usage_sources or "不可用"}），非宿主机。</p>'
            f'{proc_rows}</aside>'
            "<script>(function(){function f(s){s=Math.max(0,Math.floor(s));var d=Math.floor(s/86400);s%=86400;var h=Math.floor(s/3600);s%=3600;var m=Math.floor(s/60),x=s%60;var c=h+'小时'+m+'分'+x+'秒';return d?d+'天'+c:c}function tick(){var now=Math.floor(Date.now()/1000);document.querySelectorAll('.dur').forEach(function(e){e.textContent=f(now-+e.dataset.since)})}tick();setInterval(tick,1000)})()</script>" "</main></body></html>").encode("utf-8")


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = self.path.split("?")[0]
        if path in ("/", "/health"):
            body = render_public()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            # 安全响应头（只收紧不放宽）：页面是单文件内联样式+内联脚本、
            # 无外部资源、无子页面；CSP 按此实际需要写，脚本仍为内联，
            # 故 script-src 只放 'self' 并保留内联执行所需的 'unsafe-inline'
            # （与现行内联脚本兼容，不改页面结构）。HSTS 经反代/Cloudflare
            # 的 HTTPS 入口生效；nosniff 防 MIME 嗅探；Referrer 收紧为同源。
            self.send_header("Content-Security-Policy",
                             "default-src 'self'; script-src 'self' 'unsafe-inline'; "
                             "style-src 'self' 'unsafe-inline'; img-src 'self' data:; "
                             "font-src 'self'; connect-src 'self'; object-src 'none'; "
                             "base-uri 'self'; frame-ancestors *; form-action 'self'")
            self.send_header("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "same-origin")
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(404)
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    Thread(target=loop, daemon=True).start()
    HTTPServer(("0.0.0.0", PORT), Handler).serve_forever()