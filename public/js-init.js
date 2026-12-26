document.documentElement.classList.add('js');
/* 同步主题初始化：必须在样式表之前加载（CSP 禁内联脚本），定 data-theme 防闪白。
   无保存值时跟随系统深浅；浅色为默认（无 data-theme 属性），深色为 data-theme="dark"。
   合并口径（001 骨架 + 002 两项）：保留 .js 类、window.sleepywhaleTheme get/set 与
   sleepywhale:themechange 事件（admin 主题切换与 GSI 重渲染依赖），并入
   data-theme-resolved 属性与 theme-color meta 同步（首页依赖）。两边同用
   localStorage 键 sw-theme、同一 data-theme 约定；首页与 /admin/ 均须在样式前执行本文件。
   本文件只定主题、不碰图片：首页空 <picture> 防预扫描接线在 index.html/home.js，不在此文件。 */
(function () {
  var KEY = 'sw-theme';
  var timer = null;
  function stored() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function systemDark() { try { return window.matchMedia('(prefers-color-scheme: dark)').matches; } catch (e) { return false; } }
  function resolve(v) { if (v === 'dark' || v === 'light') return v; return systemDark() ? 'dark' : 'light'; }
  function notify(theme) {
    try { window.dispatchEvent(new CustomEvent('sleepywhale:themechange', { detail: { theme: theme } })); } catch (e) {}
  }
  function syncThemeColor(theme) {
    try {
      var meta = document.querySelector('meta[name="theme-color"]');
      if (meta) meta.setAttribute('content', theme === 'dark' ? '#0A141F' : '#F5F5F7');
    } catch (e) {}
  }
  function apply(theme, animate) {
    if (theme === 'dark') document.documentElement.setAttribute('data-theme', 'dark');
    else document.documentElement.removeAttribute('data-theme');
    document.documentElement.setAttribute('data-theme-resolved', theme);
    syncThemeColor(theme);
    if (animate) {
      document.documentElement.classList.add('theme-anim');
      if (timer) clearTimeout(timer);
      timer = setTimeout(function () { document.documentElement.classList.remove('theme-anim'); }, 180);
    }
  }
  apply(resolve(stored()), false);
  window.sleepywhaleTheme = {
    get: function () { return document.documentElement.getAttribute('data-theme') === 'dark' ? 'dark' : 'light'; },
    set: function (theme, animate) {
      var t = theme === 'dark' ? 'dark' : 'light';
      try { localStorage.setItem(KEY, t); } catch (e) {}
      apply(t, animate !== false);
      notify(t);
    },
  };
  try {
    var mq = window.matchMedia('(prefers-color-scheme: dark)');
    var onChange = function (ev) {
      if (stored()) return;
      var t = ev.matches ? 'dark' : 'light';
      apply(t, true);
      notify(t);
    };
    if (mq.addEventListener) mq.addEventListener('change', onChange);
  } catch (e) {}
})();
