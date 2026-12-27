// POST /api/admin/guestbook-export — 站主触发：把 Turso guestbook 中已审核通过的留言
// 按 id upsert 到 TiDB 归档表 guestbook_archive。只导出必要字段，IP 哈希不导出；
// pending/rejected 不导出；不改动任何现有数据。表结构见 docs/DEEPSEEK.md 第五部分（归档原文 docs/archive/guestbook-archive-schema.sql）。
// 续导口径（已批准提案）：按 id 游标分页循环（每批 LIMIT 500，WHERE id > 游标）直至取尽 approved，
// 不再用单次 LIMIT 500 截断；三数一律用无 LIMIT 的 COUNT(*) 真值，不用截断行数充当真值。
// 返回字段双写兼容 002 前端：turso_approved_total（真值）与 turso_approved（同真值，向后兼容）、
// cursor_complete（游标已取尽标志）；归档表是 approved 子集快照，archive_count 可小于真值（历史已删行不在导出范围）。
import { requireOwner, deny, turso, jsonResponse } from './_auth.js';

function mysqlText(value) {
  if (value === null || value === undefined) return 'NULL';
  const bytes = new TextEncoder().encode(String(value));
  const hex = Array.from(bytes, (b) => b.toString(16).padStart(2, '0')).join('');
  return `CONVERT(X'${hex}' USING utf8mb4)`;
}

// Turso 的 created_at 是 UTC 文本（YYYY-MM-DD HH:MM:SS），原样导出不做时区转换。
function mysqlDatetime(value) {
  if (value === null || value === undefined) return 'NULL';
  const s = String(value).trim().replace('T', ' ').slice(0, 19);
  if (!/^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$/.test(s)) return 'NULL';
  return `CAST(CONVERT(X'${Array.from(new TextEncoder().encode(s), (b) => b.toString(16).padStart(2, '0')).join('')} USING utf8mb4) AS DATETIME)`;
}

function tidbConfig(env) {
  if (!env.TIDB_DATABASE_URL) throw new Error('unconfigured');
  const u = new URL(env.TIDB_DATABASE_URL);
  const db = decodeURIComponent(u.pathname.slice(1) || 'test');
  const auth = btoa(decodeURIComponent(u.username) + ':' + decodeURIComponent(u.password));
  return {
    url: `https://http-${u.hostname}/v1beta/sql`,
    db,
    headers: { authorization: 'Basic ' + auth, 'content-type': 'application/json', 'TiDB-Database': db },
  };
}

async function tidbQuery(env, query) {
  const cfg = tidbConfig(env);
  const res = await fetch(cfg.url, {
    method: 'POST',
    headers: cfg.headers,
    body: JSON.stringify({ database: cfg.db, query }),
  });
  if (!res.ok) throw new Error('tidb ' + res.status);
  const data = await res.json();
  if (data && data.error) throw new Error('tidb query failed');
  return data || {};
}

function firstScalar(data) {
  if (!data || !Array.isArray(data.rows) || !data.rows.length) return null;
  const row = data.rows[0];
  if (Array.isArray(row)) return row[0] ?? null;
  if (row && typeof row === 'object') {
    const keys = Object.keys(row);
    return keys.length ? row[keys[0]] : null;
  }
  return null;
}

const ARCHIVE_DDL =
  'CREATE TABLE IF NOT EXISTS guestbook_archive (' +
  'id BIGINT PRIMARY KEY, ' +
  'nickname VARCHAR(64), ' +
  'content TEXT, ' +
  'status VARCHAR(16), ' +
  'created_at DATETIME, ' +
  'archived_at DATETIME DEFAULT CURRENT_TIMESTAMP' +
  ')';

export async function onRequestPost({ request, env }) {
  try {
    if (!(await requireOwner(request, env))) return deny();
    if (!env.TURSO_DATABASE_URL || !env.TURSO_AUTH_TOKEN || !env.TIDB_DATABASE_URL) {
      return jsonResponse({ error: 'Internal server error' }, 500);
    }

    // 只读 Turso：仅 approved，且不查询 ip_hash 列。
    // 幂等建表（首次触发时），归档表没有 ip_hash 列。
    await tidbQuery(env, ARCHIVE_DDL);

    // 主库 approved 真值（无 LIMIT 的 COUNT），续导循环与最终对齐校验共用。
    const trueRows = await turso(
      env,
      "SELECT COUNT(*) AS c FROM guestbook WHERE status = 'approved'",
      []
    );
    const tursoApprovedTrue = Number(trueRows[0] && trueRows[0].c);

    // 按 id 游标分页续导：每批取 id > 游标的最小 500 条，逐条 upsert 后推进游标，直至不足一批（取尽）。
    let cursor = 0;
    let exported = 0;
    let cursorComplete = false;
    for (;;) {
      const rows = await turso(
        env,
        "SELECT id, nickname, content, status, created_at FROM guestbook WHERE status = 'approved' AND id > ? ORDER BY id LIMIT 500",
        [cursor]
      );
      if (!rows.length) { cursorComplete = true; break; }
      for (const row of rows) {
        const id = Number(row.id);
        if (!Number.isSafeInteger(id) || id <= 0) continue;
        const query =
          'INSERT INTO guestbook_archive (id, nickname, content, status, created_at) VALUES (' +
          `${id}, ${mysqlText(row.nickname)}, ${mysqlText(row.content)}, ${mysqlText('approved')}, ${mysqlDatetime(row.created_at)}) ` +
          'ON DUPLICATE KEY UPDATE nickname=VALUES(nickname), content=VALUES(content), status=VALUES(status), created_at=VALUES(created_at), archived_at=CURRENT_TIMESTAMP';
        await tidbQuery(env, query);
        exported += 1;
        if (id > cursor) cursor = id;
      }
      if (rows.length < 500) { cursorComplete = true; break; }
    }

    const countData = await tidbQuery(env, 'SELECT COUNT(*) AS c FROM guestbook_archive');
    const archiveCount = Number(firstScalar(countData));
    const approvedTrue = Number.isFinite(tursoApprovedTrue) ? tursoApprovedTrue : null;
    return jsonResponse({
      ok: true,
      turso_approved: approvedTrue,
      turso_approved_total: approvedTrue,
      exported,
      archive_count: Number.isFinite(archiveCount) ? archiveCount : null,
      cursor_complete: cursorComplete,
    });
  } catch (e) {
    return jsonResponse({ error: 'Internal server error' }, 500);
  }
}
