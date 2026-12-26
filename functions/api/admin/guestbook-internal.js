// GET /api/admin/guestbook-internal — 站内留言只读列表（登录后台专用，访客读不到）。
// POST /api/admin/guestbook-internal {id} — 按 id 真删一行（处理完删除，无状态列）。
// 复用 requireOwner/deny：未登录返回与现有管理口一致的 403 {error:'forbidden'}。
// 本口为站内留言唯一读取路径：返回含 client_ip 明文与详细地理（站长完全可见定版），
// 公开接口永不读取 guestbook_internal 表。只读口在表未建时先幂等建表再返回空列表，不 500。
import { requireOwner, deny, turso, jsonResponse } from './_auth.js';
import { ensureInternalTable } from '../guestbook.js';

export async function onRequestGet({ request, env }) {
  try {
    if (!(await requireOwner(request, env))) return deny();
    await ensureInternalTable(env);
    const rows = await turso(env,
      'SELECT id, nickname, content, client_ip, geo_country, geo_region, geo_city, sent_day, created_at FROM guestbook_internal ORDER BY created_at DESC, id DESC LIMIT 100'
    );
    return jsonResponse(rows);
  } catch (e) {
    return jsonResponse({ error: 'Internal server error' }, 500);
  }
}

export async function onRequestPost({ request, env }) {
  try {
    if (!(await requireOwner(request, env))) return deny();
    let body;
    try { body = await request.json(); } catch (e) { return jsonResponse({ error: 'invalid json' }, 400); }
    const id = body && body.id;
    if (!Number.isSafeInteger(id) || id <= 0) return jsonResponse({ error: 'not found' }, 404);
    await ensureInternalTable(env);
    const rows = await turso(env, 'DELETE FROM guestbook_internal WHERE id = ? RETURNING id', [id]);
    if (!rows.length) return jsonResponse({ error: 'not found' }, 404);
    return jsonResponse({ ok: true, id });
  } catch (e) {
    return jsonResponse({ error: 'Internal server error' }, 500);
  }
}
