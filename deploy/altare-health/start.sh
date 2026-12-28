#!/bin/sh
# Altare 单端口 25834 共存启动（容器重启自恢复入口）。
# 顺序：RustXNG 共存(站长原启动命令) -> 健康监测(18099) -> 私有搜索(18100) -> 反代(25834)。
# /health 转监测、/private-search 转私有服务、其余原样转 RustXNG。
# 私有服务本体由 001 接口定版后合入；未合入前本脚本跳过该步，反代该前缀返回 502，不影响其余分流。
set -eu
cd "$(dirname "$0")"
export HEALTH_PORT="${HEALTH_PORT:-18099}"
export HEALTH_INTERVAL="${HEALTH_INTERVAL:-60}"
export PRIVATE_PORT="${PRIVATE_PORT:-18100}"
export PROXY_PORT="${PROXY_PORT:-25834}"
# RustXNG 原上游端口由站长在控制台确认后填入（默认 8080 仅占位，勿猜）：
export RUSTXNG_UPSTREAM_PORT="${RUSTXNG_UPSTREAM_PORT:-8080}"
# 站长原 RustXNG 启动命令（控制台现行命令原样填入，如已由平台单独拉起可留空并注释掉本行）：
# ${RUSTXNG_START_CMD:-}
python3 monitor.py &
MONITOR_PID=$!
# 私有搜索服务（001 定版合入后启用）：页面只认 deploy/private-search/index.html 一份，
# 后端入口 server.py 监听 18100（环境变量 PRIVATE_PORT/PRIVATE_SEARCH_PORT 覆盖），本脚本不另起第二份页面。
export PRIVATE_SEARCH_PORT="${PRIVATE_SEARCH_PORT:-18100}"
if [ -f ../private-search/server.py ]; then python3 ../private-search/server.py & PRIVATE_PID=$!; fi
sleep 2
exec python3 proxy.py
