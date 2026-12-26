import { requireOwner, deny, turso, jsonResponse } from './_auth.js';

// 本表与索引由 docs/DEEPSEEK.md 第五部分 SQL 初始化（归档原文 docs/archive/guestbook-schema.sql），不改资料表或备份。
// 站主 2026-12-27 直接要求：仅鉴权后台返回原始 IP 与 Cloudflare 地理位置；公开接口不返回这些字段。
export async function onRequestGet({ request, env }) {
  try {
    if (!(await requireOwner(request, env))) return deny();
    const rows = await turso(env,
      'SELECT id, nickname, content, client_ip, geo_country, geo_region, geo_city, status, created_at FROM guestbook ORDER BY created_at DESC, id DESC LIMIT 100'
    );
    return jsonResponse(rows);
  } catch (e) {
    return jsonResponse({ error: 'Internal server error' }, 500);
  }
}

const ACTIONS = Object.freeze({
  approve: "UPDATE guestbook SET status = 'approved' WHERE id = ? AND status = 'pending' RETURNING id",
  reject: "UPDATE guestbook SET status = 'rejected' WHERE id = ? RETURNING id",
  delete: 'DELETE FROM guestbook WHERE id = ? RETURNING id',
});

export async function performGuestbookAction(request, env, action) {
  try {
    if (!(await requireOwner(request, env))) return deny();
    if (!Object.hasOwn(ACTIONS, action)) return jsonResponse({ error: 'not found' }, 404);
    let body;
    try { body = await request.json(); } catch (e) { return jsonResponse({ error: 'invalid json' }, 400); }
    const id = body && body.id;
    if (!Number.isSafeInteger(id) || id <= 0) return jsonResponse({ error: 'not found' }, 404);
    const rows = await turso(env, ACTIONS[action], [id]);
    if (!rows.length) return jsonResponse({ error: 'not found' }, 404);
    return jsonResponse({ ok: true, id });
  } catch (e) {
    return jsonResponse({ error: 'Internal server error' }, 500);
  }
}
