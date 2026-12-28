// 私有搜索凭证转发共用逻辑：控制台登录态校验 → 服务端注入站长口令 → 转发上游 → 原样透传。
// 口令只存在于服务端环境变量 PRIVATE_ADMIN_TOKEN，绝不下发前端、不入仓、不写日志。
import { requireOwner, deny, jsonResponse } from '../admin/_auth.js';

const UPSTREAM_BASE = 'https://deepsleep.go.altare.global/private-search';
const UPSTREAM_TIMEOUT_MS = 15000;

// 允许透传到上游的请求体字段白名单（签发/续期用）；其余字段一律丢弃，避免前端注入多余参数。
const BODY_ALLOWLIST = ['note', 'tier', 'days'];

function pickBody(obj) {
  const out = {};
  if (obj && typeof obj === 'object') {
    for (const k of BODY_ALLOWLIST) {
      if (Object.prototype.hasOwnProperty.call(obj, k)) out[k] = obj[k];
    }
  }
  return out;
}

// 列表脱敏：上游 public_rec 本就不含 token/hash，这里再做一层防御——
// 只保留契约字段（id、tail、note、tier、created_at、expires_at、status、expired、revoked、last_used_at），
// 并剥掉任何 token/hash/token_hash 类字段，确保完整哈希与明文永不出现在列表响应里。
function sanitizeList(data) {
  if (!data || typeof data !== 'object') return data;
  const arr = Array.isArray(data.credentials) ? data.credentials
    : Array.isArray(data.items) ? data.items
    : Array.isArray(data) ? data
    : null;
  if (!arr) return data;
  const clean = arr.map((r) => {
    if (!r || typeof r !== 'object') return r;
    const out = {};
    for (const k of ['id', 'tail', 'note', 'tier', 'created_at', 'expires_at', 'status', 'expired', 'revoked', 'last_used_at']) {
      if (Object.prototype.hasOwnProperty.call(r, k)) out[k] = r[k];
    }
    if (!Object.prototype.hasOwnProperty.call(out, 'tail') && r.id != null) {
      out.tail = String(r.id).slice(-4);
    }
    return out;
  });
  return { ok: true, credentials: clean, items: clean, tokens: clean, list: clean };
}

async function readJsonBody(request) {
  try {
    const text = await request.text();
    if (!text) return {};
    const obj = JSON.parse(text);
    return obj && typeof obj === 'object' ? obj : {};
  } catch (e) {
    return null; // 非法 JSON → 由调用方按 400 处理（仅 POST）
  }
}

// 通用转发：先 requireOwner，未登录直接 403（deny 通用响应，不泄漏口令状态细节）；
// 再查环境变量，缺失返回 503；上游不可达返回 502。
// sanitize=true 时对响应体做列表脱敏（仅 GET 列表用）。
export async function forwardToUpstream(request, env, { upstreamPath, method = 'GET', body, sanitize = false }) {
  const info = await requireOwner(request, env);
  if (!info) return deny();
  const adminToken = env.PRIVATE_ADMIN_TOKEN || '';
  if (!adminToken) {
    return jsonResponse({ error: 'upstream_not_configured', message: '私有搜索转发未配置（缺少环境变量 PRIVATE_ADMIN_TOKEN）' }, 503);
  }
  const headers = {
    'X-Admin-Token': adminToken,
    'Accept': 'application/json',
  };
  const init = { method, headers, redirect: 'manual' };
  if (method !== 'GET' && method !== 'HEAD') {
    headers['Content-Type'] = 'application/json';
    init.body = JSON.stringify(body || {});
  }
  let upstream;
  try {
    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), UPSTREAM_TIMEOUT_MS);
    try {
      upstream = await fetch(UPSTREAM_BASE + upstreamPath, { ...init, signal: ctrl.signal });
    } finally {
      clearTimeout(timer);
    }
  } catch (e) {
    return jsonResponse({ error: 'upstream_unreachable', message: '私有搜索上游不可达，请稍后重试' }, 502);
  }
  const text = await upstream.text();
  let data = null;
  try { data = JSON.parse(text); } catch (e) { /* 非 JSON 响应原样透传文本 */ }
  if (sanitize && data !== null) data = sanitizeList(data);
  const respHeaders = {
    'Content-Type': upstream.headers.get('Content-Type') || 'application/json; charset=utf-8',
    'Cache-Control': 'no-store',
    'X-Content-Type-Options': 'nosniff',
  };
  const bodyOut = data !== null ? JSON.stringify(data) : text;
  return new Response(bodyOut, { status: upstream.status, headers: respHeaders });
}

export { pickBody, readJsonBody, sanitizeList };
