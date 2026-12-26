# DeepSeek 文档（数据库处理）

> 合并自：派工-DeepSeek-20261226、sleepywhale-DeepSeek数据库任务书-20261226、db-indexes、db-capacity 及 3 份 schema.sql。开工先读 AGENT-COLLABORATION.md，再读本文。

---

## 第一部分：派工命令

# 派工命令：DeepSeek（sleepywhale 数据库处理，2026-12-26）

> 发令：Mousa（总控）。执行者 DeepSeek：你没有站主聊天上下文，照本命令 + 《sleepywhale-DeepSeek数据库任务书-20261226.md》执行；任务书是技术细则（DDL 草案、连接写法、验收 SQL），本命令是执行顺序、交付物与交接规则。两份冲突时停下报告 Mousa，不要自行裁决。

## 0. 分工与指挥链（站主已定）

- **Mousa**：总体把控、下达维护任务、最终验收。
- **Cue**：网站前端代码 + **审计你的数据库代码**。
- **DeepSeek（你）**：数据库处理——建表、索引、校验、容量，按数据库任务书 A–E 执行。
- 指挥链：你的代码**先交 Cue 审计，通过后才许合并 `main` 上线**（见 §3 交接点）。前端问题不归你，报 Mousa 转 Cue；不要改首页文案、工具页、留言板前端。
- 谁审谁：Cue 审你；Mousa 审你和 Cue 两边；站主只做需本人登录/确认的事项。
- 冲突处理：与 Cue 意见不一致、或与任务书/分配方案冲突时，**停下，写明双方观点和你的建议，报 Mousa 裁决**；不要绕过审计、不要先上线再补审。

## 1. 现状（2026-12-26 晚，勿重做）

- 站点 https://sleepywhale.loc.cc（302 到 https://tools.sleepywhale.loc.cc），Cloudflare Pages 项目 `tools-hub`，仓库 `xhzsyywq/tools-hub`，`public/` 发布，`functions/` 为 Pages Functions，push `main` 自动部署——**正因 push 即上线，你的未审代码绝不许直接 push `main`**。
- 数据：Turso Tokyo 主库 `materials`（test 删除后**只剩 1 条**花生片段阅读）、`guestbook`（先审后发，IP 只存 SHA-256 哈希）；Neon Singapore / TiDB Tokyo `materials_backup` 各 4 条（备份侧 test 三条未同步删除，**由 Mousa 侧处理，你不要删、不要恢复、不要调用 `functions/api/admin/delete.js`**，校验时差异标注为删除未同步预期）。
- `/api/materials` 三源 fallback（Turso→Neon→TiDB）已通，`?source=turso|neon|tidb` 强制单源均 200，响应头 `X-Materials-Source` 标来源。上传自动同步（只增改不删）与留言板代码已上线，待站主本人验收，你不重做。
- 统计：站主已决定保持现状、不要第三方统计、不为 beacon 放宽 CSP。访问计数走你的任务 A（Turso 聚合表）。
- 数据库分配已定版（任务书第 4 节分配总表），不要改分配、不要新注册数据库。Aiven 不可用不分配；Altare 只放可丢弃数据。

## 2. 硬约束（违反即停，报告 Mousa）

- **CSP 严格**：`script-src 'self' https://accounts.google.com`。不放宽，不加 unsafe-inline/unsafe-eval/外部域名；浏览器永不直连数据库，所有读写经 Pages Function 同源接口。
- **密钥**：只读 Cloudflare Pages 环境密钥 `env.*`（已配置 `TURSO_DATABASE_URL`、`TURSO_AUTH_TOKEN`、可选 `TURSO_READONLY_TOKEN`、`NEON_DATABASE_URL`、`TIDB_DATABASE_URL`、`GOOGLE_CLIENT_ID`、`OWNER_EMAIL`）。永不进代码/报告/日志；不索要、不打印明文。
- **连接两坑**（任务书第 3 节细则）：Neon HTTP 端点 host 去掉 `-pooler`；TiDB `http-` 前缀用 hostname 不带端口。复用 `functions/api/materials.js`、`functions/api/admin/_backup.js` 既有写法，不另发明。
- **数据**：不删除任何数据；不 DROP 现有表；同步只增改不删；删除/DROP/凭据轮换需站主确认，你只列清单。文件本体不进数据库（无 BLOB）；IP 明文不落库、ip_hash 不导出。
- **无卡/隐私**：不绑卡不付费不新注册；不挂站主真实姓名/学校；私密内容不上站；全站 <50MB，境外栈。
- **DDL 幂等**：建表/建索引带 `IF NOT EXISTS` 或等效先查后建，可重复跑；注意 guestbook 已有 `idx_gb_status_created`，勿建同义重复索引。

