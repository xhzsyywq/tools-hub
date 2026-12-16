// 兜底 API 路由：未匹配的 /api/* 返回 JSON 404，避免回退为 200 首页 HTML
export async function onRequest() {
  return new Response(JSON.stringify({ error: 'not found' }), {
    status: 404,
    headers: {
      'Content-Type': 'application/json; charset=utf-8',
      'Cache-Control': 'no-store',
      'X-Content-Type-Options': 'nosniff',
    },
  });
}
