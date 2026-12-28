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
  // 先指出第一个非法字符，方便用户定位，而不是只说“无效”。
  const badIndex = compact.search(/[^A-Za-z0-9+/=]/);
  if (badIndex !== -1) {
    throw new Error('Base64 中有非法字符“' + compact[badIndex] + '”（第 ' + (badIndex + 1) + ' 个字符），请删掉它再试。');
  }
  let binary;
  try {
    binary = atob(compact);
  } catch (_) {
    throw new Error('Base64 内容无效，请检查长度和填充（结尾的 =）是否完整。');
  }
  const bytes = new Uint8Array(binary.length);
  for (let i = 0; i < binary.length; i += 1) bytes[i] = binary.charCodeAt(i);
  try {
    return new TextDecoder('utf-8', { fatal: true }).decode(bytes);
  } catch (_) {
    throw new Error('Base64 解码结果不是有效的 UTF-8 文本，可能不是文本内容的编码。');
  }
}

function urlEncode(text) {
  return encodeURIComponent(String(text));
}

function urlDecode(text) {
  try {
    return decodeURIComponent(String(text));
  } catch (_) {
    throw new Error('URL 编码内容无效，请检查百分号编码是否完整（例如 %E4%B8%AD）。');
  }
}

function formatJSON(text) {
  return JSON.stringify(JSON.parse(String(text)), null, 2);
}

function minifyJSON(text) {
  return JSON.stringify(JSON.parse(String(text)));
}

// 把浏览器原生的 JSON 错误（含 position）翻成带位置的友好提示。
function friendlyJSONError(err, text) {
  const raw = String(text || '');
  const msg = err && err.message ? String(err.message) : '请检查输入格式。';
  const posMatch = /position\s+(\d+)/i.exec(msg);
  if (posMatch) {
    const pos = Number(posMatch[1]);
    const before = raw.slice(0, pos);
    const line = before.split('\n').length;
    const col = pos - before.lastIndexOf('\n');
    const near = raw.slice(Math.max(0, pos - 1), pos + 12).replace(/\n/g, '↵');
    return 'JSON 解析失败：第 ' + line + ' 行第 ' + col + ' 列附近出错（…' + near + '…）。' + msg;
  }
  return 'JSON 解析失败：' + msg + ' 请检查括号、引号和逗号是否完整。';
}

if (typeof document !== 'undefined') {
  // 大文本防抖：输入停顿 120ms 后再统计，避免逐字输入时反复全量计算卡死。
  function debounce(fn, wait) {
    let timer = null;
    function debounced() {
      const args = arguments;
      const self = this;
      clearTimeout(timer);
      timer = setTimeout(function () { fn.apply(self, args); }, wait);
    }
    debounced.cancel = function () { clearTimeout(timer); timer = null; };
    return debounced;
  }

  // 一键复制：优先 navigator.clipboard，失败时退回选中复制；两次都失败时按钮明示手动复制兜底，不再静默吞掉。
  function showCopyFeedback(btn, label, ms) {
    btn.textContent = label;
    setTimeout(() => { btn.textContent = '复制结果'; }, ms || 1800);
  }

  function tryExecCopy(text, selectTarget) {
    let ok = false;
    let temp = null;
    try {
      if (selectTarget) {
        selectTarget.select();
      } else {
        temp = document.createElement('textarea');
        temp.value = text;
        temp.setAttribute('readonly', '');
        temp.style.position = 'absolute';
        temp.style.left = '-9999px';
        document.body.appendChild(temp);
        temp.select();
      }
      ok = document.execCommand('copy');
    } catch (_) {
      ok = false;
    }
    if (temp && temp.parentNode) temp.parentNode.removeChild(temp);
    return ok;
  }

  function copyTextWithFallback(text, btn, selectTarget) {
    const done = () => showCopyFeedback(btn, '已复制');
    const fallback = () => {
      if (tryExecCopy(text, selectTarget)) done();
      else showCopyFeedback(btn, '自动复制失败，请长按/选中手动复制', 3000);
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(done, fallback);
    } else {
      fallback();
    }
  }

  function bindCopy(buttonId, sourceId) {
    const btn = document.getElementById(buttonId);
    const src = document.getElementById(sourceId);
    if (!btn || !src) return;
    btn.addEventListener('click', () => {
      const text = src.value;
      if (!text) {
        showCopyFeedback(btn, '暂无可复制内容');
        return;
      }
      copyTextWithFallback(text, btn, src);
    });
  }

  function bindCopyText(buttonId, getText) {
    const btn = document.getElementById(buttonId);
    if (!btn) return;
    btn.addEventListener('click', () => {
      const text = getText();
      if (!text) {
        showCopyFeedback(btn, '暂无可复制内容');
        return;
      }
      copyTextWithFallback(text, btn, null);
    });
  }

  function bindClear(buttonId, targetIds, onClear) {
    const btn = document.getElementById(buttonId);
    if (!btn) return;
    btn.addEventListener('click', () => {
      targetIds.forEach((id) => {
        const el = document.getElementById(id);
        if (el) el.value = '';
      });
      if (typeof onClear === 'function') onClear();
      const first = document.getElementById(targetIds[0]);
      if (first) first.focus();
    });
  }

  const wcInput = document.getElementById('wcInput');
  let debouncedRefresh = null;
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
    debouncedRefresh = debounce(refreshCounts, 120);
    wcInput.addEventListener('input', debouncedRefresh);
    refreshCounts();
    bindClear('wcClear', ['wcInput'], () => {
      if (debouncedRefresh) debouncedRefresh.cancel();
      refreshCounts();
    });
    bindCopyText('wcCopy', () => {
      if (!wcInput.value) return '';
      const c = countText(wcInput.value);
      return '总字符数：' + c.total + '\n去空格字符数：' + c.noSpace + '\nUTF-8 字节数：' + c.bytes +
        '\n中文字符数：' + c.han + '\n英文单词数：' + c.words + '\n行数：' + c.lines;
    });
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
      if (!input) {
        error.textContent = '请先输入要转换的内容。';
        return;
      }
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
  bindCopy('codecCopy', 'codecOutput');
  bindClear('codecClear', ['codecInput', 'codecOutput'], () => {
    const error = document.getElementById('codecError');
    if (error) error.textContent = '';
  });

  const runJSON = (formatter) => {
    const inputEl = document.getElementById('jsonInput');
    const input = inputEl.value;
    const output = document.getElementById('jsonOutput');
    const error = document.getElementById('jsonError');
    output.value = '';
    error.textContent = '';
    if (!input.trim()) {
      error.textContent = '请先输入 JSON 内容。';
      return;
    }
    try {
      output.value = formatter(input);
    } catch (err) {
      error.textContent = friendlyJSONError(err, input);
    }
  };
  const jsonFormat = document.getElementById('jsonFormat');
  const jsonMinify = document.getElementById('jsonMinify');
  if (jsonFormat) jsonFormat.addEventListener('click', () => runJSON(formatJSON));
  if (jsonMinify) jsonMinify.addEventListener('click', () => runJSON(minifyJSON));
  bindCopy('jsonCopy', 'jsonOutput');
  bindClear('jsonClear', ['jsonInput', 'jsonOutput'], () => {
    const error = document.getElementById('jsonError');
    if (error) error.textContent = '';
  });
}