## 3. 与 Cue 审计的交接点（每项必走）

1. **提交**：每项任务在独立分支（或以 commit + diff 形式）提交给 Cue，附：DDL 原文、改动文件清单、自测证据（curl/SQL 输出）、回滚办法。未审代码不 push `main`、不在生产库执行 DDL。
   - 例外：纯只读检查（任务 C 的索引清单查询、任务 D 的一致性只读查询、任务 E 的容量查询）可在提交前执行并贴结果；一切**写操作**（建表、建索引、导出写入）等审计通过后执行。
2. **审计**：Cue 按审计清单（DDL 方言/幂等/密钥不进代码/CSP 同源/连接两坑/鉴权/数据安全/验收证据/回滚/范围）给出通过/退回修改/上报 Mousa。
3. **修改**：退回的按意见改，重新提交复审；不要请 Cue 代改，不要换个说法绕过同一问题。
4. **上线**：审计通过后合并 `main`（或由 Mousa 安排合并），执行 DDL/写操作，做线上验收，把放行 commit SHA 与验收证据写入报告，并通知 Mousa（前端上报等配合项由 Mousa 转 Cue，如任务 A 接口就绪）。
5. **冲突**：审计意见与任务书冲突、或你认为审计有误，写明理由报 Mousa 裁决，裁决前不上线。

## 4. 本轮任务：执行数据库任务书 A–E

顺序：**A → C → D → B → E**（任务书第 5 节）。每项细则（DDL 草案、做法、验收、回滚）以任务书为准，下面是每项的交付物清单。

### 任务 A：访问计数按日聚合表（Turso）
- 交付物：`visit_counter` 建表 DDL（幂等）；`functions/api/visit.js` 接口代码（path 白名单归一化、限长、upsert 计数、失败静默、不存 IP/访客标识）；自测证据（curl POST 两次同 path、查表 hits +2 的 SQL 结果）；回滚说明（删接口文件即可，表保留或站主确认后 DROP）。
- 交接：接口审计通过上线后，报告 Mousa 通知 Cue 接前端上报；你不要改 `home.js`。
- 注意：计数可被刷量，仅作参考，报告中注明；Workers 内存限频跨 isolate 不可靠，不要宣称强防刷。

### 任务 C：资料表索引检查
- 交付物：三库索引清单（Turso sqlite_master、Neon pg_indexes、TiDB SHOW INDEX 的实际输出）；缺失索引的补建 DDL（幂等、逐条说明理由）；补建后清单对比；`/api/materials` 三源仍 200 的 curl 证据。
- 交接：只读清单可先行；补索引 DDL 经审计后执行。
- 注意：guestbook 已有索引勿重复建；无缺失就如实报告「无需补建」，不要为做而做。

### 任务 D：备份一致性校验接口
- 交付物：受保护只读接口代码（如 `functions/api/admin/consistency.js`，复用 `_auth.js`，未登录 403）；调用输出 JSON（三方 count、仅主库有、仅备份有、标题不一致）；对当前差异的标注（Turso 1 条、Neon/TiDB 各 4 条，test id 2/3/4 仅备份有=删除未同步预期，只报告不处理）。
- 交接：接口代码审计后上线；只读查询逻辑不写任何库。
- 禁止：借校验之名自动删改备份对齐数据。

### 任务 B：guestbook 月度导出到 TiDB 归档表
- 交付物：`guestbook_archive` 建表 DDL（TiDB test 库，幂等，**无 ip_hash 列**）；站主触发的导出接口代码（复用 `_auth.js`，只导 status=approved、按 id upsert、created_at UTC 原样不转换）；验收步骤清单（站主在后台触发后，TiDB count 与 Turso approved 数一致、抽查一条一致）；回滚说明（DROP 归档表需站主确认）。
- 交接：代码审计后上线；**实际导出触发由站主本人做**，你交付代码+步骤，不自行触发生产导出、不登录 /admin。
- 注意：不做定时自动导出；pending/拒绝留言不导出。

### 任务 E：容量预警查询与文档
- 交付物：仓库文档 `docs/db-capacity.md`（各库用量查询 SQL、预警线、当前实测值、面板查看路径、并入 35 天复查下次 2027-01-27 的说明）；能查的贴实测数值，面板项（Turso 账号存储/月行读）标注需站主登录查看。
- 交接：纯文档+只读查询，仍交 Cue 过目（查密钥/姓名误入文档）后合并。
- 预警线以任务书为准：Turso 3GB/3 亿行读黄、Neon 700MB 黄、TiDB 行存 3.5GiB 黄、站点 35MB 黄等。

## 5. 需站主本人事项（你只列清单，不自行做）

