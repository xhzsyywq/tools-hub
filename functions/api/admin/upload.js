import { requireOwner, deny, turso } from './_auth.js';

// 仅允许白名单内的纯数据类扩展名，统一小写
const ALLOWED_EXT = new Set([
  'pdf',
  'png',
  'jpg',
  'jpeg',
  'gif',
  'webp',
  'txt',
  'md',
  'csv',
  'doc',
  'docx',
  'ppt',
  'pptx',
  'xls',
  'xlsx',
  'zip',
]);

const MAX_BYTES = 25 * 1024 * 1024;
const QUOTA_KB = 5120 * 1024;

function json(data, status = 200) {
  return new Response(JSON.stringify(data), {
    status,
    headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' },
  });
}

function toBase64(bytes) {
  // 分块拼接，避免 25MB 文件一次性生成超长字符串导致内存/CPU 抖动
  const CHUNK = 0x8000;
  let out = '';
  for (let i = 0; i < bytes.length; i += CHUNK) {
    out += String.fromCharCode.apply(null, bytes.subarray(i, i + CHUNK));
  }
  return btoa(out);
}

export async function onRequestPost({ request, env }) {
  try {
    if (!env.GITHUB_TOKEN || !env.TURSO_DATABASE_URL || !env.TURSO_AUTH_TOKEN) {
      return json({ error: 'server not configured' }, 500);
    }
    if (!(await requireOwner(request, env))) return deny();

    let fd;
    try {
      fd = await request.formData();
    } catch (e) {
      return json({ error: 'invalid form data' }, 400);
    }

    const file = fd.get('file');
    if (!file || typeof file === 'string' || !file.name) {
      return json({ error: 'missing file' }, 400);
    }
    if (file.size <= 0 || file.size > MAX_BYTES) {
      return json({ error: 'file too large (max 25MB)' }, 400);
    }

    // 白名单 + 拒绝多段扩展名（如 a.html.pdf / a.xhtml）
    const originalName = file.name;
    if (/[\\/]/.test(originalName)) return json({ error: 'invalid file name' }, 400);
    const parts = originalName.toLowerCase().split('.');
    if (parts.length < 2 || parts.some((p) => p === '')) {
      return json({ error: 'invalid file name' }, 400);
    }
    const ext = parts[parts.length - 1];
    if (!ALLOWED_EXT.has(ext)) return json({ error: 'type not allowed' }, 400);

    // 上传前做服务端配额校验
    const sum = await turso(env, 'SELECT COALESCE(SUM(size_kb), 0) kb FROM materials');
    const usedKb = Number((sum[0] && sum[0].kb) || 0);
    if (usedKb + Math.round(file.size / 1024) > QUOTA_KB) {
      return json({ error: 'storage quota exceeded' }, 400);
    }

    const safeBase = originalName
      .replace(/\.[^.]+$/, '')
      .replace(/[^\w\-\u4e00-\u9fa5【】]/g, '_')
      .slice(0, 80);
    const name = Date.now() + '_' + safeBase + '.' + ext;

    const buf = new Uint8Array(await file.arrayBuffer());
    const gh = await fetch(
      `https://api.github.com/repos/xhzsyywq/tools-hub/contents/public/materials/${encodeURIComponent(name)}`,
      {
        method: 'PUT',
        headers: {
          Authorization: 'Bearer ' + env.GITHUB_TOKEN,
          'Content-Type': 'application/json',
          'User-Agent': 'sleepywhale',
        },
        body: JSON.stringify({ message: '上传资料 ' + name, content: toBase64(buf) }),
      }
    );
    if (!gh.ok) return json({ error: 'github ' + gh.status }, 502);

    const rawTitle = String(fd.get('title') || name).trim();
    const title = (rawTitle || name).slice(0, 200);
    const rawCat = String(fd.get('category') || '未分类').trim();
    const cat = (rawCat || '未分类').slice(0, 60);

    await turso(env, 'INSERT INTO materials(title,category,type,file_url,tags,size_kb) VALUES(?,?,?,?,?,?)', [
      title,
      cat,
      ext,
      '/materials/' + name,
      '',
      Math.round(file.size / 1024),
    ]);
    return json({ ok: true, file_url: '/materials/' + name });
  } catch (e) {
    return json({ error: 'Internal server error' }, 500);
  }
}