if (typeof module !== 'undefined' && module.exports) {
  module.exports = {countText, base64Encode, base64Decode, urlEncode, urlDecode, formatJSON, minifyJSON, friendlyJSONError};
}

// 顶栏时钟与主题切换（与全站其他页一致）
(function () {
  var dEl = document.getElementById('navDate');
  var cEl = document.getElementById('navClock');
  function tick() {
    var n = new Date();
    if (dEl) dEl.textContent = n.getFullYear() + '/' + (n.getMonth() + 1) + '/' + n.getDate();
    if (cEl) cEl.textContent = [n.getHours(), n.getMinutes(), n.getSeconds()].map(function (v) { return String(v).padStart(2, '0'); }).join(':');
  }
  tick();
  setInterval(tick, 1000);
  var light = document.getElementById('btnLight');
  var dark = document.getElementById('btnDark');
  function sync() {
    var isDark = document.documentElement.getAttribute('data-theme') === 'dark';
    if (light) light.setAttribute('aria-pressed', String(!isDark));
    if (dark) dark.setAttribute('aria-pressed', String(isDark));
  }
  function setTheme(darkMode) {
    document.documentElement.setAttribute('data-theme', darkMode ? 'dark' : 'light');
    try { localStorage.setItem('sw-theme', darkMode ? 'dark' : 'light'); } catch (e) {}
    sync();
  }
  if (light) light.addEventListener('click', function () { setTheme(false); });
  if (dark) dark.addEventListener('click', function () { setTheme(true); });
  sync();
})();

/* 三工具卡统一折叠：默认收起只露工具名行，点开才用；页头说明保持展开 */
(function () {
  if (typeof document === 'undefined') return;
  var toolsFold = [
    ["btn-word-count-toggle", "word-count-collapse-wrap", "word-count-collapse-inner", "字数统计"],
    ["btn-codec-toggle", "codec-collapse-wrap", "codec-collapse-inner", "Base64 / URL 编解码"],
    ["btn-json-toggle", "json-collapse-wrap", "json-collapse-inner", "JSON 格式化"]
  ];
  function applyToolFold(btn, wrap, inner, expanded, titleText) {
    btn.setAttribute("aria-expanded", expanded ? "true" : "false");
    var lbl = expanded ? ("收起" + titleText) : ("展开" + titleText);
    btn.setAttribute("aria-label", lbl); btn.title = lbl;
    wrap.classList.toggle("is-collapsed", !expanded);
    inner.setAttribute("aria-hidden", expanded ? "false" : "true");
    inner.inert = !expanded;
  }
  function initToolFolds() {
    toolsFold.forEach(function (cfg) {
      var btn = document.getElementById(cfg[0]);
      var wrap = document.getElementById(cfg[1]);
      var inner = document.getElementById(cfg[2]);
      if (!btn || !wrap || !inner) return;
      applyToolFold(btn, wrap, inner, false, cfg[3]);
      btn.addEventListener("click", function () {
        var expanded = btn.getAttribute("aria-expanded") !== "true";
        applyToolFold(btn, wrap, inner, expanded, cfg[3]);
      });
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", initToolFolds);
  else initToolFolds();
})();
