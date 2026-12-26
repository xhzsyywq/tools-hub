// 访问计数（按日聚合，Turso）：只存聚合行，不存访客明细、不存完整 UA、不落盘精确 IP。
// 结构（均为 CREATE TABLE IF NOT EXISTS 幂等建表，不改旧表、不删旧行）：
//   visit_counter(day, path, hits) —— 既有总量口径不变（历史行继续累计）。
//   visit_device_counter(day, path, device, width, dpr, touch, theme, lang, stay, browser, returning, hits)
//     —— 新增设备维度聚合；主键为上述维度全列，hits 为该组合当日次数。
//   visit_seen(visitor_hash, last_seen_day) —— 仅存访客标识的 SHA-256 哈希（截断）与最后见到日期，用于识别回访并过期清理；不存明文标识。
//     过期口径：last_seen_day 早于「今天-90天」(与访客 Cookie Max-Age 对齐，站主定版保留 90 天) 的行在同意写入时顺带删除；只删过期哈希行，不删汇总计数。
// 表结构见 docs/DEEPSEEK.md 任务 A；首次请求时幂等建表。
import { jsonResponse, turso } from './admin/_auth.js';
import { requireOwner, deny } from './admin/_auth.js';

const ALLOWED_PATHS = new Set(['/', '/tools.html']);
const MAX_BODY_BYTES = 1024;
const MAX_PATH_LEN = 64;

// 访客 Cookie（Cue 定版）：本站自有随机标识，90 天；再次访问只认回访，不建个人档案。
export const VISITOR_COOKIE = 'sw_visitor';
export const VISITOR_MAX_AGE = 90 * 24 * 60 * 60; // 90 天（秒）= 7776000
// 回访哈希保留天数：与访客 Cookie 有效期对齐（90 天，站主定版），过期哈希在同意写入时顺带清理，不只进不出。
export const VISITOR_SEEN_RETENTION_DAYS = 90;
const VISITOR_ID_RE = /^[0-9a-f]{32}$/;

// 同意门控（Cue 补充定版，覆盖无门控写法）：只有前端明确同意才发 Cookie 并存设备档。
// 同意标记字段名 consent，取值仅字符串 "accepted" 视为已同意；其余（含缺失、"rejected"、布尔 true、非法值）一律未同意。
export const CONSENT_FIELD = 'consent';
export const CONSENT_ACCEPTED = 'accepted';
export function hasConsent(body) {
  return Boolean(body) && body[CONSENT_FIELD] === CONSENT_ACCEPTED;
}

// 设备档枚举（定版，002 前端照此上报；未知/缺失/非法一律归一为 unknown，不拒绝计数）。
export const DEVICE_VALUES = new Set(['mobile', 'tablet', 'desktop', 'unknown']);
export const WIDTH_VALUES = new Set(['le480', 'le768', 'le1024', 'gt1024', 'unknown']);
export const DPR_VALUES = new Set(['le1', 'le2', 'gt2', 'unknown']);
export const TOUCH_VALUES = new Set(['touch', 'notouch', 'unknown']);
export const THEME_VALUES = new Set(['light', 'dark', 'unknown']);
export const LANG_VALUES = new Set(['zh', 'en', 'ja', 'ko', 'other', 'unknown']);
// 停留粗档（定版，仅分段不报精确秒数）：lt10=<10秒，10to60=10–60秒，gt60=>60秒。
export const STAY_VALUES = new Set(['lt10', '10to60', 'gt60', 'unknown']);
// 浏览器大类（定版，仅大类不报完整 UA 字符串）：chrome/safari/firefox/edge/samsung/other/unknown。
export const BROWSER_VALUES = new Set(['chrome', 'safari', 'firefox', 'edge', 'samsung', 'other', 'unknown']);

let schemaReady = null;

