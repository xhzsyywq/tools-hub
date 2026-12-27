// GET /api/admin/consistency — 只读校验三库 materials/materials_backup 的 count、id 集合、标题与标签（tags）。
// 只报告差异，不自动删改任何数据。未登录（且无维护令牌）403。
// backup_sync_failures 只存 Turso、不同步 Neon/TiDB、不进一致性比对：本接口仅读其计数（backup_failures）做摘要提示，
// 不把该表纳入三库 compare。
import { requireOwner, deny, turso, jsonResponse } from './_auth.js';

function parseId(row) {
  const raw = row && (row.id ?? row.ID ?? row.Id);
  return raw === null || raw === undefined ? '' : String(raw).trim();
}

function parseTitle(row) {
  const raw = row && (row.title ?? row.TITLE ?? row.Title);
  return raw === null || raw === undefined ? '' : String(raw);
}

function parseTags(row) {
  const raw = row && (row.tags ?? row.TAGS ?? row.Tags);
  return raw === null || raw === undefined ? '' : String(raw);
}

async function fetchTurso(env) {
  const rows = await turso(env, 'SELECT id, title, tags FROM materials ORDER BY id', []);
  return rows.map((r) => ({ id: parseId(r), title: parseTitle(r), tags: parseTags(r) }));
}

async function fetchNeon(env) {
  const conn = env.NEON_DATABASE_URL;
  if (!conn) throw new Error('unconfigured');
  const host = new URL(conn).hostname.replace('-pooler', '');
  const res = await fetch(`https://${host}/sql`, {
    method: 'POST',
    headers: { 'Neon-Connection-String': conn, 'content-type': 'application/json' },
    body: JSON.stringify({ query: 'SELECT id, title, tags FROM materials_backup ORDER BY id', params: [] }),
  });
  if (!res.ok) throw new Error('neon ' + res.status);
  const data = await res.json();
  if (!Array.isArray(data.rows)) throw new Error('neon shape');
  return data.rows.map((r) => ({ id: parseId(r), title: parseTitle(r), tags: parseTags(r) }));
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
    body: JSON.stringify({ database: db, query: 'SELECT id, title, tags FROM materials_backup ORDER BY id' }),
  });
  if (!res.ok) throw new Error('tidb ' + res.status);
  const data = await res.json();
  if (!Array.isArray(data.rows)) throw new Error('tidb shape');
  if (data.rows.length && !Array.isArray(data.rows[0])) {
    return data.rows.map((r) => ({ id: parseId(r), title: parseTitle(r), tags: parseTags(r) }));
  }
  const cols = (data.types || []).map((t) => String(t.name || '').toLowerCase());
  const idIdx = cols.indexOf('id');
  const titleIdx = cols.indexOf('title');
  const tagsIdx = cols.indexOf('tags');
  if (idIdx < 0 || titleIdx < 0 || tagsIdx < 0) throw new Error('tidb shape');
  return data.rows.map((r) => ({ id: String(r[idIdx] ?? '').trim(), title: String(r[titleIdx] ?? ''), tags: String(r[tagsIdx] ?? '') }));
}

function byId(rows) {
  const m = new Map();
  for (const r of rows) if (r.id) m.set(r.id, { title: r.title, tags: r.tags ?? '' });
  return m;
}

function compare(mainRows, backupRows) {
  const main = byId(mainRows);
  const backup = byId(backupRows);
  const onlyInMain = [];
  const onlyInBackup = [];
  const titleMismatch = [];
  const tagsMismatch = [];
  for (const [id, mainRow] of main) {
    if (!backup.has(id)) onlyInMain.push({ id, title: mainRow.title });
    else if (backup.get(id).title !== mainRow.title) titleMismatch.push({ id, turso: mainRow.title, backup: backup.get(id).title });
    if (backup.has(id) && backup.get(id).tags !== mainRow.tags) tagsMismatch.push({ id, main: mainRow.tags, backup: backup.get(id).tags });
  }
  for (const [id, title] of backup) {
    if (!main.has(id)) onlyInBackup.push({ id, title: title.title });
  }
  return { only_in_main: onlyInMain, only_in_backup: onlyInBackup, title_mismatch: titleMismatch, tags_mismatch: tagsMismatch };
}

export async function onRequestGet({ request, env }) {
  try {
    if (!(await requireOwner(request, env))) return deny();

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
        // 错误统一脱敏：只返回固定字面量，不暴露内部异常 message/堆栈/连接信息。
        out.sources[name] = { ok: false, error: 'query failed' };
        out.counts[name] = null;
      }
    });

    if (rows.turso) {
      if (rows.neon) out.differences.neon = compare(rows.turso, rows.neon);
      if (rows.tidb) out.differences.tidb = compare(rows.turso, rows.tidb);
    }
    if (rows.neon && rows.tidb) out.differences.neon_vs_tidb = compare(rows.neon, rows.tidb);

    // 备份失败可见：只读 Turso 状态表计数（幂等建表后查询；表不存在或查询失败时计数为 null，不影响比对结论）。
    try {
      await turso(
        env,
        "CREATE TABLE IF NOT EXISTS backup_sync_failures (" +
          'material_id INTEGER NOT NULL, source TEXT NOT NULL, ' +
          "failed_at TEXT NOT NULL DEFAULT (datetime('now')), PRIMARY KEY (material_id, source))",
        []
      );
      const failureRows = await turso(env, 'SELECT source, COUNT(*) AS c FROM backup_sync_failures GROUP BY source', []);
      const bySource = {};
      let total = 0;
      for (const r of failureRows) {
        const n = Number(r && r.c);
        if (Number.isFinite(n) && n >= 0) {
          bySource[String(r.source || '')] = n;
          total += n;
        }
      }
      out.backup_failures = { total, by_source: bySource };
    } catch (_) {
      out.backup_failures = { total: null, by_source: {} };
    }

    return jsonResponse(out);
  } catch (e) {
    return jsonResponse({ error: 'Internal server error' }, 500);
  }
}
