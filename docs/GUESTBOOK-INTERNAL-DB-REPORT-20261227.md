# 站内留言数据库改动报告（2026-12-27）

## 1. 目的与背景

站内留言是留言框新增的一项功能：访客在现有留言框勾选「仅站长可见，不公开」后，留言只存入一张独立新表，只有站长登录控制台后能看、能删，公开列表永不显示；每 IP 每天一条的限制只管站内留言，不影响公开留言。Cue 已定版采用方案 B——另设新表，从结构上保证公开接口读不到站内行。本报告只交 Mousa 确认设置口径，落码在报告确认后另行派工，本轮不写业务代码、不建表、不合 `main`。

## 2. 现有规范与三库情况（实际核查结论）

本节结论基于当前代码核查：`functions/api/guestbook.js`、`docs/archive/guestbook-schema.sql`、`functions/api/admin/guestbook-export.js`、`functions/api/admin/_backup.js`。

- **Turso 主库留言表 `guestbook`（现有，不改）**：归档建表 SQL（`docs/archive/guestbook-schema.sql`）为 `id`、`nickname`、`content`、`ip_hash`、`status`（`pending|approved|rejected`，默认 `pending`）、`created_at`，并有 `(status, created_at DESC)` 与 `(ip_hash, created_at DESC)` 两条索引。代码在此基础上运行时幂等补四列后台地理列 `client_ip`、`geo_country`、`geo_region`、`geo_city`（`ensureAdminGeoColumns`），公开读接口只返回已通过（`approved`）行的 `id`、`nickname`、`content`、`geo_city`、`created_at`，不返回 IP、哈希、国家/地区或状态；公开提交先审后发，落 `pending` 行，站长通过后才公开。公开留言的防刷口径（同 IP 10 分钟、24 小时限流等）与本报告无关，本次一律不动。
- **TiDB（仅归档，不进站内留言）**：TiDB 侧只有两张备份/归档表——资料库的 `materials_backup`，以及留言导出用的 `guestbook_archive`。导出接口（`guestbook-export.js`）只把 Turso 中已通过的公开留言按 `id` upsert 到 `guestbook_archive`，只导出 `id`、`nickname`、`content`、`status`、`created_at` 五个字段，不导出 `ip_hash`、不导出 `client_ip`/地理列，`pending`/`rejected` 不导出；归档表本身没有 IP 哈希列。站内留言按定版口径不进 TiDB 归档（见第 4 节）。
- **Neon（与留言无关）**：Neon 只承担资料库备份（`materials_backup` 的另一份副本），留言数据从不进入 Neon，本次亦不涉及。

**结论：本次只动 Turso，只新增一张独立表，不改现有 `guestbook` 表的任何列、不改其状态口径、不改公开读写与导出逻辑。**

## 3. 新表结构（最终口径）

表名：`guestbook_internal`（Turso / SQLite 方言，与现有留言表同库同规范）。

| 列 | 类型 | 约束/默认 | 说明 |
|---|---|---|---|
| `id` | INTEGER | PRIMARY KEY AUTOINCREMENT | 行号，与现有留言表同写法 |
| `nickname` | TEXT | NOT NULL DEFAULT '匿名访客' | 昵称；空则由代码填「匿名访客」，与现有公开留言同口径 |
| `content` | TEXT | NOT NULL | 正文 |
| `ip_hash` | TEXT | NOT NULL | 派生口径见下；与 `sent_day` 组成唯一约束 |
| `client_ip` | TEXT | 可空 | 来源 IP 明文，仅站长后台可见（定版第 2 点） |
| `geo_country` | TEXT | 可空 | 来源国家/地区，仅站长后台可见 |
| `geo_region` | TEXT | 可空 | 来源地区，仅站长后台可见 |
| `geo_city` | TEXT | 可空 | 来源城市，仅站长后台可见 |
| `sent_day` | TEXT | NOT NULL | 上海日期 `YYYY-MM-DD`，每日一条的判定日（定版第 1 点） |
| `created_at` | TEXT | NOT NULL DEFAULT (datetime('now')) | 提交时刻文本，与现有 `guestbook` 表同口径 |

完整可执行 SQL 见第 5 节（与落码时代码内建表语句逐字一致，只增新表）。

- **唯一约束 `UNIQUE(ip_hash, sent_day)`**：在数据库层强制「同一 IP 同一上海自然日最多一条」。即使同一访客在同一秒并发提交多次、或应用层先查后写的检查被绕过，数据库也只允许成一条，后续插入直接被唯一约束拒绝——限额不依赖应用层记得检查，不会因并发重复写入。超限被拒绝时返回的提示文案定版为「今日已发送，明日再试」。
- **索引**：`created_at` 倒序索引一条，供后台按最新在前列出站内留言。
- **与现有表关系**：无外键、完全独立，不引用 `guestbook` 表任何列；公开列表、公开提交、TiDB 导出三条既有路径的结构上读不到本表（新表不进任何现有查询）。

### 两个既有口径的复用（不另立新口径）

