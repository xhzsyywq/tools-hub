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
