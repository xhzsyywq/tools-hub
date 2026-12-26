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
