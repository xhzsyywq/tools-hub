# Altare 健康监测部署包（与 RustXNG 共存）

任务书：Cue 任务书-Altare 健康监测-20261228（Mousa）+ 2026-12-28 补充指令。状态页由 Altare 容器自身入口直接提供，不经 Cloudflare Pages、不经主站域名；主站前端全挂时，收藏直达地址仍可打开。页脚「健康检查」与置顶错误条仅跳转到该直达地址，主站不做代理页，`public/_headers` 不动。

## 直达地址（不变，002 已按此落码）

`https://deepsleep.go.altare.global/health`

- 本轮复核结论：**仍待站长控制台确认**，地址先不变、不先斩后奏改地址。依据见下节；如控制台核对后地址有变，第一时间同步 Cue 与 002。
- 依据：仓库 `docs/CUE.md` 记录 Altare 直连域名 `https://deepsleep.go.altare.global/`（2026-12-28 单次只读复测 HTTP 200、标题 RustXNG）；002 分支 HEAD 52eade7 已按此地址落码页脚与置顶条。

## 第二端口映射核查结论

结论：**仍待站长在 Altare 控制台确认，公开资料不足以定论支持/不支持。**

依据（2026-12-28 已读 Altare 官方产品页，未登录任何账号）：

- App Hosting / Docker Apps 的官方模型是「一个应用选一个端口，Altare 给一个 HTTPS 地址」（如 `storefront.go.altare.global`、`web.go.altare.global`，端口取镜像首个暴露端口或启动命令的 `$PORT`）。官方页未见「同一应用第二端口映射」说明。
- Tunnels 产品是把本机端口转发成新的 `*.go.altare.global` 地址（免费档 2 个隧道、快速隧道每次地址会变、命名隧道需 Plus/Business），这是本机转发模型，不是容器内第二端口映射。
- 因此本容器（deepsleep，RustXNG 已占主端口）能否再映射第二个端口到新子域、或同子域加路径转发，公开页查不到，须站长在控制台看该应用的端口/域名设置截图确认（见所需资料清单第 1 项）。

如不支持第二端口映射，替代放法（不挤占 RustXNG 搜索，不先斩后奏改地址，先报 Cue 定夺）：

1. **同端口路径共存（首选）**：在容器内用一个轻量反向代理只监听 Altare 已映射的主端口，把 `/health` 转给监测服务、其余路径原样转 RustXNG。监测仍是同一直达域名同一 `/health` 路径，002 落码零改动；代理只转发公开 GET、单线程低频，内存仍远低于 512MB，不碰搜索逻辑。
2. **同进程双路由**：监测状态页由现有 RustXNG 进程同端口多挂一个只读 `/health` 路由（需改 RustXNG 代码并回归搜索，风险高于方案 1，不优先）。
3. **另开独立 Altare 应用**：在 Altare 再建一个免费应用专跑监测、拿新子域——地址会变，须先报 Cue 同步 002 改链接，不自行启用。

## 公开状态页隐私口径（已按老板口径改版）

公开页只出三样：**服务名、红/绿状态、服务持续日期**。不显示内部地址细节、接口路径、状态码、耗时、密钥或后台信息。详细探活地址与判定数值只留后台记录 `health-records.jsonl`，不上公开页。

公开字段清单：

| 字段 | 说明 |
|---|---|
| 服务名 | 网站首页 / 工具页 / now 页 / 隐私页 / 备用入口 / 搜索服务 / 资料库 / 资料备份 / 资料归档 |
| 状态 | 绿色「● 正常」/ 红色「● 不正常」 |
| 服务持续日期 | 自首次启动时间起已运行天数（启动时间落盘，重启后沿用） |

示例（公开页实际渲染）：

```
健康检查
服务持续日期：自 2026-12-28 08:00 UTC 起已运行 0 天（持续监控中）
服务        状态
网站首页    ● 正常
工具页      ● 正常
now 页      ● 正常
隐私页      ● 正常
备用入口    ● 正常
搜索服务    ● 正常
资料库      ● 正常
资料备份    ● 正常
资料归档    ● 正常
辅助服务    ● 正常
临时监测    ● 正常
绿色代表正常，红色代表不正常。本页只报告网站当前监控依赖情况。
```

后台记录（不公开）：每轮探活的服务名、完整地址、状态码、耗时、时间戳写入容器本地 `health-records.jsonl`，可丢弃、不放密钥/唯一数据。

## 监控对象（后台探活地址，只读 GET；公开页不展示）

