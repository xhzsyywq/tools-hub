// POST /api/admin/material-tags — 改存量资料标签（独立小接口，定版第 5 项）。
// 请求 JSON {"id":123,"tags":"片段阅读,花生"}；服务端规范化后只更新 Turso 主库 tags 列，
// 成功后整行 upsert 同步 Neon/TiDB 备份（_backup.js）。未登录 403；任何校验/未找到错误均不改数据。
import { requireOwner, deny, turso, jsonResponse } from './_auth.js';
import { syncMaterialBackup } from './_backup.js';
import { normalizeTags } from './_tags.js';

export async function onRequestPost({ request, env }) {
  try {
    if (!(await requireOwner(request, env))) return deny();

    let body;
    try {
      body = await request.json();
    } catch (e) {
      return jsonResponse({ error: 'invalid json' }, 400);
    }
    const id = Number(body && body.id);
    if (!Number.isSafeInteger(id) || id <= 0) {
      return jsonResponse({ error: 'invalid id' }, 400);
    }
    if (typeof (body && body.tags) !== 'string') {
      return jsonResponse({ error: 'invalid tags' }, 400);
    }
    const tagResult = normalizeTags(body.tags);
    if (!tagResult.ok) {
      return jsonResponse({ error: tagResult.error }, 400);
    }

    const rows = await turso(
      env,
      `UPDATE materials SET tags = ? WHERE id = ?
       RETURNING id,title,category,type,file_url,tags,size_kb,created_at`,
      [tagResult.tags, id]
    );
    if (!rows.length) {
      return jsonResponse({ error: 'material not found' }, 404);
    }

    await syncMaterialBackup(env, rows[0]);
    return jsonResponse({ ok: true, id, tags: tagResult.tags });
  } catch (e) {
    return jsonResponse({ error: 'Internal server error' }, 500);
  }
}
