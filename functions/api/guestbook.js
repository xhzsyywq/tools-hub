import { turso, jsonResponse } from './admin/_auth.js';
import { shanghaiDay } from './visit.js';

// ---- 常量（集中一处，方便站主调整）----
const MAX_NICK = 20;          // 昵称最长字数（Unicode 码点计）
const MAX_CONTENT = 500;      // 正文最长字数
const MAX_BODY_BYTES = 4 * 1024; // 请求体上限 4KB
const RATE_10MIN = 3;         // 同 IP 10 分钟内最多 3 条
const RATE_24H = 10;          // 同 IP 24 小时内最多 10 条
const GLOBAL_DAY = 200;       // 全站当日新增兜底上限
const MAX_LINKS = 2;          // 正文外链超过此数拦截
const MAX_REPEAT = 20;        // 连续相同字符超过此数拦截
const MIN_FILL_MS = 2000;     // 渲染到提交不足 2 秒视为脚本
const RETRY_AFTER_PUBLIC = 600;   // 公开限流 429 的 Retry-After（秒）：最短窗口 10 分钟（RATE_10MIN），到点再试
const RETRY_AFTER_INTERNAL = 3600; // 站内每日一条 429 的 Retry-After（秒）：上限按 1 小时提示，明日（上海自然日）再试
function tooManyResponse(message, retryAfterSeconds) {
  const res = jsonResponse({ error: message }, 429);
  res.headers.set('Retry-After', String(retryAfterSeconds));
  return res;
}
// 敏感词黑名单（小词表，站主可增删；命中直接 400）
const BLOCK_WORDS = [
  '博彩', '赌场', '赌博', '代孕', '发票代开', '办证', '刻章',
  '私服', '外挂', '刷单', '加我微信', '加微信', '联系QQ', 'qq联系',
  'casino', 'betting', 'porn', 'sex', 'viagra',
];

// guestbook 表与索引的初始化 SQL 见 docs/DEEPSEEK.md 第五部分（归档原文 docs/archive/guestbook-schema.sql）。

// 取客户端 IP：优先 Cloudflare 边缘头，其次 x-forwarded-for 首段；取不到用固定串（限流退化为全局粗限）。
function clientIp(request) {
  const cf = request.headers.get('cf-connecting-ip');
  if (cf && cf.trim()) return cf.trim();
  const xff = request.headers.get('x-forwarded-for') || '';
  const first = xff.split(',')[0].trim();
  if (first) return first;
  return 'unknown-ip';
}

// 只存 SHA-256 前 32 位十六进制，不存原 IP。
async function ipHash(request) {
  const ip = clientIp(request);
  const buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(ip));
  return Array.from(new Uint8Array(buf)).map((b) => b.toString(16).padStart(2, '0')).join('').slice(0, 32);
}

// 站主 2026-12-27 直接要求：后台鉴权页可见原始 IP 与详细地理位置；防刷哈希仍保留。
// 公开接口仅对 approved 留言返回城市级 geo_city，不返回 IP、国家/地区、哈希或详细地址。
const ADMIN_GEO_COLUMNS = [
  ['client_ip', 'TEXT'],
  ['geo_country', 'TEXT'],
  ['geo_region', 'TEXT'],
  ['geo_city', 'TEXT'],
];
let adminGeoColumnsReady = null;

function geoValue(value) {
  const text = String(value || '').trim().replace(/[\u0000-\u001f\u007f]/g, ' ').replace(/\s+/g, ' ').slice(0, 80);
  return text && text !== '--' ? text : null;
}

export function adminGeoFromRequest(request) {
  const cf = request.cf || {};
  return {
    clientIp: geoValue(clientIp(request)) || 'unknown-ip',
    country: geoValue(cf.country) || geoValue(request.headers.get('cf-ipcountry')),
    region: geoValue(cf.region),
    city: geoValue(cf.city),
  };
}

