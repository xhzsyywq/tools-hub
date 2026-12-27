import { requireOwner, deny, turso, jsonResponse } from './_auth.js';

// 本表与索引由 docs/DEEPSEEK.md 第五部分 SQL 初始化（归档原文 docs/archive/guestbook-schema.sql），不改资料表或备份。
// 站主 2026-12-27 直接要求：仅鉴权后台返回原始 IP 与 Cloudflare 地理位置；公开接口不返回这些字段。
// 索引补建（Mousa 已批准、先查后建幂等）：本接口是站主打开留言后台的高频触发点，查询前先幂等确保
// created_at 三条索引存在（IF NOT EXISTS，已存在即空操作）。含全局日计数无覆盖的 guestbook(created_at) 条；
// category 索引不建（无现行服务端过滤查询）。Neon/TiDB 无凭据路径不由此执行，待 Mousa 控制台按
// idx_mb_created 语句执行，不声称已执行。
const INDEX_ENSURES = [
  'CREATE INDEX IF NOT EXISTS idx_gb_created ON guestbook(created_at DESC)',
  'CREATE INDEX IF NOT EXISTS idx_materials_created ON materials(created_at DESC)',
  'CREATE INDEX IF NOT EXISTS idx_gb_internal_created ON guestbook_internal(created_at DESC)',
];
async function ensureIndexes(env) {
  for (const sql of INDEX_ENSURES) {
    try { await turso(env, sql, []); } catch (_) { /* 单条失败只跳过，不阻断列表 */ }
  }
}
export async function onRequestGet({ request, env }) {
  try {
    if (!(await requireOwner(request, env))) return deny();
    await ensureIndexes(env);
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
