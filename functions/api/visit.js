// 访问计数（按日聚合，Turso）：只存 day/path/hits，不存访客明细、不存 IP。
// 表结构与 DDL 见 docs/DEEPSEEK.md；首次请求时幂等建表。
import { jsonResponse, turso } from './admin/_auth.js';

const ALLOWED_PATHS = new Set(['/', '/tools.html']);
const MAX_BODY_BYTES = 512;
const MAX_PATH_LEN = 64;

let schemaReady = null;

function ensureSchema(env) {
  if (!schemaReady) {
    schemaReady = turso(
      env,
      'CREATE TABLE IF NOT EXISTS visit_counter (' +
        'day TEXT NOT NULL, ' +
        'path TEXT NOT NULL, ' +
        'hits INTEGER NOT NULL DEFAULT 0, ' +
        'PRIMARY KEY (day, path)' +
        ')',
      []
    ).catch((e) => {
      schemaReady = null;
      throw e;
    });
  }
  return schemaReady;
}

// 归一化路径：只接受白名单内的站内页面路径，拒绝查询串/片段/反斜杠/空白等异常输入。
export function normalizePath(input) {
  if (typeof input !== 'string') return null;
  let p = input.trim();
  if (!p || p.length > MAX_PATH_LEN) return null;
  if (/[?#\\\s]/.test(p)) return null;
  if (!p.startsWith('/')) return null;
  if (p === '/index.html' || p === '/index.htm') p = '/';
  else if (p === '/tools' || p === '/tools/') p = '/tools.html';
  if (!ALLOWED_PATHS.has(p)) return null;
  return p;
}

// 按 Asia/Shanghai（UTC+8）取日期 YYYY-MM-DD，不依赖运行环境时区。
export function shanghaiDay(date = new Date()) {
  return new Date(date.getTime() + 8 * 60 * 60 * 1000).toISOString().slice(0, 10);
}

async function readJsonBody(request) {
  const declared = Number(request.headers.get('content-length') || 0);
  if (declared > MAX_BODY_BYTES) return null;
  try {
    if (!request.body) return null;
    const reader = request.body.getReader();
    const chunks = [];
    let size = 0;
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      size += value.byteLength;
      if (size > MAX_BODY_BYTES) {
        await reader.cancel();
        return null;
      }
      chunks.push(value);
    }
    const bytes = new Uint8Array(size);
    let offset = 0;
    for (const chunk of chunks) {
      bytes.set(chunk, offset);
      offset += chunk.byteLength;
    }
    return JSON.parse(new TextDecoder('utf-8', { fatal: true }).decode(bytes));
  } catch (e) {
    return null;
  }
}

// 同源 POST 上报一次页面加载；计数失败静默，不影响页面。
const ipHits = new Map();
export async function onRequestPost({ request, env }) {
  const ip = request.headers.get('cf-connecting-ip') || 'unknown';
  const now = Date.now();
  const rec = ipHits.get(ip);
  if (rec && now - rec.t < 60000 && rec.n >= 30) return jsonResponse({ ok: false }, 429);
  ipHits.set(ip, rec && now - rec.t < 60000 ? { t: rec.t, n: rec.n + 1 } : { t: now, n: 1 });
  if (ipHits.size > 5000) ipHits.clear();
  const body = await readJsonBody(request);
  if (!body || typeof body !== 'object' || Array.isArray(body)) {
    return jsonResponse({ error: 'bad request' }, 400);
  }
  const path = normalizePath(body.path);
  if (!path) return jsonResponse({ error: 'bad path' }, 400);

  try {
    if (!env.TURSO_DATABASE_URL || !env.TURSO_AUTH_TOKEN) throw new Error('unconfigured');
    await ensureSchema(env);
    await turso(
      env,
      'INSERT INTO visit_counter (day, path, hits) VALUES (?, ?, 1) ' +
        'ON CONFLICT(day, path) DO UPDATE SET hits = hits + 1',
      [shanghaiDay(), path]
    );
    return jsonResponse({ ok: true });
  } catch (e) {
    // 计数失败不影响页面；不打印可能含凭据的错误对象。
    console.error('visit counter failed');
    return jsonResponse({ ok: false }, 200);
  }
}

// 公开读取聚合计数（只有日期、路径、次数，无访客明细），便于验收与后续展示。
export async function onRequestGet({ env }) {
  try {
    const rows = await turso(
      env,
      'SELECT day, path, hits FROM visit_counter ORDER BY day DESC, hits DESC LIMIT 50',
      []
    );
    return jsonResponse(rows);
  } catch (e) {
    return jsonResponse({ error: 'Internal server error' }, 500);
  }
}