async function ensureAdminGeoColumns(env) {
  if (!adminGeoColumnsReady) {
    adminGeoColumnsReady = (async () => {
      const rows = await turso(env, "SELECT name FROM pragma_table_info('guestbook')");
      const existing = new Set(rows.map((row) => String(row.name || '')));
      for (const [name, type] of ADMIN_GEO_COLUMNS) {
        if (!existing.has(name)) await turso(env, `ALTER TABLE guestbook ADD COLUMN ${name} ${type}`);
      }
    })();
    adminGeoColumnsReady.catch(() => { adminGeoColumnsReady = null; });
  }
  return adminGeoColumnsReady;
}

// 站内留言新表（方案 B，2026-12-27 定版）：完全独立、无状态列、处理完真删、暂不自动过期；
// 不进 TiDB/Neon、不进公开列表/导出。UNIQUE(ip_hash, sent_day) 在库层强制每 IP 每天一条；
// sent_day 复用 visit.js 的 shanghaiDay（Asia/Shanghai 自然日），created_at 与现有表同口径（UTC 文本）。
let internalTableReady = null;
export async function ensureInternalTable(env) {
  if (!internalTableReady) {
    internalTableReady = (async () => {
      await turso(env,
        'CREATE TABLE IF NOT EXISTS guestbook_internal (' +
          'id INTEGER PRIMARY KEY AUTOINCREMENT, ' +
          "nickname TEXT NOT NULL DEFAULT '匿名访客', " +
          'content TEXT NOT NULL, ' +
          'ip_hash TEXT NOT NULL, ' +
          'client_ip TEXT, ' +
          'geo_country TEXT, ' +
          'geo_region TEXT, ' +
          'geo_city TEXT, ' +
          'sent_day TEXT NOT NULL, ' +
          "created_at TEXT NOT NULL DEFAULT (datetime('now')), " +
          'UNIQUE (ip_hash, sent_day)' +
          ')',
        []
      );
      await turso(env, 'CREATE INDEX IF NOT EXISTS idx_gb_internal_created ON guestbook_internal(created_at DESC)', []);
    })();
    internalTableReady.catch(() => { internalTableReady = null; });
  }
  return internalTableReady;
}

// 清洗：去控制字符与零宽字符、剥 HTML 标签片段、折叠空白。
function cleanText(s) {
  return String(s == null ? '' : s)
    .replace(/[\u200b-\u200f\u202a-\u202e\ufeff]/g, '')
    .replace(/[\u0000-\u001f\u007f]/g, ' ')
    .replace(/<[^>]*>/g, '')
    .replace(/\s+/g, ' ')
    .trim();
}

// 按 Unicode 码点截断，避免切断 emoji 等代理对。
function truncateByCodePoints(s, max) {
  const pts = Array.from(s);
  return pts.length > max ? pts.slice(0, max).join('') : s;
}

