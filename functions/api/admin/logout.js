import { requireOwner, deny, jsonResponse } from './_auth.js';

// POST /api/admin/logout — 站主会话退出：清除两枚 admin_session Cookie 后回到登录态。
// 复用 requireOwner 失败关闭；未登录只回通用 forbidden，不泄漏管理接口名。
// 清除 Cookie 属性与签发时一致（HttpOnly; Secure; SameSite=Lax），仅 Max-Age=0 立即过期，Path 与原两枚对应。
const CLEAR_COOKIES = [
  'admin_session=; Path=/api/admin; Max-Age=0; Expires=Thu, 01 Jan 1970 00:00:00 GMT; HttpOnly; Secure; SameSite=Lax',
  'admin_session=; Path=/api/visit; Max-Age=0; Expires=Thu, 01 Jan 1970 00:00:00 GMT; HttpOnly; Secure; SameSite=Lax',
  'admin_session=; Path=/api/private-search; Max-Age=0; Expires=Thu, 01 Jan 1970 00:00:00 GMT; HttpOnly; Secure; SameSite=Lax',
];

export async function onRequestPost({ request, env }) {
  const info = await requireOwner(request, env);
  if (!info) return deny();
  const r = jsonResponse({ ok: true });
  for (const c of CLEAR_COOKIES) r.headers.append('Set-Cookie', c);
  return r;
}