1. /admin 登录验收：上传 test-sync 验同步、留言审核全流程、任务 B 导出实际触发。
2. Cloudflare 面板：密钥增删、部署状态确认（统计已决定不开，不要再提）。
3. Turso/Neon/TiDB 控制台登录、密码重置、容量面板数值。
4. 任何数据删除、DROP TABLE、凭据撤销/轮换的最终确认。
5. 备份侧 test 三条的删除同步（Mousa 侧处理，你只在校验报告中标注差异）。

## 6. 交付报告格式

每项完成回报：
- 任务编号 + 状态（完成/卡住/需站主确认/已提交待审计/审计退回修改中）
- 改动文件清单 + commit SHA（提交审的 commit 与审计放行合并的 commit 分开写）
- 执行的 DDL 原文（不含密钥）
- 线上验证证据：curl 状态码与关键输出、验收 SQL 结果（不许只说「已完成」；验证不了明说未验证）
- Cue 审计结论引用（通过/退回及处理结果）
- 回滚办法是否已备好；未完成项卡点与下一步；与 Cue 的冲突及已上报 Mousa 的事项
全部做完给一份汇总表：任务/状态/commit/证据/审计结论/待站主事项。

## 7. 禁止事项速查

未审代码不 push `main`、不在生产库先行写 DDL；不放宽 CSP、不开统计 beacon/GA4；不索要/记录密钥；不删数据、不 DROP 现有表、不调用 delete 接口；不新注册、不碰 Aiven/Nebius/ScaleDown/PixAI/Railway/Daytona/E2B/Trigger/腾讯云大陆机/switched.cloud/Weeny/OpenOrange；文件不进库、ip_hash 不导出；不改前端与首页文案；不重做已完成项。


---

## 第二部分：数据库任务书

# sleepywhale 数据库分配与建表任务书（给 DeepSeek 执行，2026-12-26）

> 执行者 DeepSeek：你没有站主聊天上下文，照本任务书执行即可。任务是把现有数据库按容量合理分配、建表、写校验。已完成项不要重做；每项做完按第 8 节格式回报。需站主登录/确认的项停下列清单，不要自作主张，不要索要任何密钥明文。

## 1. 背景与现状

- 站点：https://sleepywhale.loc.cc（302 到 https://tools.sleepywhale.loc.cc），个人工具+学习资料站，面向访客，无访客登录。备份域 sleepwhale.localhost.cc。
- 架构：Cloudflare Pages 项目 `tools-hub`，GitHub 仓库 `xhzsyywq/tools-hub`，发布目录 `public/`，Pages Functions 在 `functions/`，push `main` 自动部署。
- 首页主题：Mousa（缪斯女神·站主的个人助手），深色暖墨 #191310 + 烛光金 #d9a441，文案面向访客。
- 数据现状（2026-12-26 晚实测）：
  - Turso Tokyo 主库：`materials`（资料元数据，test 删除后 1 条，2026-12-26 23:36 实测）、`guestbook`（留言，先审后发，含 IP 的 SHA-256 哈希，不存明文 IP）。
  - Neon Singapore `materials_backup` 4 条；TiDB Tokyo `materials_backup` 4 条（备份侧 test 三条尚未删除，23:36 实测；与主库差 3 条属删除未同步，DeepSeek 只报告不处理）。
  - `/api/materials` fallback 已通：主查 Turso → 失败 Neon → 失败 TiDB；`?source=turso|neon|tidb` 强制单源，三源均实测 200（主库 1 条、备份各 4 条，见上），响应头 `X-Materials-Source` 标明来源。
  - 站主 /admin 上传后自动同步 upsert 到 Neon+TiDB（只增改不删，同步失败不阻断主上传），代码已上线，待站主本人上传验收。
  - 留言板已上线：先审后发、昵称≤20 字、正文≤500 字、同 IP 限流、蜜罐、外链/重复拦截；待站主登录后台验审核流程。
  - 3 条 test/test1 资料（id 2、3、4）站主已确认删除，删除由 Mousa 侧经 API 执行中；DeepSeek 不要重复删、不要恢复，校验时以三源实际 count 为准（主库已剩 1 条花生片段阅读；备份各 4 条，删备份由 Mousa 侧经 `functions/api/admin/delete.js` 执行，DeepSeek 不调用该接口）。
  - Cloudflare Web Analytics：站主已决定**保持现状、不要统计、不为 beacon 放宽 CSP**。访问计数如要做，走本任务书任务 A 的 Turso 聚合表，不开第三方统计。

## 2. 硬约束（违反即停）

