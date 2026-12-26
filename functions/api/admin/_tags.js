// 标签规范化（服务端唯一裁决方）：上传与存量改标签共用同一套规则。
// 规则定版（Mousa 03:31）：全角逗号转半角、trim（含全角空格）、去空段、
// 拉丁小写折叠去重（保留首次出现）、剔除控制字符；单标签 ≤20 码点、
// 每条 ≤8 个、整串 ≤200 码点，超限明确报错不存不截断；空存空串。
export const TAG_LIMITS = { single: 20, count: 8, total: 200 };

const CONTROL_RE = /[\u0000-\u001f\u007f]/g;

function codePointLen(s) {
  return [...s].length;
}

// 返回 { ok:true, tags: 规范化整串 } 或 { ok:false, error: 'tags ...' }（错误文案供前端分型提示）。
export function normalizeTags(raw) {
  const text = String(raw ?? '')
    .replace(/，/g, ',')
    .replace(CONTROL_RE, '');
  const seen = new Set();
  const tags = [];
  for (const part of text.split(',')) {
    const trimmed = part.replace(/^[\s\u3000]+|[\s\u3000]+$/g, '');
    if (!trimmed) continue;
    if (codePointLen(trimmed) > TAG_LIMITS.single) {
      return { ok: false, error: 'tag too long (max 20 characters per tag)' };
    }
    const folded = trimmed.toLowerCase();
    if (seen.has(folded)) continue;
    seen.add(folded);
    tags.push(folded);
  }
  if (tags.length > TAG_LIMITS.count) {
    return { ok: false, error: 'too many tags (max 8)' };
  }
  const joined = tags.join(',');
  if (codePointLen(joined) > TAG_LIMITS.total) {
    return { ok: false, error: 'tags too long (max 200 characters)' };
  }
  return { ok: true, tags: joined };
}
