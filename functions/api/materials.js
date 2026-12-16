// Cloudflare Pages Functions: GET /api/materials
// 环境变量（Pages 项目 Settings -> Variables and Secrets）：
//   TURSO_DATABASE_URL  libsql://<db>.turso.io
//   TURSO_AUTH_TOKEN    Turso 数据库 token（密钥，只在控制台填）
//   TURSO_READONLY_TOKEN  可选，仅供公开只读接口使用的只读 token（未配置时回退 TURSO_AUTH_TOKEN）

const SQL =
  'SELECT id,title,category,type,file_url,tags,size_kb,created_at FROM materials ORDER BY created_at DESC LIMIT 100';

function json(data, status = 200) {
  return new Response(JSON.stringify(data), {
    status,
    headers: {
      'content-type': 'application/json; charset=utf-8',
      'Cache-Control': 'no-store',
      'X-Content-Type-Options': 'nosniff',
    },
  });
}

export async function onRequestGet({ env }) {
  const url = env.TURSO_DATABASE_URL;
  const token = env.TURSO_READONLY_TOKEN || env.TURSO_AUTH_TOKEN;
  if (!url || !token) return json([]);
  try {
    const base = url.replace(/^libsql:\/\//, 'https://').replace(/\/$/, '');
    const res = await fetch(base + '/v2/pipeline', {
      method: 'POST',
      headers: {
        authorization: 'Bearer ' + token,
        'content-type': 'application/json',
      },
      body: JSON.stringify({
        requests: [
          { type: 'execute', stmt: { sql: SQL } },
          { type: 'close' },
        ],
      }),
    });
    if (!res.ok) throw new Error('turso http ' + res.status);
    const data = await res.json();
    const result =
      data.results && data.results[0] && data.results[0].response && data.results[0].response.result;
    if (!result) throw new Error('unexpected turso response');
    const cols = result.cols.map((c) => c.name);
    const rows = (result.rows || []).map((row) => {
      const obj = {};
      row.forEach((cell, i) => {
        obj[cols[i]] = cell && cell.type !== 'null' ? cell.value : null;
      });
      return obj;
    });
    return json(rows);
  } catch (e) {
    return json({ error: 'Internal server error' }, 500);
  }
}
