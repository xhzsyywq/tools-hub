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