- **CSP 严格**：`script-src 'self' https://accounts.google.com`。不放宽 CSP，不加 unsafe-inline/unsafe-eval/外部域名；所有 JS 放站内 .js 文件；不引入外部 CDN 脚本/字体；浏览器永不直连数据库，所有读写经 Pages Function 同源接口。
- **密钥**：连接串/API key 只进 Cloudflare Pages 环境密钥（已配置：`TURSO_DATABASE_URL`、`TURSO_AUTH_TOKEN`、可选 `TURSO_READONLY_TOKEN`、`NEON_DATABASE_URL`、`TIDB_DATABASE_URL`，及 admin 鉴权用的 `GOOGLE_CLIENT_ID`、`OWNER_EMAIL`）。永不进代码仓库、聊天、报告；不要索要、打印、记录明文；代码里只读 `env.*`。
- **无卡**：不绑卡、不付费、不注册需绑卡服务，不新注册数据库；免费额度耗尽即停并报告。
- **隐私**：不挂站主真实姓名、学校班级；成人/私密内容不上站；私藏图不公开。
- **数据**：删除任何数据需站主确认；同步策略只增改不删（防误删），删除走人工清单同批删三库。
- **文件本体不进数据库**：PDF 等放 GitHub `public/materials/` + Pages CDN，禁止存 BLOB 进任何库。
- 全站 <50MB，境外栈，不用大陆节点。

## 3. 数据库清单（容量/区域/保活/连接方式）

| 资源 | 区域 | 容量/额度 | 现有表 | 保活/风险 |
|---|---|---|---|---|
| Turso（libSQL/SQLite）主库 | Tokyo | 100 库/5GB/每月 5 亿行读（**账号级共享**，酒馆库、记忆备份库共用，网站不能独占规划） | materials、guestbook | 面板记录「10 天不活动会归档」，靠站点流量/探活保活 |
| TiDB Cloud Starter（MySQL 兼容）第一备份+冷归档 | AWS Tokyo | 5GiB 行存 + 5GiB 列存 | materials_backup（test 库） | **90 天无活跃删号**，保活提醒 2027-02-24 已设；每次同步写入即活跃 |
| Neon Postgres Free 第二备份 | AWS Singapore | 1GB/项目，compute 额度（CU-hrs） | materials_backup（neondb/production） | 闲置休眠、首查冷启动唤醒，不删数据；compute 超额当月停机 |
| Aiven Postgres Free | Bangalore | 1GB | 空置 | 密码未记录，**不可用，不分配**；找回也只作冷备 |
| Altare 容器 | Portland | 4GiB 内存/15GiB 磁盘 | 跑 RustXNG | 重启数据持久性未验证，只放可丢弃数据（日志/可重建索引） |
| GitHub + Pages | 全球 CDN | 站点 <50MB | public/materials 文件本体 | Git 历史即版本备份 |

### 连接方式与两个已踩的坑（务必照此写）

- **Turso**：`TURSO_DATABASE_URL` 把 `libsql://` 换 `https://`，POST `/v2/pipeline`，`Authorization: Bearer <token>`，body 为 requests 数组（execute + close）。只读场景优先 `TURSO_READONLY_TOKEN`（若已配置）。
- **Neon**：serverless HTTP，POST `https://<host>/sql`，头 `Neon-Connection-String: <连接串>`，body `{query, params}`。
  - ⚠️ 坑 1：连接串 host 带 `-pooler` 后缀时，HTTP 端点必须**去掉 `-pooler`** 再拼 URL，否则 500。代码：`new URL(conn).hostname.replace('-pooler','')`。
- **TiDB**：serverless HTTP，POST `https://http-<hostname>/v1beta/sql`，Basic Auth（用户名:密码，URL 解码后 btoa），头 `TiDB-Database: <db>`，body `{database, query}`。响应可能是 `{types:[{name}], rows:[[...]]}` 或 rows 为对象数组，两种都要兼容。
  - ⚠️ 坑 2：主机名**不带端口**。连接串里有 `:4000`，拼 `http-` 前缀时用 `new URL(conn).hostname`（不是 `.host`），否则 500。
- 参考实现：仓库 `functions/api/materials.js`（三源 fallback）、`functions/api/admin/_backup.js`（同步写入）。新代码复用其连接写法，不要另发明。

## 4. 分配总表（哪类数据放哪，不要改）

