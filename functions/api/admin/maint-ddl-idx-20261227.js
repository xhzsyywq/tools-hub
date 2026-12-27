// TEMP maintenance endpoint (2026-12-27): create idx_mb_created on Neon/TiDB materials_backup.
// One-time token in Pages env MAINT_DDL_TOKEN_20261227; delete this file + secret after use.
function json(data, status = 200) {
  return new Response(JSON.stringify(data), { status, headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' } });
}
function safeErr(e) {
  return String((e && e.message) || e || 'error').replace(/postgres(ql)?:\/\/\S+/gi, '[redacted]').replace(/mysql:\/\/\S+/gi, '[redacted]').slice(0, 300);
}
async function neon(env, query) {
  const conn = env.NEON_DATABASE_URL;
  if (!conn) throw new Error('neon unconfigured');
  const host = new URL(conn).hostname.replace('-pooler', '');
  const r = await fetch(`https://${host}/sql`, {
    method: 'POST',
    headers: { 'Neon-Connection-String': conn, 'content-type': 'application/json' },
    body: JSON.stringify({ query, params: [] }),
  });
  const d = await r.json().catch(() => null);
  if (!r.ok) throw new Error('neon http ' + r.status + ' ' + safeErr(d && (d.message || d.error)));
  return d;
}
async function tidb(env, query) {
  const conn = env.TIDB_DATABASE_URL;
  if (!conn) throw new Error('tidb unconfigured');
  const u = new URL(conn);
  const db = decodeURIComponent(u.pathname.slice(1) || 'test');
  const auth = btoa(decodeURIComponent(u.username) + ':' + decodeURIComponent(u.password));
  const r = await fetch(`https://http-${u.hostname}/v1beta/sql`, {
    method: 'POST',
    headers: { authorization: 'Basic ' + auth, 'content-type': 'application/json', 'TiDB-Database': db },
    body: JSON.stringify({ database: db, query }),
  });
  const d = await r.json().catch(() => null);
  if (!r.ok) throw new Error('tidb http ' + r.status + ' ' + safeErr(d && (d.message || d.error)));
  return d;
}
function tidbIndexRows(d) {
  const cols = (d.types || []).map((t) => String(t.name || ''));
  const rows = Array.isArray(d.rows) ? d.rows : [];
  return rows.map((r) => {
    if (Array.isArray(r)) return Object.fromEntries(cols.map((c, i) => [c, r[i]]));
    return r;
  });
}
export async function onRequestPost({ env, request }) {
  const expected = env.MAINT_DDL_TOKEN_20261227 || '';
  const given = request.headers.get('x-maint-token') || '';
  if (!expected || given.length !== expected.length || given !== expected) return json({ error: 'forbidden' }, 403);
  const out = {};
  // Neon
  try {
    const before = (await neon(env, "SELECT indexname, indexdef FROM pg_indexes WHERE tablename='materials_backup' ORDER BY indexname")).rows || [];
    out.neon_before = before;
    const hasNamed = before.some((r) => r.indexname === 'idx_mb_created');
    const synonymous = before.filter((r) => r.indexname !== 'idx_mb_created' && /\(\s*created_at\b[^)]*\)\s*$/i.test(String(r.indexdef || '')));
    out.neon_synonymous = synonymous.map((r) => r.indexname);
    if (hasNamed) out.neon_action = 'already_exists';
    else if (synonymous.length) out.neon_action = 'skipped_synonymous_exists';
    else {
      await neon(env, 'CREATE INDEX IF NOT EXISTS idx_mb_created ON materials_backup(created_at DESC)');
      out.neon_action = 'created';
    }
    const after = (await neon(env, "SELECT indexname, indexdef FROM pg_indexes WHERE tablename='materials_backup' ORDER BY indexname")).rows || [];
    out.neon_after = after;
    out.neon_verified = after.some((r) => r.indexname === 'idx_mb_created');
    const cnt = (await neon(env, 'SELECT COUNT(*)::int AS n FROM materials_backup')).rows || [];
    out.neon_count = cnt[0] ? cnt[0].n : null;
  } catch (e) { out.neon_error = safeErr(e); }
  // TiDB
  try {
    const before = tidbIndexRows(await tidb(env, 'SHOW INDEX FROM materials_backup'));
    const slim = (rows) => rows.map((r) => ({ Key_name: r.Key_name ?? r.key_name, Column_name: r.Column_name ?? r.column_name, Seq_in_index: r.Seq_in_index ?? r.seq_in_index, Non_unique: r.Non_unique ?? r.non_unique, Sub_part: r.Sub_part ?? r.sub_part ?? null }));
    out.tidb_before = slim(before);
    const hasNamed = before.some((r) => String(r.Key_name ?? r.key_name) === 'idx_mb_created');
    // synonymous: another index whose only/first column is created_at
    const firstCols = before.filter((r) => Number(r.Seq_in_index ?? r.seq_in_index) === 1 && String(r.Column_name ?? r.column_name) === 'created_at' && String(r.Key_name ?? r.key_name) !== 'idx_mb_created' && String(r.Key_name ?? r.key_name) !== 'PRIMARY');
    out.tidb_synonymous = firstCols.map((r) => String(r.Key_name ?? r.key_name));
    if (hasNamed) out.tidb_action = 'already_exists';
    else if (firstCols.length) out.tidb_action = 'skipped_synonymous_exists';
    else {
      // created_at is TEXT in TiDB (Error 1170 without key length); timestamps are 19 chars,
      // so a 32-char prefix index covers the full value. Record column type/max length as evidence.
      const colRows = tidbIndexRows(await tidb(env, "SHOW COLUMNS FROM materials_backup LIKE 'created_at'"));
      out.tidb_created_at_column = colRows.map((r) => ({ Field: r.Field ?? r.field, Type: r.Type ?? r.type }));
      const lenRows = tidbIndexRows(await tidb(env, 'SELECT MAX(CHAR_LENGTH(created_at)) AS max_len FROM materials_backup'));
      out.tidb_created_at_max_len = lenRows[0] ? (lenRows[0].max_len ?? Object.values(lenRows[0])[0]) : null;
      await tidb(env, 'CREATE INDEX IF NOT EXISTS idx_mb_created ON materials_backup(created_at(32))');
      out.tidb_action = 'created_prefix32';
    }
    const after = tidbIndexRows(await tidb(env, 'SHOW INDEX FROM materials_backup'));
    out.tidb_after = slim(after);
    out.tidb_verified = after.some((r) => String(r.Key_name ?? r.key_name) === 'idx_mb_created' && String(r.Column_name ?? r.column_name) === 'created_at');
    const cntD = await tidb(env, 'SELECT COUNT(*) AS n FROM materials_backup');
    const cntRows = tidbIndexRows(cntD);
    out.tidb_count = cntRows[0] ? (cntRows[0].n ?? Object.values(cntRows[0])[0]) : null;
  } catch (e) { out.tidb_error = safeErr(e); }
  return json(out, (out.neon_error || out.tidb_error) ? 207 : 200);
}