- **`ip_hash` 派生口径与现有完全一致**：即 `functions/api/guestbook.js` 中 `ipHash()` 的写法——取客户端 IP（优先 `cf-connecting-ip`，其次 `x-forwarded-for` 首段，取不到用固定串 `unknown-ip`），做 SHA-256，取十六进制前 32 位。新表存的 `ip_hash` 与现有公开留言表同法派生，保证同一访客在两表中的哈希可对上、限额判定一致；本报告不另立新派生方法。
- **`sent_day` 复用访客统计的上海日期口径**：即 `functions/api/visit.js` 中 `shanghaiDay()` 的写法（UTC+8 换算、不依赖运行环境时区），结果为 `YYYY-MM-DD`。
- **两个时间字段并存、各管一件事**（避免混淆）：`sent_day` 是上海日期，只用于「每天一条」的判定，午夜（上海时间）翻篇；`created_at` 保持与现有 `guestbook` 表完全相同的口径——UTC 文本 `datetime('now')`，只用于后台排序与展示，不参与每日限额判定。

## 4. 口径定版四点（逐条）

以下四点已由 Cue 定夺，本报告按定版写入，Mousa 确认时请逐条核对：

1. **每日一条按 Asia/Shanghai 自然日**：`sent_day` 存提交时的上海日期（`YYYY-MM-DD`，复用 `shanghaiDay()`）；同一 IP 在同一上海自然日内只能提交一条站内留言，上海午夜后翻篇、次日可再投一条。判定由第 3 节的 `UNIQUE(ip_hash, sent_day)` 在数据库层强制。
2. **存来源 IP 明文与地理，仅站长后台可见**：新表存 `client_ip` 明文与 `geo_country`/`geo_region`/`geo_city`；这四列只允许在站长登录鉴权后的后台读取接口中返回，公开接口永不读取本表、永不返回这些字段。与现有公开留言「后台可见详细地理、公开只给城市级」的既有规范同源，但站内留言因整表不公开，后台可见范围即全部。
3. **无状态列，处理完删除，暂不设自动过期**：新表不设 `status` 列、没有已读/已处理标记；站长看完处理后直接删除该行（真删，不是软删）。本轮不设任何自动过期/定期清理，留存多久由站长手动管理。
4. **不进 TiDB/Neon、不进任何备份**：站内留言只存 Turso 主库这一张新表；不写入 TiDB 的 `guestbook_archive`、不写入 Neon、不进任何备份流程。导出接口一行不改（见第 7 节预告）。

## 5. 建表方式

与访客统计表同一既有规范：**首次站内提交时由代码触发幂等建表**（`CREATE TABLE IF NOT EXISTS` / `CREATE INDEX IF NOT EXISTS`），表已存在时重复执行无任何效果，不改已有行。本报告**不是**要 Mousa 手工执行 SQL，而是请其确认新表口径；若她习惯先行建表，下附完整可执行 SQL 一份，与落码时代码内的建表语句逐字一致，只增新表、不动任何现有表：

```sql
CREATE TABLE IF NOT EXISTS guestbook_internal (
  id          INTEGER PRIMARY KEY AUTOINCREMENT,
  nickname    TEXT NOT NULL DEFAULT '匿名访客',
  content     TEXT NOT NULL,
  ip_hash     TEXT NOT NULL,
  client_ip   TEXT,
  geo_country TEXT,
  geo_region  TEXT,
  geo_city    TEXT,
  sent_day    TEXT NOT NULL,
  created_at  TEXT NOT NULL DEFAULT (datetime('now')),
  UNIQUE (ip_hash, sent_day)
);
CREATE INDEX IF NOT EXISTS idx_gb_internal_created ON guestbook_internal(created_at DESC);
```

## 6. 回滚

如需撤销本功能，执行 `DROP TABLE guestbook_internal;` 即可整表删除（索引随表一并删除，无需单独处理）。**该操作须站主确认后才执行，本轮不执行。** 现有 `guestbook` 表与全部公开留言数据零影响：新表与现有表无外键、无触发器、无共享序列，删新表不触碰任何现有行、现有列与现有索引。

## 7. 后续落码范围预告（只列不做，本报告确认后另行派工）

- **提交入口分支判断**：公开提交接口解析请求时，仅当字段严格等于 `internal === true` 才算站内留言、走新表；字段缺省或为非法值一律按公开留言走现有 `guestbook` 流程。站内分支落 `guestbook_internal`（含 `ip_hash` 派生、上海 `sent_day`、来源 IP 与地理四列），每日一条由唯一约束兜底，站内分支超限时返回的提示文案同口径为「今日已发送，明日再试」。
- **后台只读口与删除**：控制台新增站内留言读取口（站长登录鉴权后才可读，返回含来源 IP 与地理列）与删除口（按 `id` 真删一行）；未登录一律拒绝。
- **前端勾选行**：留言框新增一行勾选「仅站长可见，不公开」，勾选后提交时带 `internal: true`（002 做，不在本单范围）。
- **结构保证（公开路径一行不改）**：公开列表读取、公开提交、TiDB 导出三个既有接口的查询与代码一行不改；公开列表永远只读 `guestbook` 表已通过行，结构上读不到 `guestbook_internal`。

## 8. 本单边界

本单只写本报告并入仓交 Mousa 确认口径：不写业务代码、不建表、不写任何数据库、不合 `main`。报告经 Cue 确认后，落码另行派工。
