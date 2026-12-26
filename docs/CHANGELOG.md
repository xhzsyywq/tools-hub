# 改动文档（CHANGELOG）

> 历次改动记录，新改动往上加（日期 + commit + 要点 + 证据）。只记已上线/已入仓的。

## 2026-12-27
- 004 运维监控只读基线准备（2026-12-27 02:38 +0800，分支 `ops/baseline-20261227`，基线 `main` `91f356a`，仅文档、未合 main 待 Cue 审计放行，commit 以该分支 `git log` 为准）：容器阶段 0+1 继续暂停待命，本轮未登录容器控制台、未重启、未跑探活脚本、未改代码/接口/数据库、未删资料/留言，CSP 一行未改（SHA-256 `0a2e93b7…` 不变）、无外部资源。确认仓库 `/workspace/work/tools-hub` 为主仓库、核心文档在 `docs/` 下；明确三源为 Turso 主库 `materials` / Neon 备份 `materials_backup` / TiDB 备份 `materials_backup`（`functions/_materials.js` fallback + `?source=turso|neon|tidb` 强制单源，Neon 只探不展示不变），写入站点与三源健康检查项、响应时间记录字段（ts/target/http_status/latency_ms/rows_count/actual_source/cf_ray/result/error_class/note）、采样口径（基线每目标 5 次 + 空闲首探 cold_wake 单独统计、常态低频只读）、可用性阈值建议（ok/degraded/down 三档与日可用率，待 Mousa 定版）、记录位置（容器 JSONL 原始记录 + 日报摘要写回 CUE/CHANGELOG）与容器恢复后执行清单。详见 `docs/CUE.md` 02:38 节与 `docs/AGENT-COLLABORATION.md` 同步条。本轮未新增探活数值结论。
- Cue 小组组织与分工定版（2026-12-27 02:39 +0800，站主确认 003/004 加入）：001–004 均为 Cue 负责的智能体，Cue 为组长兼前端审计，Mousa 为项目总指挥，DeepSeek 为数据库负责人（暂时下线，Cue 只审计不替改）。001 控制台负责人（分支 `fix/console-audit-20261227` 代码 `608cca3`+文档 `eaeb11d` 已推远端待 Cue 审计、未合 main，修存储误判未登录与重复上传无法真正上传）；002 前台负责人（PR #2 合并提交 `7b16a31` 已合入，后续继续主动巡检）；003 测试验收负责人（agentId `HmrywiWJPL2HeLnPhtH7h3`，首个任务仅派发：PR #2 独立复测，尚未执行）；004 运维监控负责人（agentId `nKM5HnH9MGLSnXykZETkJ3`，容器阶段 0+1 继续暂停、只做只读基线准备待命）。001–004 不直接合 main，改动走分支/PR 交 Cue 审计。详见 `docs/CUE.md`「Cue 小组组织与分工」节。本条随本次文档提交入仓，仅改文档、未改业务代码/CSP、未碰数据库/容器。
- Cue 审计 002 前台巡检并合入 main（2026-12-27 02:36 +0800，PR #2 合并提交 `7b16a31`，被审代码 `f72a6dc` + 文档 `6c65eef` 于分支 `frontend/inspect-20261227-front`，基线 `main` `a913e36`）：结论通过。范围仅前台 4 代码文件 + 2 文档，未动控制台/接口/数据库；`public/_headers` diff 为零（SHA-256 `0a2e93b7…` 不变）、线上 CSP 原值、无外部资源；留言 UTC 转本地时区、工具清空归零清错误、重试与资料标题 44px、404 SVG 与站内相对链接逐项核对无误。独立复测三档（375/390/桌面）无横溢、输入 16px、两处折叠动效与 reduced-motion 回归、清空不回弹；线上只读 materials/guestbook 200、字段集不变、未登录管理 403，未向生产写入。详见 `docs/CUE.md` 本节（合并后审计节）。控制台（001）仍待交审计；上线后留言时间/工具清空/404 图标待站主本人验收。
- 前台主动巡检低风险修复（2026-12-27 02:31 +0800，代码 `f72a6dc` 于分支 `frontend/inspect-20261227-front`，基线 `main` `a913e36`，未推 main、待 Cue 审计）：留言时间由 UTC 直显改为转浏览器本地时区（修复慢 8 小时）并补 `datetime`；工具页清空同步归零计数（取消防抖尾调用）并清除残留错误；留言重试按钮 36→44px、补 `.gb-city` 样式、桌面资料标题链接放宽窄宽限制；404 页失效羽毛字符换 SVG、绝对链接改站内相对、补图标/焦点环/减动效。CSP 一行未改（SHA-256 `0a2e93b7…` 不变）、无外部资源、未改接口/数据库结构、未删资料/留言、未动控制台与 `functions/`；375/390px 与桌面三档无横溢、输入均 16px、前台两处折叠动效回归通过。控制台问题仅记录清单（边缘 challenge、GSI/CSP 拦截、真实登录验收），容器阶段 0+1 按指示保持暂停。详见 `docs/CUE.md` 02:31 节。
- Cue 审计《sleepywhale 容器利用计划（Altare）》（2026-12-27 02:21 +0800，仅文档审计、未执行任何阶段）：来源为站主上传计划文件（2026-12-27），基线 `main` `bead7a7`；只读复测确认三源 materials 各 2 条 200（计划「1 条」已过期，新增 id=7）、api 域名与直连根路径 200、公开留言字段仅城市级不含 IP、CSP 原值未放宽、站点对容器零运行时依赖。一致项/冲突项/未验证项与待裁决清单见 `docs/CUE.md` 02:21 节：冲突为阶段 1 探活 Neon 与 quota 不查询 Neon 口径、阶段 4 导出不导 IP 与后台详细口径；DeepSeek 范围待其恢复后分派；阶段 0+1 待站主批准、待 Mousa 下派工命令入仓。未登录控制台、未重启容器、未连数据库、未建索引、未跑探活、未部署。本条随本次文档提交入仓。
- Cue 四处折叠统一小箭头+流畅动效与全站动效取舍（2026-12-27 02:12 +0800，代码 `49bed6e` 已推 main）：后台资料列表（含 `79d89a4` 大字按钮返工）、后台留言管理、前台资料区、前台留言展示区四处统一为紧凑小箭头（展开向下/收起向右旋转、44px 热区、aria-label 随状态切换、可见无长字）+ grid 高度 260ms 平滑动效（reduced-motion 直接切换），默认展开；前台资料只折叠结果区、搜索筛选始终可见且筛选后自动展开，空状态隐藏箭头；后台留言收起仍显示待审数。本轮按站主授权做动效取舍：保留吸顶导航（补滚动阴影）、视差、渐显、开场与遮罩并加桌面 hover 轻反馈，不采用跑马灯/横向滚动/滚动叙事/多级悬停菜单（理由见 CUE.md）。CSP 一行未改、无外部资源、未改数据库结构、未删任何资料/留言；375/390px 与桌面本地模拟全过，线上只读复测新版已生效、公开接口字段集不变（不含 IP）、未登录管理接口 403；真实登录手感待站主验收。详见 `docs/CUE.md` 02:12 节。
- Cue 重复核对/列表折叠/标题自动填充（2026-12-27 02:02 +0800，代码 `79d89a4` 已推 main）：只读核对三源，截图两条相同「文学」已不在列表、文件本体已由站主侧 01:57 经 GitHub 删除（`f02cdeb`/`a23d176`），本任务未删任何现有资料；后台资料列表改为整表折叠（按钮+`aria-expanded`，默认展开，展开后删除按钮完整）；上传选文件后标题自动填入去扩展名文件名，手动改过不覆盖（空或仍等于上次自动值才更新）。CSP 一行未改、无外部资源、未改数据库结构；375/390px 与桌面本地模拟全过，未向生产写入；真实登录验收待站主本人。详见 `docs/CUE.md` 02:02 节。
- Cue 上传进度/防重复/删资料三项修复（2026-12-27 01:53 +0800，`e0d5b69` 已推 main）：后台上传改 XHR 进度条（百分比+已传大小、成败状态）；点击即禁用防重复提交，前端同名同大小确认 + 服务端 409 去重（`force=true` 确认放行），不删已有重复资料；资料列表新增「删除资料」按钮接现有三库删接口并补 GitHub 文件本体清理（`file_deleted` 回执）。CSP 一行未改、无外部资源。隔离测试 10 项与浏览器模拟全过，未向生产写入、未删任何现有资料；真实登录验收待站主本人。详见 `docs/CUE.md` 01:53 节。
- Cue 四项派工收尾（2026-12-27 01:32 +0800）：存储仅 Turso+TiDB、Neon 不显示；30 分钟滑动会话已补续期缺口（`c3f04ef`）；上传补强 MIME/扩展名一致性与双扩展名可执行类型拒绝，容器深度校验缺口如实保留；留言按站主最新口径改为后台可见原始 IP 与详细地理、公开仅城市级（`190640f` 后台详细、`e082b58` 公开城市），本地隔离回归通过。线上公开 `/api/guestbook` 仍未返回 `geo_city`，已在 `docs/CUE.md` 01:32 节记录已查路径、现象与下一步；真实登录/上传/审批未验证，CSP 未改。本条随本次文档提交入仓。
- Cue 复测与修复（2026-12-27 01:20 +0800）：按 Mousa 最新口径确认 quota 仅返回/显示 Turso+TiDB 两块、Neon 请求为 0，未登录 403、三源各 1 条 200；修复后台成功操作后会话续期与 Google 登录先建会话再加载（`c3f04ef`），本地假时钟验证 30 分钟边界、续期后继续有效及闲置过期；上传补强 MIME/扩展名一致性与双扩展名可执行类型拒绝（`c3f04ef`），本地隔离样本未向生产写入；资料静态规则增加附件下载头，CSP 未改；留言代码核对仅存 IP SHA-256 截断哈希，后台改为「IP 哈希摘要」短码（`f2d84ca`），未发现原始 IP 或地理位置落库。真实登录、EPUB 上传和留言审批仍待站主验收；容器深度校验列为后续上报项。提示注入警报已按原派工处理并记录于 CUE.md。本条随本次文档提交入仓。
- Mousa 存储展示调整：Neon 为重要备份，后台不显示；quota 接口不再查询/返回 Neon 用量，admin 只展示 Turso 主库 + TiDB 备份。本条随本次提交入仓。
- Mousa 登录态保持：admin 新增 `/api/admin/session`，Google 登录后换 30 分钟 HttpOnly/Secure/SameSite=Lax 会话 cookie（HMAC 签名，滑动续期），退出控制台短时间回来不用重登；未登录仍 403。CUE.md 下发存储分库展示派工。
- Mousa 修复 epub 上传（2026-12-27）：站主手机上传 epub 报 type not allowed，根因白名单/魔数校验无 epub。`upload.js` 放行 epub（扩展名 + PK 魔数 + 头部 mimetype 内容 application/epub+zip 校验，伪装 zip 改名拒绝）；后台前端 accept 同步含 .epub 并加支持格式/25MB 提示。本条随本次提交入仓，commit 以本次提交为准。
- Cue 后台/留言/移动端复查（2026-12-27 01:00 +0800）：代码 `f095ff164e6817e09f688586dd05c0664f78cb4f` 已推 main、Cloudflare Pages 检查成功。后台新增 viewport 与站内响应式样式、表单/分区和留言操作反馈；公开留言修复页面已打开时不更新（恢复可见及可见时每 30 秒重读，版本化脚本防旧缓存）。线上 `/api/guestbook` 200 `[]` 且 no-store，具体留言的真实审批状态及是否公开仍待站主核验；审批链 mock 通过。375/390 首页与工具页线上无横溢，部署后 375/390 后台未登录页无横溢，390 首次遇 403 challenge、重试 200；登录态本地模拟通过。当前发现 Cloudflare/GSI 资源受原 CSP 拦截，需站主验收登录；`_headers` 未改、未动数据库代码/DDL/数据，前端轮询会增加数据库读取，交接与证据详见 `docs/CUE.md` 本次执行记录。此文档条目随本次文档提交入仓。
- Cue 低项修复 + DeepSeek 审计合并（2026-12-27 00:40 +0800）：Cue 提交 `420caa4` 清死代码（`api/materials.js`、`public/index.js`、`public/package.json`、`public/materials-test.txt`，删前确认无引用）、修 3 处过期注释路径至 `DEEPSEEK.md` 第五部分/archive、feed 链接收紧为站内 `/materials/` 白名单（本地 12 组验证外链回退首页）；DeepSeek 分支 `fix/deepseek-low-20261227`（`3833529`+`e039916`）经 Cue 独立审计通过（CSP 未改/无密钥/无新增危险语句/无 MAINT_TOKEN 残留、`encodeTursoArg` mock 21/21、错误脱敏、容量核对与线上一致），建 PR #1 合并，合并 commit `3a65331`。线上只读复测：首页/feed/三源 materials/visit/guestbook 200、consistency 未登录 403、CSP 原值（死代码 URL 边缘缓存未过期属 CDN 延迟）。仅修低项，未加功能、未删数据、未执行 DDL。详见 `docs/CUE.md` 修复任务执行记录。
- Mousa 总指挥合并与修复：无开放 PR；task5/task6 已在 main；audit 分支退回不合并（会回退前端）；删 delete/consistency 的 MAINT_TOKEN 后门分支只留站主校验、delete 错误脱敏、visit 同 IP 限频、guestbook-export LIMIT 500。
- Cue 逐分支审计与合并处理（2026-12-27 00:26 +0800）：`task5-tools`（`e3c3b68`）、`task6-filter`（`8ae5aa0`）已在 `main` 历史中，追溯审计通过，无需合并、无 PR；`audit/deepseek-db-20261226`（`2ba8894`、`4a03280`）审计退回不合并——模拟合并会回退已上线的 `/api/visit` 上报与后台数据维护区，数据库代码已在 `main`（`d2bed8d`），回滚 SQL 已由 `099ed5a` 修正关闭。线上只读复测：materials/visit 200、consistency 未登录 403、CSP 原值。详见 `docs/CUE.md` 第四部分。仅文档改动，未改代码、未执行 DDL、未删数据。
- Cue 按新结构写回 CUE.md 第四部分并同步本看板（2026-12-27 00:17 +0800）：§3.3 完成（545dca7、99daf24）、§3.1/§3.2 未完成验收待 Mousa 裁决后修复（6f4a0ad）、DeepSeek 审计退回+上报（被审 d2bed8d、5745d07）。本条随本次文档提交入仓，commit 以本次提交为准。
- DeepSeek 回写进展/审计处理/交接至 `docs/DEEPSEEK.md` 第六部分与 `docs/AGENT-COLLABORATION.md`（§5 签到、§6 上报区）：修正索引回滚 SQL 方言（Turso/Neon `DROP INDEX IF EXISTS`，TiDB `SHOW INDEX` 确认后 `DROP INDEX idx_mb_created ON materials_backup`）；记录 Cue 审计退回项、任务 A 限流待裁决、任务 B 导出/任务 C 索引清单/任务 D 授权留证待站主执行；仅文档改动，未新建 MD、未 push main 代码、未执行生产 DDL/写入（本文件所在 docs 回写提交）。
- docs 重构为 4 份核心：AGENT-COLLABORATION / CUE / DEEPSEEK / CHANGELOG，旧文档移 archive 登记。
- Cue 上报与前端收尾记录（34a58e3、bf55b0f、d14289e）；移动端 CSS（545dca7、99daf24）；留言板四状态+工具页打磨（6f4a0ad）。

