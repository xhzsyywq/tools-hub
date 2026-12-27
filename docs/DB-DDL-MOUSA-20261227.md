# 数据库 DDL 交 Mousa 执行表（2026-12-27，待 Mousa 在各库控制台执行）

> 基线：远端 `main` `06ffc608bb3c2a74e01126a3e3aa537e7798d72f`（「Mousa批准数据库四项提案DDL执行」）。定版依据：`docs/DB-PROPOSALS-001-20261227.md`（状态表与索引口径以该文件为准）；批准记录见 `docs/CUE.md`「2026-12-27 08:03 Mousa 批准数据库四项提案 DDL 执行」。
>
> 本文件是给 Mousa 在 Turso / Neon / TiDB 各库控制台逐条粘贴执行的完整 DDL 清单：共 4 条语句，全部幂等（`IF NOT EXISTS`），可重复执行不报错、不重复建。执行前先按各库验收查询确认现状，缺失才执行对应条；已存在的条目跳过即可，重复执行同一条语句也不会报错。
>
> 边界（定版，不得改动）：`backup_sync_failures` 只存 Turso（主库本地留痕），不同步 Neon/TiDB、不进一致性比对；`category` 索引不建（现行无服务端 `WHERE category` 过滤查询，分类仅前端内存过滤）；全部语句幂等。备份失败留痕与重试、归档游标续导、容量黄线展示等业务代码不在本表范围，另行派工落码；本表只交 DDL，不连生产库、不执行任何 DDL/DML。
>
> 执行顺序总览：先 Turso 两条（①状态表 → ②索引），再 Neon 一条（③），最后 TiDB 一条（④）。三库之间无依赖，任一库失败不影响其他库已执行的条目；单库内按编号顺序执行即可。

## ① Turso 状态表：backup_sync_failures（备份同步失败留痕，只存 Turso）

- 对应库：Turso（主库，SQLite 方言）
- 执行顺序：第 1 条（Turso 内第一条）
- 幂等说明：`CREATE TABLE IF NOT EXISTS`，表已存在时直接跳过、不报错、不改已有结构与数据；可重复执行。
- 口径：只存 Turso 不同步 Neon/TiDB、不进一致性比对；主键 `(material_id, source)`，同资料同来源失败只留一行、以最新失败时间更新（应用侧 upsert，本表只定结构）。

```sql
CREATE TABLE IF NOT EXISTS backup_sync_failures (material_id INTEGER NOT NULL, source TEXT NOT NULL, failed_at TEXT NOT NULL DEFAULT (datetime('now')), PRIMARY KEY (material_id, source));
```

## ② Turso 索引：idx_materials_created（公开资料按时间倒序读）

- 对应库：Turso（主库，SQLite 方言）
- 执行顺序：第 2 条（Turso 内第二条，①之后）
- 幂等说明：`CREATE INDEX IF NOT EXISTS`，同名索引已存在时直接跳过、不报错；可重复执行。
- 说明：对应公开资料读 `ORDER BY created_at DESC LIMIT 100`；`category` 索引按定版不建，本条不含。

```sql
CREATE INDEX IF NOT EXISTS idx_materials_created ON materials(created_at DESC);
```

## ③ Neon 索引：idx_mb_created（备份表按时间倒序读）

- 对应库：Neon（PostgreSQL 方言）
- 执行顺序：第 3 条（Turso 两条之后）
- 幂等说明：`CREATE INDEX IF NOT EXISTS`，同名索引已存在时直接跳过、不报错；可重复执行。

```sql
CREATE INDEX IF NOT EXISTS idx_mb_created ON materials_backup(created_at DESC);
```

## ④ TiDB 索引：idx_mb_created（备份表按时间正序读）

- 对应库：TiDB（MySQL 方言）
- 执行顺序：第 4 条（最后一条）
- 幂等说明：TiDB/MySQL 不支持 `CREATE INDEX IF NOT EXISTS`，本条为普通 `CREATE INDEX`——执行前先用下方验收查询确认同名索引不存在，缺失才执行；已存在则跳过本条（重复执行普通 `CREATE INDEX` 会报「索引已存在」错误，属预期提示，不影响其他条）。其余三条均为真正的幂等语句，可无条件重复执行。

```sql
CREATE INDEX idx_mb_created ON materials_backup(created_at(32));
```

## 回滚 SQL（逐条对应，执行前请先确认需要回滚的条目）