| 数据 | 主存放 | 备份 | 理由 |
|---|---|---|---|
| 资料元数据 materials | Turso | TiDB+Neon materials_backup | 行小读多要快，三源 fallback 已实测 |
| 留言 guestbook | Turso | 月度导出已通过留言到 TiDB（任务 B） | 审核状态机同库最简单；IP 哈希不扩散 |
| 访问计数 | Turso 按日聚合表（任务 A） | 月度汇总到 TiDB | 高频小写走边缘；只存聚合不存明细 |
| 工具配置 | GitHub 代码内静态 JSON/HTML | Git 历史 | 低频改动、要版本管理、零查询成本 |
| 搜索索引 | 前端内存过滤（现状）→ 量大后 Altare | 可由 materials 重建 | 不为 Pagefind 放宽 CSP |
| 文件本体 | GitHub + Pages CDN | Git 历史 | 禁止进数据库 |
| 冷归档/月度导出 | TiDB archive 表 | Neon 抽样 | 容量最大，顺带制造活跃保活 |
| 日志 | Altare 本地轮转或不存 | 不备份 | 量大价低，绝不进数据库吃额度 |
| 未来用户/收藏 | Neon（真做时） | TiDB 导出 | 当前无登录体系，**不预建** |

## 5. 建表与操作任务清单（按顺序执行）

执行顺序：A → C → D → B → E。每项先在报告中写明将执行的 DDL，执行后贴验收证据。所有 DDL 必须幂等（`IF NOT EXISTS`），可重复跑不报错。

### 任务 A：访问计数按日聚合表（Turso）

- 目标：不用第三方统计，站内自有计数；只存按日聚合，不存访客明细、不存 IP。
- DDL 草案（Turso/SQLite）：
  ```sql
  CREATE TABLE IF NOT EXISTS visit_counter (
    day TEXT NOT NULL,          -- YYYY-MM-DD，Asia/Shanghai
    path TEXT NOT NULL,         -- 归一化路径，如 / 、/tools/xxx
    hits INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (day, path)
  );
  -- 注：主键 (day,path) 已覆盖按 day 查询，无需再建 day 索引
  ```
- 做法：Pages Function（如 `functions/api/visit.js`）接收前端同源 POST（path 白名单归一化、限长、拒绝异常路径），`INSERT ... ON CONFLICT(day,path) DO UPDATE SET hits=hits+1`。前端在 home.js 里同源上报，不加外部请求、不改 CSP。计数失败静默，不影响页面。加简单防刷：只计页面加载一次并校验 path 白名单；注意 Workers 内存限频跨 isolate 不可靠、POST 接口可被刷量，计数仅作参考不作计费依据；不要存 IP。
- 验收：curl POST 两次同一 path，查表 hits 增加 2；`SELECT day,path,hits FROM visit_counter ORDER BY day DESC LIMIT 5;` 贴结果；首页加载无 CSP 报错。
- 回滚：删 Function 与前端上报代码即可；表保留无害，或站主确认后 `DROP TABLE visit_counter;`。

### 任务 B：guestbook 月度导出到 TiDB 归档表

- 目标：补 guestbook 单副本缺口。只导**审核通过**留言的必要字段，**IP 哈希不导出**，pending/拒绝不导出。
- DDL 草案（TiDB/MySQL，test 库）：
  ```sql
  CREATE TABLE IF NOT EXISTS guestbook_archive (
    id BIGINT PRIMARY KEY,
    nickname VARCHAR(64),
    content TEXT,
    status VARCHAR(16),
    created_at DATETIME,  -- Turso 存 UTC 文本，原样导出不做时区转换
    archived_at DATETIME DEFAULT CURRENT_TIMESTAMP
  );
  ```
- 做法：写一个站主触发的导出接口或脚本逻辑（复用 admin 鉴权 `_auth.js`，未登录 403）：读 Turso guestbook 中 status=approved，按 id upsert 到 TiDB guestbook_archive。不要做定时自动导出（无调度基建），做成 /admin 后台按钮或受保护接口，站主每月点一次；顺带给 TiDB 制造活跃。
- 验收：导出后 TiDB `SELECT COUNT(*) FROM guestbook_archive;` 与 Turso approved 数一致；抽查一条内容一致；确认归档表无 ip_hash 列。
- 回滚：`DROP TABLE guestbook_archive;`（需站主确认）；导出接口代码可单独 revert。

### 任务 C：资料表索引检查

- 目标：确认三库 materials/materials_backup 有主键与常用查询索引，缺则补。
- 检查 SQL：
  - Turso：`SELECT name, sql FROM sqlite_master WHERE type IN ('table','index') AND tbl_name='materials';` 及 guestbook 同查。
  - Neon：`SELECT indexname, indexdef FROM pg_indexes WHERE tablename='materials_backup';`
  - TiDB：`SHOW INDEX FROM materials_backup;`
