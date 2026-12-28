import { requireOwner, deny, jsonResponse, makeSessionCookie, makeVisitSessionCookie, makePrivateSearchSessionCookie } from './_auth.js';
// POST: 用 Google ID token 换 30 分钟 HttpOnly 会话 cookie（滑动续期）
// GET: 检查会话并续期
async function setSessionCookies(response, env) {
  response.headers.append('Set-Cookie', await makeSessionCookie(env));
  // 单独 Path 只向只读访问统计口发送，不扩展后台会话 Cookie 的原有作用范围。
  response.headers.append('Set-Cookie', await makeVisitSessionCookie(env));
  // 单独 Path 只向私有搜索凭证转发口发送（/api/private-search），作用范围与上同理收窄。
  response.headers.append('Set-Cookie', await makePrivateSearchSessionCookie(env));
  return response;
}
export async function onRequestPost({ request, env }) {
  const info = await requireOwner(request, env);
  if (!info) return deny();
  const r = jsonResponse({ ok: true, email: info.email });
  return setSessionCookies(r, env);
}
export async function onRequestGet({ request, env }) {
  const info = await requireOwner(request, env);
  if (!info) return deny();
  const r = jsonResponse({ ok: true, email: info.email });
  return setSessionCookies(r, env);
}
