import { requireOwner, deny, turso, jsonResponse } from './_auth.js';

// 存储用量（只展示 Turso+TiDB；Neon 为重要备份，不查询不展示）：used_mb 为 materials 文件大小合计（size_kb 求和）的估算，
// 不是数据库物理占用；limit_mb 为各免费档容量上限。
async function tidbUsage(env) {
  const conn = env.TIDB_DATABASE_URL;
  if (!conn) return { status: 'unconfigured' };
  const u = new URL(conn);
  const db = decodeURIComponent(u.pathname.slice(1) || 'test');
  const auth = btoa(decodeURIComponent(u.username) + ':' + decodeURIComponent(u.password));
  const r = await fetch(`https://http-${u.hostname}/v1beta/sql`, {
    method: 'POST',
    headers: { authorization: 'Basic ' + auth, 'content-type': 'application/json', 'TiDB-Database': db },
    body: JSON.stringify({ database: db, query: 'SELECT COUNT(*) AS c, COALESCE(SUM(size_kb),0) AS kb FROM materials_backup' }),
  });
  if (!r.ok) throw new Error('tidb query failed');
  const d = await r.json();
  let c, kb;
  if (Array.isArray(d.rows) && d.rows.length && !Array.isArray(d.rows[0])) { c = d.rows[0].c; kb = d.rows[0].kb; }
  else if (Array.isArray(d.rows) && d.rows.length) { c = d.rows[0][0]; kb = d.rows[0][1]; }
  else throw new Error('tidb shape');
  return { status: 'ok', count: Number(c), used_mb: Math.round((Number(kb) / 1024) * 100) / 100, limit_mb: 5120 };
}

export async function onRequestGet({ request, env }) {
  try {
    if (!(await requireOwner(request, env))) return deny();
    const rows = await turso(env, 'SELECT COUNT(*) c, COALESCE(SUM(size_kb),0) kb FROM materials');
    const tursoUsed = Math.round((rows[0].kb / 1024) * 100) / 100;
    const tidb = await tidbUsage(env).catch(() => ({ status: 'error' }));
    return jsonResponse({
      count: Number(rows[0].c), used_mb: tursoUsed, limit_mb: 5120,
      databases: [
        { name: 'Turso 主库（东京）', status: 'ok', count: Number(rows[0].c), used_mb: tursoUsed, limit_mb: 5120 },
        { name: 'TiDB 备份（东京）', ...tidb },
      ],
      note: '已用为资料文件大小合计估算，非数据库物理占用',
    });
  } catch (e) {
    return jsonResponse({ error: 'Internal server error' }, 500);
  }
}