function countLinks(s) {
  const m = s.match(/https?:\/\//gi);
  return m ? m.length : 0;
}

// 连续相同字符超过 MAX_REPEAT（按码点计）判为刷屏。
function hasLongRepeat(s) {
  let prev = null;
  let run = 0;
  for (const ch of s) {
    if (ch === prev) {
      run += 1;
      if (run > MAX_REPEAT) return true;
    } else {
      prev = ch;
      run = 1;
    }
  }
  return false;
}

// 公开读：只返回已审核通过的留言；地理字段仅 geo_city（城市级），不含 IP/哈希/国家/地区/status。
export async function onRequestGet({ request, env }) {
  try {
    await ensureAdminGeoColumns(env);
    const rows = await turso(
      env,
      "SELECT id, nickname, content, geo_city, created_at FROM guestbook WHERE status = 'approved' ORDER BY created_at DESC, id DESC LIMIT 50"
    );
    return jsonResponse(rows);
  } catch (e) {
    return jsonResponse({ error: 'Internal server error' }, 500);
  }
}

// 公开提交：先审后发（落 pending），站主在 /admin 通过后才公开显示。
export async function onRequestPost({ request, env }) {
  try {
    // 请求体大小预检：content-length 超过 4KB 直接 400。
    const len = Number(request.headers.get('content-length') || 0);
    if (len > MAX_BODY_BYTES) {
      return jsonResponse({ error: '请求内容过大' }, 400);
    }

    let body;
    try {
      // 分块读取，既防没有 Content-Length 的请求绕过上限，也避免缓冲超大请求。
      if (!request.body) return jsonResponse({ error: '请求格式不正确' }, 400);
      const reader = request.body.getReader();
      const chunks = [];
      let size = 0;
      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        size += value.byteLength;
        if (size > MAX_BODY_BYTES) {
          await reader.cancel();
          return jsonResponse({ error: '请求内容过大' }, 400);
        }
        chunks.push(value);
      }
      const bytes = new Uint8Array(size);
      let offset = 0;
      for (const chunk of chunks) { bytes.set(chunk, offset); offset += chunk.byteLength; }
      body = JSON.parse(new TextDecoder('utf-8', { fatal: true }).decode(bytes));
    } catch (e) {
      return jsonResponse({ error: '请求格式不正确' }, 400);
    }
    if (!body || typeof body !== 'object' || Array.isArray(body)) {
      return jsonResponse({ error: '请求格式不正确' }, 400);
    }

    // 蜜罐 + 时间陷阱：静默丢弃假成功（200），不入库，机器人无感。
    const honey = typeof body.website === 'string' ? body.website.trim() : '';
    if (honey) return jsonResponse({ ok: true });
    const ts = body.ts;
    if (typeof ts !== 'number' || !Number.isFinite(ts) || ts <= 0 || Date.now() - ts < MIN_FILL_MS) {
      return jsonResponse({ ok: true });
    }

    // 清洗与限长（服务端为准，前端校验只作体验）。
    const rawContent = typeof body.content === 'string' ? body.content : '';
    // 先按原文检查超长：截断前超过上限判 400，避免超长内容被悄悄截短入库。
    if (Array.from(rawContent).length > MAX_CONTENT) {
      return jsonResponse({ error: '留言太长了（最多 500 字）' }, 400);
    }
    const content = cleanText(rawContent);
    if (!content) {
      return jsonResponse({ error: '留言不能为空' }, 400);
    }
    // 昵称存在但非字符串（数字/对象/数组/布尔/null 等）→ 400；字段缺省才走下方默认匿名。
    if (body.nickname !== undefined && typeof body.nickname !== 'string') {
      return jsonResponse({ error: '昵称格式不正确' }, 400);
    }
    const rawNick = typeof body.nickname === 'string' ? body.nickname : '';
    if (Array.from(rawNick).length > MAX_NICK) {
      return jsonResponse({ error: '昵称太长了（最多 20 字）' }, 400);
    }
    const nickname = truncateByCodePoints(cleanText(rawNick), MAX_NICK) || '匿名访客';

    // 内容过滤。
    if (countLinks(content) > MAX_LINKS) {
      return jsonResponse({ error: '留言含不允许的内容' }, 400);
    }
    if (hasLongRepeat(content)) {
      return jsonResponse({ error: '留言含不允许的内容' }, 400);
    }
    const lower = content.toLowerCase();
    if (BLOCK_WORDS.some((w) => lower.includes(w.toLowerCase()))) {
      return jsonResponse({ error: '留言含不允许的内容' }, 400);
    }

    // 站内留言分支：仅严格 internal === true 才入站内表；缺省/非法值一律走下方公开流程。
    // 与公开限流完全隔离：不查不写公开表计数，公开三项限流保持只计公开行。
    if (body.internal === true) {
      const hash = await ipHash(request);
      const adminGeo = adminGeoFromRequest(request);
      await ensureInternalTable(env);
      const sentDay = shanghaiDay();
      try {
        const inserted = await turso(
          env,
          'INSERT INTO guestbook_internal(nickname, content, ip_hash, client_ip, geo_country, geo_region, geo_city, sent_day) VALUES (?, ?, ?, ?, ?, ?, ?, ?) RETURNING id',
          [nickname, content, hash, adminGeo.clientIp, adminGeo.country, adminGeo.region, adminGeo.city, sentDay]
        );
        if (!inserted.length) return tooManyResponse('今日已发送，明日再试', RETRY_AFTER_INTERNAL);
      } catch (e) {
        // 库层唯一约束拒绝 = 同 IP 同一上海自然日已发一条（并发下应用层先查会漏检，以此为准）。
        // turso() 已透传 Hrana SQL 错误 message/code（见 _auth.js），约束冲突据此识别转 429；
        // 其他真实错误记日志后向上抛，由外层 catch 回固定 500（不外泄内部错误信息）。
        const msg = String((e && e.message) || '');
        if (msg.includes('UNIQUE constraint failed') || String((e && e.code) || '').includes('constraint')) {
          return tooManyResponse('今日已发送，明日再试', RETRY_AFTER_INTERNAL);
        }
        console.error('guestbook_internal insert failed:', msg, (e && e.code) || '');
        throw e;
      }
      return jsonResponse({ ok: true, internal: true }, 201);
    }

    const hash = await ipHash(request);
    const adminGeo = adminGeoFromRequest(request);
    await ensureAdminGeoColumns(env);

    // 重复内容：同 IP 近 10 分钟内正文完全相同则拦截。
    const dup = await turso(
      env,
      "SELECT id FROM guestbook WHERE ip_hash = ? AND content = ? AND created_at > datetime('now','-10 minutes') LIMIT 1",
      [hash, content]
    );
    if (dup.length) {
      return jsonResponse({ error: '留言含不允许的内容' }, 400);
    }

    // 频率限制（先查给明确文案，最终由条件插入原子校验防并发绕过）：
    // 同 IP 10 分钟 ≥3 条或 24 小时 ≥10 条 → 429；全站当日新增 ≥200 条 → 429 兜底。
    const cnt = await turso(
      env,
      "SELECT (SELECT COUNT(*) FROM guestbook WHERE ip_hash = ? AND created_at > datetime('now','-10 minutes')) AS c10, " +
        "(SELECT COUNT(*) FROM guestbook WHERE ip_hash = ? AND created_at > datetime('now','-1 day')) AS c24, " +
        "(SELECT COUNT(*) FROM guestbook WHERE created_at >= datetime('now','start of day')) AS cday",
      [hash, hash]
    );
    const c = cnt[0] || {};
    if (Number(c.c10 || 0) >= RATE_10MIN || Number(c.c24 || 0) >= RATE_24H || Number(c.cday || 0) >= GLOBAL_DAY) {
      return tooManyResponse('提交太频繁了，请稍后再试', RETRY_AFTER_PUBLIC);
    }

    // 原子写入：条件插入，超限时不插入（与 upload.js 相同的防并发写法）。原始 IP/地理字段仅供鉴权后台读取。
    const inserted = await turso(
      env,
      "INSERT INTO guestbook(nickname, content, ip_hash, client_ip, geo_country, geo_region, geo_city) " +
        "SELECT ?, ?, ?, ?, ?, ?, ? " +
        "WHERE (SELECT COUNT(*) FROM guestbook WHERE ip_hash = ? AND created_at > datetime('now','-10 minutes')) < ? " +
        "AND (SELECT COUNT(*) FROM guestbook WHERE ip_hash = ? AND created_at > datetime('now','-1 day')) < ? " +
        "AND (SELECT COUNT(*) FROM guestbook WHERE created_at >= datetime('now','start of day')) < ? " +
        "AND NOT EXISTS (SELECT 1 FROM guestbook WHERE ip_hash = ? AND content = ? AND created_at > datetime('now','-10 minutes')) " +
        'RETURNING id',
      [nickname, content, hash, adminGeo.clientIp, adminGeo.country, adminGeo.region, adminGeo.city, hash, RATE_10MIN, hash, RATE_24H, GLOBAL_DAY, hash, content]
    );
    if (!inserted.length) {
      const duplicate = await turso(env,
        "SELECT id FROM guestbook WHERE ip_hash = ? AND content = ? AND created_at > datetime('now','-10 minutes') LIMIT 1",
        [hash, content]);
      if (duplicate.length) return jsonResponse({ error: '留言含不允许的内容' }, 400);
      return tooManyResponse('提交太频繁了，请稍后再试', RETRY_AFTER_PUBLIC);
    }

    return jsonResponse({ ok: true, pending: true }, 201);
  } catch (e) {
    return jsonResponse({ error: 'Internal server error' }, 500);
  }
}
