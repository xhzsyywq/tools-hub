// POST /api/admin/delete {ids:[2,3,4]} — 站主 Google 登录
import { requireOwner, deny, jsonResponse, turso } from './_auth.js';

async function neonDelete(env, ids) {
  const conn = env.NEON_DATABASE_URL;
  const host = new URL(conn).hostname.replace('-pooler', '');
  const r = await fetch(`https://${host}/sql`, { method: 'POST',
    headers: { 'Neon-Connection-String': conn, 'content-type': 'application/json' },
    body: JSON.stringify({ query: `DELETE FROM materials_backup WHERE id IN (${ids.join(',')}) RETURNING id`, params: [] }) });
  if (!r.ok) throw new Error('neon ' + r.status);
  const d = await r.json();
  return Array.isArray(d.rows) ? d.rows.length : -1;
}
async function tidbDelete(env, ids) {
  const u = new URL(env.TIDB_DATABASE_URL);
  const db = decodeURIComponent(u.pathname.slice(1) || 'test');
  const auth = btoa(decodeURIComponent(u.username) + ':' + decodeURIComponent(u.password));
  const r = await fetch(`https://http-${u.hostname}/v1beta/sql`, { method: 'POST',
    headers: { authorization: 'Basic ' + auth, 'content-type': 'application/json', 'TiDB-Database': db },
    body: JSON.stringify({ database: db, query: `DELETE FROM materials_backup WHERE id IN (${ids.join(',')})` }) });
  if (!r.ok) throw new Error('tidb ' + r.status);
  const d = await r.json();
  return d.rowsAffected ?? -1;
}
export async function onRequestPost({ env, request }) {
  try {
    if (!(await requireOwner(request, env))) return deny();
    let ids;
    try { ids = (await request.json()).ids; } catch { return jsonResponse({ error: 'bad json' }, 400); }
    if (!Array.isArray(ids) || !ids.length || ids.length > 50 || !ids.every(i => Number.isSafeInteger(i) && i > 0))
      return jsonResponse({ error: 'bad ids' }, 400);
    const out = {};
    // 错误信息统一脱敏：只返回固定字面量，不向客户端透传内部异常 message/堆栈/连接信息。
    try { await turso(env, `DELETE FROM materials WHERE id IN (${ids.join(',')})`); out.turso = 'ok'; }
    catch (e) { out.turso = 'error'; }
    try { out.neon_deleted = await neonDelete(env, ids); } catch (e) { out.neon = 'error'; }
    try { out.tidb_deleted = await tidbDelete(env, ids); } catch (e) { out.tidb = 'error'; }
    return jsonResponse(out);
  } catch (e) {
    return jsonResponse({ error: 'Internal server error' }, 500);
  }
}

