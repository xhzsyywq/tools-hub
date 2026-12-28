# Altare 健康监测部署包（与 RustXNG 共存）

任务书：Cue 任务书-Altare 健康监测-20261228（Mousa）+ 2026-12-28 补充指令。状态页由 Altare 容器自身入口直接提供，不经 Cloudflare Pages、不经主站域名；主站前端全挂时，收藏直达地址仍可打开。页脚「健康检查」与置顶错误条仅跳转到该直达地址，主站不做代理页，`public/_headers` 不动。

## 直达地址（不变，002 已按此落码）

`https://deepsleep.go.altare.global/health`

- 老板私发已定版：Altare 单端口 **25834**、子域 `deepsleep.go.altare.global`，直达地址不变。健康口现 404 为部署前正常，api 口 200、RustXNG 正常。
- 依据：仓库 `docs/CUE.md` 记录 Altare 直连域名 `https://deepsleep.go.altare.global/`（2026-12-28 单次只读复测 HTTP 200、标题 RustXNG）；002 分支 HEAD 52eade7 已按此地址落码页脚与置顶条。

## 单端口定版与共存方式（老板私发锁定）

- Altare 只映射单端口 **25834**，子域 `deepsleep.go.altare.global`；不走第二端口、不另开应用，直达地址不变。
- 共存方式：容器内轻量反代 `proxy.py` 只监听 25834 三分流——`/health` 转监测（18099）、`/private-search` 转私有服务（18100，待 001 定版合入）、其余原样转 RustXNG。只转发不改搜索逻辑。
- 启动顺序见 `start.sh`：先 RustXNG（站长原启动命令/原上游端口，由站长在控制台确认后填入 `RUSTXNG_UPSTREAM_PORT` 与原启动命令，不猜端口）→ 监测 → 反代。重启由控制台启动命令指向 `start.sh` 自恢复。

## 私有搜索容器集成（004 分流设计，基线 317151c，待 001 接口定版合入）

单端口 25834 三分流（`proxy.py`，顺序即优先级）：

| 路径 | 转发 | 说明 |
|---|---|---|
| `/health` | 健康监测（容器内 18099） | 不变，公开只读隐私口径 |
| `/private-search`、`/private-search/...` | 私有搜索服务（容器内新端口，默认 18100） | 带边界匹配：`/private-searchx` 不命中、走 RustXNG；页面只留一份 `deploy/private-search/index.html`（002 这份），后端与分流都引用这一份，不留第二份；路径统一走 `/private-search/api/me|login|logout|search|article|translate|image`，管理走 `/private-search/api/admin/*`（001 后端保留无 /api 的 login/logout 别名兼容，页面只用 api/ 这套）；翻译按 001 后端形状：请求 items（带 kind/rank/is_first）+ target_lang + mode/full/query，返回 original/translated/is_translated；搜索走容器内 127.0.0.1 的 RustXNG JSON 接口（由 001 服务本体实现，本包只分流不改接口） |
| 其余全部 | RustXNG 上游原样转发 | 根路径与 `/search` 等不截获、不改写 |

启动顺序（`start.sh`）：RustXNG 共存（站长原启动命令）→ 健康监测 → 私有服务 → 反代监听 25834。私有服务本体未合入前跳过该步，该前缀回 502，其余分流不受影响。

### 环境变量清单（只写变量名，值在控制台填，不入仓）

