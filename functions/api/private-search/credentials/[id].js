// POST /api/private-search/credentials/{id}/revoke — 吊销凭证
// POST /api/private-search/credentials/{id}/renew  — 续期凭证
// POST /api/private-search/credentials/{id}/rotate — 换发新密钥：吊销旧的并签发新的，响应含新 token 明文仅此一次
import { forwardToUpstream, pickBody, readJsonBody } from '../_forward.js';
import { jsonResponse } from '../../admin/_auth.js';

const ID_RE = /^[\w-]+$/;

export async function onRequestPost({ request, env, params }) {
  const url = new URL(request.url);
  const segments = url.pathname.split('/').filter(Boolean);
  const action = segments[segments.length - 1] || '';
  const id = params && params.id ? String(params.id) : '';
  if (!ID_RE.test(id)) {
    return jsonResponse({ error: 'not_found', message: '凭证不存在' }, 404);
  }

  if (action === 'revoke') {
    return forwardToUpstream(request, env, {
      upstreamPath: `/api/admin/credentials/${encodeURIComponent(id)}/revoke`,
      method: 'POST',
      body: {},
    });
  }

  if (action === 'renew') {
    const body = await readJsonBody(request);
    if (body === null) {
      return jsonResponse({ error: 'bad_request', message: '请求体不是合法 JSON' }, 400);
    }
    return forwardToUpstream(request, env, {
      upstreamPath: `/api/admin/credentials/${encodeURIComponent(id)}/renew`,
      method: 'POST',
      body: pickBody(body),
    });
  }

  if (action === 'rotate') {
    const body = await readJsonBody(request);
    if (body === null) {
      return jsonResponse({ error: 'bad_request', message: '请求体不是合法 JSON' }, 400);
    }
    const picked = pickBody(body);
    // 换发 = 吊销旧凭证 + 按原备注/档位签发新凭证；任一步失败即停，不产生半成品新密钥裸奔。
    const revoked = await forwardToUpstream(request, env, {
      upstreamPath: `/api/admin/credentials/${encodeURIComponent(id)}/revoke`,
      method: 'POST',
      body: {},
    });
    if (revoked.status < 200 || revoked.status >= 300) return revoked;
    let revokedData = null;
    try { revokedData = await revoked.clone().json(); } catch (e) { /* 非 JSON 时继续，签发结果仍会透传 */ }
    const issueBody = {};
    if (picked.note !== undefined) issueBody.note = picked.note;
    else if (revokedData && typeof revokedData.note === 'string') issueBody.note = revokedData.note;
    if (picked.tier !== undefined) issueBody.tier = picked.tier;
    else if (picked.days !== undefined) issueBody.days = picked.days;
    else if (revokedData && typeof revokedData.tier === 'string') issueBody.tier = revokedData.tier;
    return forwardToUpstream(request, env, {
      upstreamPath: '/api/admin/credentials',
      method: 'POST',
      body: issueBody,
    });
  }

  return jsonResponse({ error: 'not_found' }, 404);
}
