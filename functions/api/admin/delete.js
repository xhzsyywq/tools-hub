// POST /api/admin/delete {ids:[2,3,4]} — 站主 Google 登录
import { requireOwner, deny, jsonResponse, turso } from './_auth.js';

const GH_REPO = 'xhzsyywq/tools-hub';
const GH_DIR = 'public/materials';

async function neonDelete(env, ids) {
  const conn = env.NEON_DATABASE_URL;
  const host = new URL(conn).hostname.replace('-pooler', '');
  const r = await fetch(`https://${host}/sql`, { method: 'POST',
    headers: { 'Neon-Connection-String': conn, 'content-type': 'application/json' },
    body: JSON.stringify({ query: `DELETE FROM materials_backup WHERE id IN (${ids.join(',')}) RETURNING id`, params: [] }) });
  if (!r.ok) throw new Error('neon ' + r.status);
  const d = await r.json();
  return Array.isArray(d.rows) ? d.rows.length : -1;
}
async function tidbDelete(env, ids) {
  const u = new URL(env.TIDB_DATABASE_URL);
  const db = decodeURIComponent(u.pathname.slice(1) || 'test');
  const auth = btoa(decodeURIComponent(u.username) + ':' + decodeURIComponent(u.password));
  const r = await fetch(`https://http-${u.hostname}/v1beta/sql`, { method: 'POST',
    headers: { authorization: 'Basic ' + auth, 'content-type': 'application/json', 'TiDB-Database': db },
    body: JSON.stringify({ database: db, query: `DELETE FROM materials_backup WHERE id IN (${ids.join(',')})` }) });
  if (!r.ok) throw new Error('tidb ' + r.status);
  const d = await r.json();
  return d.rowsAffected ?? -1;
}

// 删除 GitHub 上的文件本体（仅 /materials/ 站内路径，文件名取末段防穿越）。
// 文件不存在（404）视为已删；其它失败返回 false 供前端提示核对，不回滚已删的数据库记录。
async function deleteGithubFile(env, fileUrl) {
  const m = String(fileUrl || '').match(/^\/materials\/([^/]+)$/);
  if (!m || !env.GITHUB_TOKEN) return false;
  const name = decodeURIComponent(m[1]);
  const apiUrl = `https://api.github.com/repos/${GH_REPO}/contents/${GH_DIR}/${encodeURIComponent(name)}`;
  const authHeaders = { Authorization: 'Bearer ' + env.GITHUB_TOKEN, 'User-Agent': 'sleepywhale' };
  const g = await fetch(apiUrl, { headers: authHeaders });
  if (g.status === 404) return true;
  if (!g.ok) return false;
  const data = await g.json().catch(() => null);
  const sha = data && typeof data.sha === 'string' ? data.sha : null;
  if (!sha) return false;
  const d = await fetch(apiUrl, {
    method: 'DELETE',
    headers: { ...authHeaders, 'Content-Type': 'application/json' },
    body: JSON.stringify({ message: '删除资料文件 ' + name, sha }),
  });
  return d.ok;
}

export async function onRequestPost({ env, request }) {
  try {
    if (!(await requireOwner(request, env))) return deny();
    let ids;
    try { ids = (await request.json()).ids; } catch { return jsonResponse({ error: 'bad json' }, 400); }
    if (!Array.isArray(ids) || !ids.length || ids.length > 50 || !ids.every(i => Number.isSafeInteger(i) && i > 0))
      return jsonResponse({ error: 'bad ids' }, 400);
    const out = {};
    // 先查待删行，拿到 file_url 以便主库删成功后同步删文件本体（旧实现只删三库记录、留孤儿文件）。
    let fileUrls = [];
    try {
      const rows = await turso(env, `SELECT id,file_url FROM materials WHERE id IN (${ids.join(',')})`);
      fileUrls = rows.map((r) => r.file_url).filter(Boolean);
    } catch (e) { fileUrls = []; }
    // 删除顺序定版：主库 Turso 成功后才删文件本体与 Neon/TiDB 备份；主库失败一律跳过三者。
    // 待补偿标记只在返回体（pending_compensation:true + backup_deleted:false + turso:'error'），
    // 不写库、不新建表、不复用 backup_sync_failures（主库未删时三源一致、无分歧，用户重试即可）。
    // 错误信息统一脱敏：只返回固定字面量，不向客户端透传内部异常 message/堆栈/连接信息。
    try { await turso(env, `DELETE FROM materials WHERE id IN (${ids.join(',')})`); out.turso = 'ok'; }
    catch (e) { out.turso = 'error'; }
    if (out.turso !== 'ok') {
      out.pending_compensation = true;
      out.backup_deleted = false;
      out.file_deleted = false;
      out.neon_deleted = 0;
      out.tidb_deleted = 0;
      out.neon = 'skipped';
      out.tidb = 'skipped';
      return jsonResponse(out);
    }
    let allOk = true;
    for (const url of fileUrls) {
      try { if (!(await deleteGithubFile(env, url))) allOk = false; }
      catch (e) { allOk = false; }
    }
    out.file_deleted = allOk;
    try { out.neon_deleted = await neonDelete(env, ids); } catch (e) { out.neon = 'error'; }
    try { out.tidb_deleted = await tidbDelete(env, ids); } catch (e) { out.tidb = 'error'; }
    out.backup_deleted = !(out.neon === 'error' || out.tidb === 'error');
    out.pending_compensation = !out.backup_deleted;
    return jsonResponse(out);
  } catch (e) {
    return jsonResponse({ error: 'Internal server error' }, 500);
  }
}
