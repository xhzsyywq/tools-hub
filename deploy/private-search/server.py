#!/usr/bin/env python3
"""私有搜索后端（Altare 容器内，与 RustXNG / 健康监测共存）。

纯 Python 标准库实现，不引入 pip 依赖。只监听容器内回环端口，由单端口
反代按路径 /private-search 转发进来（反代改动归部署包负责，本文件不碰）。

功能：随机访问凭证（只存哈希）登录与会话、搜索透传（容器内 RustXNG
JSON 接口）、网页正文代理（SSRF 防护 + 逐跳重定向复检 + 消毒提取）、
图片代理、可选翻译（选段/切分/去重/缓存，翻译源走环境变量）。

密钥不入仓：管理员令牌与翻译源凭据只读环境变量，代码与文档只写变量名。
"""
import hashlib
import hmac
import ipaddress
import json
import os
import re
import secrets
import socket
import ssl
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from collections import deque
from datetime import datetime, timedelta, timezone
from http.client import HTTPResponse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from html import escape as html_escape, unescape as html_unescape
from html.parser import HTMLParser

BASE = "/private-search"
HERE = os.path.dirname(os.path.abspath(__file__))
# 页面只留一份：同目录 index.html（002 的 deploy/private-search/index.html），不设 pages/ 子目录。
PAGES_DIR = HERE
INDEX_FILE = os.path.join(HERE, "index.html")

# --- 环境变量（只写变量名，不写值） -------------------------------------------
PORT = int(os.environ.get("PRIVATE_SEARCH_PORT", "18100"))
BIND_HOST = os.environ.get("PRIVATE_SEARCH_HOST", "127.0.0.1")
DATA_FILE = os.environ.get(
    "PRIVATE_SEARCH_DATA_FILE", os.path.join(HERE, "private-search-data.json"))
ADMIN_TOKEN_ENV = "PRIVATE_ADMIN_TOKEN"

# RustXNG 上游：优先本服务专用变量，其次部署包既有变量名，最后占位默认 8080。
# 默认值仅为占位，真实端口必须与反代的 RUSTXNG_UPSTREAM_PORT 一致（站长确认）。
UPSTREAM_HOST = (os.environ.get("PRIVATE_SEARCH_UPSTREAM_HOST")
                 or os.environ.get("RUSTXNG_UPSTREAM_HOST", "127.0.0.1"))
UPSTREAM_PORT = int(os.environ.get("PRIVATE_SEARCH_UPSTREAM_PORT")
                    or os.environ.get("RUSTXNG_UPSTREAM_PORT", "8080"))
UPSTREAM_TIMEOUT = float(os.environ.get("PRIVATE_SEARCH_UPSTREAM_TIMEOUT", "20"))

FETCH_TIMEOUT = float(os.environ.get("PRIVATE_SEARCH_FETCH_TIMEOUT", "15"))
MAX_BYTES = int(os.environ.get("PRIVATE_SEARCH_MAX_BYTES", str(5 * 1024 * 1024)))
MAX_REDIRECTS = int(os.environ.get("PRIVATE_SEARCH_MAX_REDIRECTS", "5"))
# 仅本地测试用：允许抓取回环/私网假上游。生产必须为 0（默认）。
ALLOW_PRIVATE_TEST = os.environ.get("PRIVATE_SEARCH_ALLOW_PRIVATE_TEST", "0") == "1"
RATE_PER_MIN = int(os.environ.get("PRIVATE_SEARCH_RATE_PER_MIN", "60"))
SESSION_MAX_SECONDS = int(os.environ.get("PRIVATE_SEARCH_SESSION_MAX_SECONDS", "43200"))
LOGIN_FAIL_MAX = int(os.environ.get("PRIVATE_SEARCH_LOGIN_FAIL_MAX", "5"))
LOGIN_FAIL_WINDOW = int(os.environ.get("PRIVATE_SEARCH_LOGIN_FAIL_WINDOW", "600"))

TRANSLATE_URL = os.environ.get("PRIVATE_TRANSLATE_URL", "")
TRANSLATE_API_KEY = os.environ.get("PRIVATE_TRANSLATE_API_KEY", "")
TRANSLATE_TIMEOUT = float(os.environ.get("PRIVATE_TRANSLATE_TIMEOUT", "15"))
TRANSLATE_MAX_TEXTS = int(os.environ.get("PRIVATE_TRANSLATE_MAX_TEXTS", "50"))
TRANSLATE_MAX_CHARS = int(os.environ.get("PRIVATE_TRANSLATE_MAX_CHARS", "20000"))
TRANSLATE_CACHE_MAX = int(os.environ.get("PRIVATE_TRANSLATE_CACHE_MAX", "5000"))

UA = "PrivateSearchBackend/1.0 (+stdlib)"
COOKIE_NAME = "ps_session"

# --- 凭证档位 -----------------------------------------------------------------
def add_months(dt, months):
    month = dt.month - 1 + months
    year = dt.year + month // 12
    month = month % 12 + 1
    day = min(dt.day, [31, 29 if year % 4 == 0 and (year % 100 != 0 or year % 400 == 0) else 28,
                       31, 30, 31, 30, 31, 31, 30, 31, 30, 31][month - 1])
    return dt.replace(year=year, month=month, day=day)

TIERS = {
    "3d": lambda now: now + timedelta(days=3),
    "7d": lambda now: now + timedelta(days=7),
    "15d": lambda now: now + timedelta(days=15),
    "30d": lambda now: now + timedelta(days=30),
    "6m": lambda now: add_months(now, 6),
    "1y": lambda now: add_months(now, 12),
}

def now_iso():
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

def parse_iso(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))

