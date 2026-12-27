import { loadMaterials } from './_materials.js';

const SITE = 'https://tools.sleepywhale.loc.cc';
const CHANNEL_TITLE = 'sleepywhale · Mousa 的酒馆 | 学习资料';
const CHANNEL_DESCRIPTION = 'sleepywhale 收录的学习资料。';

export function xmlEscape(value) {
  return String(value ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&apos;');
}

function absoluteItemUrl(value) {
  // 只允许站内路径：相对路径须以 /materials/ 开头（与 public/home.js 的
  // file_url 白名单正则一致）；绝对 URL 仅同域 SITE 时取其 pathname。
  // 外站、协议相对、javascript: 等一律回退到首页，避免 feed 链接外跳。
  if (!value) return SITE + '/';
  try {
    const raw = String(value).trim();
    if (!raw) return SITE + '/';
    if (/^\/materials\/[A-Za-z0-9._\-%\u4e00-\u9fa5【】]+$/.test(raw)) {
      return new URL(raw, SITE + '/').href;
    }
    const url = new URL(raw, SITE + '/');
    if (url.origin !== SITE) return SITE + '/';
    if (!/^\/materials\/[A-Za-z0-9._\-%\u4e00-\u9fa5【】]+$/.test(url.pathname)) return SITE + '/';
    return url.href;
  } catch (_) {
    return SITE + '/';
  }
}

function pubDate(value) {
  if (value === null || value === undefined || value === '') return '';
  const date = new Date(value);
  if (!Number.isFinite(date.getTime())) return '';
  return `<pubDate>${xmlEscape(date.toUTCString())}</pubDate>`;
}

export function buildFeed(rows) {
  const items = rows.map((row) => {
    const title = row.title || '未命名资料';
    const link = absoluteItemUrl(row.file_url);
    const details = [row.category, row.type, row.tags]
      .filter(value => value !== null && value !== undefined && String(value).trim() !== '')
      .map(value => String(value).trim());
    const description = details.join(' · ');
    const guid = row.id !== null && row.id !== undefined && String(row.id) !== ''
      ? `${SITE}/?material=${encodeURIComponent(String(row.id))}`
      : link;
    return [
      '<item>',
      `<title>${xmlEscape(title)}</title>`,
      `<link>${xmlEscape(link)}</link>`,
      `<guid isPermaLink="false">${xmlEscape(guid)}</guid>`,
      `<description>${xmlEscape(description)}</description>`,
      pubDate(row.created_at),
      '</item>'
    ].filter(Boolean).join('\n');
  }).join('\n');

  return `<?xml version="1.0" encoding="UTF-8"?>\n` +
    `<rss version="2.0"><channel>\n` +
    `<title>${xmlEscape(CHANNEL_TITLE)}</title>\n` +
    `<link>${xmlEscape(SITE + '/')}</link>\n` +
    `<description>${xmlEscape(CHANNEL_DESCRIPTION)}</description>\n` +
    `<language>zh-CN</language>\n` +
    items + '\n' +
    '</channel></rss>\n';
}

export async function onRequestGet({ env }) {
  const result = await loadMaterials(env);
  if (result.error) {
    return new Response('RSS feed temporarily unavailable.\n', {
      status: 500,
      headers: {
        'content-type': 'text/plain; charset=utf-8',
        'Cache-Control': 'no-store',
        'X-Content-Type-Options': 'nosniff'
      }
    });
  }

  return new Response(buildFeed(result.rows), {
    status: 200,
    headers: {
      'content-type': 'application/rss+xml; charset=utf-8',
      'Cache-Control': 'no-store',
      'X-Content-Type-Options': 'nosniff',
      'X-Materials-Source': result.source
    }
  });
}
