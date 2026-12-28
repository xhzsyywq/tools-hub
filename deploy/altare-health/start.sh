#!/bin/sh
# Altare 容器重启自恢复：容器启动命令指向本脚本即可。
# 行为：先确认 RustXNG 不被挤占（监测低频只读、单线程），再拉起轻量监测。
# 数据可丢弃：health-records.jsonl 仅本地记录，容器重启后重建即可。
set -eu
cd "$(dirname "$0")"
export HEALTH_PORT="${HEALTH_PORT:-18099}"
export HEALTH_INTERVAL="${HEALTH_INTERVAL:-60}"
# 若 RustXNG 已由平台启动命令拉起，本脚本只补拉监测；若容器入口只执行本脚本，
# 站长需在启动命令中同时保留 RustXNG 原启动命令（不要替换掉搜索服务）。
exec python3 monitor.py
