import { requireOwner, deny, turso, jsonResponse } from './_auth.js';

// 站主留言管理（单文件路由）：
//   GET  /api/admin/guestbook            返回最新 100 条（含 status 与 ip_hash 前 8 位掩码）
//   POST /api/admin/guestbook/approve    {id} pending → approved
//   POST /api/admin/guestbook/reject     {id} → rejected（软删）
//   POST /api/admin/guestbook/delete     {id} 硬删
// 全部经 requireOwner，未登录一律 403（deny）。动作由请求体 action 字段或 URL 尾段决定，
// 以兼容 Pages Functions 的文件路由（带后缀的子路径需对应文件，故用单文件 + 分发）。

const CREATE_TABLE_SQL = `CREATE TABLE IF NOT EXISTS guestbook (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  nickname TEXT NOT NULL DEFAULT '匿名访客',
  content TEXT NOT NULL,
  ip_hash TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','approved','rejected')),
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
)`;

async function ensureTable(env) {
  await turso(env, CREATE_TABLE_SQL);
  await turso(env, 'CREATE INDEX IF NOT EXISTS idx_gb_status_created ON guestbook(status, created_at DESC)');
  await turso(env, 'CREATE INDEX IF NOT EXISTS idx_gb_ip_created ON guestbook(ip_hash, created_at DESC)');
}

const ACTIONS = {
  approve: "UPDATE guestbook SET status = 'approved' WHERE id = ? RETURNING id",
  reject: "UPDATE guestbook SET status = 'rejected' WHERE id = ? RETURNING id",
  delete: 'DELETE FROM guestbook WHERE id = ? RETURNING id',
};

export async function onRequestGet({ request, env }) {
  try {
    if (!(await requireOwner(request, env))) return deny();
    await ensureTable(env);
    const rows = await turso(
      env,
      'SELECT id, nickname, content, ip_hash, status, created_at FROM guestbook ORDER BY created_at DESC, id DESC LIMIT 100'
    );
    // ip_hash 只回前 8 位掩码，便于站主排查刷屏源，又不暴露完整哈希。
    const masked = rows.map((r) => ({
      id: r.id,
      nickname: r.nickname,
      content: r.content,
      ip_hash_masked: r.ip_hash ? String(r.ip_hash).slice(0, 8) : '',
      status: r.status,
      created_at: r.created_at,
    }));
    return jsonResponse(masked);
  } catch (e) {
    return jsonResponse({ error: 'Internal server error' }, 500);
  }
}

export async function onRequestPost({ request, env }) {
  try {
    if (!(await requireOwner(request, env))) return deny();
    let body;
    try {
      body = await request.json();
    } catch (e) {
      return jsonResponse({ error: 'invalid json' }, 400);
    }
    // 动作优先取请求体 action 字段，其次取 URL 尾段（兼容将来带后缀文件路由）。
    const fromUrl = new URL(request.url).pathname.split('/').filter(Boolean).pop();
    const action = (body && typeof body.action === 'string' && body.action) || fromUrl;
    const sql = ACTIONS[action];
    if (!sql) return jsonResponse({ error: 'not found' }, 404);
    const id = body && body.id;
    // id 必须为正整数（拒绝字符串/小数/负数等一切非整数形态）。
    if (!Number.isInteger(id) || id <= 0) {
      return jsonResponse({ error: 'invalid id' }, 400);
    }
    await ensureTable(env);
    const rows = await turso(env, sql, [id]);
    if (!rows.length) {
      return jsonResponse({ error: 'not found' }, 404);
    }
    return jsonResponse({ ok: true, id });
  } catch (e) {
    return jsonResponse({ error: 'Internal server error' }, 500);
  }
}