- 补索引草案（按需，幂等）：
  ```sql
  -- Turso
  CREATE INDEX IF NOT EXISTS idx_materials_created ON materials(created_at DESC);
  CREATE INDEX IF NOT EXISTS idx_materials_category ON materials(category);
  -- guestbook 已有 idx_gb_status_created(status,created_at DESC) 与 idx_gb_ip_created（见 docs/guestbook-schema.sql），勿重复建同义索引
  -- Neon
  CREATE INDEX IF NOT EXISTS idx_mb_created ON materials_backup(created_at DESC);
  -- TiDB 支持 CREATE INDEX IF NOT EXISTS，但仍先查 SHOW INDEX 确认无同义索引
  -- ALTER TABLE materials_backup ADD INDEX idx_mb_created (created_at);
  ```
- 验收：贴三库索引清单前后对比；`/api/materials` 三源仍 200。
- 回滚：`DROP INDEX <name>;`（逐个，需报告）。

### 任务 D：备份一致性校验脚本/接口

- 目标：一键查三库 materials count 与 id 集合是否一致，差异列明（只报告，不自动删改）。
- 做法：受保护接口（如 `functions/api/admin/consistency.js`，复用 `_auth.js`）或仓库内脚本：分别查 Turso materials、Neon/TiDB materials_backup 的 `id,title` 集合，输出三方 count、仅主库有、仅备份有（已删未同步属预期，标注）、标题不一致。只读查询，不写任何库。
- 验收：调用接口贴 JSON 结果；当前实测（2026-12-26 23:36）：Turso 1 条、Neon/TiDB 各 4 条，差异为 test id 2/3/4 仅备份有，属删除未同步预期；报告差异不要自行处理。
- 回滚：删接口文件即可，无数据影响。

### 任务 E：容量预警查询

- 目标：给出各库用量查询方法与预警线，写入仓库文档（如 `docs/db-capacity.md`），并入每 35 天额度复查（下次 2027-01-27）。
- 查询草案：
  - Turso：各表行数 `SELECT COUNT(*) FROM materials;` / guestbook / visit_counter；账号总存储与月行读在 Turso 面板看（需站主登录，DeepSeek 只写明查看路径）。
  - Neon：`SELECT pg_size_pretty(pg_database_size(current_database()));` 及各表 `pg_total_relation_size`。
  - TiDB：`SELECT table_name, ROUND((data_length+index_length)/1024/1024,2) AS mb FROM information_schema.tables WHERE table_schema='test';`
- 预警线：Turso 账号 3GB 或 3 亿行读/月黄线、4.5GB/4.5 亿红线；Neon 700MB 黄、900MB 红；TiDB 行存 3.5GiB 黄、4.5GiB 红；站点 35MB 黄、45MB 红；guestbook 1 万行开始归档；materials 1000 行改服务端分页。
- 验收：文档含查询 SQL、预警线、当前实测值（能查的贴数值，面板项标注需站主看）。
- 回滚：纯文档，删文件即可。

## 6. 禁止事项

- 不放宽 CSP、不加外部脚本/字体/CDN、不开 Cloudflare Web Analytics beacon、不上 GA4/cookie 横幅。
- 不索要/打印/记录任何密钥、连接串、token 明文；不在代码里硬编码凭据。
- 不删除数据（test 三条由 Mousa 侧删，DeepSeek 不碰）；不做自动删除同步；不 DROP 任何现有表。
- 不新注册数据库/服务，不绑卡不付费；不碰 Aiven、Nebius、ScaleDown、PixAI、Railway/Daytona/E2B、Trigger、腾讯云大陆机、switched.cloud/Weeny/OpenOrange。
- 文件本体不进数据库；IP 明文不落库，IP 哈希不导出到备份。
- 不挂真实姓名/学校；私密图不上站；不改首页文案定位（Mousa=站主的个人助手，面向访客）。
- 不重做已完成项（OG/robots/404/favicon/工具/搜索/RSS/PWA/头像抽文件/留言板/同步备份代码）。

## 7. 需站主本人登录/确认（DeepSeek 不能自行做，只列清单）

1. /admin 登录验收：上传 test-sync 资料验三源同步；留言审核通过/拒绝/硬删全流程。
2. Cloudflare 面板：密钥增删、Web Analytics 状态查看（已决定不开）、部署状态确认。
3. Turso/Neon/TiDB 控制台登录、密码重置、容量面板数值查看。
4. 任何数据删除、DROP TABLE、凭据撤销/轮换的最终确认。
5. 任务 B 导出接口的实际触发（站主在后台点），DeepSeek 只交付代码与验收步骤。

## 8. 交付报告格式

每项完成回报：
- 任务编号 + 状态（完成/卡住/需站主确认）
- 改动文件清单 + commit SHA
- 执行的 DDL 原文（不含密钥）
- 线上验证证据：curl 状态码与关键输出、验收 SQL 结果（不许只说「已完成」；验证不了明说未验证）
- 回滚办法是否已备好
- 未完成项卡点与下一步
全部做完给一份汇总表：任务/状态/commit/证据/待站主事项。


