// GET  /api/private-search/credentials — 凭证列表（脱敏：含 tail 尾号、备注、到期、状态；不含 token 原文与完整哈希）
// POST /api/private-search/credentials — 签发新凭证，响应含新 token 明文仅此一次（上游原样透传）
import { forwardToUpstream, pickBody, readJsonBody } from '../_forward.js';
import { jsonResponse } from '../../admin/_auth.js';

export async function onRequestGet({ request, env }) {
  return forwardToUpstream(request, env, {
    upstreamPath: '/api/admin/credentials',
    method: 'GET',
    sanitize: true,
  });
}

export async function onRequestPost({ request, env }) {
  const body = await readJsonBody(request);
  if (body === null) {
    return jsonResponse({ error: 'bad_request', message: '请求体不是合法 JSON' }, 400);
  }
  return forwardToUpstream(request, env, {
    upstreamPath: '/api/admin/credentials',
    method: 'POST',
    body: pickBody(body),
  });
}
