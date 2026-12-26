function countText(text) {
  const value = String(text);
  const words = value.match(/[A-Za-z]+(?:'[A-Za-z]+)?/g);
  return {
    total: [...value].length,
    noSpace: [...value.replace(/\s/g, '')].length,
    bytes: new TextEncoder().encode(value).length,
    han: (value.match(/[\u3400-\u4dbf\u4e00-\u9fff]/g) || []).length,
    words: words ? words.length : 0,
    lines: value.length === 0 ? 0 : value.split('\n').length
  };
}

function base64Encode(text) {
  const bytes = new TextEncoder().encode(String(text));
  let binary = '';
  for (let i = 0; i < bytes.length; i += 0x8000) {
    binary += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
  }
  return btoa(binary);
}

function base64Decode(text) {
  const compact = String(text).replace(/\s/g, '');
  let binary;
  try {
    binary = atob(compact);
  } catch (_) {
    throw new Error('Base64 内容无效，请检查字符和填充格式。');
  }
  const bytes = new Uint8Array(binary.length);
  for (let i = 0; i < binary.length; i += 1) bytes[i] = binary.charCodeAt(i);
  try {
    return new TextDecoder('utf-8', { fatal: true }).decode(bytes);
  } catch (_) {
    throw new Error('Base64 解码结果不是有效的 UTF-8 文本。');
  }
}

function urlEncode(text) {
  return encodeURIComponent(String(text));
}

function urlDecode(text) {
  try {
    return decodeURIComponent(String(text));
  } catch (_) {
    throw new Error('URL 编码内容无效，请检查百分号编码是否完整。');
  }
}

function formatJSON(text) {
  return JSON.stringify(JSON.parse(String(text)), null, 2);
}

function minifyJSON(text) {
  return JSON.stringify(JSON.parse(String(text)));
}

if (typeof document !== 'undefined') {
  const wcInput = document.getElementById('wcInput');
  if (wcInput) {
    const statIds = {
      total: 'wcTotal',
      noSpace: 'wcNoSpace',
      bytes: 'wcBytes',
      han: 'wcHan',
      words: 'wcWords',
      lines: 'wcLines'
    };
    const refreshCounts = () => {
      const counts = countText(wcInput.value);
      Object.keys(statIds).forEach((key) => {
        const node = document.getElementById(statIds[key]);
        if (node) node.textContent = String(counts[key]);
      });
    };
    wcInput.addEventListener('input', refreshCounts);
    refreshCounts();
  }

  const codecRun = document.getElementById('codecRun');
  if (codecRun) {
    codecRun.addEventListener('click', () => {
      const mode = document.getElementById('codecMode').value;
      const input = document.getElementById('codecInput').value;
      const output = document.getElementById('codecOutput');
      const error = document.getElementById('codecError');
      output.value = '';
      error.textContent = '';
      try {
        const actions = {
          'base64-encode': base64Encode,
          'base64-decode': base64Decode,
          'url-encode': urlEncode,
          'url-decode': urlDecode
        };
        output.value = actions[mode](input);
      } catch (err) {
        error.textContent = err && err.message ? err.message : '转换失败，请检查输入内容。';
      }
    });
  }

  const runJSON = (formatter) => {
    const input = document.getElementById('jsonInput').value;
    const output = document.getElementById('jsonOutput');
    const error = document.getElementById('jsonError');
    output.value = '';
    error.textContent = '';
    try {
      output.value = formatter(input);
    } catch (err) {
      error.textContent = `JSON 解析失败：${err && err.message ? err.message : '请检查输入格式。'}`;
    }
  };
  const jsonFormat = document.getElementById('jsonFormat');
  const jsonMinify = document.getElementById('jsonMinify');
  if (jsonFormat) jsonFormat.addEventListener('click', () => runJSON(formatJSON));
  if (jsonMinify) jsonMinify.addEventListener('click', () => runJSON(minifyJSON));
}

if (typeof module !== 'undefined' && module.exports) {
  module.exports = {countText, base64Encode, base64Decode, urlEncode, urlDecode, formatJSON, minifyJSON};
}