function ensureSchema(env) {
  if (!schemaReady) {
    schemaReady = (async () => {
      await turso(
        env,
        'CREATE TABLE IF NOT EXISTS visit_counter (' +
          'day TEXT NOT NULL, ' +
          'path TEXT NOT NULL, ' +
          'hits INTEGER NOT NULL DEFAULT 0, ' +
          'PRIMARY KEY (day, path)' +
          ')',
        []
      );
      await turso(
        env,
        'CREATE TABLE IF NOT EXISTS visit_device_counter (' +
          'day TEXT NOT NULL, ' +
          'path TEXT NOT NULL, ' +
          'device TEXT NOT NULL, ' +
          'width TEXT NOT NULL, ' +
          'dpr TEXT NOT NULL, ' +
          'touch TEXT NOT NULL, ' +
          'theme TEXT NOT NULL, ' +
          'lang TEXT NOT NULL, ' +
          'stay TEXT NOT NULL DEFAULT \'unknown\', ' +
          'browser TEXT NOT NULL DEFAULT \'unknown\', ' +
          '"returning" INTEGER NOT NULL DEFAULT 0, ' +
          'hits INTEGER NOT NULL DEFAULT 0, ' +
          'PRIMARY KEY (day, path, device, width, dpr, touch, theme, lang, stay, browser, "returning")' +
          ')',
        []
      );
      await turso(
        env,
        'CREATE TABLE IF NOT EXISTS visit_seen (' +
          'visitor_hash TEXT PRIMARY KEY, ' +
          'last_seen_day TEXT NOT NULL DEFAULT \'\'' +
          ')',
        []
      );
      // 兼容先前已建的无日期列旧表（功能未上线前无生产行）：补列；列已存在时报错忽略。
      try {
        await turso(env, 'ALTER TABLE visit_seen ADD COLUMN last_seen_day TEXT NOT NULL DEFAULT \'\'', []);
      } catch (e) {
        // 列已存在等情形：忽略，保持幂等。
      }
    })().catch((e) => {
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

// 在 YYYY-MM-DD 上加减天数（按 UTC 日历计算，结果仍为日期字符串），供过期阈值使用。
export function dayOffset(dayStr, deltaDays) {
  const [y, m, d] = String(dayStr).split('-').map(Number);
  return new Date(Date.UTC(y, m - 1, d) + deltaDays * 86400 * 1000).toISOString().slice(0, 10);
}

// 枚举归一：值必须为字符串且在允许集合内，否则归一为 unknown（不因设备字段非法拒绝整条计数）。
function normalizeEnum(value, allowed) {
  return typeof value === 'string' && allowed.has(value) ? value : 'unknown';
}

// 从请求 Cookie 头解析访客标识：仅接受 32 位小写十六进制随机标识，其余视为无 Cookie。
export function parseVisitorCookie(request) {
  const header = request.headers.get('Cookie') || '';
  const m = header.match(new RegExp(VISITOR_COOKIE + '=([^;]+)'));
  if (!m) return null;
  const v = m[1].trim();
  return VISITOR_ID_RE.test(v) ? v : null;
}

// 生成访客标识：16 字节随机数 → 32 位小写十六进制（128 位熵）。
export function newVisitorId() {
  const bytes = new Uint8Array(16);
  crypto.getRandomValues(bytes);
  return Array.from(bytes).map((b) => b.toString(16).padStart(2, '0')).join('');
}

// 签发访客 Cookie 头：90 天、HttpOnly、Secure、SameSite=Lax，路径为全站（不含 Domain）。
export function visitorCookieHeader(visitorId) {
  return `${VISITOR_COOKIE}=${visitorId}; Path=/; Max-Age=${VISITOR_MAX_AGE}; HttpOnly; Secure; SameSite=Lax`;
}

// 访客哈希：仅哈希落盘（SHA-256 前 32 位十六进制），明文标识不入库。
async function visitorHash(visitorId) {
  const buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(visitorId));
  return Array.from(new Uint8Array(buf)).map((b) => b.toString(16).padStart(2, '0')).join('').slice(0, 32);
}

// 给响应附加访客 Cookie（首次访问或标识非法时新发；已有合法标识时不重复签发、不续期改写）。
function withVisitorCookie(response, visitorId, shouldSet) {
  if (shouldSet && visitorId) response.headers.set('Set-Cookie', visitorCookieHeader(visitorId));
  return response;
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
// 请求体（定版字段）：
//   path    必填，白名单路径（既有总量口径不变）
//   consent 同意标记：仅字符串 "accepted" 视为已同意（接受后才发访客 Cookie 并按设备档汇总上传服务器用于改进网站体验）；
//           缺失、"rejected" 或其他值一律未同意：不发 Cookie、不存设备档、不登记回访哈希，仅走既有总量计数。
//   device  可选枚举 mobile|tablet|desktop|unknown（粗粒度设备档，仅同意时记录）
//   width   可选枚举 le480|le768|le1024|gt1024|unknown（屏幕宽度档，仅同意时记录）
//   dpr     可选枚举 le1|le2|gt2|unknown（清晰度档，仅同意时记录）
//   touch   可选枚举 touch|notouch|unknown（是否触控，仅同意时记录）
//   theme   可选枚举 light|dark|unknown（深浅主题，仅同意时记录）
//   lang    可选枚举 zh|en|ja|ko|other|unknown（语言大类，仅同意时记录）
//   stay    可选枚举 lt10|10to60|gt60|unknown（停留粗档：<10秒/10–60秒/>60秒，仅同意时记录；精确秒数一律归 unknown 不落盘）
//   browser 可选枚举 chrome|safari|firefox|edge|samsung|other|unknown（浏览器大类，仅同意时记录；完整 UA 字符串一律归 unknown 不落盘）
// 设备字段可缺省/可为 unknown/可非法：同意时缺失或非法归一为 unknown（兼容旧前端仅报 path 的总量计数不变）。
const ipHits = new Map();
export async function onRequestPost({ request, env }) {
  const ip = request.headers.get('cf-connecting-ip') || 'unknown';
  const now = Date.now();
  const rec = ipHits.get(ip);
  if (rec && now - rec.t < 60000 && rec.n >= 30) return jsonResponse({ ok: false }, 429);
  ipHits.set(ip, rec && now - rec.t < 60000 ? { t: now, n: rec.n + 1 } : { t: now, n: 1 });
  if (ipHits.size > 5000) ipHits.clear();
  const body = await readJsonBody(request);
  if (!body || typeof body !== 'object' || Array.isArray(body)) {
    return jsonResponse({ error: 'bad request' }, 400);
  }
  const path = normalizePath(body.path);
  if (!path) return jsonResponse({ error: 'bad path' }, 400);

  const consented = hasConsent(body);
  const device = normalizeEnum(body.device, DEVICE_VALUES);
  const width = normalizeEnum(body.width, WIDTH_VALUES);
  const dpr = normalizeEnum(body.dpr, DPR_VALUES);
  const touch = normalizeEnum(body.touch, TOUCH_VALUES);
  const theme = normalizeEnum(body.theme, THEME_VALUES);
  const lang = normalizeEnum(body.lang, LANG_VALUES);
  const stay = normalizeEnum(body.stay, STAY_VALUES);
  const browser = normalizeEnum(body.browser, BROWSER_VALUES);

  // 访客识别（仅同意时）：无合法 Cookie → 新发标识，本次计为首次（returning=0）；已有合法标识 → 查哈希表判定回访。
  // 未同意：不读 Cookie 做回访、不发 Cookie、不登记哈希、不存设备档。
  const incomingId = consented ? parseVisitorCookie(request) : null;
  const visitorId = consented ? (incomingId || newVisitorId()) : null;
  const shouldSetCookie = consented && !incomingId;

  try {
    if (!env.TURSO_DATABASE_URL || !env.TURSO_AUTH_TOKEN) throw new Error('unconfigured');
    await ensureSchema(env);

    const day = shanghaiDay();
    let returning = 0;
    if (consented) {
      // 回访登记：有合法入站标识查哈希判回访并刷新最后见到日期；无标识登记新哈希。明文不入库。
      const seenHash = incomingId ? await visitorHash(incomingId) : await visitorHash(visitorId);
      if (incomingId) {
        const seen = await turso(env, 'SELECT visitor_hash, last_seen_day FROM visit_seen WHERE visitor_hash = ? LIMIT 1', [seenHash]);
        returning = seen.length ? 1 : 0;
      }
      await turso(
        env,
        'INSERT INTO visit_seen (visitor_hash, last_seen_day) VALUES (?, ?) ' +
          'ON CONFLICT(visitor_hash) DO UPDATE SET last_seen_day = excluded.last_seen_day',
        [seenHash, day]
      );
      // 过期清理（写入时顺带，不另设定时器）：删最后见到早于「今天-90天」的哈希行（恰好第 90 天当天保留）；
      // 只删 visit_seen 过期行，不清空 visit_counter / visit_device_counter 汇总，不改旧表结构。
      // 无日期的历史行（last_seen_day='') 不在此删：下次回访会补上日期；功能上线前无生产行。
      const cutoff = dayOffset(day, -VISITOR_SEEN_RETENTION_DAYS);
      await turso(env, 'DELETE FROM visit_seen WHERE last_seen_day <> ? AND last_seen_day < ?', ['', cutoff]);
    }
    await turso(
      env,
      'INSERT INTO visit_counter (day, path, hits) VALUES (?, ?, 1) ' +
        'ON CONFLICT(day, path) DO UPDATE SET hits = hits + 1',
      [day, path]
    );
    if (consented) {
      await turso(
        env,
        'INSERT INTO visit_device_counter (day, path, device, width, dpr, touch, theme, lang, stay, browser, "returning", hits) ' +
          'VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1) ' +
          'ON CONFLICT(day, path, device, width, dpr, touch, theme, lang, stay, browser, "returning") DO UPDATE SET hits = hits + 1',
        [day, path, device, width, dpr, touch, theme, lang, stay, browser, returning]
      );
    }
    return withVisitorCookie(jsonResponse({ ok: true, consented, returning: consented ? Boolean(returning) : false }), visitorId, shouldSetCookie);
  } catch (e) {
    // 计数失败不影响页面；不打印可能含凭据的错误对象。仅同意时仍下发访客 Cookie，下次可识别回访；未同意不发。
    console.error('visit counter failed');
    return withVisitorCookie(jsonResponse({ ok: false }, 200), visitorId, shouldSetCookie);
  }
}

// 读取聚合计数（只有日期、路径、维度与次数，无访客明细）。
// 访问面板分支改为需登录：未登录返回与管理口一致的 403 {error:'forbidden'}，访客读不到汇总；
// 登录后行为与此前公开版 {totals, devices} 返回完全一致。POST 上报逻辑不变。
// 兼容：旧行（无维度）仍在 visit_counter 中单独可查；新维度行在 visit_device_counter 中按组合汇总。
export async function onRequestGet({ request, env }) {
  try {
    if (!(await requireOwner(request, env))) return deny();
    const totals = await turso(
      env,
      'SELECT day, path, hits FROM visit_counter ORDER BY day DESC, hits DESC LIMIT 50',
      []
    );
    let devices = [];
    try {
      devices = await turso(
        env,
        'SELECT day, path, device, width, dpr, touch, theme, lang, stay, browser, "returning", hits ' +
          'FROM visit_device_counter ORDER BY day DESC, hits DESC LIMIT 200',
        []
      );
    } catch (e) {
      devices = [];
    }
    return jsonResponse({ totals, devices });
  } catch (e) {
    return jsonResponse({ error: 'Internal server error' }, 500);
  }
}
