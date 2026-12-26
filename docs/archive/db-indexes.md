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
