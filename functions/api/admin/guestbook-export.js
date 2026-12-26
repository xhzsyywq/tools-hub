// POST /api/admin/guestbook-export — 站主触发：把 Turso guestbook 中已审核通过的留言
// 按 id upsert 到 TiDB 归档表 guestbook_archive。只导出必要字段，IP 哈希不导出；
// pending/rejected 不导出；不改动任何现有数据。表结构见 docs/DEEPSEEK.md 第五部分（归档原文 docs/archive/guestbook-archive-schema.sql）。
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
    const rows = await turso(
      env,
      "SELECT id, nickname, content, status, created_at FROM guestbook WHERE status = 'approved' ORDER BY id LIMIT 500",
      []
    );

    // 幂等建表（首次触发时），归档表没有 ip_hash 列。
    await tidbQuery(env, ARCHIVE_DDL);

    let exported = 0;
    for (const row of rows) {
      const id = Number(row.id);
      if (!Number.isSafeInteger(id) || id <= 0) continue;
      const query =
        'INSERT INTO guestbook_archive (id, nickname, content, status, created_at) VALUES (' +
        `${id}, ${mysqlText(row.nickname)}, ${mysqlText(row.content)}, ${mysqlText('approved')}, ${mysqlDatetime(row.created_at)}) ` +
        'ON DUPLICATE KEY UPDATE nickname=VALUES(nickname), content=VALUES(content), status=VALUES(status), created_at=VALUES(created_at), archived_at=CURRENT_TIMESTAMP';
      await tidbQuery(env, query);
      exported += 1;
    }

    const countData = await tidbQuery(env, 'SELECT COUNT(*) AS c FROM guestbook_archive');
    const archiveCount = Number(firstScalar(countData));
    return jsonResponse({
      ok: true,
      turso_approved: rows.length,
      exported,
      archive_count: Number.isFinite(archiveCount) ? archiveCount : null,
    });
  } catch (e) {
    return jsonResponse({ error: 'Internal server error' }, 500);
  }
}