## 2026-12-26
- 多 Agent 合作协议入仓（03af4a5）；派工命令与任务书入仓（a4b07f7）；docs 索引与归档整理（e60a3a2 等）。
- test 资料三库+文件删除完成（ecf6d43 删除接口、022a419/479670b/57f63ef 删文件、0fc2cee 撤自检），三源各剩 1 条。
- 数据库任务：访问计数/留言归档/一致性校验（d2bed8d）、索引与容量文档（5745d07）。
- 留言板上线（c3af417、248a4aa、a307c36）；上传同步备份 Neon+TiDB（f5ceb4c、e65188d）。
- 工具区三纯前端工具（e3c3b68）、资料搜索筛选（8ae5aa0）、RSS（6b25723）、PWA（a21a0b4）。
- OG 分享卡（98f41c4）、robots/sitemap（5c192ef）、真 404（961252d）、favicon（c7d2abc）、头像抽文件（284f8a9）。
- 首页重写上线（Mousa 个人助手主题、访客文案、无真实姓名）、时钟 CSP 修复（脚本抽 home.js）、资料接 Turso、Neon+TiDB 双备份与三源 fallback 实测 200、工具区加入小Git书。
- 2026-12-27 修复冻结：站主定不再加功能；Mousa 下发低项修复任务至 CUE.md/DEEPSEEK.md，看板同步。
- 2026-12-27 Mousa 合并 fix/deepseek-low-20261227 入 main（0d87a2d，审查通过：参数编码+错误脱敏，无后门）；Cue 低项修复 420caa4 已在 main；部署实测首页200/三源各1/admin403/feed200/404/CSP未放宽；CUE.md 下发复测清单。audit 分支仍退回不合并。
- 2026-12-27 后台存储分数据库展示：quota 接口扩展三库用量（Turso 5120MB/Neon 1024MB/TiDB 5120MB，已用为 size_kb 合计估算），admin 页分三块展示。

- 2026-12-27 修复公开城市字段未生效：Turso null 值映射为 undefined 被 JSON 丢弃，_auth.js 显式映射 null，geo_city 历史留言返回 null、新留言返回城市。
- 2026-12-27 01:39 +0800 随机 IP 留言测试：RFC5737 测试网段 5 条（昵称 IP测试01–05），边缘层先拦 11 次（403/1000/1010），浏览器 UA 批次 3 条入待审（201 pending）、2 条被同 IP 限流（429），证伪造 IP 头不绕过限频且被 Cloudflare 覆写；公开接口已返回 `geo_city`（历史为 null，`ec586fd` 修复确认在 main），测试留言未审批未删，详见 CUE.md 01:39 节。本条随本次文档提交入仓。

## 2026-12-27 02:23 容器计划阶段 0+1 派工
- 站主批准阶段 0（摸底持久性测试）+阶段 1（健康监控+三库保活探活），冻结新功能例外仅此两阶段。
- 裁决：Neon 只探不展示；留言归档只导 approved 不导 IP 哈希。
- 分工 Cue 前端/审计、DeepSeek 数据库探活、Mousa 验收；派工写入 AGENT-COLLABORATION/CUE/DEEPSEEK。
