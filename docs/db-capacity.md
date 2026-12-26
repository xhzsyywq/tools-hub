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
