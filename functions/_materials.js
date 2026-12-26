// Shared read path for /api/materials and /feed.xml.
// Credentials are read only from Cloudflare Pages environment bindings.
const COLS = 'id,title,category,type,file_url,tags,size_kb,created_at';

async function fromTurso(env) {
  const url = env.TURSO_DATABASE_URL;
  const token = env.TURSO_READONLY_TOKEN || env.TURSO_AUTH_TOKEN;
  if (!url || !token) throw new Error('turso unconfigured');
  const base = url.replace(/^libsql:\/\//, 'https://').replace(/\/$/, '');
  const res = await fetch(base + '/v2/pipeline', {
    method: 'POST',
    headers: { authorization: 'Bearer ' + token, 'content-type': 'application/json' },
    body: JSON.stringify({ requests: [
      { type: 'execute', stmt: { sql: `SELECT ${COLS} FROM materials ORDER BY created_at DESC LIMIT 100` } },
      { type: 'close' }
    ] })
  });
  if (!res.ok) throw new Error('turso ' + res.status);
  const data = await res.json();
  const result = data.results?.[0]?.response?.result;
  if (!result) throw new Error('turso shape');
  const cols = result.cols.map(c => c.name);
  return (result.rows || []).map(row => {
    const item = {};
    row.forEach((cell, i) => { item[cols[i]] = cell && cell.type !== 'null' ? cell.value : null; });
    return item;
  });
}

async function fromNeon(env) {
  const conn = env.NEON_DATABASE_URL;
  if (!conn) throw new Error('neon unconfigured');
  const host = new URL(conn).hostname.replace('-pooler', '');
  const res = await fetch(`https://${host}/sql`, {
    method: 'POST',
    headers: { 'Neon-Connection-String': conn, 'content-type': 'application/json' },
    body: JSON.stringify({ query: `SELECT ${COLS} FROM materials_backup ORDER BY created_at DESC LIMIT 100`, params: [] })
  });
  if (!res.ok) throw new Error('neon ' + res.status);
  const data = await res.json();
  if (!Array.isArray(data.rows)) throw new Error('neon shape');
  return data.rows;
}

async function fromTiDB(env) {
  const conn = env.TIDB_DATABASE_URL;
  if (!conn) throw new Error('tidb unconfigured');
  const u = new URL(conn);
  const db = (u.pathname || '/test').slice(1) || 'test';
  const auth = btoa(decodeURIComponent(u.username) + ':' + decodeURIComponent(u.password));
  const res = await fetch(`https://http-${u.hostname}/v1beta/sql`, {
    method: 'POST',
    headers: { authorization: 'Basic ' + auth, 'content-type': 'application/json', 'TiDB-Database': db },
    body: JSON.stringify({ database: db, query: `SELECT ${COLS} FROM materials_backup ORDER BY created_at DESC LIMIT 100` })
  });
  if (!res.ok) throw new Error('tidb ' + res.status);
  const data = await res.json();
  // Serverless driver response: {types:[{name}], rows:[[...]]} or rows as objects.
  if (Array.isArray(data.rows) && data.rows.length && !Array.isArray(data.rows[0])) return data.rows;
  const cols = (data.types || []).map(t => t.name);
  if (!cols.length || !Array.isArray(data.rows)) throw new Error('tidb shape');
  return data.rows.map(row => {
    const item = {};
    row.forEach((value, i) => { item[cols[i]] = value; });
    return item;
  });
}

// Returns the first successful source using the same Turso -> Neon -> TiDB order
// as /api/materials. A requested source preserves the API's diagnostic behavior.
export async function loadMaterials(env, forced = '') {
  const chain = [['turso', fromTurso], ['neon', fromNeon], ['tidb', fromTiDB]].filter(([name]) => !forced || name === forced);
  for (const [source, query] of chain) {
    try {
      return { rows: await query(env), source };
    } catch (_) {
      // Continue to the next configured source, matching the existing endpoint.
    }
  }
  return { error: true, source: forced || 'none' };
}
