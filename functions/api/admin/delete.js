// POST /api/admin/delete {ids:[2,3,4]} — 站主 Google 登录或一次性维护令牌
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
  const maint = env.MAINT_TOKEN && request.headers.get('X-Maint-Token') === env.MAINT_TOKEN;
  if (!maint && !(await requireOwner(request, env))) return deny();
  let ids;
  try { ids = (await request.json()).ids; } catch { return jsonResponse({ error: 'bad json' }, 400); }
  if (!Array.isArray(ids) || !ids.length || ids.length > 50 || !ids.every(i => Number.isSafeInteger(i) && i > 0))
    return jsonResponse({ error: 'bad ids' }, 400);
  const out = {};
  try { await turso(env, `DELETE FROM materials WHERE id IN (${ids.join(',')})`); out.turso = 'ok'; }
  catch (e) { out.turso = String(e.message || e); }
  try { out.neon_deleted = await neonDelete(env, ids); } catch (e) { out.neon = String(e.message || e); }
  try { out.tidb_deleted = await tidbDelete(env, ids); } catch (e) { out.tidb = String(e.message || e); }
  return jsonResponse(out);
}

// maint v2
export async function onRequestGet({ env }) {
  return jsonResponse({ maint_configured: !!env.MAINT_TOKEN, neon: !!env.NEON_DATABASE_URL, tidb: !!env.TIDB_DATABASE_URL });
}

// maint v3