| 变量名 | 用途 | 默认/备注 |
|---|---|---|
| `PROXY_PORT` | 反代对外监听端口 | 25834（Altare 单端口，不改） |
| `HEALTH_PORT` / `HEALTH_UPSTREAM_HOST` | 健康监测容器内端口/上游 | 18099 / 127.0.0.1 |
| `PRIVATE_PORT` / `PRIVATE_UPSTREAM_HOST` | 私有搜索容器内新端口/上游 | 18100 / 127.0.0.1 |
| `RUSTXNG_UPSTREAM_PORT` / `RUSTXNG_UPSTREAM_HOST` | RustXNG 原上游端口/地址 | 站长控制台确认后填，不猜 |
| `RUSTXNG_START_CMD` | RustXNG 原启动命令 | 控制台现行命令原样，已单独拉起可空 |
| `HEALTH_INTERVAL` | 探活间隔秒数 | 60 |
| `PRIVATE_ADMIN_TOKEN` | 私有搜索站长令牌（管理接口门禁） | 只填容器环境配置，不入仓；未设时管理接口拒绝 |
| `PRIVATE_SEARCH_PORT` | 私有搜索服务容器内监听端口 | 18100（与反代转发对齐；`PRIVATE_PORT` 为反代侧同端口别名） |
| `PRIVATE_SEARCH_ALLOW_PRIVATE_TEST` | 私有搜索测试放行开关（放行本机/内网地址调试） | 生产须为 0（不设即 0），仅本地调试时设 1 |
| `HEALTH_ALERT_TO` | 告警收件人 | asi 邮箱（默认已填） |
| `HEALTH_SMTP_HOST` / `HEALTH_SMTP_USER` / `HEALTH_SMTP_PASS` / `HEALTH_SMTP_PORT` | 发件通道（凭据类） | 只填容器环境配置，不入仓、不进文档 |

### 五步部署清单（老板本人登录控制台执行，部署前先报 Mousa）

1. 确认现行 RustXNG 启动命令与上游端口，原样记下不改动；确认 001 私有服务交付文件与启动命令。
2. 把 `monitor.py`、`proxy.py`、`start.sh` 与 001 私有服务文件、`deploy/private-search/index.html` 放入容器工作目录（页面只一份）。
3. 启动命令指向 `start.sh`，在控制台环境变量填上表变量（`RUSTXNG_UPSTREAM_PORT`、私有端口、SMTP 凭据如需）。
4. 重启容器一次，逐项验证：`/health` 出公开页、根路径与搜索仍为 RustXNG、`/private-search` 出私有页、故意坏地址判红。私有服务上容器前不要单独部署三分流那版，只更新健康页文件。
5. 管理员/凭证由老板本人按任务书自设（随机凭证只存哈希），本包不含任何密钥。

### 回滚办法

恢复控制台原启动命令（去掉 `start.sh` 指向）并重启一次即回滚：25834 与子域指向不变、RustXNG 原路径立即恢复，`/health` 与 `/private-search` 停用（回 404/原样），数据均为可丢弃本地记录、无需清理。

## 公开状态页隐私口径（已按老板口径改版）

公开页只出三样：**服务名、红/绿状态、服务持续日期**。不显示内部地址细节、接口路径、状态码、耗时、密钥或后台信息。详细探活地址与判定数值只留后台记录 `health-records.jsonl`，不上公开页。

公开字段清单：

| 字段 | 说明 |
|---|---|
| 服务名 | 网站首页 / 工具页 / now 页 / 隐私页 / 备用入口 / 搜索服务 / 资料库 / 资料备份 / 资料归档 / 辅助服务 / 临时监测 |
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

Wispbyte 未启动：先排除出探活清单、不探不猜、不上公开页；待启动并补齐地址后再启用（见所需资料清单第 4 项）。

## 资源与共存

- 纯 Python 标准库轻量服务 `monitor.py`，单线程低频只读探活（默认 60 秒一轮），无第三方依赖。
- 本地实测进程 RSS 约 21MB，远低于 512MB 上限，不挤占 RustXNG 搜索。
- 管理员密码由站长首次访问时自设，本包不含任何密码、不设默认密码、不入仓。

## 重启自恢复与老板控制台步骤（真部署由老板本人做）

`start.sh` 为容器启动入口（单端口共存，见上节）。老板在 Altare 控制台依次做：

