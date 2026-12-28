#!/usr/bin/env python3
"""Altare 单端口共存反代（25834）。

Altare 只映射单端口 25834、子域 deepsleep.go.altare.global。本反代只监听
该端口：/health 转给容器内监测服务，其余路径原样转 RustXNG，不改搜索逻辑。
纯标准库转发公开请求，不记录凭据，不展示后台信息。
"""
import os
import http.client
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

LISTEN_PORT = int(os.environ.get("PROXY_PORT", "25834"))
HEALTH_HOST = os.environ.get("HEALTH_UPSTREAM_HOST", "127.0.0.1")
HEALTH_PORT = int(os.environ.get("HEALTH_PORT", "18099"))
RUST_HOST = os.environ.get("RUSTXNG_UPSTREAM_HOST", "127.0.0.1")
RUST_PORT = int(os.environ.get("RUSTXNG_UPSTREAM_PORT", "8080"))


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def _forward(self, host, port):
        length = int(self.headers.get("Content-Length", "0") or "0")
        body = self.rfile.read(length) if length else None
        headers = {k: v for k, v in self.headers.items()
                   if k.lower() not in ("host", "connection")}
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
