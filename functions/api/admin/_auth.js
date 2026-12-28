const TOKENINFO_URL = 'https://oauth2.googleapis.com/tokeninfo?id_token=';

const JSON_HEADERS = {
  'Content-Type': 'application/json; charset=utf-8',
  'Cache-Control': 'no-store',
  'X-Content-Type-Options': 'nosniff',
};

export function jsonResponse(data, status = 200) {
  return new Response(JSON.stringify(data), { status, headers: JSON_HEADERS });
}

const SESSION_COOKIE = 'admin_session';
export const SESSION_MAX_AGE = 30 * 60; // 30 分钟滑动过期（≥10分钟，退出短时间回来不重登）

function b64url(bytes){let b='';new Uint8Array(bytes).forEach(c=>b+=String.fromCharCode(c));return btoa(b).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'');}
function unb64url(str){const b=atob(str.replace(/-/g,'+').replace(/_/g,'/'));return Uint8Array.from(b,c=>c.charCodeAt(0));}
async function hmac(env, data){
  const secret = env.SESSION_SECRET || env.TURSO_AUTH_TOKEN || '';
  const key = await crypto.subtle.importKey('raw', new TextEncoder().encode(secret), {name:'HMAC',hash:'SHA-256'}, false, ['sign','verify']);
  return {key, sig: await crypto.subtle.sign('HMAC', key, new TextEncoder().encode(data))};
}
async function makeSessionCookieForPath(env, path){
  const exp = Math.floor(Date.now()/1000) + SESSION_MAX_AGE;
  const payload = b64url(new TextEncoder().encode(JSON.stringify({email:String(env.OWNER_EMAIL||'').toLowerCase(), exp})));
  const {sig} = await hmac(env, payload);
  return `${SESSION_COOKIE}=${payload}.${b64url(sig)}; Path=${path}; Max-Age=${SESSION_MAX_AGE}; HttpOnly; Secure; SameSite=Lax`;
}
export async function makeSessionCookie(env){
  return makeSessionCookieForPath(env, '/api/admin');
}
export async function makeVisitSessionCookie(env){
  return makeSessionCookieForPath(env, '/api/visit');
}
export async function makePrivateSearchSessionCookie(env){
  return makeSessionCookieForPath(env, '/api/private-search');
}
export async function checkSession(request, env){
  const tokens = [];
  for (const item of (request.headers.get('Cookie') || '').split(';')) {
    const i = item.indexOf('=');
    if (i >= 0 && item.slice(0, i).trim() === SESSION_COOKIE) tokens.push(item.slice(i + 1).trim());
  }
  // Path 限定的重复同名 Cookie 不应混淆验证；接受其中任一有效签名，拒绝无效值。
  for (const token of tokens) {
    try {
      const [payload, sig] = token.split('.');
      if (!payload || !sig) continue;
      const { key } = await hmac(env, payload);
      const ok = await crypto.subtle.verify('HMAC', key, unb64url(sig), new TextEncoder().encode(payload));
      if (!ok) continue;
      const info = JSON.parse(new TextDecoder().decode(unb64url(payload)));
      if (info.email === String(env.OWNER_EMAIL || '').toLowerCase() && info.exp > Math.floor(Date.now() / 1000)) return info;
    } catch (e) {
      // Ignore malformed duplicate cookie values and continue with other exact-name values.
    }
  }
  return null;
}

export async function requireOwner(request, env) {
  try {
    const sess = await checkSession(request, env);
    if (sess) return sess;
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
  const first = d.results && d.results[0];
  // Hrana v2 规范（HTTP_V2_SPEC）：错误结果是顶层 {type:'error', error:{message,code}}（无 response 字段），
  // 成功才是 {type:'ok', response:{...}}。透传 message/code 给调用方识别（如唯一约束冲突），
  // 对外响应由各接口固定字面量兜底，不外泄内部错误；旧 response.error 形状顺带兼容。
  const hranaError = first && first.type === 'error' ? first.error
    : (first && first.response && first.response.type === 'error' ? first.response.error : null);
  if (hranaError) {
    const err = new Error(String(hranaError.message || 'turso error'));
    if (hranaError.code) err.code = String(hranaError.code);
    throw err;
  }
  const res = first && first.response && first.response.result;
  if (!res) throw new Error('turso error');
  return res.rows.map((row) => Object.fromEntries(res.cols.map((c, i) => [c.name, row[i] && row[i].type !== 'null' ? row[i].value : null])));
}
