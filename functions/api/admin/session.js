import { requireOwner, deny, jsonResponse, makeSessionCookie } from './_auth.js';
// POST: 用 Google ID token 换 30 分钟 HttpOnly 会话 cookie（滑动续期）
// GET: 检查会话并续期
export async function onRequestPost({ request, env }) {
  const info = await requireOwner(request, env);
  if (!info) return deny();
  const r = jsonResponse({ ok: true, email: info.email });
  r.headers.set('Set-Cookie', await makeSessionCookie(env));
  return r;
}
export async function onRequestGet({ request, env }) {
  const info = await requireOwner(request, env);
  if (!info) return deny();
  const r = jsonResponse({ ok: true, email: info.email });
  r.headers.set('Set-Cookie', await makeSessionCookie(env));
  return r;
}
