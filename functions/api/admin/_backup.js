// 资料备份同步：主库（Turso）写入成功后，把同一行 upsert 到 Neon / TiDB 的
// materials_backup 镜像表，供 /api/materials 的 fallback 读取。
//
// 约束（任务 7 方案 A）：
// - 只增改不删：仅 INSERT ... ON CONFLICT / ON DUPLICATE KEY UPDATE，绝不删除镜像行。
//   删除同步需站主确认后另行实现，本模块不提供任何删除路径。
// - 同步失败不能拖垮主上传：本模块永不抛错，失败仅 console.error 记录
//   （来源 + 主库 id + 错误信息，不记录连接串等密钥），调用方照常返回成功。
// - 密钥只从 Cloudflare 环境变量读取（NEON_DATABASE_URL / TIDB_DATABASE_URL），不硬编码。
// - Neon 走 HTTP 参数绑定（params）；TiDB Serverless HTTP 驱动无服务端绑定，
//   驱动本身也是客户端格式化后发送 {query}，故按其官方转义规则逐值转义拼接，
//   所有外部文本（标题/分类/路径等）都经 mysqlLiteral() 处理，数字经数值校验。

function toInt(value) {
  const n = Number(value);
  return Number.isFinite(n) ? Math.trunc(n) : null;
}

function textOrNull(value) {
  if (value === null || value === undefined) return null;
  return String(value);
}

// 与 TiDB serverless 驱动 format.ts 相同的转义规则（MySQL 字符串字面量）。
function mysqlQuote(text) {
  const escaped = String(text).replace(/[\0\b\n\r\t\x1a\\"']/g, (ch) => {
    switch (ch) {
      case '"': return '\\"';
      case "'": return "\\'";
      case '\n': return '\\n';
      case '\r': return '\\r';
      case '\t': return '\\t';
      case '\\': return '\\\\';
      case '\0': return '\\0';
      case '\b': return '\\b';
      case '\x1a': return '\\Z';
      default: return '';
    }
  });
  return "'" + escaped + "'";
}

function mysqlLiteral(value) {
  if (value === null || value === undefined) return 'NULL';
  if (typeof value === 'number') {
    if (!Number.isFinite(value)) throw new Error('non-finite numeric value');
    return String(value);
  }
  return mysqlQuote(String(value));
}

// 归一化一行主库记录；created_at 缺失时不写该列，让镜像表默认值生效。
function normalizeRow(row) {
  const id = toInt(row && row.id);
  if (id === null) throw new Error('backup row missing id');
  const sizeKb = toInt(row.size_kb);
  const createdAt = textOrNull(row.created_at);
  const normalized = {
    id,
    title: textOrNull(row.title),
    category: textOrNull(row.category),
    type: textOrNull(row.type),
    file_url: textOrNull(row.file_url),
    tags: textOrNull(row.tags) ?? '',
    size_kb: sizeKb,
    hasCreatedAt: createdAt !== null && createdAt !== '',
    created_at: createdAt,
  };
  return normalized;
}

async function neonUpsert(env, row) {
  const conn = env.NEON_DATABASE_URL;
  if (!conn) throw new Error('neon unconfigured');
  const host = new URL(conn).hostname.replace('-pooler', '');
  const cols = ['id', 'title', 'category', 'type', 'file_url', 'tags', 'size_kb'];
  const params = [row.id, row.title, row.category, row.type, row.file_url, row.tags, row.size_kb];
  if (row.hasCreatedAt) {
    cols.push('created_at');
    params.push(row.created_at);
  }
  const placeholders = cols.map((_, i) => '$' + (i + 1)).join(',');
  const updates = cols
    .filter((c) => c !== 'id')
    .map((c) => `${c}=EXCLUDED.${c}`)
    .join(',');
  const query =
    `INSERT INTO materials_backup(${cols.join(',')}) VALUES(${placeholders}) ` +
    `ON CONFLICT (id) DO UPDATE SET ${updates} RETURNING id`;
  const res = await fetch(`https://${host}/sql`, {
    method: 'POST',
    headers: { 'Neon-Connection-String': conn, 'content-type': 'application/json' },
    body: JSON.stringify({ query, params }),
  });
  if (!res.ok) throw new Error('neon ' + res.status);
  const data = await res.json().catch(() => null);
  if (!data || !Array.isArray(data.rows) || data.rows.length !== 1) {
    throw new Error('neon shape');
  }
}

async function tidbUpsert(env, row) {
  const conn = env.TIDB_DATABASE_URL;
  if (!conn) throw new Error('tidb unconfigured');
  const u = new URL(conn);
  const db = (u.pathname || '/test').slice(1) || 'test';
  const auth = btoa(decodeURIComponent(u.username) + ':' + decodeURIComponent(u.password));
  const cols = ['id', 'title', 'category', 'type', 'file_url', 'tags', 'size_kb'];
  const values = [row.id, row.title, row.category, row.type, row.file_url, row.tags, row.size_kb];
  if (row.hasCreatedAt) {
    cols.push('created_at');
    values.push(row.created_at);
  }
  const updates = cols
    .filter((c) => c !== 'id')
    .map((c) => `${c}=VALUES(${c})`)
    .join(',');
  const query =
    `INSERT INTO materials_backup(${cols.join(',')}) VALUES(${values.map(mysqlLiteral).join(',')}) ` +
    `ON DUPLICATE KEY UPDATE ${updates}`;
  const res = await fetch(`https://http-${u.hostname}/v1beta/sql`, {
    method: 'POST',
    headers: {
      authorization: 'Basic ' + auth,
      'content-type': 'application/json',
      'TiDB-Database': db,
    },
    body: JSON.stringify({ database: db, query }),
  });
  if (!res.ok) throw new Error('tidb ' + res.status);
}

// 主上传成功后调用：并行同步两个备份源。永不抛错，失败只记录日志。
// 返回简要结果供调用方日志/测试使用，调用方不得因失败改变给访客的响应。
export async function syncMaterialBackup(env, row) {
  const summary = { neon: 'skipped', tidb: 'skipped' };
  let normalized;
  try {
    normalized = normalizeRow(row || {});
  } catch (e) {
    console.error('backup sync skipped: invalid row ' + (e && e.message ? e.message : 'unknown'));
    return summary;
  }
  const jobs = [];
  if (env && env.NEON_DATABASE_URL) jobs.push(['neon', neonUpsert(env, normalized)]);
  else console.error(`backup sync skipped source=neon id=${normalized.id} err=unconfigured`);
  if (env && env.TIDB_DATABASE_URL) jobs.push(['tidb', tidbUpsert(env, normalized)]);
  else console.error(`backup sync skipped source=tidb id=${normalized.id} err=unconfigured`);

  const results = await Promise.allSettled(jobs.map(([, p]) => p));
  results.forEach((result, i) => {
    const source = jobs[i][0];
    if (result.status === 'fulfilled') {
      summary[source] = 'ok';
    } else {
      summary[source] = 'failed';
      const msg = result.reason && result.reason.message ? result.reason.message : 'unknown';
      console.error(`backup sync failed source=${source} id=${normalized.id} err=${msg}`);
    }
  });
  return summary;
}
