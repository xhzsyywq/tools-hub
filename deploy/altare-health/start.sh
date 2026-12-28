#!/bin/sh
# Altare 单端口 25834 共存启动（容器重启自恢复入口）。
# 顺序：先拉 RustXNG（站长原启动命令）-> 监测服务(容器内 18099) -> 反代监听 25834。
# /health 转监测、其余原样转 RustXNG；不挤占搜索，数据均为可丢弃本地记录。
set -eu
cd "$(dirname "$0")"
export HEALTH_PORT="${HEALTH_PORT:-18099}"
export HEALTH_INTERVAL="${HEALTH_INTERVAL:-60}"
export PROXY_PORT="${PROXY_PORT:-25834}"
# RustXNG 原上游端口由站长在控制台确认后填入（默认 8080 仅占位，勿猜）：
export RUSTXNG_UPSTREAM_PORT="${RUSTXNG_UPSTREAM_PORT:-8080}"
# 站长原 RustXNG 启动命令（控制台现行命令原样填入，如已由平台单独拉起可留空并注释掉本行）：
# ${RUSTXNG_START_CMD:-}
python3 monitor.py &
MONITOR_PID=$!
sleep 2
exec python3 proxy.py
