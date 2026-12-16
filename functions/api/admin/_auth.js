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

export async function turso(env, sql, args = []) {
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
            args: args.map((a) =>
              typeof a === 'number' ? { type: 'integer', value: String(a) } : { type: 'text', value: String(a) }
            ),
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