| 公开服务名 | 后台探活地址 |
|---|---|
| 网站首页 | https://sleepywhale.loc.cc/ |
| 工具页 | https://tools.sleepywhale.loc.cc/ |
| now 页 | https://tools.sleepywhale.loc.cc/now |
| 隐私页 | https://tools.sleepywhale.loc.cc/privacy |
| 备用入口 | https://tools-hub-951.pages.dev/ |
| 搜索服务 | https://api.sleepywhale.loc.cc/ |
| 资料库 | https://tools.sleepywhale.loc.cc/api/materials?source=turso |
| 资料备份 | https://tools.sleepywhale.loc.cc/api/materials?source=neon（只探存活，不展示其地址/凭据） |
| 资料归档 | https://tools.sleepywhale.loc.cc/api/materials?source=tidb |
| 辅助服务 | https://yoj7ebs8-express-sleepywhale-helper.apps-6.websson.cloud/health |
| 临时监测 | https://sleepywhale-uptime-kuma.bot-keep.xyz/ |

仍缺项默认不探、不猜：Wispbyte 启动后地址待补齐（见所需资料清单第 4 项）。

## 资源与共存

- 纯 Python 标准库轻量服务 `monitor.py`，单线程低频只读探活（默认 60 秒一轮），无第三方依赖。
- 本地实测进程 RSS 约 21MB，远低于 512MB 上限，不挤占 RustXNG 搜索。
- 管理员密码由站长首次访问时自设，本包不含任何密码、不设默认密码、不入仓。

## 重启自恢复

`start.sh` 为容器启动入口：保留 RustXNG 原启动命令的前提下补拉监测服务。真重启验收需站长批准后在控制台执行一次，agent 不代登录、不自行重启容器。

## 验收（四项）

1. 三类目标显示 Up：本地等效运行已验——9 项公开服务对应探活均 Up（HTTP 200）。Altare 容器内部署后待复验。
2. 故意坏地址 Down：本地已验——`https://example.invalid/health` 正确判 Down（模拟服务失败，未停主站、未反复探活）。
3. RustXNG 搜索不降级：本地单样本 api 与直连均 200；容器共存后延迟待部署后复测。
4. 重启恢复：`start.sh` 逻辑已就绪；真容器重启未执行（需站长批准+本人登录控制台），列为待办。

## Down 告警（已接邮箱逻辑，待配发件通道）

- 渠道：发老板 asi 邮箱（`asiamarier245@gmail.com`，已写为默认收件人）；发件 SMTP 凭据只走容器环境变量（`HEALTH_SMTP_HOST/USER/PASS/PORT`），未配通道时只记录不发送，配好后自动生效，凭据不入仓。
- 阈值（按原提案）：连续 3 轮 Down（约 3 分钟）才发一条，恢复时再发一条恢复通知，00:00–08:00 只记录、天亮后汇总发送。
- Altare 现状补充：健康口部署前为 404（正常，部署后才有），api 口 200、RustXNG 正常，与老板私发一致。

## 所需资料清单（经 Cue 私发转交，不在群里要、不猜）

| # | 要什么 | 为什么 | 拿到后怎么用 |
|---|---|---|---|
| 1 | Altare 控制台该容器设置页截图（不含密钥）：应用端口、已映射域名/端口、启动命令、自启/重启方式、内存/CPU 实测 | 定第二端口是否支持、锁定最终直达地址、确认自恢复入口 | 支持则监测独立端口直出 `/health`；不支持则按上节方案 1 同端口路径共存；地址如有变立刻同步 Cue/002 |
| 2 | Uppcoder helper `/health` 完整域名 | 任务书要求全量监控，报告只有应用名无域名 | 填入环境变量 `UPPCODER_HEALTH_URL` 后启用探活，公开名「辅助服务」 |
| 3 | Botkeep Kuma 入口地址（部署验收后） | 任务书要求监控 Botkeep Kuma，报告记未验收无地址 | 填入 `BOTKEEP_KUMA_URL` 启用探活，公开名「临时监测」；Altare 长期运行后 Botkeep 退为临时 |
| 4 | Wispbyte 容器启动后的访问地址（现 `78.154.103.55:9655` 实测空回复） | 任务书要求监控 Wispbyte，报告记未启动 | 启动后以实际地址启用探活，公开名「备用容器」 |
| 5 | 告警渠道确认（邮箱发件方式或机器人凭据，由站长自填容器环境配置） | 落实 Down 告警提案 | 按「连续 3 轮 Down」阈值接入，凭据不入仓、不经群消息 |

## 约束遵守

未登录任何面板、未使用任何密码/密钥、未替站长设管理员密码、未重启容器、未删数据；CSP 未改；Neon 不展示；密钥不入仓。本包在分支 `ops/altare-health-monitor-20261228` 增量修改，未合 main、未 push main，待 Cue 审计（无凭据推送失败如实报，需 Cue 补推）。
