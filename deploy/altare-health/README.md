# Altare 健康监测部署包（与 RustXNG 共存）

任务书：Cue 任务书-Altare 健康监测-20261228（Mousa）。状态页由 Altare 容器自身入口直接提供，不经 Cloudflare Pages、不经主站域名；主站前端全挂时，收藏直达地址仍可打开。页脚「健康检查」与置顶错误条仅跳转到该直达地址，主站不做代理页，`public/_headers` 不动。

## 直达地址（先行确认，供 002 落码）

`https://deepsleep.go.altare.global/health`

- 依据：仓库 `docs/CUE.md` 记录 Altare 直连域名 `https://deepsleep.go.altare.global/`（2026-12-28 单次只读复测 HTTP 200、标题 RustXNG）。
- 保留条件：当前容器主端口由 RustXNG 占用。若 Altare 控制台只映射单个端口到该子域，监测服务（第二端口）需在控制台另配端口映射/子域，届时以控制台分配的地址为准替换路径部分，主机与「不经主站」原则不变。此项需站长本人在控制台核对端口/域名设置后锁定，agent 不登录面板、不猜端口。

## 监控对象（确切地址，只读 GET）

| 项目 | 地址 | 状态页展示 |
|---|---|---|
| 主站根 | https://sleepywhale.loc.cc/ | 是 |
| tools 首页 | https://tools.sleepywhale.loc.cc/ | 是 |
| now 页 | https://tools.sleepywhale.loc.cc/now | 是 |
| privacy 页 | https://tools.sleepywhale.loc.cc/privacy | 是 |
| pages.dev 直连 | https://tools-hub-951.pages.dev/ | 是 |
| api RustXNG 代理 | https://api.sleepywhale.loc.cc/ | 是 |
| Altare 直连 RustXNG | https://deepsleep.go.altare.global/ | 是 |
| materials Turso 源 | https://tools.sleepywhale.loc.cc/api/materials?source=turso | 是 |
| materials Neon 源 | https://tools.sleepywhale.loc.cc/api/materials?source=neon | 只显示存活结论，不展示 Neon 地址/凭据 |
| materials TiDB 源 | https://tools.sleepywhale.loc.cc/api/materials?source=tidb | 是 |

缺口（报告未给出确切完整 URL，不猜、不探）：

- Uppcoder helper `/health`：报告仅记应用名 sleepywhale-helper 与路径 `/health`，无完整域名，待站长补齐后填入 `UPPCODER_HEALTH_URL`。
- Botkeep Kuma（临时监测）：报告仅记部署进行中、未验收，无入口地址，待部署验收后补 `BOTKEEP_KUMA_URL`。Altare 这套起来后以 Altare 为长期，Botkeep 退为临时。
- Wispbyte：报告记共享地址 `78.154.103.55:9655`、未启动；2026-12-28 单次只读探活为空回复（000），符合未启动状态，启动后可启用表中注释行。

## 资源与共存

- 纯 Python 标准库轻量服务 `monitor.py`，单线程低频只读探活（默认 60 秒一轮），无第三方依赖。
- 本地实测进程 RSS 约 21MB，远低于 512MB 上限，不挤占 RustXNG 搜索。
- 数据只写本地 `health-records.jsonl` 可丢弃记录；不放密钥、不放唯一数据。管理员密码由站长首次访问时自设，本包不含任何密码、不设默认密码、不入仓。

## 重启自恢复

`start.sh` 为容器启动入口：保留 RustXNG 原启动命令的前提下补拉监测服务。容器重启后按站长在控制台配置的启动命令自动恢复；记录文件可重建。真重启验收需站长批准后在控制台执行一次，agent 不代登录、不自行重启容器。

## 验收（四项）

1. 三类目标显示 Up：本地等效运行已验——主站/tools/now/privacy/pages.dev/api/直连/三源共 10 项均 Up（HTTP 200）。Altare 容器内部署后待复验。
2. 故意坏地址 Down：本地已验——`https://example.invalid/health` 正确判 Down。
3. RustXNG 搜索不降级：本地单样本 api 与直连均 200（约 2.9–3.7 秒，沙箱出口单样本）；容器共存后延迟需站长部署后复测。
4. 重启恢复：`start.sh` 逻辑已就绪；真容器重启未执行（需站长批准+本人登录控制台），列为待办。

模拟服务失败验证：以坏地址判 Down 完成逻辑验证，未停主站、未反复探活。

## Down 告警提案（只提案，未接外部 webhook）

- 渠道建议：① 状态页置顶 Down 标识 + 页脚/置顶条跳转（已有前端方案）；② 站长邮箱每日摘要（需站长确认发件方式后再接）；③ 可选企业微信/Telegram 机器人（需站长提供机器人凭据，凭据只进容器环境配置，不入仓）。
- 阈值建议：连续 3 轮（约 3 分钟）Down 才告警，单轮失败只记录不打扰；恢复 Up 时发一条恢复通知；夜间（00:00–08:00）只记录不发送，次日汇总。

## 约束遵守

未登录任何面板、未使用任何密码/密钥、未替站长设管理员密码、未重启容器、未删数据；CSP 未改；Neon 不展示；密钥不入仓。本包在分支 `ops/altare-health-monitor-20261228`，未合 main、未 push main，待 Cue 审计。
