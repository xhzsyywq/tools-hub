// Only mirror successful primary uploads. Never delete backup records here.
// 同步失败留痕（Mousa 已批准 DDL，幂等建表随首次触发）：backup_sync_failures 只存 Turso，
// 不同步 Neon/TiDB、不进一致性比对（consistency.js 仅读计数做摘要提示）；状态表写入失败只记脱敏日志，
// 不影响主上传。Mousa 若已在控制台手工建表，代码内 CREATE TABLE IF NOT EXISTS 即空操作。
import { turso } from './_auth.js';

const TIMEOUT_MS = 5000;
const RETRY_DELAY_MS = 300;
const COLUMNS = ['id', 'title', 'category', 'type', 'file_url', 'tags', 'size_kb', 'created_at'];
const FAILURES_DDL =
  "CREATE TABLE IF NOT EXISTS backup_sync_failures (" +
  "material_id INTEGER NOT NULL, source TEXT NOT NULL, " +
  "failed_at TEXT NOT NULL DEFAULT (datetime('now')), PRIMARY KEY (material_id, source))";

function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

// 幂等确保失败状态表存在；每次留痕/清行前调用，表已存在时为空操作。
async function ensureFailuresTable(env) {
  await turso(env, FAILURES_DDL, []);
}

async function recordFailure(env, materialId, source) {
  try {
    await ensureFailuresTable(env);
    await turso(
      env,
      'INSERT INTO backup_sync_failures (material_id, source, failed_at) VALUES (?, ?, datetime(\'now\')) ' +
        'ON CONFLICT(material_id, source) DO UPDATE SET failed_at = excluded.failed_at',
      [materialId, source]
    );
  } catch (_) {
    // Never log request errors: they may contain connection strings or credentials.
    console.error(`materials backup failure record failed source=${source} id=${materialId}`);
  }
}

async function clearFailure(env, materialId, source) {
  try {
    await ensureFailuresTable(env);
    await turso(env, 'DELETE FROM backup_sync_failures WHERE material_id = ? AND source = ?', [materialId, source]);
  } catch (_) {
    console.error(`materials backup failure clear failed source=${source} id=${materialId}`);
  }
}

function normalize(row) {
  const id = String(row?.id ?? '');
  if (!/^[1-9][0-9]*$/.test(id)) throw new Error('invalid id');
  const size = Number(row.size_kb);
  if (!Number.isSafeInteger(size) || size < 0) throw new Error('invalid size');
  if (!row.created_at) throw new Error('missing created_at');
  return [id, row.title, row.category, row.type, row.file_url, row.tags ?? '', size, row.created_at];
}

// Encode text as UTF-8 hex rather than SQL string literals, which also works
// when the MySQL session has NO_BACKSLASH_ESCAPES enabled.
function mysqlText(value) {
  if (value === null || value === undefined) return 'NULL';
  const bytes = new TextEncoder().encode(String(value));
  const hex = Array.from(bytes, b => b.toString(16).padStart(2, '0')).join('');
  return `CONVERT(X'${hex}' USING utf8mb4)`;
}

async function neonUpsert(env, values, signal) {
  if (!env.NEON_DATABASE_URL) throw new Error('unconfigured');
  const conn = env.NEON_DATABASE_URL;
  const host = new URL(conn).hostname.replace('-pooler', '');
  const placeholders = COLUMNS.map((_, i) => `$${i + 1}`).join(',');
  const updates = COLUMNS.slice(1).map(c => `${c}=EXCLUDED.${c}`).join(',');
  const query = `INSERT INTO materials_backup(${COLUMNS.join(',')}) VALUES(${placeholders}) ` +
    `ON CONFLICT (id) DO UPDATE SET ${updates} RETURNING id`;
  const response = await fetch(`https://${host}/sql`, {
    method: 'POST', signal,
    headers: { 'Neon-Connection-String': conn, 'content-type': 'application/json' },
    body: JSON.stringify({ query, params: values }),
  });
  if (!response.ok) throw new Error('request failed');
  const data = await response.json();
  if (!Array.isArray(data.rows) || data.rows.length !== 1) throw new Error('unexpected response');
}

async function tidbUpsert(env, values, signal) {
  if (!env.TIDB_DATABASE_URL) throw new Error('unconfigured');
  const u = new URL(env.TIDB_DATABASE_URL);
  const db = decodeURIComponent(u.pathname.slice(1) || 'test');
  const auth = btoa(decodeURIComponent(u.username) + ':' + decodeURIComponent(u.password));
  // id is validated decimal digits, size is a safe integer; all text is UTF-8 hex.
  const literals = values.map((v, i) => i === 0 || i === 6 ? String(v) : mysqlText(v));
  const updates = COLUMNS.slice(1).map(c => `${c}=VALUES(${c})`).join(',');
  const query = `INSERT INTO materials_backup(${COLUMNS.join(',')}) VALUES(${literals.join(',')}) ` +
    `ON DUPLICATE KEY UPDATE ${updates}`;
  const response = await fetch(`https://http-${u.hostname}/v1beta/sql`, {
    method: 'POST', signal,
    headers: { authorization: 'Basic ' + auth, 'content-type': 'application/json', 'TiDB-Database': db },
    body: JSON.stringify({ database: db, query }),
  });
  if (!response.ok) throw new Error('request failed');
  const data = await response.json();
  if (!data || typeof data !== 'object' || !('rowsAffected' in data)) throw new Error('unexpected response');
}

async function attempt(source, fn, env, values) {
  const materialId = Number(values[0]);
  // 同次请求内每源最多重试 1 次（短退避）；两次都失败才留痕，首次失败不留痕。
  for (let tries = 0; tries < 2; tries += 1) {
    const controller = new AbortController();
    let timer;
    try {
      // Race as well as abort: an uncooperative network operation must not delay upload.
      await Promise.race([
        fn(env, values, controller.signal),
        new Promise((_, reject) => { timer = setTimeout(() => { controller.abort(); reject(new Error('timeout')); }, TIMEOUT_MS); }),
      ]);
      return true;
    } catch (_) {
      if (tries === 0) await sleep(RETRY_DELAY_MS);
    } finally {
      clearTimeout(timer);
    }
  }
  // Never log request errors: they may contain connection strings or credentials.
  console.error(`materials backup sync failed source=${source} id=${values[0]}`);
  await recordFailure(env, materialId, source);
  return false;
}

export async function syncMaterialBackup(env, row) {
  try {
    const values = normalize(row);
    const [neonOk, tidbOk] = await Promise.all([
      attempt('neon', neonUpsert, env, values),
      attempt('tidb', tidbUpsert, env, values),
    ]);
    // 同步成功清行：此前失败已留痕的同源同资料在本次成功后删除失败记录。
    const materialId = Number(values[0]);
    if (neonOk) await clearFailure(env, materialId, 'neon');
    if (tidbOk) await clearFailure(env, materialId, 'tidb');
  } catch (_) {
    console.error('materials backup sync failed: invalid primary row');
  }
}
