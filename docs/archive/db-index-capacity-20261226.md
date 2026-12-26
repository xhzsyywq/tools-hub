# sleepywhale 三库索引清单 + 补索引 SQL + 容量预警复查（2026-12-26）

> 用途：站主可直接复制本文件里的 SQL 到对应控制台执行；补索引全部为幂等 DDL。
> 说明：本机没有 Turso / Neon / TiDB 连接串（按约束不索取、不落盘），所以「索引清单前后对比」和「库容量数值」需要在控制台或带 Pages 环境密钥的端执行；本文件给出检查 SQL、可直接执行的补索引 SQL、以及当前能从公开接口复核到的容量状态。

## 一、三库索引检查 SQL（执行前先跑，贴结果即可）

### 1. Turso（Tokyo 主库，SQLite 方言）

```sql
SELECT name, sql FROM sqlite_master
WHERE type IN ('table','index') AND tbl_name = 'materials';

SELECT name, sql FROM sqlite_master
WHERE type IN ('table','index') AND tbl_name = 'guestbook';
```

### 2. Neon（Singapore，Postgres）

```sql
SELECT indexname, indexdef FROM pg_indexes
WHERE tablename = 'materials_backup';
```

### 3. TiDB Cloud Starter（Tokyo，MySQL 方言，库名 test）

```sql
SHOW INDEX FROM materials_backup;
```

## 二、补索引 DDL（可直接复制执行，全部幂等）

> 建议先在上一节确认「没有同义索引」再执行；`CREATE INDEX IF NOT EXISTS` 重复执行不会报错。
> `guestbook` 已有 `idx_gb_status_created(status, created_at DESC)` 与 `idx_gb_ip_created(ip_hash, created_at DESC)`，**不要重复建同义索引**。

### 1. Turso（在 Turso 控制台 SQL 或带凭据端执行）

```sql
CREATE INDEX IF NOT EXISTS idx_materials_created ON materials(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_materials_category ON materials(category);
```

### 2. Neon（在 Neon SQL Editor 或带凭据端执行）

```sql
CREATE INDEX IF NOT EXISTS idx_mb_created ON materials_backup(created_at DESC);
```

### 3. TiDB（在 TiDB Cloud SQL Editor 或带凭据端执行）

```sql
CREATE INDEX IF NOT EXISTS idx_mb_created ON materials_backup(created_at);
```

### 4. 执行后验收

```sql
-- Turso：应能看到 idx_materials_created / idx_materials_category（若执行了）
SELECT name, sql FROM sqlite_master WHERE type = 'index' AND tbl_name = 'materials';

-- Neon：应能看到 idx_mb_created
SELECT indexname, indexdef FROM pg_indexes WHERE tablename = 'materials_backup';

-- TiDB：应能看到 idx_mb_created
SHOW INDEX FROM materials_backup;
```

接口回归（无需登录）：

```bash
curl -sS -o /dev/null -w "default %{http_code}\n" https://tools.sleepywhale.loc.cc/api/materials
curl -sS -o /dev/null -w "neon    %{http_code}\n" "https://tools.sleepywhale.loc.cc/api/materials?source=neon"
curl -sS -o /dev/null -w "tidb    %{http_code}\n" "https://tools.sleepywhale.loc.cc/api/materials?source=tidb"
```

### 5. 回滚（逐个执行，需报告）

```sql
-- Turso
DROP INDEX IF EXISTS idx_materials_created;
DROP INDEX IF EXISTS idx_materials_category;
-- Neon / TiDB
DROP INDEX idx_mb_created;
```

## 三、当前索引清单状态

| 库 | 表 | 已有索引（已知/待查） | 需要补 | 状态 |
|---|---|---|---|---|
| Turso | materials | 主键 + 待查（本机无法直连） | 视查得结果补 `idx_materials_created`、`idx_materials_category` | 待站主执行检查 SQL |
| Turso | guestbook | `docs/guestbook-schema.sql` 已定义 `idx_gb_status_created`、`idx_gb_ip_created` | 不重复建同义索引 | 待确认线上存在 |
| Neon | materials_backup | 主键 + 待查 | 视查得结果补 `idx_mb_created` | 待站主执行检查 SQL |
| TiDB | materials_backup | 主键 + 待查 | 视查得结果补 `idx_mb_created` | 待站主执行检查 SQL |

