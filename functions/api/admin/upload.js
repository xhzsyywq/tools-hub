import { requireOwner, deny, turso, jsonResponse } from './_auth.js';
import { syncMaterialBackup } from './_backup.js';
import { normalizeTags } from './_tags.js';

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
  'epub',
]);

// 浏览器可能不提供类型或使用通用二进制类型；二者仍须通过下方魔数检查。
const MIME_BY_EXT = {
  pdf: ['application/pdf'],
  png: ['image/png'], jpg: ['image/jpeg'], jpeg: ['image/jpeg'],
  gif: ['image/gif'], webp: ['image/webp'],
  txt: ['text/plain'], md: ['text/markdown', 'text/plain'],
  csv: ['text/csv', 'text/plain', 'application/vnd.ms-excel'],
  doc: ['application/msword'], xls: ['application/vnd.ms-excel'],
  ppt: ['application/vnd.ms-powerpoint'],
  docx: ['application/vnd.openxmlformats-officedocument.wordprocessingml.document', 'application/zip'],
  xlsx: ['application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', 'application/zip'],
  pptx: ['application/vnd.openxmlformats-officedocument.presentationml.presentation', 'application/zip'],
  zip: ['application/zip', 'application/x-zip-compressed'],
  epub: ['application/epub+zip', 'application/zip'],
};

const EXECUTABLE_EXT = new Set([
  'html', 'htm', 'xhtml', 'svg', 'js', 'mjs', 'cjs', 'php', 'phtml', 'phar',
  'sh', 'bat', 'cmd', 'ps1', 'exe', 'dll', 'scr', 'com', 'jar', 'vbs',
  'py', 'rb', 'pl', 'cgi', 'asp', 'aspx', 'jsp', 'jspx',
]);

const MAX_BYTES = 25 * 1024 * 1024;
const QUOTA_KB = 5120 * 1024;
const GH_REPO = 'xhzsyywq/tools-hub';
const GH_DIR = 'public/materials';

function toBase64(bytes) {
  // 分块拼接，避免 25MB 文件一次性生成超长字符串导致内存/CPU 抖动
  const CHUNK = 0x8000;
  let out = '';
  for (let i = 0; i < bytes.length; i += CHUNK) {
    out += String.fromCharCode.apply(null, bytes.subarray(i, i + CHUNK));
  }
  return btoa(out);
}

const ascii = (u8) => String.fromCharCode(...u8);

