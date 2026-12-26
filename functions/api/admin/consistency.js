// GET /api/admin/consistency — 只读校验三库 materials/materials_backup 的 count、id 集合与标题。
// 只报告差异，不自动删改任何数据。未登录（且无维护令牌）403。
import { requireOwner, deny, turso, jsonResponse } from './_auth.js';

function parseId(row) {
  const raw = row && (row.id ?? row.ID ?? row.Id);
  return raw === null || raw === undefined ? '' : String(raw).trim();
}

function parseTitle(row) {
  const raw = row && (row.title ?? row.TITLE ?? row.Title);
  return raw === null || raw === undefined ? '' : String(raw);
}

async function fetchTurso(env) {
  const rows = await turso(env, 'SELECT id, title FROM materials ORDER BY id', []);
  return rows.map((r) => ({ id: parseId(r), title: parseTitle(r) }));
}

async function fetchNeon(env) {
  const conn = env.NEON_DATABASE_URL;
  if (!conn) throw new Error('unconfigured');
  const host = new URL(conn).hostname.replace('-pooler', '');
  const res = await fetch(`https://${host}/sql`, {
    method: 'POST',
    headers: { 'Neon-Connection-String': conn, 'content-type': 'application/json' },
    body: JSON.stringify({ query: 'SELECT id, title FROM materials_backup ORDER BY id', params: [] }),
  });
  if (!res.ok) throw new Error('neon ' + res.status);
  const data = await res.json();
  if (!Array.isArray(data.rows)) throw new Error('neon shape');
  return data.rows.map((r) => ({ id: parseId(r), title: parseTitle(r) }));
}

async function fetchTiDB(env) {
  const conn = env.TIDB_DATABASE_URL;
  if (!conn) throw new Error('unconfigured');
  const u = new URL(conn);
  const db = decodeURIComponent(u.pathname.slice(1) || 'test');
  const auth = btoa(decodeURIComponent(u.username) + ':' + decodeURIComponent(u.password));
  const res = await fetch(`https://http-${u.hostname}/v1beta/sql`, {
    method: 'POST',
    headers: { authorization: 'Basic ' + auth, 'content-type': 'application/json', 'TiDB-Database': db },
    body: JSON.stringify({ database: db, query: 'SELECT id, title FROM materials_backup ORDER BY id' }),
  });
  if (!res.ok) throw new Error('tidb ' + res.status);
  const data = await res.json();
  if (!Array.isArray(data.rows)) throw new Error('tidb shape');
  if (data.rows.length && !Array.isArray(data.rows[0])) {
    return data.rows.map((r) => ({ id: parseId(r), title: parseTitle(r) }));
  }
  const cols = (data.types || []).map((t) => String(t.name || '').toLowerCase());
  const idIdx = cols.indexOf('id');
  const titleIdx = cols.indexOf('title');
  if (idIdx < 0 || titleIdx < 0) throw new Error('tidb shape');
  return data.rows.map((r) => ({ id: String(r[idIdx] ?? '').trim(), title: String(r[titleIdx] ?? '') }));
}

function byId(rows) {
  const m = new Map();
  for (const r of rows) if (r.id) m.set(r.id, r.title);
  return m;
}

function compare(mainRows, backupRows) {
  const main = byId(mainRows);
  const backup = byId(backupRows);
  const onlyInMain = [];
  const onlyInBackup = [];
  const titleMismatch = [];
  for (const [id, title] of main) {
    if (!backup.has(id)) onlyInMain.push({ id, title });
    else if (backup.get(id) !== title) titleMismatch.push({ id, turso: title, backup: backup.get(id) });
  }
  for (const [id, title] of backup) {
    if (!main.has(id)) onlyInBackup.push({ id, title });
  }
  return { only_in_main: onlyInMain, only_in_backup: onlyInBackup, title_mismatch: titleMismatch };
}

export async function onRequestGet({ request, env }) {
  try {
    const maint = env.MAINT_TOKEN && request.headers.get('X-Maint-Token') === env.MAINT_TOKEN;
    if (!maint && !(await requireOwner(request, env))) return deny();

    const out = {
      generated_at: new Date().toISOString(),
      counts: {},
      sources: {},
      differences: {},
      note: '只读对比，不自动删改；备份里仅存在而主库没有的记录可能是已删未同步（预期差异，需人工确认）。',
    };

    const results = await Promise.allSettled([
      fetchTurso(env),
      fetchNeon(env),
      fetchTiDB(env),
    ]);
    const names = ['turso', 'neon', 'tidb'];
    const rows = {};
    results.forEach((r, i) => {
      const name = names[i];
      if (r.status === 'fulfilled') {
        rows[name] = r.value;
        out.sources[name] = { ok: true, count: r.value.length };
        out.counts[name] = r.value.length;
      } else {
        rows[name] = null;
        out.sources[name] = { ok: false, error: 'query failed' };
        out.counts[name] = null;
      }
    });

    if (rows.turso) {
      if (rows.neon) out.differences.neon = compare(rows.turso, rows.neon);
      if (rows.tidb) out.differences.tidb = compare(rows.turso, rows.tidb);
    }
    if (rows.neon && rows.tidb) out.differences.neon_vs_tidb = compare(rows.neon, rows.tidb);

    return jsonResponse(out);
  } catch (e) {
    return jsonResponse({ error: 'Internal server error' }, 500);
  }
}