1. 确认容器现行 RustXNG 启动命令与上游端口（现监听端口），原样记下，不要改动。
2. 把本目录三文件（`monitor.py`、`proxy.py`、`start.sh`）放进容器工作目录。
3. 启动命令改为指向 `start.sh`，并按第 1 步确认值填好 `RUSTXNG_UPSTREAM_PORT`（与 RustXNG 原启动命令）；SMTP 凭据如需启用只填容器环境变量，不进文件。
4. 重启容器一次，验证：`https://deepsleep.go.altare.global/health` 出公开状态页、根路径与搜索仍为 RustXNG、故意坏地址判定为红（不正常）。
5. 首次访问如需管理员设置，由老板本人自设密码（本包不含密码、不设默认密码）。

agent 不自行部署容器、不代登录、不重启；真部署与重启验收等老板登录控制台后执行。

## 验收（四项）

1. 三类目标显示 Up：本地等效运行已验——11 项探活对应公开服务均 Up（HTTP 200，含辅助服务/临时监测）。Altare 容器内部署后待复验。
2. 故意坏地址 Down：本地已验——`https://example.invalid/health` 正确判 Down（模拟服务失败，未停主站、未反复探活）。
3. RustXNG 搜索不降级：本地单样本 api 与直连均 200；容器共存后延迟待部署后复测。
4. 重启恢复：同端口反代共存本地复测通过（见下）；真容器重启未执行，等老板登录控制台部署后验收。本地复测：假 RustXNG 上游 + 监测经反代 25834，`/health` 出公开页、根路径原样转上游，搜索路径不被截获。

## Down 告警（已接邮箱逻辑，待配发件通道）

- 渠道：发老板 asi 邮箱（`asiamarier245@gmail.com`，已写为默认收件人）；发件 SMTP 凭据只走容器环境变量（`HEALTH_SMTP_HOST/USER/PASS/PORT`），未配通道时只记录不发送，配好后自动生效，凭据不入仓。
- 阈值（按原提案）：连续 3 轮 Down（约 3 分钟）才发一条，恢复时再发一条恢复通知，00:00–08:00 只记录、天亮后汇总发送。
- Altare 现状补充：健康口部署前为 404（正常，部署后才有），api 口 200、RustXNG 正常，与老板私发一致。

## 所需资料清单（经 Cue 私发转交，不在群里要、不猜）

| # | 要什么 | 为什么 | 拿到后怎么用 |
|---|---|---|---|
| 1 | Altare 控制台 RustXNG 现行启动命令与上游监听端口（不含密钥） | 单端口反代需原样转发其余路径，端口填错会打断搜索 | 填入 `RUSTXNG_UPSTREAM_PORT` 与原启动命令后按控制台步骤部署，地址不变 |
| 2 | Uppcoder helper `/health` 完整域名 | 任务书要求全量监控，报告只有应用名无域名 | 填入环境变量 `UPPCODER_HEALTH_URL` 后启用探活，公开名「辅助服务」 |
| 3 | Botkeep Kuma 入口地址（部署验收后） | 任务书要求监控 Botkeep Kuma，报告记未验收无地址 | 填入 `BOTKEEP_KUMA_URL` 启用探活，公开名「临时监测」；Altare 长期运行后 Botkeep 退为临时 |
| 4 | Wispbyte 容器启动后的访问地址（现 `78.154.103.55:9655` 实测空回复） | 任务书要求监控 Wispbyte，报告记未启动 | 启动后以实际地址启用探活，公开名「备用容器」 |
| 5 | 告警渠道确认（邮箱发件方式或机器人凭据，由站长自填容器环境配置） | 落实 Down 告警提案 | 按「连续 3 轮 Down」阈值接入，凭据不入仓、不经群消息 |

## 约束遵守

未登录任何面板、未使用任何密码/密钥、未替站长设管理员密码、未自行部署/重启容器、未删数据；CSP 未改；Neon 不展示；密钥不入仓。本包在分支 `ops/altare-health-monitor-20261228` 增量修改，未合 main，待 Cue 审计。
