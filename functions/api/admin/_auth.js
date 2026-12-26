const TOKENINFO_URL = 'https://oauth2.googleapis.com/tokeninfo?id_token=';

const JSON_HEADERS = {
  'Content-Type': 'application/json; charset=utf-8',
  'Cache-Control': 'no-store',
  'X-Content-Type-Options': 'nosniff',
};

export function jsonResponse(data, status = 200) {
  return new Response(JSON.stringify(data), { status, headers: JSON_HEADERS });
}

export async function requireOwner(request, env) {
  try {
    const auth = request.headers.get('Authorization') || '';
    if (!auth.startsWith('Bearer ')) return null;
    const token = auth.slice(7).trim();
    if (!token) return null;

    const r = await fetch(TOKENINFO_URL + encodeURIComponent(token));
    if (!r.ok) return null;
    const info = await r.json();

    if (info.aud !== env.GOOGLE_CLIENT_ID) return null;
    if (!['accounts.google.com', 'https://accounts.google.com'].includes(info.iss)) return null;
    if (String(info.email).toLowerCase() !== String(env.OWNER_EMAIL || '').toLowerCase()) return null;
    if (String(info.email_verified) !== 'true') return null;

    const now = Math.floor(Date.now() / 1000);
    if (!(Number(info.exp) > now)) return null;

    return info;
  } catch (e) {
    return null;
  }
}

export function deny() {
  return jsonResponse({ error: 'forbidden' }, 403);
}

// Hrana / Turso HTTP pipeline 参数编码：
// - null/undefined -> null
// - boolean -> integer 1/0（Hrana 无 boolean 类型）
// - safe integer -> integer（value 为字符串）
// - 有限非整数 number -> float（value 必须是 JSON number，不能是字符串）
// - string -> text
// - 其它类型（object/array/function/symbol/bigint）-> 明确抛 TypeError，避免静默变成 "[object Object]"
export function encodeTursoArg(value) {
  if (value === null || value === undefined) return { type: 'null' };
  const t = typeof value;
  if (t === 'boolean') return { type: 'integer', value: value ? '1' : '0' };
  if (t === 'number') {
    if (!Number.isFinite(value)) throw new TypeError('turso arg: non-finite number');
    if (Number.isSafeInteger(value)) return { type: 'integer', value: String(value) };
    return { type: 'float', value };
  }
  if (t === 'string') return { type: 'text', value };
  throw new TypeError('turso arg: unsupported type ' + t);
}

export async function turso(env, sql, args = []) {
  if (!Array.isArray(args)) throw new TypeError('turso args must be an array');
  const host = env.TURSO_DATABASE_URL.replace(/^libsql:\/\//, 'https://').replace(/\/$/, '');
  const r = await fetch(host + '/v2/pipeline', {
    method: 'POST',
    headers: {
      Authorization: 'Bearer ' + env.TURSO_AUTH_TOKEN,
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      requests: [
        {
          type: 'execute',
          stmt: {
            sql,
            args: args.map(encodeTursoArg),
          },
        },
        { type: 'close' },
      ],
    }),
  });
  if (!r.ok) throw new Error('turso http ' + r.status);
  const d = await r.json();
  const res = d.results && d.results[0] && d.results[0].response && d.results[0].response.result;
  if (!res) throw new Error('turso error');
  return res.rows.map((row) => Object.fromEntries(res.cols.map((c, i) => [c.name, row[i].value])));
}
