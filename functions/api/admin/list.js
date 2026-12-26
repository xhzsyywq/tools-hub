import { requireOwner, deny, turso, jsonResponse } from './_auth.js';

export async function onRequestGet({ request, env }) {
  try {
    if (!(await requireOwner(request, env))) return deny();
    const rows = await turso(
      env,
      'SELECT id,title,category,type,file_url,tags,size_kb,created_at FROM materials ORDER BY id DESC LIMIT 100'
    );
    return jsonResponse(rows);
  } catch (e) {
    return jsonResponse({ error: 'Internal server error' }, 500);
  }
}