// 按扩展名校验文件魔数/内容特征，避免仅凭扩展名放行伪装文件
function matchesMagic(ext, buf) {
  const b = buf.subarray(0, 16);
  const sw = (arr) => arr.every((v, i) => b[i] === v);
  switch (ext) {
    case 'pdf':
      return sw([0x25, 0x50, 0x44, 0x46, 0x2d]); // %PDF-
    case 'png':
      return sw([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
    case 'jpg':
    case 'jpeg':
      return sw([0xff, 0xd8, 0xff]);
    case 'gif':
      return sw([0x47, 0x49, 0x46, 0x38]); // GIF8
    case 'webp':
      return ascii(b.subarray(0, 4)) === 'RIFF' && ascii(b.subarray(8, 12)) === 'WEBP';
    case 'epub': {
      // EPUB 是 ZIP 容器：须 PK 本地文件头，且首部 mimetype 条目内容为 application/epub+zip
      // （规范要求 mimetype 为首个未压缩条目，故该字符串出现在文件头部）
      if (!sw([0x50, 0x4b, 0x03, 0x04])) return false;
      const head = ascii(buf.subarray(0, 2048));
      return head.includes('mimetype') && head.includes('application/epub+zip');
    }
    case 'zip':
    case 'docx':
    case 'xlsx':
    case 'pptx':
      return sw([0x50, 0x4b, 0x03, 0x04]) || sw([0x50, 0x4b, 0x05, 0x06]);
    case 'doc':
    case 'xls':
    case 'ppt':
      return sw([0xd0, 0xcf, 0x11, 0xe0, 0xa1, 0xb1, 0x1a, 0xe1]); // OLE2
    case 'txt':
    case 'md':
    case 'csv': {
      if (buf.includes(0x00)) return false;
      const head = new TextDecoder('utf-8').decode(buf.subarray(0, 512)).trimStart().toLowerCase();
      return !/^<(!doctype\s+html|html|script|svg|iframe|object)/.test(head);
    }
    default:
      return false;
  }
}

// 删除刚写入但未成功入库的 GitHub 文件；拿不到 sha 时先 GET 再删
async function rollbackGithubFile(env, name, knownSha) {
  const apiUrl = `https://api.github.com/repos/${GH_REPO}/contents/${GH_DIR}/${encodeURIComponent(name)}`;
  const authHeaders = {
    Authorization: 'Bearer ' + env.GITHUB_TOKEN,
    'User-Agent': 'sleepywhale',
  };
  try {
    let sha = knownSha;
    if (!sha) {
      const g = await fetch(apiUrl, { headers: authHeaders });
      if (!g.ok) return;
      const data = await g.json();
      sha = data && typeof data.sha === 'string' ? data.sha : null;
    }
    if (!sha) return;
    await fetch(apiUrl, {
      method: 'DELETE',
      headers: { ...authHeaders, 'Content-Type': 'application/json' },
      body: JSON.stringify({ message: '回滚未入库文件 ' + name, sha }),
    });
  } catch (e) {
    // 补偿失败交由对账任务兜底，不覆盖原始错误
  }
}

export async function onRequestPost({ request, env }) {
  try {
    // 先鉴权，再检查服务端配置，避免未授权请求探测配置状态
    if (!(await requireOwner(request, env))) return deny();
    if (!env.GITHUB_TOKEN || !env.TURSO_DATABASE_URL || !env.TURSO_AUTH_TOKEN) {
      return jsonResponse({ error: 'Internal server error' }, 500);
    }

    let fd;
    try {
      fd = await request.formData();
    } catch (e) {
      return jsonResponse({ error: 'invalid form data' }, 400);
    }

    const file = fd.get('file');
    if (!file || typeof file === 'string' || !file.name) {
      return jsonResponse({ error: 'missing file' }, 400);
    }
    if (file.size <= 0) {
      return jsonResponse({ error: 'file is empty' }, 400);
    }
    if (file.size > MAX_BYTES) {
      return jsonResponse({ error: 'file too large (max 25MB)' }, 400);
    }

    // 扩展名白名单；同时拒绝空段（如 "a..pdf"、尾部点）与路径分隔符
    const originalName = file.name;
    if (/[\\/]/.test(originalName)) return jsonResponse({ error: 'invalid file name' }, 400);
    const parts = originalName.toLowerCase().split('.');
    if (parts.length < 2 || parts.some((p) => p === '')) {
      return jsonResponse({ error: 'invalid file name' }, 400);
    }
    if (parts.slice(1, -1).some((part) => EXECUTABLE_EXT.has(part))) {
      return jsonResponse({ error: 'type not allowed' }, 400);
    }
    const ext = parts[parts.length - 1];
    if (!ALLOWED_EXT.has(ext)) return jsonResponse({ error: 'type not allowed' }, 400);
    const mime = String(file.type || '').toLowerCase().split(';', 1)[0].trim();
    if (mime && mime !== 'application/octet-stream' && !MIME_BY_EXT[ext].includes(mime)) {
      return jsonResponse({ error: 'type not allowed' }, 400);
    }

    const buf = new Uint8Array(await file.arrayBuffer());
    if (!matchesMagic(ext, buf)) {
      return jsonResponse({ error: 'type not allowed' }, 400);
    }

    // 标签规范化（服务端裁决）：超限直接 400 不存不截断，须在上传 GitHub 前拦截，避免孤儿文件。
    const tagResult = normalizeTags(fd.get('tags'));
    if (!tagResult.ok) {
      return jsonResponse({ error: tagResult.error }, 400);
    }
    const tags = tagResult.tags;

    const safeBase = originalName
      .replace(/\.[^.]+$/, '')
      .replace(/[^\w\-\u4e00-\u9fa5【】]/g, '_')
      .slice(0, 80);
    // 时间戳 + 随机段 + 清洗后的基名，避免同名/同毫秒冲突与路径注入
    const name = `${Date.now()}_${crypto.randomUUID().slice(0, 8)}_${safeBase}.${ext}`;
    const sizeKb = Math.max(1, Math.ceil(file.size / 1024));

    // 服务端去重（第二层）：同名（原始名/清洗基名与既有标题相同或以其结尾）且同大小的资料已存在时，
    // 未带 force=true 直接拒绝并提示，避免重复点击/重传产生第二份。前端已有确认框，
    // 站主确认后重发时带上 force=true 放行。已存在资料一律不删除、不改动。
    const wantForce = String(fd.get('force') || '').toLowerCase() === 'true';
    if (!wantForce) {
      const titleForDup = String(fd.get('title') || '').trim().replace(/[\u0000-\u001f\u007f]/g, '');
      const dupNames = [originalName, safeBase + '.' + ext, safeBase, titleForDup].filter(Boolean);
      const existing = await turso(env, 'SELECT title FROM materials WHERE size_kb = ? LIMIT 20', [sizeKb]);
      const hit = existing.find((r) => {
        const t = String(r.title || '');
        return dupNames.some((n) => t === n || t.endsWith('_' + n));
      });
      if (hit) {
        return jsonResponse({ error: 'duplicate material exists', duplicate: String(hit.title || '') }, 409);
      }
    }

    // 快速预检查：已超限时不再上传 GitHub；并发最终由条件 INSERT 保证
    const sum = await turso(env, 'SELECT COALESCE(SUM(size_kb), 0) kb FROM materials');
    const usedKb = Number((sum[0] && sum[0].kb) || 0);
    if (usedKb + sizeKb > QUOTA_KB) {
      return jsonResponse({ error: 'storage quota exceeded' }, 400);
    }

    const ghUrl = `https://api.github.com/repos/${GH_REPO}/contents/${GH_DIR}/${encodeURIComponent(name)}`;
    let gh;
    try {
      gh = await fetch(ghUrl, {
        method: 'PUT',
        headers: {
          Authorization: 'Bearer ' + env.GITHUB_TOKEN,
          'Content-Type': 'application/json',
          'User-Agent': 'sleepywhale',
        },
        body: JSON.stringify({ message: '上传资料 ' + name, content: toBase64(buf) }),
      });
    } catch (e) {
      // PUT 可能已在 GitHub 落盘（如响应超时），尝试按文件名回滚
      await rollbackGithubFile(env, name, null);
      return jsonResponse({ error: 'Internal server error' }, 500);
    }
    if (!gh.ok) return jsonResponse({ error: 'github ' + gh.status }, 502);

    const ghBody = await gh.json().catch(() => null);
    const fileSha = (ghBody && ghBody.content && ghBody.content.sha) || null;

    const rawTitle = String(fd.get('title') || '')
      .trim()
      .replace(/[\u0000-\u001f\u007f]/g, '');
    const fallbackTitle = (safeBase || 'file') + '.' + ext;
    const title = (rawTitle || fallbackTitle).slice(0, 200);
    const rawCat = String(fd.get('category') || '')
      .trim()
      .replace(/[\u0000-\u001f\u007f]/g, '');
    const cat = (rawCat || '未分类').slice(0, 60);

    let inserted = false;
    let insertedRow = null;
    try {
      const rows = await turso(
        env,
        `INSERT INTO materials(title,category,type,file_url,tags,size_kb)
         SELECT ?,?,?,?,?,?
         WHERE (SELECT COALESCE(SUM(size_kb),0) FROM materials) + ? <= ?
         RETURNING id,title,category,type,file_url,tags,size_kb,created_at`,
        [title, cat, ext, '/materials/' + name, tags, sizeKb, sizeKb, QUOTA_KB]
      );
      inserted = rows.length > 0;
      insertedRow = inserted ? rows[0] : null;
    } catch (e) {
      await rollbackGithubFile(env, name, fileSha);
      return jsonResponse({ error: 'Internal server error' }, 500);
    }

    if (!inserted) {
      // 并发导致条件写入未命中：删除刚上传的文件，避免产生孤儿文件
      await rollbackGithubFile(env, name, fileSha);
      return jsonResponse({ error: 'storage quota exceeded' }, 400);
    }

    // 任务 7 方案 A：主库写入成功后同步 upsert 到 Neon/TiDB 备份（只增改不删）。
    // 同步失败只记录不报错给访客，绝不回滚主上传结果；见 _backup.js。
    await syncMaterialBackup(env, insertedRow);

    return jsonResponse({ ok: true, file_url: '/materials/' + name });
  } catch (e) {
    return jsonResponse({ error: 'Internal server error' }, 500);
  }
}