## 四、容量预警复查（2026-12-26 23:57 复核）

### 1. 是否能确认「没触发」

| 预警项 | 黄线 / 红线 | 当前实测 / 复核结果 | 是否触发 |
|---|---|---|---|
| 站点 `public/` 体积 | 35MB / 45MB | 约 9.60 MB（10,065,411 字节；首页 HTML 33,344 字节） | **未触发** |
| `materials` 行数（三分页阈值） | 1000 行改服务端分页 | Turso 1 条 / Neon 4 条 / TiDB 4 条（公开接口实测 HTTP 200） | **未触发** |
| `visit_counter` | 按日聚合，不设行数清理线 | 1 行（`2026-12-26 / / / hits=2`） | **未触发** |
| `guestbook` 行数 | 1 万行开始归档 | 公开接口 `approved` 0 条；pending 数需后台/数据库查询 | 已通过项未触发；pending 数未核实 |
| Turso 账号总存储（3GB 黄 / 4.5GB 红）与月行读（3 亿黄 / 4.5 亿红） | — | 需站主登录 Turso 面板查看（账号级共享，含酒馆库、记忆备份库） | **无法确认，需面板复核** |
| Neon 存储（700MB 黄 / 900MB 红） | — | 需在 Neon 控制台或带 Pages 环境密钥端执行 `pg_database_size` | **无法确认，需控制台复核** |
| TiDB 行存（3.5GiB 黄 / 4.5GiB 红） | — | 需在 TiDB 控制台或带 Pages 环境密钥端执行 information_schema 查询 | **无法确认，需控制台复核** |
| TiDB 90 天无活跃删号（提醒 2027-02-24） | — | 近期 `/api/materials?source=tidb` 仍返回 200，说明库与连接正常；保活提醒在 Mousa 侧设置，本机无法核验 | 未发现异常；提醒状态需 Mousa/站主确认 |

### 2. 是否存在「容量预警」机制在跑

- 仓库内搜索 `预警` / `容量` / `capacity`：**只有本文件与 `docs/db-capacity.md` 文档，没有任何定时脚本或告警接口**。
- WorkBuddy 自动化列表查询：**0 条自动化**，没有被挂起的「容量预警」定时任务。
- 结论：**目前不存在会自动触发的容量告警**；「是否真没触发」的准确回答是：
  - 能从公开侧算出来的 4 项（站点体积、materials 行数、visit_counter、guestbook approved）**确实都没触发预警线**；
  - 依赖面板/凭据的容量项（Turso 总存储与月行读、Neon 库大小、TiDB 行存）**本机无法核实是否触发**，需要站主面板确认；
  - 没有任何自动化在监控这些阈值，所以不是「触发了但没通知」，而是**本来就没有自动告警，只有每 35 天人工复查文档（下次 2027-01-27）**。

### 3. 面板/凭据侧复核用 SQL

```sql
-- Neon 库大小与表大小
SELECT pg_size_pretty(pg_database_size(current_database()));
SELECT relname, pg_size_pretty(pg_total_relation_size(relid)) AS total
FROM pg_catalog.pg_statio_user_tables ORDER BY pg_total_relation_size(relid) DESC;

-- TiDB 表大小
SELECT table_name, ROUND((data_length + index_length) / 1024 / 1024, 2) AS mb
FROM information_schema.tables WHERE table_schema = 'test';

-- Turso 行数（数量级参考）
SELECT COUNT(*) FROM materials;
SELECT COUNT(*) FROM guestbook;
SELECT COUNT(*) FROM visit_counter;
-- Turso 账号总存储 / 月行读：Turso 面板 → 数据库用量（需站主登录）
```