---

## 第三部分：索引清单

# 数据库索引检查与补索引（2026-12-26）

目标：确认 Turso `materials` / `guestbook`、Neon `materials_backup`、TiDB `materials_backup` 有主键与常用查询索引，缺则补。

## 检查 SQL

```sql
-- Turso（SQLite 方言）
SELECT name, sql FROM sqlite_master WHERE type IN ('table','index') AND tbl_name='materials';
SELECT name, sql FROM sqlite_master WHERE type IN ('table','index') AND tbl_name='guestbook';

-- Neon（Postgres）
SELECT indexname, indexdef FROM pg_indexes WHERE tablename='materials_backup';

-- TiDB（MySQL 方言）
SHOW INDEX FROM materials_backup;
```

## 补索引草案（按需执行，幂等）

```sql
-- Turso
CREATE INDEX IF NOT EXISTS idx_materials_created ON materials(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_materials_category ON materials(category);
-- guestbook 已有 idx_gb_status_created(status, created_at DESC) 与 idx_gb_ip_created(ip_hash, created_at DESC)，勿重复建同义索引

-- Neon
CREATE INDEX IF NOT EXISTS idx_mb_created ON materials_backup(created_at DESC);

-- TiDB（先 SHOW INDEX 确认无同义索引；TiDB 支持 CREATE INDEX IF NOT EXISTS）
CREATE INDEX IF NOT EXISTS idx_mb_created ON materials_backup(created_at);
```

## 当前状态（2026-12-26）

- 三源读取接口实测可用（`/api/materials` 主源 1 条、`?source=neon` 4 条、`?source=tidb` 4 条，均 HTTP 200），说明三库连接与 `materials`/`materials_backup` 读写路径正常。
- 索引清单查询需要在持有 Cloudflare Pages 环境密钥的运行时（Dashboard/Functions）或数据库控制台执行；本机未持有三库连接串（任务书要求不索取、不落盘明文凭据），因此**三库索引清单前后对比尚未执行**，属于待站主/有凭据端执行项。
- 未对任何库执行写操作（补索引 DDL 尚未执行）；执行时请按上面幂等 DDL 逐条运行，并保留 `sqlite_master` / `pg_indexes` / `SHOW INDEX` 前后输出作为验收证据。
- 回滚：`DROP INDEX <name>;`（逐个执行，需报告）。


---

## 第四部分：容量预警

# 数据库容量预警与月度复查（2026-12-26）

纳入每 35 天额度复查（下次复查：2027-01-27）。原则：**只增改不删**；文件本体进 GitHub/Pages CDN，不进任何数据库；不存 BLOB。

## 预警线

| 资源 | 黄线（预警） | 红线（停止写入/立即清理） | 备注 |
|---|---|---|---|
| Turso 账号存储（共享） | 3 GB | 4.5 GB | 100 库/5GB 账号级共享，酒馆库、记忆备份库共用 |
| Turso 月行读（账号级） | 3 亿行/月 | 4.5 亿行/月 | 主库读走 Turso，面板查看 |
| Neon 存储 | 700 MB | 900 MB | Free 1GB/项目；compute 超额当月停机 |
| TiDB 行存 | 3.5 GiB | 4.5 GiB | Starter 5GiB 行存 + 5GiB 列存；90 天无活跃删号（保活提醒 2027-02-24 已设） |
| 站点体积（public/） | 35 MB | 45 MB | 任务要求全站 <50MB |
| `guestbook` 行数 | 1 万行开始归档 | — | 站主在 `/admin` 触发「导出已通过留言到 TiDB 归档」 |
| `materials` 行数 | 1000 行改服务端分页 | — | 当前 `/api/materials` LIMIT 100 |
| `visit_counter` 行数 | 按日聚合，无需清理 | — | 只存 day/path/hits，不存明细/IP |

## 查询 SQL

```sql
-- Turso（SQLite）
SELECT COUNT(*) FROM materials;
SELECT COUNT(*) FROM guestbook;
SELECT COUNT(*) FROM visit_counter;
-- 账号总存储与月行读：Turso 面板查看（需站主登录，控制台 → 数据库用量）

-- Neon（Postgres）
SELECT pg_size_pretty(pg_database_size(current_database()));
SELECT relname, pg_size_pretty(pg_total_relation_size(relid)) AS total
FROM pg_catalog.pg_statio_user_tables ORDER BY pg_total_relation_size(relid) DESC;

-- TiDB（MySQL）
SELECT table_name, ROUND((data_length+index_length)/1024/1024, 2) AS mb
FROM information_schema.tables WHERE table_schema = 'test';
```