回滚与执行顺序相反，建议按 ④ → ③ → ② → ① 逐条执行；每条只删对应对象，不动其他表与数据。TiDB 回滚需带表名 `DROP INDEX ... ON ...`；Turso/Neon 用普通 `DROP INDEX`。回滚语句同样可在控制台逐条执行，执行后用下方验收查询确认对象已消失。

| 条 | 对应库 | 回滚 SQL |
|---|---|---|
| ① 状态表 | Turso | `DROP TABLE IF EXISTS backup_sync_failures;` |
| ② 索引 idx_materials_created | Turso | `DROP INDEX IF EXISTS idx_materials_created;` |
| ③ 索引 idx_mb_created | Neon | `DROP INDEX IF EXISTS idx_mb_created;` |
| ④ 索引 idx_mb_created | TiDB | `DROP INDEX idx_mb_created ON materials_backup;` |

```sql
-- ① Turso 回滚（状态表）
DROP TABLE IF EXISTS backup_sync_failures;
-- ② Turso 回滚（索引）
DROP INDEX IF EXISTS idx_materials_created;
-- ③ Neon 回滚（索引）
DROP INDEX IF EXISTS idx_mb_created;
-- ④ TiDB 回滚（索引，MySQL 方言须带表名）
DROP INDEX idx_mb_created ON materials_backup;
```

注意：④ TiDB 无 `IF EXISTS` 写法，索引不存在时执行回滚会报错，属预期；回滚前先用验收查询确认索引存在再执行。①回滚删表会连带删表内失败留痕行，确认无需保留留痕后再执行。

## 执行后验收查询（在对应库控制台执行，确认对象存在）

执行 DDL 前也可用同一组查询确认现状：查不到对应行即缺失、按上表执行对应条；查得到即已存在、跳过对应条。

### Turso（查状态表与索引，均查 sqlite_master）

```sql
SELECT type, name, tbl_name, sql FROM sqlite_master WHERE name IN ('backup_sync_failures', 'idx_materials_created') ORDER BY type, name;
```

期望结果：2 行——一行 `type='table'`、`name='backup_sync_failures'`，一行 `type='index'`、`name='idx_materials_created'`、`tbl_name='materials'`。另可单独确认状态表结构：

```sql
PRAGMA table_info(backup_sync_failures);
```

期望列：`material_id`（INTEGER）、`source`（TEXT）、`failed_at`（TEXT，默认 `datetime('now')`），主键为前两列。

### Neon（查索引，查 pg_indexes）

```sql
SELECT tablename, indexname, indexdef FROM pg_indexes WHERE tablename = 'materials_backup' AND indexname = 'idx_mb_created';
```

期望结果：1 行，`indexdef` 含 `materials_backup` 与 `created_at DESC`。

### TiDB（查索引，SHOW INDEX）

```sql
SHOW INDEX FROM materials_backup WHERE Key_name = 'idx_mb_created';
```

期望结果：1 行，`Key_name='idx_mb_created'`、`Column_name='created_at'`、`Sub_part=32`（TiDB 本条为正序前缀索引，不带 DESC；`created_at` 为 TEXT，须带 32 前缀长度，核对时确认 `Sub_part` 为 32）。`SHOW INDEX` 无结果即索引缺失、执行第 ④ 条；有结果即已存在、跳过第 ④ 条。

## 执行记录（Mousa 执行后回填）

- 执行人/日期：Mousa 侧 2026-12-27 执行四条：①② Turso 两条此前已执行验证（据 Mousa 派工记录）；③ Neon 于 08:15 +0800 执行、④ TiDB 于 08:19 +0800 执行（临时维护口 + 一次性 token，执行后接口与 secret 均已删除，见 `docs/CUE.md`「数据库四条 DDL 执行完成并验证」节）。
- 验收结果：③ Neon `pg_indexes` 复查得 `idx_mb_created`，`indexdef='CREATE INDEX idx_mb_created ON public.materials_backup USING btree (created_at DESC)'`，行数 2；④ TiDB 原语句无长度报 Error 1170（`created_at` 为 TEXT），改 `created_at(32)` 前缀版执行，`SHOW INDEX` 复查 `Key_name='idx_mb_created'`、`Column_name='created_at'`、`Sub_part=32`、`Non_unique=1`，列最大长度实测 19，行数 2；①② 此前已验证。执行前 Neon/TiDB 均只有主键索引、无同义索引。回归：首页 200，三源 `/api/materials` 均 200 各 2 条。
- 备注：本表 DDL 由 Cue 写入仓库交接；执行由 Mousa 侧临时维护口完成并清理（接口删除 commit `8333fa1`、一次性 secret 已删、线上 POST 404），密钥未进仓。
