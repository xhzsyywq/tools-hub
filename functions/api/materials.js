import { loadMaterials } from '../_materials.js';

function json(data, status = 200, source = '') {
  return new Response(JSON.stringify(data), {
    status,
    headers: {
      'content-type': 'application/json; charset=utf-8',
      'Cache-Control': 'no-store',
      'X-Content-Type-Options': 'nosniff',
      'X-Materials-Source': source
    }
  });
}

export async function onRequestGet({ env, request }) {
  const forced = new URL(request.url).searchParams.get('source') || '';
  const result = await loadMaterials(env, forced);
  if (result.error) return json({ error: 'Internal server error' }, 500, result.source);
  return json(result.rows, 200, result.source);
}
