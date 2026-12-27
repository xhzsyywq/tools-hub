// 登录壳（未登录可见）：只含登录必需逻辑，不含任何管理接口路径。
// 登录成功后经鉴权口动态加载面板 JS；加载期间在卡内提示行显示加载反馈，不整页刷新、不跳版。
let panelLoadPromise = null;

function shellSetMsg(text, kind) {
  const el = document.getElementById('msg');
  if (!el) return;
  el.textContent = text;
  el.classList.toggle('is-error', kind === 'error');
  el.classList.toggle('is-ok', kind === 'ok');
}
function shellCurrentTheme() {
  return document.documentElement.getAttribute('data-theme') === 'dark' ? 'dark' : 'light';
}
function shellSyncThemeSwitchUi() {
  const dark = shellCurrentTheme() === 'dark';
  const lightBtn = document.getElementById('theme-light-btn');
  const darkBtn = document.getElementById('theme-dark-btn');
  if (lightBtn) lightBtn.setAttribute('aria-checked', dark ? 'false' : 'true');
  if (darkBtn) darkBtn.setAttribute('aria-checked', dark ? 'true' : 'false');
}
function shellSetSettingsOpen(open) {
  const btn = document.getElementById('settings-btn');
  const panel = document.getElementById('settings-panel');
  if (!btn || !panel) return;
  btn.setAttribute('aria-expanded', open ? 'true' : 'false');
  btn.setAttribute('aria-label', open ? '收起设置' : '打开设置');
  panel.hidden = !open;
}
function shellRenderGsiButton() {
  const g = document.getElementById('g');
  if (!g || !window.google || !window.google.accounts || !window.google.accounts.id) return false;
  g.replaceChildren();
  google.accounts.id.renderButton(g, {
    theme: shellCurrentTheme() === 'dark' ? 'filled_black' : 'outline',
    size: 'large',
    width: 288,
    shape: 'pill',
  });
  if (g.dataset.loggedIn === '1') g.style.display = 'none';
  return true;
}
function shellHideGsi() {
  const g = document.getElementById('g');
  if (g) { g.dataset.loggedIn = '1'; g.style.display = 'none'; }
}
function shellShowGsi() {
  const g = document.getElementById('g');
  if (g) { g.dataset.loggedIn = '0'; g.style.display = ''; }
}
// 已登录才走这里：用同源 script 元素加载鉴权下发的面板 JS（接口返回 JS，
// 现行 CSP script-src 'self' 放行外部脚本但拦截内联注入，故禁止 textContent 内联）。
// 成功以 onload 判定（脚本已执行、面板已接管）、失败以 onerror 判定并回登录壳原提示，不露管理接口名。
function loadPanelJs() {
  if (panelLoadPromise) return panelLoadPromise;
  shellSetMsg('登录成功，正在加载控制台…', '');
  panelLoadPromise = new Promise((resolve) => {
    const s = document.createElement('script');
    s.src = '/api/admin/panel-js';
    s.onload = () => resolve(true);
    s.onerror = () => {
      panelLoadPromise = null;
      shellShowGsi();
      shellSetMsg('登录会话建立失败，请重试', 'error');
      resolve(false);
    };
    document.head.appendChild(s);
  });
  return panelLoadPromise;
}
function shellInitG() {
  if (!window.google || !window.google.accounts || !window.google.accounts.id) {
    shellSetMsg('登录组件加载失败，请检查网络后刷新页面重试', 'error');
    return;
  }
  google.accounts.id.initialize({
    client_id: '967120186435-fnmn21ima3bqfeutr64oabsvno7bhu0d.apps.googleusercontent.com',
    callback: async (r) => {
      try {
        const session = await fetch('/api/admin/session', { method: 'POST', headers: { Authorization: 'Bearer ' + r.credential } });
        if (!session.ok) throw new Error('session failed');
        shellHideGsi();
        await loadPanelJs();
      } catch (e) {
        shellSetMsg('登录会话建立失败，请重试', 'error');
      }
    },
  });
  shellRenderGsiButton();
}

document.addEventListener('DOMContentLoaded', async () => {
  shellSyncThemeSwitchUi();
  const settingsBtn = document.getElementById('settings-btn');
  if (settingsBtn) settingsBtn.addEventListener('click', () => {
    const panel = document.getElementById('settings-panel');
    shellSetSettingsOpen(!(panel && !panel.hidden));
  });
  document.addEventListener('keydown', (e) => {
    if (e.key !== 'Escape') return;
    const panel = document.getElementById('settings-panel');
    if (panel && !panel.hidden) {
      shellSetSettingsOpen(false);
      if (settingsBtn) settingsBtn.focus();
    }
  });
  document.addEventListener('pointerdown', (e) => {
    const menu = document.querySelector('.settings-menu');
    const panel = document.getElementById('settings-panel');
    if (menu && panel && !panel.hidden && !menu.contains(e.target)) shellSetSettingsOpen(false);
  });
  const lightBtn = document.getElementById('theme-light-btn');
  const darkBtn = document.getElementById('theme-dark-btn');
  if (lightBtn) lightBtn.addEventListener('click', () => { if (window.sleepywhaleTheme) window.sleepywhaleTheme.set('light'); shellSyncThemeSwitchUi(); shellRenderGsiButton(); });
  if (darkBtn) darkBtn.addEventListener('click', () => { if (window.sleepywhaleTheme) window.sleepywhaleTheme.set('dark'); shellSyncThemeSwitchUi(); shellRenderGsiButton(); });
  window.addEventListener('sleepywhale:themechange', () => { shellSyncThemeSwitchUi(); shellRenderGsiButton(); });
  // 已有会话：直接加载面板 JS（不显示谷歌按钮闪烁由面板接管后隐藏）
  try {
    const r = await fetch('/api/admin/session', { cache: 'no-store' });
    if (r.ok) {
      shellHideGsi();
      const loaded = await loadPanelJs();
      if (loaded) shellSetMsg('已登录（会话保持中）', 'ok');
    }
  } catch (e) {}
  // 动态引入 GSI，避免依赖内联 onload 属性（便于开启严格 CSP）
  const s = document.createElement('script');
  s.src = 'https://accounts.google.com/gsi/client';
  s.async = true;
  s.defer = true;
  s.onload = shellInitG;
  s.onerror = () => shellSetMsg('登录组件加载失败，请检查网络后刷新页面重试', 'error');
  document.head.appendChild(s);
});
