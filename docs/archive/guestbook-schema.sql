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