def sha256_hex(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()

# --- 凭证存储（本地 JSON 文件，只存哈希；重启后吊销状态仍生效） ----------------
class Store:
    def __init__(self, path):
        self.path = path
        self.lock = threading.Lock()
        self.credentials = {}  # hash -> record
        self._load()

    def _load(self):
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                data = json.load(f)
            for rec in data.get("credentials", []):
                self.credentials[rec["hash"]] = rec
        except (OSError, ValueError, KeyError):
            self.credentials = {}

    def _save_locked(self):
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump({"credentials": list(self.credentials.values())}, f,
                      ensure_ascii=False, indent=1)
        os.replace(tmp, self.path)

    def create(self, note, tier):
        token = secrets.token_urlsafe(32)  # 43 字符随机串，>=32 位要求
        created = datetime.now(timezone.utc)
        rec = {
            "id": uuid.uuid4().hex[:16],
            "hash": sha256_hex(token),
            "tail": token[-4:],  # 仅后4位，供控制台列表辨识；存量旧凭证无此字段
            "note": note or "",
            "tier": tier,
            "created_at": created.isoformat().replace("+00:00", "Z"),
            "expires_at": TIERS[tier](created).isoformat().replace("+00:00", "Z"),
            "revoked": False,
            "last_used_at": None,
        }
        with self.lock:
            self.credentials[rec["hash"]] = rec
            self._save_locked()
        return token, rec

    def by_hash(self, h):
        with self.lock:
            rec = self.credentials.get(h)
            return dict(rec) if rec else None

    def by_id(self, cid):
        with self.lock:
            for rec in self.credentials.values():
                if rec["id"] == cid:
                    return dict(rec)
        return None

    def list_all(self):
        with self.lock:
            return [dict(r) for r in self.credentials.values()]

    def touch(self, h):
        with self.lock:
            rec = self.credentials.get(h)
            if not rec:
                return
            last = rec.get("last_used_at")
            now = datetime.now(timezone.utc)
            if last and (now - parse_iso(last)).total_seconds() < 60:
                return
            rec["last_used_at"] = now.isoformat().replace("+00:00", "Z")
            self._save_locked()

    def revoke(self, cid):
        with self.lock:
            for rec in self.credentials.values():
                if rec["id"] == cid:
                    rec["revoked"] = True
                    self._save_locked()
                    return dict(rec)
        return None

    def renew(self, cid, tier):
        with self.lock:
            for rec in self.credentials.values():
                if rec["id"] == cid:
                    now = datetime.now(timezone.utc)
                    base = max(now, parse_iso(rec["expires_at"]))
                    rec["expires_at"] = TIERS[tier](base).isoformat().replace("+00:00", "Z")
                    rec["tier"] = tier
                    rec["revoked"] = False  # 续期即恢复可用（管理员明确操作）
                    self._save_locked()
                    return dict(rec)
        return None

    def rotate(self, cid, tier_override=None):
        """换发：吊销旧凭证并签发新凭证（note 沿用，tier 默认沿用旧档位）。

        返回 (新明文 token, 新记录)；旧凭证不存在返回 None。
        吊销与签发在同一把锁内完成；旧会话因凭证被吊销而实时失效。
        """
        with self.lock:
            old = None
            for rec in self.credentials.values():
                if rec["id"] == cid:
                    old = rec
                    break
            if old is None:
                return None
            old["revoked"] = True
            tier = tier_override or old.get("tier") or "7d"
            if tier not in TIERS:
                tier = "7d"
            token = secrets.token_urlsafe(32)
            created = datetime.now(timezone.utc)
            rec = {
                "id": uuid.uuid4().hex[:16],
                "hash": sha256_hex(token),
                "tail": token[-4:],
                "note": old.get("note") or "",
                "tier": tier,
                "created_at": created.isoformat().replace("+00:00", "Z"),
                "expires_at": TIERS[tier](created).isoformat().replace("+00:00", "Z"),
                "revoked": False,
                "last_used_at": None,
            }
            self.credentials[rec["hash"]] = rec
            self._save_locked()
            return token, dict(rec)

    def delete(self, cid):
        """硬删除：仅已吊销/已过期记录可删，生效中拒绝（防误删在用凭证）。

        返回 (结果, 记录快照)：结果为 "ok"/"not_found"/"active"。
        删除后记录从库中彻底移除，列表不再出现，单条接口一律 404。
        """
        with self.lock:
            for h, rec in list(self.credentials.items()):
                if rec["id"] == cid:
                    expired = parse_iso(rec["expires_at"]) <= datetime.now(timezone.utc)
                    if not rec.get("revoked") and not expired:
                        return "active", dict(rec)
                    snapshot = dict(rec)
                    del self.credentials[h]
                    self._save_locked()
                    return "ok", snapshot
        return "not_found", None

def public_rec(rec):
    out = {k: rec[k] for k in ("id", "note", "tier", "created_at",
                               "expires_at", "revoked", "last_used_at")}
    # tail：新凭证为 token 后4位；存量旧凭证无此字段时返回 ****（不编造）
    out["tail"] = rec.get("tail") or "****"
    out["expired"] = parse_iso(rec["expires_at"]) <= datetime.now(timezone.utc)
    out["status"] = "revoked" if rec.get("revoked") else ("expired" if out["expired"] else "active")
    return out

STORE = Store(DATA_FILE)
SESSIONS = {}  # session hash -> {cred_hash, cred_id, expires_at(datetime)}
SESSIONS_LOCK = threading.Lock()

def cred_valid(rec):
    if not rec or rec.get("revoked"):
        return False
    return parse_iso(rec["expires_at"]) > datetime.now(timezone.utc)

# --- 登录失败限速 / 接口限速 ---------------------------------------------------
FAIL_LOCK = threading.Lock()
FAILURES = {}  # ip -> deque[timestamps]
RATE_LOCK = threading.Lock()
RATE_HITS = {}  # cred_id -> deque[timestamps]

def login_blocked(ip):
    with FAIL_LOCK:
        dq = FAILURES.setdefault(ip, deque())
        cutoff = time.time() - LOGIN_FAIL_WINDOW
        while dq and dq[0] < cutoff:
            dq.popleft()
        return len(dq) >= LOGIN_FAIL_MAX

def login_failed(ip):
    with FAIL_LOCK:
        FAILURES.setdefault(ip, deque()).append(time.time())

def login_ok(ip):
    with FAIL_LOCK:
        FAILURES.pop(ip, None)

def rate_limited(cred_id):
    with RATE_LOCK:
        dq = RATE_HITS.setdefault(cred_id, deque())
        cutoff = time.time() - 60
        while dq and dq[0] < cutoff:
            dq.popleft()
        if len(dq) >= RATE_PER_MIN:
            return True
        dq.append(time.time())
        return False

# --- SSRF 防护与受控抓取 --------------------------------------------------------
BLOCKED_NETS = [ipaddress.ip_network(n) for n in (
    "0.0.0.0/8", "10.0.0.0/8", "100.64.0.0/10", "127.0.0.0/8",
    "169.254.0.0/16", "172.16.0.0/12", "192.0.0.0/24", "192.0.2.0/24",
    "192.88.99.0/24", "192.168.0.0/16", "198.18.0.0/15", "198.51.100.0/24",
    "203.0.113.0/24", "240.0.0.0/4", "255.255.255.255/32",
    "::/128", "::1/128", "64:ff9b::/96", "100::/64", "2001:db8::/32",
    "fc00::/7", "fe80::/10", "ff00::/8",
)]
BLOCKED_HOSTS = {"localhost", "metadata.google.internal", "metadata"}

class FetchError(Exception):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code
        self.message = message

def ip_blocked(ip_str):
    try:
        ip = ipaddress.ip_address(ip_str)
    except ValueError:
        return True
    if ALLOW_PRIVATE_TEST:
        return False
    if (ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast
            or ip.is_reserved or ip.is_unspecified):
        return True
    return any(ip in net for net in BLOCKED_NETS if ip.version == net.version)

def validate_url(url):
    """校验 scheme/host 并解析 DNS 复检 IP（防 rebinding：后续直连已校验 IP）。"""
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme not in ("http", "https"):
        raise FetchError("bad_scheme", "仅允许 http/https 链接")
    host = (parsed.hostname or "").lower()
    if not host:
        raise FetchError("bad_url", "链接缺少主机名")
    if host in BLOCKED_HOSTS or host.endswith(".localhost") or host.endswith(".local"):
        raise FetchError("ssrf_blocked", "该地址被拒绝（本机/内网地址）")
    if not ALLOW_PRIVATE_TEST and "." not in host and ":" not in host:
        raise FetchError("ssrf_blocked", "该地址被拒绝（单标签主机名）")
    port = parsed.port or (443 if parsed.scheme == "https" else 80)
    try:
        infos = socket.getaddrinfo(host, port, proto=socket.IPPROTO_TCP)
    except (socket.gaierror, UnicodeError):
        raise FetchError("dns_failed", "域名解析失败")
    ips = sorted({info[4][0] for info in infos})
    if not ips:
        raise FetchError("dns_failed", "域名解析失败")
    for ip in ips:
        if ip_blocked(ip):
            raise FetchError("ssrf_blocked", "该地址指向内网/本机，已拒绝抓取")
    return parsed, host, port, ips

def fetch_url(url, max_bytes=None, timeout=None):
    """受控抓取：逐跳重定向复检、直连已校验 IP、大小上限、超时。

    返回 dict: status, content_type, body(bytes), truncated, final_url
    """
    max_bytes = MAX_BYTES if max_bytes is None else max_bytes
    timeout = FETCH_TIMEOUT if timeout is None else timeout
    current = url
    for _hop in range(MAX_REDIRECTS + 1):
        parsed, host, port, ips = validate_url(current)
        ip = ips[0]
        path = parsed.path or "/"
        if parsed.query:
            path += "?" + parsed.query
        is_https = parsed.scheme == "https"
        try:
            sock = socket.create_connection((ip, port), timeout=timeout)
            sock.settimeout(timeout)
            if is_https:
                ctx = ssl.create_default_context()
                sock = ctx.wrap_socket(sock, server_hostname=host)
            host_header = host if port in (80, 443) else "%s:%d" % (host, port)
            req = ("GET %s HTTP/1.1\r\nHost: %s\r\nUser-Agent: %s\r\n"
                   "Accept: text/html,application/xhtml+xml,image/*,*/*;q=0.5\r\n"
                   "Accept-Language: zh-CN,zh;q=0.8,en;q=0.5\r\n"
                   "Connection: close\r\n\r\n" % (path, host_header, UA))
            sock.sendall(req.encode("utf-8", "ignore"))
            resp = HTTPResponse(sock, method="GET")
            resp.begin()
            status = resp.status
            headers = {k.lower(): v for k, v in resp.getheaders()}
            if status in (301, 302, 303, 307, 308):
                location = headers.get("location", "")
                resp.read()  # 排空后关闭
                sock.close()
                if not location:
                    raise FetchError("bad_redirect", "重定向缺少目标地址")
                current = urllib.parse.urljoin(current, location)
                continue
            body = resp.read(max_bytes + 1)
            truncated = len(body) > max_bytes
            if truncated:
                body = body[:max_bytes]
            sock.close()
            return {"status": status,
                    "content_type": headers.get("content-type", ""),
                    "body": body, "truncated": truncated,
                    "final_url": current}
        except FetchError:
            raise
        except (socket.timeout, TimeoutError):
            raise FetchError("timeout", "抓取超时（%s 秒）" % int(timeout))
        except ssl.SSLError:
            raise FetchError("tls_error", "目标站点 TLS 握手失败")
        except OSError:
            raise FetchError("connect_failed", "连接目标站点失败")
    raise FetchError("too_many_redirects", "重定向次数过多，已停止抓取")

def decode_body(body, content_type):
    m = re.search(r"charset=([\w\-]+)", content_type or "", re.I)
    candidates = []
    if m:
        candidates.append(m.group(1))
    head = body[:4096].decode("ascii", "ignore")
    m2 = re.search(r"charset=[\"']?([\w\-]+)", head, re.I)
    if m2:
        candidates.append(m2.group(1))
    candidates += ["utf-8", "gb18030"]
    for enc in candidates:
        try:
            return body.decode(enc)
        except (UnicodeDecodeError, LookupError):
            continue
    return body.decode("utf-8", "replace")

# --- 正文提取与消毒（纯标准库 HTMLParser） --------------------------------------
# 实体解码口径（与 Cue 审计确认）：
# - 正文路径 Extractor(convert_charrefs=True)：HTMLParser 已对文本节点与属性
#   值（title/meta/href/src/alt）各解码一次，handle_data/title/meta 拿到的是
#   解码后文本，html 输出再 escape 一次即正确；此处再 unescape 会双重解码
#   （源 &amp;amp; -> &amp; -> &，html 回写成 &amp; 改变原意），故正文路径不加解码。
# - 搜索透传路径（RustXNG 原样 JSON）：上游若把抓取到的 HTML 转义文本原样
#   放进 title/snippet 等展示字段，前端 textContent 直显会看到 &amp; &quot; &#39;
#   原文。此路径未经过 HTMLParser，必须在后端对展示字段做且仅做一次
#   html.unescape；url/link 等链接字段不解码（其 &amp; 由前端设 href 时浏览器
#   按属性规则处理，且避免 &amp; 误吞后续参数名如 &copy= 的双重解码风险）。
SKIP_TAGS = {"script", "style", "iframe", "object", "embed", "svg", "form",
             "nav", "header", "footer", "aside", "noscript", "button",
             "select", "textarea", "input", "video", "audio", "canvas", "map"}
BLOCK_TAGS = {"p", "h1", "h2", "h3", "h4", "h5", "h6", "li", "blockquote", "figcaption"}
INLINE_TAGS = {"strong", "em", "b", "i", "code", "span", "small", "sub", "sup"}
SKIP_CLASS_RE = re.compile(r"(nav|menu|sidebar|footer|header|comment|related|"
                           r"recommend|advert|promo|share|social|breadcrumb|"
                           r"cookie|popup|toolbar)", re.I)

class Extractor(HTMLParser):
    def __init__(self, base_url):
        super().__init__(convert_charrefs=True)
        self.base_url = base_url
        self.title = ""
        self.meta = {}
        self.blocks = []       # (tag, text, sanitized_html)
        self.body_text = []
        self.skip_depth = 0
        self.in_title = False
        self.cur = None        # 当前块 {tag, text[], html[], inline_stack[]}
        self.list_stack = []

    def _abs(self, ref):
        return urllib.parse.urljoin(self.base_url, ref or "")

    def handle_starttag(self, tag, attrs):
        ad = dict(attrs)
        if tag == "meta":
            key = (ad.get("name") or ad.get("property") or "").lower()
            if key and ad.get("content"):
                self.meta[key] = ad["content"]
            return
        if self.skip_depth:
            if tag not in ("br", "img", "meta", "link", "hr"):
                self.skip_depth += 1
            return
        cls = (ad.get("class", "") + " " + ad.get("id", "")).lower()
        if tag in SKIP_TAGS or (tag in ("div", "section", "span", "ul", "ol")
                                and SKIP_CLASS_RE.search(cls)):
            self.skip_depth = 1
            return
        if tag == "title":
            self.in_title = True
            return
        if tag in ("ul", "ol"):
            self.list_stack.append(tag)
            if self.cur is None:
                self._flush_list_open(tag)
            return
        if tag in BLOCK_TAGS:
            if self.cur is not None:
                self._close_cur()
            self.cur = {"tag": tag, "text": [], "html": [], "inline": []}
            return
        if tag == "img":
            src = ad.get("src") or ad.get("data-src") or ""
            if src and not src.startswith("data:"):
                frag = '<img src="%s" alt="%s">' % (
                    html_escape(BASE + "/api/image?url=" + urllib.parse.quote(self._abs(src), safe=""),
                                quote=True),
                    html_escape(ad.get("alt", ""), quote=True))
                if self.cur is not None:
                    self.cur["html"].append(frag)
                else:
                    self.blocks.append(("p", ad.get("alt", ""), "<p>%s</p>" % frag))
            return
        if tag == "br":
            if self.cur is not None:
                self.cur["html"].append("<br>")
            return
        if self.cur is not None:
            if tag == "a":
                href = ad.get("href", "")
                if href and not href.startswith(("#", "javascript:", "mailto:", "tel:")):
                    self.cur["html"].append(
                        '<a href="%s" rel="noopener noreferrer">' % html_escape(
                            BASE + "/api/article?url=" + urllib.parse.quote(self._abs(href), safe=""),
                            quote=True))
                    self.cur["inline"].append("a")
                return
            if tag in INLINE_TAGS:
                self.cur["html"].append("<%s>" % tag)
                self.cur["inline"].append(tag)

    def _flush_list_open(self, tag):
        pass  # 列表结构由 li 块承载，输出时用 p 呈现（最小版）

    def handle_endtag(self, tag):
        if self.in_title and tag == "title":
            self.in_title = False
            return
        if self.skip_depth:
            self.skip_depth -= 1
            return
        if tag in ("ul", "ol") and self.list_stack:
            self.list_stack.pop()
            return
        if self.cur is not None:
            if tag == self.cur["tag"]:
                self._close_cur()
                return
            if tag in self.cur["inline"]:
                # 关闭到该标签为止的内联标签
                while self.cur["inline"]:
                    t = self.cur["inline"].pop()
                    self.cur["html"].append("</%s>" % t)
                    if t == tag:
                        break
                return

    def _close_cur(self):
        cur = self.cur
        self.cur = None
        while cur["inline"]:
            cur["html"].append("</%s>" % cur["inline"].pop())
        text = re.sub(r"\s+", " ", "".join(cur["text"])).strip()
        html = "".join(cur["html"]).strip()
        if text or "<img" in html:
            if not html:
                html = html_escape(text)
            if cur["tag"] not in ("p",) and not html.startswith("<" + cur["tag"]):
                html = "<%s>%s</%s>" % (cur["tag"], html, cur["tag"])
            self.blocks.append((cur["tag"], text, html))

    def handle_data(self, data):
        if self.in_title:
            self.title += data
            return
        if self.skip_depth:
            return
        self.body_text.append(data)
        if self.cur is not None:
            self.cur["text"].append(data)
            self.cur["html"].append(html_escape(data))

    def finish(self):
        if self.cur is not None:
            self._close_cur()
        return self

def extract_article(html_text, base_url):
    parser = Extractor(base_url)
    try:
        parser.feed(html_text)
    except Exception:
        pass
    parser.finish()
    title = parser.title.strip() or parser.meta.get("og:title", "")
    author = parser.meta.get("author", "")
    date = (parser.meta.get("article:published_time")
            or parser.meta.get("publishdate") or parser.meta.get("date") or "")
    blocks = parser.blocks
    block_text_len = sum(len(t) for _, t, _ in blocks)
    body_text = re.sub(r"\s+", " ", " ".join(parser.body_text)).strip()
    if blocks and block_text_len >= 120:
        html_out = "\n".join(h for _, _, h in blocks)
        text_out = "\n".join(t for _, t, _ in blocks if t)
        return {"title": title, "author": author, "date": date,
                "html": html_out, "text": text_out, "mode": "html"}
    if body_text:
        paras = [p.strip() for p in re.split(r"\n{2,}|\r\n|\n", body_text) if p.strip()]
        if not paras:
            paras = [body_text]
        html_out = "\n".join("<p>%s</p>" % html_escape(p) for p in paras)
        return {"title": title, "author": author, "date": date,
                "html": html_out, "text": "\n".join(paras), "mode": "text"}
    return {"title": title, "author": author, "date": date,
            "html": "", "text": "", "mode": "error"}

# --- 翻译（最小可用：选段/切分/去重/缓存/总量上限；源走环境变量） -----------------
CJK_RE = re.compile(r"[一-鿿぀-ヿ가-힯]")
LATIN_RE = re.compile(r"[A-Za-z]")
URL_RE = re.compile(r"https?://\S+|www\.\S+", re.I)
EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
CODE_SPAN_RE = re.compile(r"`[^`]*`")
NUMBER_RE = re.compile(r"\b\d[\d,]*\.?\d*\b")
PROTECTED_KINDS = {"domain", "url", "link", "date", "engine", "source", "code"}
AUTO_ARTICLE_KINDS = {"title", "heading", "caption"}

TRANSLATE_CACHE = {}
CACHE_LOCK = threading.Lock()

def is_chinese(text):
    cjk = len(CJK_RE.findall(text))
    latin = len(LATIN_RE.findall(text))
    return cjk >= 2 and cjk >= latin * 0.5

def is_code_like(text):
    if "```" in text:
        return True
    code_marks = sum(text.count(m) for m in ("{", "}", ";", "=>", "()", "://", " = "))
    letters = len(LATIN_RE.findall(text))
    if code_marks >= 3 and code_marks >= max(1, letters // 20):
        return True
    if re.search(r"\b(import|from|function|return|def|class)\s+[\w.(]", text) and code_marks >= 1:
        return True
    return False

def split_sentences(text):
    parts = re.split(r"(?<=[.!?。！？])\s+", text.strip())
    return [p for p in (s.strip() for s in parts) if p]

def pick_summary_sentence(text, query):
    sentences = split_sentences(text)
    if not sentences:
        return text.strip()[:200]
    if query:
        q = query.lower()
        for s in sentences:
            if q in s.lower():
                return s[:200]
    return sentences[0][:200]

def protect_tokens(text):
    holders = []
    def repl(m):
        holders.append(m.group(0))
        return "⟦%d⟧" % (len(holders) - 1)
    out = CODE_SPAN_RE.sub(repl, text)
    out = URL_RE.sub(repl, out)
    out = EMAIL_RE.sub(repl, out)
    out = NUMBER_RE.sub(repl, out)
    return out, holders

def restore_tokens(text, holders):
    for i, orig in enumerate(holders):
        text = text.replace("⟦%d⟧" % i, orig)
    return text

def call_translate_upstream(texts, target_lang):
    """调用环境变量配置的翻译源。契约见 README：POST JSON -> {translations[]}。"""
    payload = json.dumps({
        "texts": texts,
        "target_lang": target_lang,
        "system_hint": "Translate faithfully. Keep brand names, person names, "
                       "code, commands, URLs and numbers unchanged.",
    }, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(TRANSLATE_URL, data=payload, method="POST")
    req.add_header("Content-Type", "application/json")
    if TRANSLATE_API_KEY:
        req.add_header("Authorization", "Bearer " + TRANSLATE_API_KEY)
    with urllib.request.urlopen(req, timeout=TRANSLATE_TIMEOUT) as resp:
        data = json.loads(resp.read().decode("utf-8", "replace"))
    out = data.get("translations")
    if not isinstance(out, list) or len(out) != len(texts):
        raise ValueError("翻译源返回格式不符")
    return [str(x) for x in out]

def select_for_translate(item, idx, mode, scene, query, full, target_lang):
    """返回 (待译文本或 None, 跳过原因或 None)。"""
    kind = str(item.get("kind", "paragraph")).lower()
    text = str(item.get("text", ""))
    if mode == "none":
        return None, "mode_none"
    if kind in PROTECTED_KINDS:
        return None, "protected_kind"
    if not text.strip():
        return None, "empty"
    if target_lang == "zh" and is_chinese(text):
        return None, "already_chinese"
    if is_code_like(text):
        return None, "code_like"
    if not LATIN_RE.search(text) and not CJK_RE.search(text):
        return None, "no_text"
    if mode == "single" or full:
        return text, None
    # smart 模式
    if scene == "search":
        rank = item.get("rank", idx)
        try:
            rank = int(rank)
        except (TypeError, ValueError):
            rank = idx
        if rank >= 10:
            return None, "beyond_first_10"
        if kind == "summary":
            return pick_summary_sentence(text, query), None
        if kind == "title":
            return text, None
        return None, "scene_not_auto"
    # article 场景
    if kind in AUTO_ARTICLE_KINDS:
        return text, None
    if kind == "paragraph":
        if item.get("is_first") or (query and query.lower() in text.lower()):
            return text, None
        return None, "not_priority"
    return None, "scene_not_auto"

def translate_items(body):
    mode = str(body.get("mode", "smart")).lower()
    if mode not in ("none", "smart", "single"):
        mode = "smart"
    scene = str(body.get("scene", "search")).lower()
    if scene not in ("search", "article"):
        scene = "search"
    target_lang = str(body.get("target_lang") or "zh")
    query = str(body.get("query") or "")
    full = bool(body.get("full")) and mode != "none"
    items = body.get("items") or []
    if not isinstance(items, list):
        items = []
    items = items[:500]

    results = []
    pending = []  # (result_index, protected_text, holders, cache_key)
    total_chars = 0
    for idx, raw in enumerate(items):
        item = raw if isinstance(raw, dict) else {"text": str(raw)}
        text = str(item.get("text", ""))
        entry = {"id": item.get("id", idx), "kind": item.get("kind", "paragraph"),
                 "original": text, "translated": text, "is_translated": False,
                 "skipped_reason": None, "cached": False}
        to_tr, reason = select_for_translate(item, idx, mode, scene, query, full, target_lang)
        if to_tr is None:
            entry["skipped_reason"] = reason
            results.append(entry)
            continue
        if len(pending) >= TRANSLATE_MAX_TEXTS or total_chars + len(to_tr) > TRANSLATE_MAX_CHARS:
            entry["skipped_reason"] = "over_limit"
            results.append(entry)
            continue
        total_chars += len(to_tr)
        protected, holders = protect_tokens(to_tr)
        cache_key = sha256_hex(target_lang + "\0" + protected)
        with CACHE_LOCK:
            cached = TRANSLATE_CACHE.get(cache_key)
        if cached is not None:
            entry["translated"] = restore_tokens(cached, holders)
            entry["is_translated"] = True
            entry["cached"] = True
            results.append(entry)
            continue
        pending.append((len(results), protected, holders, cache_key, to_tr))
        results.append(entry)

    upstream_configured = bool(TRANSLATE_URL)
    if pending:
        if not upstream_configured:
            for ridx, _p, _h, _k, _t in pending:
                results[ridx]["skipped_reason"] = "upstream_not_configured"
        else:
            try:
                translations = call_translate_upstream(
                    [p for _i, p, _h, _k, _t in pending], target_lang)
                with CACHE_LOCK:
                    for (ridx, protected, holders, cache_key, _t), tr in zip(pending, translations):
                        restored = restore_tokens(tr, holders)
                        results[ridx]["translated"] = restored
                        results[ridx]["is_translated"] = True
                        if len(TRANSLATE_CACHE) >= TRANSLATE_CACHE_MAX:
                            TRANSLATE_CACHE.pop(next(iter(TRANSLATE_CACHE)), None)
                        TRANSLATE_CACHE[cache_key] = tr
            except Exception:
                for ridx, _p, _h, _k, _t in pending:
                    results[ridx]["skipped_reason"] = "upstream_error"

    return {
        "mode": mode, "scene": scene, "target_lang": target_lang,
        "upstream_configured": upstream_configured,
        "translated_count": sum(1 for r in results if r["is_translated"]),
        "cached_count": sum(1 for r in results if r.get("cached")),
        "results": results,
    }

# --- HTTP 服务 ------------------------------------------------------------------
PLACEHOLDER_HTML = """<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>私有搜索（测试功能）</title></head>
<body>
<h1>私有搜索 <small>测试功能</small></h1>
<p>请先输入访问凭证登录。页面（登录页/搜索页/阅读页/管理页）由前端页负责，
本入口仅为后端占位，接口契约见部署说明。</p>
<form method="post" action="/private-search/login">
<label>访问凭证 <input name="token" type="password" required></label>
<button type="submit">登录</button>
</form>
</body></html>"""

STATIC_TYPES = {".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8",
                ".js": "text/javascript; charset=utf-8", ".png": "image/png",
                ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".svg": "image/svg+xml",
                ".ico": "image/x-icon", ".webp": "image/webp", ".json": "application/json"}

class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *args):
        pass  # 不记录请求行，避免凭证/查询泄漏到日志

    # 工具
    def _send_json(self, status, obj, extra_headers=None):
        data = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        for k, v in (extra_headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    def _send_bytes(self, status, data, content_type, extra_headers=None):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        for k, v in (extra_headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    def _read_body(self):
        length = int(self.headers.get("Content-Length", "0") or "0")
        if length <= 0:
            return b""
        if length > 1024 * 1024:
            raise ValueError("body_too_large")
        return self.rfile.read(length)

    def _json_body(self):
        raw = self._read_body()
        if not raw:
            return {}
        ctype = self.headers.get("Content-Type", "")
        if "application/x-www-form-urlencoded" in ctype:
            parsed = urllib.parse.parse_qs(raw.decode("utf-8", "replace"))
            return {k: v[0] for k, v in parsed.items()}
        try:
            obj = json.loads(raw.decode("utf-8"))
            return obj if isinstance(obj, dict) else {}
        except ValueError:
            return {}

    def _cookie(self, name):
        raw = self.headers.get("Cookie", "")
        for part in raw.split(";"):
            part = part.strip()
            if part.startswith(name + "="):
                return part[len(name) + 1:]
        return ""

    def _client_ip(self):
        """登录限速用的来源 IP。

        本服务只监听回环并由同容器反代按 /private-search 转发。对端是回环时
        才认反代写的 X-Forwarded-For（取链最左真实访客）/X-Real-IP；
        对端非回环（被误直连）时忽略一切转发头，防伪造绕过限速。
        """
        peer = self.client_address[0]
        try:
            peer_ip = ipaddress.ip_address(peer)
        except ValueError:
            return peer
        if not peer_ip.is_loopback:
            return peer
        xff = self.headers.get("X-Forwarded-For", "")
        if xff:
            first = xff.split(",")[0].strip()
            try:
                ipaddress.ip_address(first)
                return first
            except ValueError:
                pass
        real = (self.headers.get("X-Real-IP", "") or "").strip()
        if real:
            try:
                ipaddress.ip_address(real)
                return real
            except ValueError:
                pass
        return peer

    def _current_cred(self):
        """会话 Cookie -> 凭证记录（实时复检吊销/过期，吊销立即失效）。"""
        token = self._cookie(COOKIE_NAME)
        if not token:
            return None
        th = sha256_hex(token)
        with SESSIONS_LOCK:
            sess = SESSIONS.get(th)
            if not sess:
                return None
            if sess["expires_at"] <= datetime.now(timezone.utc):
                SESSIONS.pop(th, None)
                return None
            cred_hash = sess["cred_hash"]
        rec = STORE.by_hash(cred_hash)
        if not cred_valid(rec):
            return None
        STORE.touch(cred_hash)
        return rec

    def _require_auth(self):
        rec = self._current_cred()
        if rec is None:
            self._send_json(401, {"error": "unauthorized",
                                  "message": "未登录或凭证无效/过期/已被吊销"})
            return None
        if rate_limited(rec["id"]):
            self._send_json(429, {"error": "rate_limited", "message": "请求过于频繁，请稍后再试"})
            return None
        return rec

    def _admin_ok(self):
        token = os.environ.get(ADMIN_TOKEN_ENV, "")
        if not token:
            self._send_json(503, {"error": "admin_disabled",
                                  "message": "管理员令牌未配置（%s），后台不可用" % ADMIN_TOKEN_ENV})
            return False
        given = self.headers.get("X-Admin-Token", "")
        if not given:
            auth = self.headers.get("Authorization", "")
            if auth.lower().startswith("bearer "):
                given = auth[7:].strip()
        if not hmac.compare_digest(given, token):
            self._send_json(401, {"error": "unauthorized", "message": "管理员鉴权失败"})
            return False
        return True

    # 路由
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path.rstrip("/") or "/"
        qs = urllib.parse.parse_qs(parsed.query)
        try:
            if path == BASE:
                return self._serve_entry()
            if path.startswith(BASE + "/api/admin/"):
                return self._admin_get(path)
            if path == BASE + "/api/search":
                return self._api_search(qs)
            if path == BASE + "/api/article":
                return self._api_article(qs)
            if path == BASE + "/api/image":
                return self._api_image(qs)
            if path == BASE + "/api/me":
                return self._api_me()
            if path.startswith(BASE + "/"):
                return self._serve_static(path[len(BASE) + 1:])
            self._send_json(404, {"error": "not_found"})
        except BrokenPipeError:
            pass
        except Exception:
            try:
                self._send_json(500, {"error": "internal_error", "message": "服务内部错误"})
            except Exception:
                pass

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path.rstrip("/") or "/"
        try:
            if path in (BASE + "/login", BASE + "/api/login"):
                return self._login()
            if path in (BASE + "/logout", BASE + "/api/logout"):
                return self._logout()
            if path == BASE + "/api/translate":
                return self._api_translate()
            if path.startswith(BASE + "/api/admin/"):
                return self._admin_post(path)
            self._send_json(404, {"error": "not_found"})
        except BrokenPipeError:
            pass
        except ValueError:
            self._send_json(413, {"error": "body_too_large", "message": "请求体过大"})
        except Exception:
            try:
                self._send_json(500, {"error": "internal_error", "message": "服务内部错误"})
            except Exception:
                pass

    def do_DELETE(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path.rstrip("/") or "/"
        try:
            if path.startswith(BASE + "/api/admin/"):
                return self._admin_delete(path)
            self._send_json(404, {"error": "not_found"})
        except BrokenPipeError:
            pass
        except Exception:
            try:
                self._send_json(500, {"error": "internal_error", "message": "服务内部错误"})
            except Exception:
                pass

    do_HEAD = do_GET

    # 页面入口与静态文件（唯一一份页面：同目录 index.html，即 deploy/private-search/index.html）
    def _serve_entry(self):
        index = INDEX_FILE
        if os.path.isfile(index):
            with open(index, "rb") as f:
                return self._send_bytes(200, f.read(), STATIC_TYPES[".html"],
                                        {"Cache-Control": "no-store"})
        return self._send_bytes(200, PLACEHOLDER_HTML.encode("utf-8"),
                                "text/html; charset=utf-8", {"Cache-Control": "no-store"})

    def _serve_static(self, rel):
        if rel.startswith("api/"):
            return self._send_json(404, {"error": "not_found"})
        safe = os.path.normpath(rel).replace("\\", "/")
        if safe.startswith("../") or safe == ".." or os.path.isabs(safe):
            return self._send_json(404, {"error": "not_found"})
        # 只允许页面静态资源；后端源码、文档与凭证数据文件绝不对外（PAGES_DIR 即本目录，须显式拦）
        if safe in ("server.py", "README.md", "private-search-data.json") or safe.endswith(".py"):
            return self._send_json(404, {"error": "not_found"})
        full = os.path.join(PAGES_DIR, safe)
        if not os.path.isfile(full) or os.path.commonpath([full, PAGES_DIR]) != PAGES_DIR:
            return self._send_json(404, {"error": "not_found"})
        ext = os.path.splitext(safe)[1].lower()
        with open(full, "rb") as f:
            data = f.read()
        self._send_bytes(200, data, STATIC_TYPES.get(ext, "application/octet-stream"),
                         {"Cache-Control": "no-store"})

    # 登录 / 登出
    def _login(self):
        ip = self._client_ip()
        if login_blocked(ip):
            return self._send_json(429, {"error": "rate_limited",
                                         "message": "登录失败次数过多，请稍后再试"},
                                  {"Retry-After": str(LOGIN_FAIL_WINDOW)})
        body = self._json_body()
        token = str(body.get("token") or body.get("credential")
                    or body.get("access_token") or "").strip()
        rec = STORE.by_hash(sha256_hex(token)) if token else None
        if not cred_valid(rec):
            login_failed(ip)
            return self._send_json(401, {"error": "invalid_credential",
                                         "message": "凭证无效、过期或已被吊销"})
        login_ok(ip)
        STORE.touch(rec["hash"])
        expires_at = parse_iso(rec["expires_at"])
        session_exp = min(datetime.now(timezone.utc) + timedelta(seconds=SESSION_MAX_SECONDS),
                          expires_at)
        max_age = max(0, int((session_exp - datetime.now(timezone.utc)).total_seconds()))
        session_token = secrets.token_urlsafe(32)
        with SESSIONS_LOCK:
            SESSIONS[sha256_hex(session_token)] = {
                "cred_hash": rec["hash"], "cred_id": rec["id"], "expires_at": session_exp}
        cookie = ("%s=%s; HttpOnly; Secure; SameSite=Lax; Path=%s; Max-Age=%d"
                  % (COOKIE_NAME, session_token, BASE, max_age))
        self._send_json(200, {"ok": True, "note": rec["note"],
                              "credential_expires_at": rec["expires_at"],
                              "session_max_age_seconds": max_age},
                        {"Set-Cookie": cookie})

    def _logout(self):
        token = self._cookie(COOKIE_NAME)
        if token:
            with SESSIONS_LOCK:
                SESSIONS.pop(sha256_hex(token), None)
        cookie = ("%s=; HttpOnly; Secure; SameSite=Lax; Path=%s; Max-Age=0"
                  % (COOKIE_NAME, BASE))
        self._send_json(200, {"ok": True}, {"Set-Cookie": cookie})

    def _api_me(self):
        rec = self._require_auth()
        if rec is None:
            return
        self._send_json(200, {"ok": True, "id": rec["id"], "note": rec["note"],
                              "tier": rec["tier"], "expires_at": rec["expires_at"],
                              "last_used_at": rec.get("last_used_at")})

    # 搜索透传（容器内 RustXNG JSON 接口，不经 25834）
    # 展示字段（title/snippet/summary/abstract/source/domain）只解码一次 HTML
    # 实体；url/link/date 等非展示字段原样透传，JSON 形状不变（见上方解码口径）。
    _SEARCH_DISPLAY_FIELDS = ("title", "snippet", "summary", "abstract",
                              "source", "domain")

    def _unescape_search_payload(self, payload):
        """对已解析的搜索 JSON 做展示字段一次解码；非 dict/list 原样返回。"""
        if isinstance(payload, dict):
            for key in self._SEARCH_DISPLAY_FIELDS:
                val = payload.get(key)
                if isinstance(val, str) and "&" in val:
                    payload[key] = html_unescape(val)
            for val in payload.values():
                if isinstance(val, (dict, list)):
                    self._unescape_search_payload(val)
        elif isinstance(payload, list):
            for item in payload:
                if isinstance(item, (dict, list)):
                    self._unescape_search_payload(item)
        return payload

    def _api_search(self, qs):
        if self._require_auth() is None:
            return
        q = (qs.get("q") or [""])[0].strip()
        if not q:
            return self._send_json(400, {"error": "missing_query", "message": "缺少查询词 q"})
        upstream_url = "http://%s:%d/search?%s" % (
            UPSTREAM_HOST, UPSTREAM_PORT,
            urllib.parse.urlencode({"q": q, "format": "json"}))
        try:
            req = urllib.request.Request(upstream_url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=UPSTREAM_TIMEOUT) as resp:
                data = resp.read()
        except Exception:
            return self._send_json(502, {"error": "upstream_unavailable",
                                         "message": "搜索上游暂不可用"})
        try:
            payload = json.loads(data.decode("utf-8"))
        except ValueError:
            return self._send_json(502, {"error": "upstream_bad_response",
                                         "message": "搜索上游返回异常"})
        payload = self._unescape_search_payload(payload)
        self._send_json(200, payload)

    # 正文代理
    def _api_article(self, qs):
        if self._require_auth() is None:
            return
        url = (qs.get("url") or [""])[0].strip()
        if not url:
            return self._send_json(400, {"error": "missing_url", "message": "缺少 url",
                                         "source_url": ""})
        try:
            fetched = fetch_url(url)
        except FetchError as e:
            return self._send_json(502, {"error": e.code, "message": e.message,
                                         "mode": "error", "source_url": url,
                                         "title": "", "author": "", "date": "",
                                         "html": "", "text": ""})
        final_url = fetched["final_url"]
        if fetched["status"] >= 400:
            return self._send_json(502, {"error": "http_%d" % fetched["status"],
                                         "message": "目标页面返回错误状态",
                                         "mode": "error", "source_url": url,
                                         "final_url": final_url, "title": "",
                                         "author": "", "date": "", "html": "", "text": ""})
        ctype = fetched["content_type"]
        if "html" not in ctype and "text" not in ctype and ctype:
            return self._send_json(502, {"error": "unsupported_content",
                                         "message": "目标不是文本页面",
                                         "mode": "error", "source_url": url,
                                         "final_url": final_url, "title": "",
                                         "author": "", "date": "", "html": "", "text": ""})
        text = decode_body(fetched["body"], ctype)
        result = extract_article(text, final_url)
        if result["mode"] == "error":
            return self._send_json(502, {"error": "no_content",
                                         "message": "未能提取到正文内容",
                                         "mode": "error", "source_url": url,
                                         "final_url": final_url,
                                         "title": result["title"],
                                         "author": result["author"],
                                         "date": result["date"],
                                         "html": "", "text": "",
                                         "truncated": fetched["truncated"]})
        result.update({"source_url": url, "final_url": final_url,
                       "truncated": fetched["truncated"]})
        if fetched["truncated"]:
            result["truncated_note"] = "页面过大，已截断显示前部分内容"
        self._send_json(200, result)

    # 图片代理
    def _api_image(self, qs):
        if self._require_auth() is None:
            return
        url = (qs.get("url") or [""])[0].strip()
        if not url:
            return self._send_json(400, {"error": "missing_url", "message": "缺少 url"})
        try:
            fetched = fetch_url(url)
        except FetchError as e:
            return self._send_json(502, {"error": e.code, "message": e.message})
        ctype = (fetched["content_type"] or "").split(";")[0].strip().lower()
        if fetched["status"] >= 400 or not ctype.startswith("image/"):
            return self._send_json(502, {"error": "not_image",
                                         "message": "目标不是图片或抓取失败"})
        if fetched["truncated"]:
            return self._send_json(413, {"error": "image_too_large",
                                         "message": "图片过大，已拒绝（上限约 5MB）"})
        self._send_bytes(200, fetched["body"], ctype,
                         {"Cache-Control": "private, max-age=600"})

    # 翻译
    def _api_translate(self):
        if self._require_auth() is None:
            return
        body = self._json_body()
        self._send_json(200, translate_items(body))

    # 管理接口（站长，PRIVATE_ADMIN_TOKEN）
    def _admin_get(self, path):
        if not self._admin_ok():
            return
        if path in (BASE + "/api/admin/credentials", BASE + "/api/admin/list"):
            items = [public_rec(r) for r in STORE.list_all()]
            items.sort(key=lambda r: r["created_at"])
            return self._send_json(200, {"ok": True, "credentials": items,
                                         "tokens": items, "items": items, "list": items})
        self._send_json(404, {"error": "not_found"})

    def _tier_from_body(self, body):
        """定版 {tier} 优先；兼容 002 的 {days}（30->30d，其余就近映射到六档）。"""
        tier = str(body.get("tier") or "")
        if tier in TIERS:
            return tier
        try:
            days = int(body.get("days") or 0)
        except (TypeError, ValueError):
            days = 0
        if days <= 3:
            return "3d"
        if days <= 7:
            return "7d"
        if days <= 15:
            return "15d"
        if days <= 45:
            return "30d"
        if days <= 240:
            return "6m"
        return "1y"

    def _admin_post(self, path):
        if not self._admin_ok():
            return
        m = re.match(re.escape(BASE) + r"/api/admin/credentials/([\w\-]+)/(revoke|renew|rotate)$", path)
        body = self._json_body()
        # 定版颁发：POST /api/admin/credentials {note, tier}
        # 兼容 002：POST /api/admin/issue {note, days}
        if path in (BASE + "/api/admin/credentials", BASE + "/api/admin/issue"):
            if str(body.get("tier") or "") and str(body.get("tier")) not in TIERS:
                return self._send_json(400, {"error": "bad_tier",
                                             "message": "档位须为：%s" % ", ".join(TIERS)})
            tier = self._tier_from_body(body) if ("tier" in body or "days" in body) else "7d"
            token, rec = STORE.create(str(body.get("note") or ""), tier)
            out = public_rec(rec)
            out["ok"] = True
            out["token"] = token  # 明文仅此一次显示，库中只存哈希
            return self._send_json(201, out)
        # 定版：/credentials/{id}/revoke|renew|rotate；兼容 002：/revoke|/renew {id, ...}
        cid = action = None
        if m:
            cid, action = m.group(1), m.group(2)
        elif path == BASE + "/api/admin/revoke":
            cid, action = str(body.get("id") or ""), "revoke"
        elif path == BASE + "/api/admin/renew":
            cid, action = str(body.get("id") or ""), "renew"
        if cid and action:
            if action == "revoke":
                rec = STORE.revoke(cid)
                if rec is None:
                    return self._send_json(404, {"error": "not_found", "message": "凭证不存在"})
                out = public_rec(rec); out["ok"] = True
                return self._send_json(200, out)
            if action == "rotate":
                # 换发：旧凭证吊销 + 新凭证签发（明文仅此一次）；tier 缺省沿用旧档位
                tier_override = None
                if str(body.get("tier") or ""):
                    if str(body.get("tier")) not in TIERS:
                        return self._send_json(400, {"error": "bad_tier",
                                                     "message": "档位须为：%s" % ", ".join(TIERS)})
                    tier_override = str(body.get("tier"))
                rotated = STORE.rotate(cid, tier_override)
                if rotated is None:
                    return self._send_json(404, {"error": "not_found", "message": "凭证不存在"})
                token, rec = rotated
                out = public_rec(rec)
                out["ok"] = True
                out["token"] = token  # 新明文仅此一次显示，库中只存哈希
                return self._send_json(201, out)
            if str(body.get("tier") or "") and str(body.get("tier")) not in TIERS:
                return self._send_json(400, {"error": "bad_tier",
                                             "message": "档位须为：%s" % ", ".join(TIERS)})
            tier = self._tier_from_body(body) if ("tier" in body or "days" in body) else "7d"
            rec = STORE.renew(cid, tier)
            if rec is None:
                return self._send_json(404, {"error": "not_found", "message": "凭证不存在"})
            out = public_rec(rec); out["ok"] = True
            return self._send_json(200, out)
        self._send_json(404, {"error": "not_found"})

    def _admin_delete(self, path):
        """DELETE /api/admin/credentials/{id}：硬删除（仅已吊销/已过期）。

        成功 200（同 revoke 形状：公开字段 + ok:true + deleted:true）；
        不存在 404；生效中 409 credential_active（先吊销再删）。
        """
        if not self._admin_ok():
            return
        m = re.match(re.escape(BASE) + r"/api/admin/credentials/([\w\-]+)$", path)
        if not m:
            return self._send_json(404, {"error": "not_found"})
        result, rec = STORE.delete(m.group(1))
        if result == "not_found":
            return self._send_json(404, {"error": "not_found", "message": "凭证不存在"})
        if result == "active":
            return self._send_json(409, {"error": "credential_active",
                                         "message": "凭证仍生效中，请先吊销（revoke）后再删除"})
        out = public_rec(rec)
        out["ok"] = True
        out["deleted"] = True
        return self._send_json(200, out)

if __name__ == "__main__":
    ThreadingHTTPServer((BIND_HOST, PORT), Handler).serve_forever()
