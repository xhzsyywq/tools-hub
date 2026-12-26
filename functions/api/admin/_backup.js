// Only mirror successful primary uploads. Never delete backup records here.
const TIMEOUT_MS = 5000;
const COLUMNS = ['id', 'title', 'category', 'type', 'file_url', 'tags', 'size_kb', 'created_at'];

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
  const controller = new AbortController();
  let timer;
  try {
    // Race as well as abort: an uncooperative network operation must not delay upload.
    await Promise.race([
      fn(env, values, controller.signal),
      new Promise((_, reject) => { timer = setTimeout(() => { controller.abort(); reject(new Error('timeout')); }, TIMEOUT_MS); }),
    ]);
  } catch (_) {
    // Never log request errors: they may contain connection strings or credentials.
    console.error(`materials backup sync failed source=${source} id=${values[0]}`);
  } finally {
    clearTimeout(timer);
  }
}

export async function syncMaterialBackup(env, row) {
  try {
    const values = normalize(row);
    await Promise.all([
      attempt('neon', neonUpsert, env, values),
      attempt('tidb', tidbUpsert, env, values),
    ]);
  } catch (_) {
    console.error('materials backup sync failed: invalid primary row');
  }
}
