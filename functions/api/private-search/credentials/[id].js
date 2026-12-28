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
    // 换发单次直通 Altare 原生 rotate（同锁吊销旧签发新）；请求体经 pickBody 白名单透传（tier 等）。
    return forwardToUpstream(request, env, {
      upstreamPath: `/api/admin/credentials/${encodeURIComponent(id)}/rotate`,
      method: 'POST',
      body: pickBody(body),
    });
  }

  return jsonResponse({ error: 'not_found' }, 404);
}