## 当前实测值（2026-12-26 23:48 左右）

| 项 | 当前值 | 来源/状态 |
|---|---|---|
| Turso `materials` | 1 条 | `/api/materials` 实测（HTTP 200） |
| Neon `materials_backup` | 4 条 | `/api/materials?source=neon` 实测（HTTP 200） |
| TiDB `materials_backup` | 4 条 | `/api/materials?source=tidb` 实测（HTTP 200） |
| 站点 `public/` 体积 | 约 9.60 MB（10,063,962 字节） | 本地仓库 `public/` 统计，低于 35MB 黄线 |
| Turso `guestbook` 行数 | 需控制台/有凭据端查询 | 本机无连接串，未查询 |
| Turso `visit_counter` 行数 | 上线后由 `/api/visit` 自动建表累计 | 表见 `docs/visit-counter-schema.sql` |
| Turso 账号总存储 / 月行读 | 需站主登录 Turso 面板查看 | 只写明查看路径，不索取凭据 |
| Neon 数据库大小 | 需在 Pages 环境或 Neon 控制台执行 `pg_database_size` | 查询 SQL 见上 |
| TiDB 表大小 | 需在 Pages 环境或 TiDB 控制台执行 information_schema 查询 | 查询 SQL 见上 |

## 复查步骤（每 35 天）

1. 打开 Turso 面板看账号存储与月行读（对比 3GB/3亿 黄线）。
2. 在 `/admin` 点击「备份一致性检查」（`/api/admin/consistency`）确认三库 count 与 id 集合差异。
3. 在 `/admin` 点击「导出已通过留言到 TiDB 归档」（`/api/admin/guestbook-export`），顺带为 TiDB 制造活跃（90 天保活）。
4. 检查 GitHub 仓库 `public/` 体积是否接近 35MB。
5. 若触及任一红线：停止新增写入，按站主确认的清单处理，不自行删除数据。


---

## 第五部分：Schema SQL

### guestbook-schema.sql

```sql
-- 留言板表结构（Turso，SQLite 方言）
-- 幂等执行，不动 materials 表；接口不在每次请求中建表。
-- 留言不进入 Neon/TiDB 的 materials_backup（那是资料库专用备份）。

CREATE TABLE IF NOT EXISTS guestbook (
  id          INTEGER PRIMARY KEY AUTOINCREMENT,
  nickname    TEXT NOT NULL DEFAULT '匿名访客',
  content     TEXT NOT NULL,
  ip_hash     TEXT NOT NULL,              -- SHA-256(IP) 十六进制前 32 位，只存哈希不存原 IP
  status      TEXT NOT NULL DEFAULT 'pending'
              CHECK (status IN ('pending','approved','rejected')),
  created_at  TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS idx_gb_status_created ON guestbook(status, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_gb_ip_created     ON guestbook(ip_hash, created_at DESC);
```

### guestbook-archive-schema.sql

```sql
-- 留言归档表（TiDB / MySQL 方言）
-- 幂等 DDL，可重复执行；由站主在 /admin 点击「导出已通过留言到 TiDB 归档」触发写入。
-- 只归档审核通过的留言必要字段，不含 ip_hash 列，pending/rejected 不导出。

CREATE TABLE IF NOT EXISTS guestbook_archive (
  id BIGINT PRIMARY KEY,
  nickname VARCHAR(64),
  content TEXT,
  status VARCHAR(16),
  created_at DATETIME,                    -- Turso 存 UTC 文本，原样导出不做时区转换
  archived_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 验收查询：
-- SELECT COUNT(*) FROM guestbook_archive;
-- 确认无 ip_hash 列：SHOW COLUMNS FROM guestbook_archive;
-- 回滚（需站主确认）：DROP TABLE guestbook_archive;
```

### visit-counter-schema.sql

```sql
-- 访问计数按日聚合表（Turso / SQLite 方言）
-- 幂等 DDL，可重复执行；只存按日聚合，不存访客明细、不存 IP。
-- 接口：functions/api/visit.js（首次请求也会幂等建表）。

CREATE TABLE IF NOT EXISTS visit_counter (
  day TEXT NOT NULL,          -- YYYY-MM-DD，Asia/Shanghai
  path TEXT NOT NULL,         -- 归一化路径白名单：/ 或 /tools.html
  hits INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY (day, path)
);
-- 注：主键 (day, path) 已覆盖按 day 查询，无需再建 day 索引。

-- 验收查询：
-- SELECT day, path, hits FROM visit_counter ORDER BY day DESC, hits DESC LIMIT 5;
-- 回滚（需站主确认）：DROP TABLE visit_counter;
```
