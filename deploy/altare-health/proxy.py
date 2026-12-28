#!/usr/bin/env python3
"""Altare 单端口三分流反代（25834）。

Altare 只映射单端口 25834、子域 deepsleep.go.altare.global。本反代只监听
该端口，按路径分流（顺序即优先级）：
  /health          -> 健康监测服务（容器内 18099）
  /private-search  -> 私有搜索服务（容器内新端口，默认 18100）
  其余             -> RustXNG 原样转发，不改搜索逻辑
前缀匹配带边界：/private-search 与 /private-search/... 命中，
/private-searchx 不命中、仍走 RustXNG，避免误截获。
纯标准库转发，不记录凭据，不展示后台信息。001 接口定版后合入。
"""
import os
import http.client
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

LISTEN_PORT = int(os.environ.get("PROXY_PORT", "25834"))
HEALTH_HOST = os.environ.get("HEALTH_UPSTREAM_HOST", "127.0.0.1")
HEALTH_PORT = int(os.environ.get("HEALTH_PORT", "18099"))
PRIVATE_HOST = os.environ.get("PRIVATE_UPSTREAM_HOST", "127.0.0.1")
PRIVATE_PORT = int(os.environ.get("PRIVATE_PORT", "18100"))
RUST_HOST = os.environ.get("RUSTXNG_UPSTREAM_HOST", "127.0.0.1")
RUST_PORT = int(os.environ.get("RUSTXNG_UPSTREAM_PORT", "8080"))


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def _forward(self, host, port):
        length = int(self.headers.get("Content-Length", "0") or "0")
        body = self.rfile.read(length) if length else None
        headers = {k: v for k, v in self.headers.items()
                   if k.lower() not in ("host", "connection", "x-forwarded-for", "x-real-ip", "x-forwarded-proto")}
        # 真实来源 IP：取直连对端地址写 X-Real-IP，并把已有 XFF 链追加在后；
        # 登录限速按此 IP 计（反代后对端为回环/内网时由 001 侧配合认这两个头）。
        client_ip = self.client_address[0]
        prior = self.headers.get("X-Forwarded-For", "")
        headers["X-Forwarded-For"] = f"{prior}, {client_ip}" if prior else client_ip
        headers["X-Real-IP"] = client_ip
        proto = self.headers.get("X-Forwarded-Proto", "")
        if proto:
            headers["X-Forwarded-Proto"] = proto
        conn = http.client.HTTPConnection(host, port, timeout=30)
        try:
            conn.request(self.command, self.path, body=body, headers=headers)
            resp = conn.getresponse()
            data = resp.read()
            self.send_response(resp.status, resp.reason)
            for k, v in resp.getheaders():
                if k.lower() in ("transfer-encoding", "connection"):
                    continue
                self.send_header(k, v)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(data)
        except Exception:
            self.send_response(502)
            self.send_header("Content-Length", "0")
            self.end_headers()
        finally:
            conn.close()

    def _handle(self):
        path = self.path.split("?")[0]
        if path == "/health":
            self._forward(HEALTH_HOST, HEALTH_PORT)
        elif path == "/private-search" or path.startswith("/private-search/"):
            self._forward(PRIVATE_HOST, PRIVATE_PORT)
        else:
            self._forward(RUST_HOST, RUST_PORT)

    do_GET = _handle
    do_HEAD = _handle
    do_POST = _handle
    do_PUT = _handle
    do_DELETE = _handle
    do_PATCH = _handle

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", LISTEN_PORT), Handler).serve_forever()
