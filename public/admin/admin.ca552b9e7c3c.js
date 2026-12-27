let gbBusy = false;
let lastSessionRenewal = 0;
let sessionRenewalPending = null;
let uploading = false;
let matBusy = false;
let opsBusy = false;
let cachedMaterials = [];
let lastAutoTitle = '';
let matListExpanded = true;
let gbListExpanded = true;
let matListHasItems = false;
let gbListHasItems = false;
let confirmedDuplicate = false;
let visitRange = '7d';
let visitByDayExpanded = false;
let visitByPathExpanded = false;
let visitSeq = 0;
let visitLoggedIn = false;
let visitLoaded = false;
let visitController = null;

function setMsg(text, kind) {
  const el = document.getElementById('msg');
  if (!el) return;
  el.textContent = text;
  el.classList.toggle('is-error', kind === 'error');
  el.classList.toggle('is-ok', kind === 'ok');
}

function currentTheme() {
  return document.documentElement.getAttribute('data-theme') === 'dark' ? 'dark' : 'light';
}

// 深浅切换后清空 #g 并按新主题重新 renderButton（浅 outline / 深 filled_black），已登录隐藏态保留。
function syncThemeSwitchUi() {
  const dark = currentTheme() === 'dark';
  const lightBtn = document.getElementById('theme-light-btn');
  const darkBtn = document.getElementById('theme-dark-btn');
  if (lightBtn) lightBtn.setAttribute('aria-checked', dark ? 'false' : 'true');
  if (darkBtn) darkBtn.setAttribute('aria-checked', dark ? 'true' : 'false');
}

// 设置菜单：只控制面板显隐；深浅按钮仍走原 js-init 主题键与 GSI 重渲接线。
function setSettingsOpen(open) {
  const btn = document.getElementById('settings-btn');
  const panel = document.getElementById('settings-panel');
  if (!btn || !panel) return;
  btn.setAttribute('aria-expanded', open ? 'true' : 'false');
  btn.setAttribute('aria-label', open ? '收起设置' : '打开设置');
  panel.hidden = !open;
}

function renderGsiButton() {
  const g = document.getElementById('g');
  if (!g || !window.google || !window.google.accounts || !window.google.accounts.id) return false;
  g.replaceChildren();
  google.accounts.id.renderButton(g, {
    theme: currentTheme() === 'dark' ? 'filled_black' : 'outline',
    size: 'large',
    width: 288,
    shape: 'pill',
  });
  // 若当前已登录（#g 隐藏态），保持隐藏不露出
  if (g.dataset.loggedIn === '1') g.style.display = 'none';
  return true;
}

// U2 登录态：已登录隐藏 GSI 按钮只留状态行；403 时收起面板并恢复登录按钮，提示重新登录。
function setLoggedInUi(loggedIn) {
  const g = document.getElementById('g');
  if (g) { g.dataset.loggedIn = loggedIn ? '1' : '0'; g.style.display = loggedIn ? 'none' : ''; }
  const wasLoggedIn = visitLoggedIn;
  visitLoggedIn = !!loggedIn;
  if (loggedIn && !wasLoggedIn) visitLoaded = false;
  if (!loggedIn) {
    visitLoaded = false;
    clearVisitData();
    document.getElementById('panel').style.display = 'none';
    document.getElementById('gb-panel').style.display = 'none';
  }
}

// U5 成败着色：失败文案标 is-error（浅红），成功/进行中恢复金色。
function setStatusMsg(el, text, isError) {
  if (!el) return;
  el.textContent = text;
  el.classList.toggle('is-error', !!isError);
}

function setCollapseUi(btnId, wrapId, innerId, expanded, labelExpanded, labelCollapsed) {
  const btn = document.getElementById(btnId);
  const wrap = document.getElementById(wrapId);
  const inner = document.getElementById(innerId);
  if (!btn || !wrap || !inner) return;
  btn.setAttribute('aria-expanded', expanded ? 'true' : 'false');
  const label = expanded ? labelExpanded : labelCollapsed;
  btn.setAttribute('aria-label', label);
  btn.title = label;
  wrap.classList.toggle('is-collapsed', !expanded);
  inner.setAttribute('aria-hidden', expanded ? 'false' : 'true');
  inner.inert = !expanded;
}

function applyMatListCollapsed() {
  const btn = document.getElementById('btn-mat-toggle');
  if (btn) btn.hidden = !matListHasItems;
  setCollapseUi('btn-mat-toggle', 'mat-collapse-wrap', 'mat-collapse-inner', matListExpanded, '收起资料列表', '展开资料列表');
}

function applyGbListCollapsed() {
  const btn = document.getElementById('btn-gb-toggle');
  if (!btn) return;
  btn.hidden = !gbListHasItems;
  setCollapseUi('btn-gb-toggle', 'gb-collapse-wrap', 'gb-collapse-inner', gbListExpanded, '收起留言管理', '展开留言管理');
}

// 访问统计面板：登录后才经管理只读口拉汇总（服务端鉴权，未登录拿不到数据），
// 只显示计数与占比、不显示任何哈希；按天/按页面默认收起，复用小箭头折叠模式。
const VISIT_DIM_LABELS = [
  ['device', '设备类型'],
  ['width', '屏幕宽度档'],
  ['dpr', '清晰度档'],
  ['touch', '触控'],
  ['theme', '深浅主题'],
  ['lang', '语言大类'],
  ['stay', '停留粗档'],
  ['browser', '浏览器大类'],
];
const VISIT_KEY_LABELS = {
  mobile: '手机', tablet: '平板', desktop: '桌面', unknown: '未知',
  le480: '≤480px', le768: '≤768px', le1024: '≤1024px', gt1024: '>1024px',
  le1: '≤1x', le2: '≤2x', gt2: '>2x',
  touch: '触控', notouch: '非触控',
  light: '浅色', dark: '深色',
  zh: '中文', en: '英文', ja: '日文', ko: '韩文',
  lt10: '<10 秒', '10to60': '10–60 秒', gt60: '>60 秒',
  chrome: 'Chrome', safari: 'Safari', firefox: 'Firefox', edge: 'Edge', samsung: '三星浏览器',
};

function visitPct(hits, total) {
  if (!total) return '0%';
  return Math.round((hits / total) * 1000) / 10 + '%';
}

function visitCount(value) {
  const n = Number(value);
  return Number.isFinite(n) && n > 0 ? Math.floor(n) : 0;
}

function clearVisitData() {
  visitSeq += 1;
  if (visitController) {
    visitController.abort();
    visitController = null;
  }
  const body = document.getElementById('visit-panel-body');
  if (body) body.replaceChildren();
  const msg = document.getElementById('visit-msg');
  if (msg) {
    msg.textContent = '';
    msg.classList.remove('is-error');
  }
}

function visitLine(label, hits, total) {
  const row = document.createElement('div');
  row.className = 'visit-line';
  const name = document.createElement('span');
  name.className = 'visit-line-name';
  name.textContent = label;
  const val = document.createElement('span');
  val.className = 'visit-line-val';
  val.textContent = `${hits} 次 · ${visitPct(hits, total)}`;
  row.append(name, val);
  return row;
}

function visitSection(title, rows, total) {
  const sec = document.createElement('div');
  sec.className = 'visit-sec';
  const h = document.createElement('h3');
  h.textContent = title;
  sec.appendChild(h);
  if (!rows || !rows.length) {
    const p = document.createElement('p');
    p.className = 'hint';
    p.textContent = '暂无数据。';
    sec.appendChild(p);
    return sec;
  }
  for (const r of rows) sec.appendChild(visitLine(r.label, r.hits, total));
  return sec;
}

function visitCollapsible(title, expanded, toggleId, wrapId, innerId, rows, total, emptyText) {
  const sec = document.createElement('div');
  sec.className = 'visit-sec';
  const head = document.createElement('div');
  head.className = 'mat-head';
  const h = document.createElement('h3');
  h.textContent = title;
  const btn = document.createElement('button');
  btn.type = 'button';
  btn.className = 'collapse-toggle';
  btn.id = toggleId;
  btn.setAttribute('aria-controls', wrapId);
  btn.setAttribute('aria-label', expanded ? `收起${title}` : `展开${title}`);
  const chev = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  chev.setAttribute('class', 'collapse-chevron');
  chev.setAttribute('width', '18');
  chev.setAttribute('height', '18');
  chev.setAttribute('viewBox', '0 0 24 24');
  chev.setAttribute('fill', 'none');
  chev.setAttribute('stroke', 'currentColor');
  chev.setAttribute('stroke-width', '2');
  chev.setAttribute('stroke-linecap', 'round');
  chev.setAttribute('stroke-linejoin', 'round');
  chev.setAttribute('aria-hidden', 'true');
  chev.setAttribute('focusable', 'false');
  const path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
  path.setAttribute('d', 'M9 5l7 7-7 7');
  chev.appendChild(path);
  btn.appendChild(chev);
  btn.addEventListener('click', () => {
    if (toggleId === 'btn-visit-day-toggle') visitByDayExpanded = !visitByDayExpanded;
    else visitByPathExpanded = !visitByPathExpanded;
    applyVisitCollapseUi();
  });
  head.append(h, btn);
  const wrap = document.createElement('div');
  wrap.className = 'collapse-wrap' + (expanded ? '' : ' is-collapsed');
  wrap.id = wrapId;
  const inner = document.createElement('div');
  inner.className = 'collapse-inner';
  inner.id = innerId;
  inner.setAttribute('aria-hidden', expanded ? 'false' : 'true');
  inner.inert = !expanded;
  if (!rows || !rows.length) {
    const p = document.createElement('p');
    p.className = 'hint';
    p.textContent = emptyText;
    inner.appendChild(p);
  } else {
    for (const r of rows) inner.appendChild(visitLine(r.label, r.hits, total));
  }
  wrap.appendChild(inner);
  sec.append(head, wrap);
  return sec;
}

function applyVisitCollapseUi() {
  setCollapseUi('btn-visit-day-toggle', 'visit-day-wrap', 'visit-day-inner', visitByDayExpanded, '收起按天列表', '展开按天列表');
  setCollapseUi('btn-visit-path-toggle', 'visit-path-wrap', 'visit-path-inner', visitByPathExpanded, '收起按页面列表', '展开按页面列表');
}

function renderVisit(data) {
  const body = document.getElementById('visit-panel-body');
  if (!body) return;
  data = data && typeof data === 'object' ? data : {};
  body.replaceChildren();
  const total = visitCount(data.totalHits);
  const today = visitCount(data.todayHits);
  const ret = data.returning && typeof data.returning === 'object' ? data.returning : {};
  const first = visitCount(ret.first);
  const returning = visitCount(ret.returning);
  const consented = ret.consented === null || ret.consented === undefined
    ? first + returning
    : visitCount(ret.consented);

  const stats = document.createElement('div');
  stats.className = 'visit-stats';
  const mkStat = (label, value, detail = '') => {
    const box = document.createElement('div');
    box.className = 'visit-stat';
    const v = document.createElement('div');
    v.className = 'visit-stat-val';
    v.textContent = String(value);
    const l = document.createElement('div');
    l.className = 'visit-stat-label';
    l.textContent = label;
    box.append(v, l);
    if (detail) {
      const d = document.createElement('div');
      d.className = 'visit-stat-detail';
      d.textContent = detail;
      box.appendChild(d);
    }
    return box;
  };
  stats.append(
    mkStat('总访问量', total),
    mkStat('今日访问量', today),
    mkStat('首次访问（接受 Cookie）', first, `${visitPct(first, consented)} 的接受 Cookie 访问`),
    mkStat('回访（接受 Cookie）', returning, `${visitPct(returning, consented)} 的接受 Cookie 访问`)
  );
  body.appendChild(stats);

  const note = document.createElement('p');
  note.className = 'hint';
  note.textContent = '首次/回访只按接受 Cookie 的访问统计，数量可能小于总访问量；各设备档及首次/回访占比以接受 Cookie 的访问量为分母。';
  body.appendChild(note);

  const collapsibles = document.createElement('div');
  collapsibles.className = 'visit-collapse-grid';
  const dayRows = (Array.isArray(data.byDay) ? data.byDay : []).map((r) => ({ label: String(r && r.day != null ? r.day : ''), hits: visitCount(r && r.hits) }));
  collapsibles.appendChild(visitCollapsible('按天', visitByDayExpanded, 'btn-visit-day-toggle', 'visit-day-wrap', 'visit-day-inner', dayRows, total, '该范围内暂无按天数据。'));

  const pathRows = (Array.isArray(data.byPath) ? data.byPath : []).map((r) => ({ label: String(r && r.path != null ? r.path : ''), hits: visitCount(r && r.hits) }));
  collapsibles.appendChild(visitCollapsible('按页面', visitByPathExpanded, 'btn-visit-path-toggle', 'visit-path-wrap', 'visit-path-inner', pathRows, total, '该范围内暂无按页面数据。'));
  body.appendChild(collapsibles);

  const grid = document.createElement('div');
  grid.className = 'visit-grid';
  const dists = data.distributions && typeof data.distributions === 'object' ? data.distributions : {};
  for (const [dim, title] of VISIT_DIM_LABELS) {
    const rows = (Array.isArray(dists[dim]) ? dists[dim] : []).map((r) => ({
      label: (dim === 'lang' && String(r && r.key) === 'other') ? '其他语言' : (VISIT_KEY_LABELS[String(r && r.key)] || String(r && r.key != null ? r.key : '')),
      hits: visitCount(r && r.hits),
    }));
    grid.appendChild(visitSection(title, rows, consented));
  }
  body.appendChild(grid);
  applyVisitCollapseUi();
}

async function loadVisit() {
  if (!visitLoggedIn) return;
  const msg = document.getElementById('visit-msg');
  const seq = ++visitSeq;
  const range = visitRange;
  if (visitController) visitController.abort();
  const controller = new AbortController();
  visitController = controller;
  document.querySelectorAll('.visit-range-btn').forEach((b) => {
    b.setAttribute('aria-pressed', b.dataset.visitRange === visitRange ? 'true' : 'false');
  });
  // 范围切换期间不保留旧范围的数字，避免请求失败时错把旧结果当新结果。
  const body = document.getElementById('visit-panel-body');
  if (body) body.replaceChildren();
  if (msg) setStatusMsg(msg, '加载访问统计…', false);
  try {
    const data = await api('/api/admin/visit?range=' + encodeURIComponent(range), { signal: controller.signal });
    if (seq !== visitSeq || !visitLoggedIn) return;
    if (msg) msg.textContent = '';
    renderVisit(data);
  } catch (e) {
    if (seq !== visitSeq || !visitLoggedIn || e.name === 'AbortError') return;
    // 403 时 api() 已按既有约定收起面板并提示登录过期；此处不渲染任何汇总数据。
    if (msg) setStatusMsg(msg, '访问统计加载失败：' + e.message, true);
  } finally {
    if (visitController === controller) visitController = null;
  }
}

function titleFromFileName(name) {
  const base = String(name || '').split(/[\\/]/).pop() || '';
  return base.replace(/\.[^.]*$/, '').trim();
}

function syncTitleFromFile() {
  const fileInput = document.getElementById('f');
  const titleInput = document.getElementById('title');
  const file = fileInput && fileInput.files && fileInput.files[0];
  if (!file || !titleInput) return;
  const current = titleInput.value.trim();
  // 仅当标题为空、或仍是上一次自动填充的值时才更新，不覆盖手动编辑
  if (current && current !== lastAutoTitle) return;
  const next = titleFromFileName(file.name);
  if (!next) return;
  titleInput.value = next;
  lastAutoTitle = next;
}

function renewSessionAfterActivity() {
  if (sessionRenewalPending || Date.now() - lastSessionRenewal < 60000) return;
  sessionRenewalPending = fetch('/api/admin/session', { cache: 'no-store' })
    .then((r) => { if (r.ok) lastSessionRenewal = Date.now(); })
    .catch(() => {})
    .finally(() => { sessionRenewalPending = null; });
}

async function api(p, o = {}) {
  const r = await fetch(p, o);
  if (!r.ok) {
    let msg = '请求失败（' + r.status + '）';
    if (r.status === 403) {
      msg = '登录已过期，请用本人谷歌账号重新登录';
      setLoggedInUi(false);
      setMsg('登录已过期，请用本人谷歌账号重新登录', 'error');
    } else {
      try {
        const d = await r.json();
        if (d && typeof d.error === 'string') msg = d.error;
      } catch (e) {}
    }
    const err = new Error(msg);
    err.status = r.status;
    throw err;
  }
  renewSessionAfterActivity();
  return r.json();
}

function renderList(items) {
  cachedMaterials = Array.isArray(items) ? items : [];
  // U6 分类建议：用已有分类填充 datalist（textContent 写入，防注入），不改分类输入本身。
  const catList = document.getElementById('cat-list');
  if (catList) {
    catList.replaceChildren();
    for (const c of [...new Set(cachedMaterials.map((x) => String(x.category ?? '').trim()).filter(Boolean))]) {
      const opt = document.createElement('option');
      opt.value = c;
      catList.appendChild(opt);
    }
  }
  const ul = document.getElementById('list');
  ul.replaceChildren();
  matListHasItems = Array.isArray(items) && items.length > 0;
  if (!matListHasItems) matListExpanded = true;
  if (!Array.isArray(items) || !items.length) {
    const li = document.createElement('li');
    li.textContent = '暂无资料。上传第一份资料后会显示在这里。';
    ul.appendChild(li);
    applyMatListCollapsed();
    return;
  }
  for (const x of items) {
    const li = document.createElement('li');
    // 全部走 textContent，避免 title/category 中的恶意 HTML 被执行
    const label = document.createElement('span');
    label.className = 'mat-label';
    const tagsText = String(x.tags ?? '').trim();
    label.textContent = `${x.title ?? ''}（${x.category ?? ''} · ${Number(x.size_kb) || 0}KB${tagsText ? ' · 标签：' + tagsText : ''}）`;
    li.appendChild(label);
    const actions = document.createElement('div');
    actions.className = 'mat-actions';
    const tagsBtn = document.createElement('button');
    tagsBtn.type = 'button';
    tagsBtn.className = 'btn-edit-tags';
    tagsBtn.textContent = '改标签';
    tagsBtn.addEventListener('click', () => matEditTags(x, tagsBtn));
    actions.appendChild(tagsBtn);
    const delBtn = document.createElement('button');
    delBtn.type = 'button';
    delBtn.className = 'btn-del-mat';
    delBtn.textContent = '删除资料';
    delBtn.addEventListener('click', () => matDelete(x));
    actions.appendChild(delBtn);
    li.appendChild(actions);
    ul.appendChild(li);
  }
  applyMatListCollapsed();
}

// 改存量标签：独立小接口 POST /api/admin/material-tags，服务端规范化为准；失败保留输入不清空。
async function matEditTags(item, btn) {
  if (matBusy) return;
  const id = Number(item && item.id);
  if (!Number.isSafeInteger(id) || id <= 0) {
    setStatusMsg(document.getElementById('mat-msg'), '操作失败：无效的资料 ID', true);
    return;
  }
  const current = String(item.tags ?? '');
  const input = prompt(`修改资料「${String(item.title ?? '')}」的标签（多个用半角逗号分隔，可留空；单个≤20字、最多8个）：`, current);
  if (input === null) return;
  const msg = document.getElementById('mat-msg');
  matBusy = true;
  if (btn) btn.disabled = true;
  setStatusMsg(msg, '保存标签中…', false);
  try {
    const result = await api('/api/admin/material-tags', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ id, tags: input }),
    });
    const savedText = result && result.tags ? `标签已保存：${result.tags}` : '标签已保存。';
    setStatusMsg(msg, savedText, false);
    await load();
    setStatusMsg(msg, savedText, false);
  } catch (e) {
    setStatusMsg(msg, '保存标签失败：' + uploadErrorText(e), true);
  } finally {
    matBusy = false;
    if (btn) btn.disabled = false;
  }
}

async function matDelete(item) {
  if (matBusy) return;
  const id = Number(item && item.id);
  if (!Number.isSafeInteger(id) || id <= 0) {
    setStatusMsg(document.getElementById('mat-msg'), '操作失败：无效的资料 ID', true);
    return;
  }
  const title = String(item.title ?? '');
  if (!confirm(`删除资料「${title}」？将同步删除三库记录与文件本体，删除后不可恢复，确认继续？`)) return;
  const msg = document.getElementById('mat-msg');
  matBusy = true;
  document.querySelectorAll('.btn-del-mat').forEach((b) => { b.disabled = true; });
  setStatusMsg(msg, '删除中…', false);
  try {
    const result = await api('/api/admin/delete', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ ids: [id] }),
    });
    if (!result || result.turso !== 'ok') throw new Error('服务器未确认删除（主库未删除）');
    const fileNote = result.file_deleted === false
      ? '数据库记录已删除，但文件本体删除未确认，请稍后核对仓库文件。'
      : '已删除。';
    setStatusMsg(msg, fileNote, result.file_deleted === false);
    await load();
    setStatusMsg(msg, fileNote, result.file_deleted === false);
  } catch (e) {
    setStatusMsg(msg, '删除失败：' + e.message, true);
  } finally {
    matBusy = false;
    document.querySelectorAll('.btn-del-mat').forEach((b) => { b.disabled = false; });
  }
}

async function load() {
  // 存储用量与列表/留言解耦：quota 失败（非 403）只影响存储区文案，
  // 不能把已登录会话误判为未登录而隐藏整个面板；仅 403 才判定无权访问。
  let q = null;
  let quotaErr = null;
  try {
    q = await api('/api/admin/quota');
  } catch (e) {
    quotaErr = e;
  }
  if (quotaErr && quotaErr.status === 403) {
    setMsg('无权访问', 'error');
    return;
  }
  document.getElementById('panel').style.display = 'block';
  document.getElementById('gb-panel').style.display = 'block';
  setMsg('已登录', 'ok');
  setLoggedInUi(true);
  const quotaEl = document.getElementById('quota');
  quotaEl.replaceChildren();
  if (q) {
    const dbs = Array.isArray(q.databases) ? q.databases : [{ name: 'Turso 主库', status: 'ok', count: q.count, used_mb: q.used_mb, limit_mb: q.limit_mb }];
    for (const db of dbs) {
      const line = document.createElement('div');
      line.textContent = db.status === 'ok'
        ? `${db.name}：已用约 ${db.used_mb} MB / 容量 ${db.limit_mb} MB（${db.count} 条）`
        : `${db.name}：${db.status === 'unconfigured' ? '未配置' : '查询失败'}`;
      quotaEl.appendChild(line);
    }
    if (q.note) { const n = document.createElement('div'); n.textContent = q.note; quotaEl.appendChild(n); }
  } else {
    const line = document.createElement('div');
    line.textContent = '存储用量加载失败，资料与留言列表不受影响，可稍后刷新页面重试。';
    quotaEl.appendChild(line);
  }
  try {
    renderList(await api('/api/admin/list'));
  } catch (e) {
    setStatusMsg(document.getElementById('mat-msg'), '资料列表加载失败：' + e.message, true);
  }
  if (visitLoggedIn && !visitLoaded) {
    visitLoaded = true;
    loadVisit();
  }
  loadGuestbook();
}

function renderGuestbook(items) {
  const ul = document.getElementById('gb-list');
  const badge = document.getElementById('gb-pending-count');
  ul.replaceChildren();
  const pending = (Array.isArray(items) ? items : []).filter((x) => x.status === 'pending').length;
  badge.textContent = pending ? `（待审 ${pending}）` : '';
  gbListHasItems = Array.isArray(items) && items.length > 0;
  if (!gbListHasItems) gbListExpanded = true;
  if (!Array.isArray(items) || !items.length) {
    const li = document.createElement('li');
    li.textContent = '暂无留言。访客留言后会显示在这里。';
    ul.appendChild(li);
    applyGbListCollapsed();
    return;
  }
  for (const x of items) {
    const li = document.createElement('li');
    // 全部走 textContent，避免留言正文中的恶意 HTML 被执行
    const main = document.createElement('span');
    main.className = 'gb-main';
    const statusText = { pending: '待审核', approved: '已通过', rejected: '已拒绝' }[x.status] || x.status || '';
    const geo = [x.geo_country, x.geo_region, x.geo_city].filter(Boolean).join(' / ') || '未知';
    main.textContent = `${x.nickname ?? ''}：${x.content ?? ''}`;
    const meta = document.createElement('span');
    meta.className = 'gb-meta';
    meta.textContent = `${statusText} · ${x.created_at ?? ''} · IP ${x.client_ip || '未知'} · 地理位置 ${geo}`;
    main.appendChild(meta);
    li.appendChild(main);
    const actions = document.createElement('div');
    actions.className = 'gb-actions';
    const mkBtn = (text, action) => {
      const b = document.createElement('button');
      b.type = 'button';
      b.textContent = text;
      b.addEventListener('click', () => gbAction(x.id, action));
      return b;
    };
    if (x.status === 'pending') {
      actions.appendChild(mkBtn('通过（公开显示）', 'approve'));
    }
    if (x.status !== 'rejected') {
      actions.appendChild(mkBtn(x.status === 'approved' ? '拒绝（下架，不再公开显示）' : '拒绝（不公开）', 'reject'));
    }
    actions.appendChild(mkBtn('硬删（永久删除）', 'delete'));
    li.appendChild(actions);
    ul.appendChild(li);
  }
  applyGbListCollapsed();
}

async function loadGuestbook() {
  try {
    renderGuestbook(await api('/api/admin/guestbook'));
    return true;
  } catch (e) {
    setStatusMsg(document.getElementById('gb-msg'), '留言加载失败：' + e.message, true);
    return false;
  }
}

async function gbAction(id, action) {
  if (gbBusy) return;
  if (action === 'delete' && !confirm('硬删除这条留言？将永久删除，不可恢复，确认继续？')) return;
  const msg = document.getElementById('gb-msg');
  gbBusy = true;
  document.querySelectorAll('#gb-list button').forEach((b) => { b.disabled = true; });
  setStatusMsg(msg, '处理中…', false);
  try {
    const numericId = Number(id);
    if (!Number.isSafeInteger(numericId) || numericId <= 0) throw new Error('无效的留言 ID');
    const result = await api('/api/admin/guestbook/' + action, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ id: numericId }),
    });
    if (!result || result.ok !== true) throw new Error('服务器未确认操作');
    const refreshed = await loadGuestbook();
    const label = { approve: '已通过', reject: '已拒绝', delete: '已硬删' }[action] || '已处理';
    setStatusMsg(msg, refreshed ? label + '。' : label + '，但列表刷新失败，请重新加载页面。', !refreshed);
  } catch (e) {
    setStatusMsg(msg, '操作失败：' + e.message, true);
  } finally {
    gbBusy = false;
    document.querySelectorAll('#gb-list button').forEach((b) => { b.disabled = false; });
  }
}

function formatBytes(n) {
  if (!Number.isFinite(n) || n < 1024) return `${Math.round(n || 0)} B`;
  if (n < 1024 * 1024) return `${(n / 1024).toFixed(1)} KB`;
  return `${(n / (1024 * 1024)).toFixed(2)} MB`;
}

function setUploadUi(busy, statusText) {
  const btn = document.getElementById('btn-up');
  const status = document.getElementById('up-status');
  const wrap = document.getElementById('up-progress-wrap');
  const bar = document.getElementById('up-progress');
  const text = document.getElementById('up-progress-text');
  btn.disabled = busy;
  btn.textContent = busy ? '上传中…' : '上传';
  if (statusText != null) setStatusMsg(status, statusText, !busy && statusText !== '上传成功。');
  if (!busy) { wrap.hidden = true; bar.value = 0; text.textContent = ''; }
}

function findDuplicate(file, titleVal) {
  const sizeKb = Math.max(1, Math.ceil(file.size / 1024));
  const base = file.name.replace(/\.[^.]+$/, '');
  const names = [file.name, base, String(titleVal || '').trim()].filter(Boolean);
  return cachedMaterials.filter((x) => {
    if (Number(x.size_kb) !== sizeKb) return false;
    const t = String(x.title ?? '');
    return names.some((n) => t === n || t.endsWith('_' + n));
  });
}

function xhrUpload(fd, onProgress) {
  return new Promise((resolve, reject) => {
    const xhr = new XMLHttpRequest();
    xhr.open('POST', '/api/admin/upload', true);
    xhr.responseType = 'json';
    xhr.upload.onprogress = (ev) => {
      if (ev.lengthComputable) onProgress(ev.loaded, ev.total);
    };
    xhr.onload = () => {
      const body = xhr.response || {};
      if (xhr.status >= 200 && xhr.status < 300 && body.ok === true) resolve(body);
      else if (body.error === 'duplicate material exists') {
        const e = new Error('duplicate material exists');
        e.isDuplicate = true;
        e.duplicateTitle = typeof body.duplicate === 'string' ? body.duplicate : '';
        reject(e);
      }
      else {
        const e = new Error(typeof body.error === 'string' ? body.error : `请求失败（${xhr.status}）`);
        e.status = xhr.status;
        reject(e);
      }
    };
    xhr.onerror = () => { const e = new Error('网络错误，上传失败'); e.isNetwork = true; reject(e); };
    xhr.onabort = () => { const e = new Error('上传已取消'); e.isNetwork = true; reject(e); };
    xhr.send(fd);
  });
}

// 上传失败分型（仅前端映射，不改服务端校验）：格式/大小被拒→换文件；重复→确认后可再传；传输失败→可直接重试且保留已填。
function uploadErrorText(e) {
  const msg = (e && e.message) || '';
  const status = e && e.status;
  if (e && e.isDuplicate) return `资料已存在（${e.duplicateTitle || '已有资料'}），本次未重复上传。如确需再传一份，请再次点击「上传」直接上传。`;
  if (msg.includes('file too large')) return '文件超过 25MB 上限，本次未上传。请换一个更小的文件后重新选择上传；标题和分类已保留，可直接改标题后重传。';
  if (msg.includes('storage quota exceeded')) return '存储空间已满，本次未上传。请先在资料列表删除不再需要的旧资料，或等站主扩容后再传；标题和分类已保留。';
  if (msg.includes('type not allowed')) return '该文件格式不被支持（仅支持 pdf / epub / 图片 / txt / md / csv / Office / zip），本次未上传。请换一个符合要求的文件后重新选择上传；标题和分类已保留。';
  if (msg.includes('invalid file name')) return '文件名不合法（不能包含路径分隔符等字符），本次未上传。请把文件改名后重新选择上传；标题和分类已保留。';
  if (msg.includes('missing file')) return '还没有选择文件。请先点「选择文件」选好文件再上传；标题和分类已保留。';
  if (msg.includes('file is empty')) return '所选文件是空文件，本次未上传。请换一个有内容的文件后重新选择上传；标题和分类已保留。';
  if (msg.includes('invalid form data')) return '上传数据不完整，本次未上传。请重新选择文件后再上传；标题和分类已保留。';
  if (msg.includes('tag too long')) return '有标签超过 20 字，本次未保存。请把超长标签删短后重新提交；标题、分类和标签已保留。';
  if (msg.includes('too many tags')) return '标签超过 8 个，本次未保存。请删减到 8 个以内后重新提交；标题、分类和标签已保留。';
  if (msg.includes('tags too long')) return '标签总长度超过 200 字，本次未保存。请删减标签后重新提交；标题、分类和标签已保留。';
  if (e && e.isNetwork) return '网络传输中断，本次未上传完成。标题和分类已保留，请检查网络后直接再次点击「上传」重试，无需重新填写。';
  if (status === 403) return '登录已过期或无权访问，无法上传。请刷新页面重新登录后再传；标题和分类已保留。';
  if (status === 409) return '资料已存在，本次未重复上传。如确需再传一份，请再次点击「上传」直接上传。';
  if (status && status >= 500) return `服务器处理失败（HTTP ${status}：${msg}），本次未上传完成。标题和分类已保留，请稍后直接再次点击「上传」重试；如反复失败，把这行文案发给 Cue 排查。`;
  if (status) return `上传被拒（HTTP ${status}：${msg}），本次未上传。标题和分类已保留，请按上提示调整后重新上传。`;
  return `上传失败：${msg}。标题和分类已保留，请调整后重新上传。`;
}

async function up() {
  if (uploading) return;
  const fileInput = document.getElementById('f');
  const file = fileInput.files[0];
  const dupWarn = document.getElementById('up-dup-warning');
  dupWarn.hidden = true;
  dupWarn.textContent = '';
  if (!file) { setUploadUi(false, '请先选择文件'); return; }
  const dup = findDuplicate(file, document.getElementById('title').value);
  if (dup.length && !confirmedDuplicate) {
    if (!confirm(`资料列表中已有同名同大小的资料（${dup.map((x) => String(x.title ?? '')).join('；')}），仍要再上传一份吗？`)) {
      setUploadUi(false, '已取消上传（检测到同名同大小资料已存在）。');
      return;
    }
    confirmedDuplicate = true;
  }
  const fd = new FormData();
  fd.append('file', file);
  fd.append('title', document.getElementById('title').value || file.name);
  fd.append('category', document.getElementById('cat').value);
  const tagsInput = document.getElementById('tags');
  fd.append('tags', tagsInput ? tagsInput.value : '');
  if (confirmedDuplicate) fd.append('force', 'true');
  uploading = true;
  setUploadUi(true, '上传中…');
  const wrap = document.getElementById('up-progress-wrap');
  const bar = document.getElementById('up-progress');
  const text = document.getElementById('up-progress-text');
  wrap.hidden = false;
  bar.value = 0;
  text.textContent = `0%（0 B / ${formatBytes(file.size)}）`;
  try {
    await xhrUpload(fd, (loaded, total) => {
      const pct = total ? Math.round((loaded / total) * 100) : 0;
      bar.value = pct;
      text.textContent = `${pct}%（${formatBytes(loaded)} / ${formatBytes(total)}）`;
      setStatusMsg(document.getElementById('up-status'), `上传中… ${pct}%`, false);
    });
    renewSessionAfterActivity();
    confirmedDuplicate = false;
    bar.value = 100;
    text.textContent = `100%（${formatBytes(file.size)} / ${formatBytes(file.size)}）`;
    setUploadUi(false, '上传成功。');
    wrap.hidden = true;
    await load();
  } catch (e) {
    if (e && e.isDuplicate) {
      confirmedDuplicate = true;
      dupWarn.textContent = `检测到同名同大小资料已存在（${e.duplicateTitle || '已有资料'}），本次未上传。` + uploadErrorText(e);
      dupWarn.hidden = false;
      setUploadUi(false, '已取消：' + uploadErrorText(e));
    } else {
      wrap.hidden = true;
      setUploadUi(false, uploadErrorText(e));
    }
  } finally {
    uploading = false;
  }
}

function setOpsBusy(busy) {
  document.getElementById('btn-gb-export').disabled = busy;
  document.getElementById('btn-consistency').disabled = busy;
}

// 维护区失败文案翻译：403 用统一登录提示，其余带状态码原文便于排查；网络异常单独说明。
function opsErrorText(e) {
  if (e && e.status === 403) return '登录已过期或无权访问，请刷新页面重新登录';
  if (e && e.status) return `${e.message}（HTTP ${e.status}）`;
  return (e && e.message) || '未知错误';
}

function opsCountText(v) {
  return v === null || v === undefined ? '读取失败' : `${v} 条`;
}

function opsDiffLines(label, diff, mainName, backupName) {
  const lines = [];
  const onlyMain = Array.isArray(diff && diff.only_in_main) ? diff.only_in_main : [];
  const onlyBackup = Array.isArray(diff && diff.only_in_backup) ? diff.only_in_backup : [];
  const mismatch = Array.isArray(diff && diff.title_mismatch) ? diff.title_mismatch : [];
  const tagsMismatch = Array.isArray(diff && diff.tags_mismatch) ? diff.tags_mismatch : [];
  lines.push(`${label}：仅在${mainName}有 ${onlyMain.length} 条，仅在${backupName}有 ${onlyBackup.length} 条，标题不一致 ${mismatch.length} 条，标签不一致 ${tagsMismatch.length} 条`);
  for (const d of onlyMain) lines.push(`· 仅${mainName}有（${backupName}缺失）：id ${d.id}《${d.title}》`);
  for (const d of onlyBackup) lines.push(`· 仅${backupName}有（${mainName}缺失）：id ${d.id}《${d.title}》`);
  for (const d of mismatch) lines.push(`· 标题不一致：id ${d.id}，${mainName}《${d.turso}》≠ ${backupName}《${d.backup}》`);
  for (const d of tagsMismatch) lines.push(`· 标签不一致：id ${d.id}，${mainName}「${d.main || '（空）'}」≠ ${backupName}「${d.backup || '（空）'}」`);
  return lines;
}

function formatConsistencySummary(r) {
  const counts = (r && r.counts) || {};
  const sources = (r && r.sources) || {};
  const lines = ['一致性检查结果：'];
  // Cue 群内裁决：摘要只展示 Turso 主库与 TiDB 备份两行；另一备份源仍在服务端内部比对与原始数据中保留，界面摘要不展示。
  for (const [key, name] of [['turso', 'Turso 主库'], ['tidb', 'TiDB 备份']]) {
    const s = sources[key];
    if (s && s.ok) lines.push(`${name}：${opsCountText(s.count != null ? s.count : counts[key])}，读取正常`);
    else lines.push(`${name}：读取失败，计数未知，本项无法比对`);
  }
  const diffs = (r && r.differences) || {};
  if (diffs.tidb) lines.push(...opsDiffLines('Turso 与 TiDB 备份比对', diffs.tidb, 'Turso 主库', 'TiDB 备份'));
  // 备份失败状态（只存 Turso、不进一致性比对）：仅提示计数，不计入 totalDiff；total 为 null 表示读取失败。
  const backupFailures = (r && r.backup_failures) || {};
  if (backupFailures.total === null || backupFailures.total === undefined) lines.push('备份同步失败记录：读取失败，计数未知（状态表只存 Turso，不参与一致性比对）。');
  else if (backupFailures.total > 0) lines.push(`备份同步失败记录：${backupFailures.total} 条（同步失败留痕，只存 Turso、不参与一致性比对；处理完再次同步成功后自动清行）。`);
  else lines.push('备份同步失败记录：0 条（状态表只存 Turso，不参与一致性比对）。');
  const totalDiff = [diffs.tidb].reduce((sum, d) => sum + (d ? (d.only_in_main || []).length + (d.only_in_backup || []).length + (d.title_mismatch || []).length + (d.tags_mismatch || []).length : 0), 0);
  const failedCount = ['turso', 'tidb'].filter((k) => !(sources[k] && sources[k].ok)).length;
  const anySourceFailed = failedCount > 0;
  if (totalDiff === 0 && !anySourceFailed) lines.push('结论：Turso 主库与 TiDB 备份条数、标题与标签一致，未发现差异。');
  else if (failedCount === 2) lines.push('结论：Turso 主库与 TiDB 备份均读取失败，本次未能比对，请稍后重试；如反复失败，把这行文案发给 Cue 排查。检查只读，未改动任何数据。');
  else if (totalDiff === 0) lines.push('结论：有库读取失败，本次未能完整比对，完整结论待该库恢复后重查。');
  else lines.push(`结论：发现差异共 ${totalDiff} 项（明细见上）；备份里仅有而主库没有的记录也可能是已删未同步，需人工确认，本检查不自动删改任何数据。`);
  if (r && r.note) lines.push(`说明：${r.note}`);
  return lines.join('\n');
}

function formatExportSummary(r) {
  const lines = ['导出结果：'];
  if (r && r.ok) lines.push('状态：成功');
  else lines.push(`状态：${r && r.error ? r.error : '未知'}`);
  lines.push(`Turso 主库已通过留言：${opsCountText(r && r.turso_approved)}`);
  lines.push(`本次写入 TiDB 归档：${opsCountText(r && r.exported)}`);
  lines.push(`TiDB 归档表现有：${opsCountText(r && r.archive_count)}`);
  lines.push('只导出已通过留言，不含 IP 哈希；未改动现有留言。');
  return lines.join('\n');
}

// 维护区输出：默认中文摘要（textContent 渲染），有原始数据时附「查看原始」按钮展开原始 JSON。
function setOpsOut(text, raw) {
  const out = document.getElementById('ops-out');
  if (!out) return;
  out.replaceChildren();
  const summary = document.createElement('span');
  summary.className = 'ops-summary';
  summary.textContent = text;
  out.appendChild(summary);
  if (raw != null) {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'ops-raw-toggle';
    btn.textContent = '查看原始';
    btn.setAttribute('aria-expanded', 'false');
    const pre = document.createElement('pre');
    pre.className = 'ops-raw';
    pre.hidden = true;
    pre.textContent = JSON.stringify(raw, null, 2);
    btn.addEventListener('click', () => {
      const open = pre.hidden;
      pre.hidden = !open;
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
      btn.textContent = open ? '收起原始' : '查看原始';
    });
    out.appendChild(btn);
    out.appendChild(pre);
  }
}

async function exportGuestbook() {
  if (opsBusy) return;
  opsBusy = true;
  setOpsBusy(true);
  const out = document.getElementById('ops-out');
  setOpsOut('导出中…', null);
  try {
    const r = await api('/api/admin/guestbook-export', { method: 'POST' });
    setOpsOut(formatExportSummary(r), r);
    loadGuestbook();
  } catch (e) {
    setOpsOut('导出失败：' + opsErrorText(e) + '。请稍后重试；如仍失败，把这行文案发给 Cue 排查（已通过留言仍在 Turso 主库，未丢失）。', null);
  } finally {
    opsBusy = false;
    setOpsBusy(false);
  }
}

async function checkConsistency() {
  if (opsBusy) return;
  opsBusy = true;
  setOpsBusy(true);
  const out = document.getElementById('ops-out');
  setOpsOut('检查中…', null);
  try {
    const r = await api('/api/admin/consistency');
    setOpsOut(formatConsistencySummary(r), r);
  } catch (e) {
    setOpsOut('检查失败：' + opsErrorText(e) + '。请稍后重试；如仍失败，把这行文案发给 Cue 排查。检查只读、未改动任何数据。', null);
  } finally {
    opsBusy = false;
    setOpsBusy(false);
  }
}

function initG() {
  if (!window.google || !window.google.accounts || !window.google.accounts.id) {
    setMsg('登录组件加载失败，请检查网络后刷新页面重试', 'error');
    return;
  }
  google.accounts.id.initialize({
    client_id: '967120186435-fnmn21ima3bqfeutr64oabsvno7bhu0d.apps.googleusercontent.com',
    callback: async (r) => {
      try {
        const session = await fetch('/api/admin/session', { method: 'POST', headers: { Authorization: 'Bearer ' + r.credential } });
        if (!session.ok) throw new Error('session failed');
        lastSessionRenewal = Date.now();
        await load();
      } catch (e) {
        setMsg('登录会话建立失败，请重试', 'error');
      }
    },
  });
  renderGsiButton();
}

document.addEventListener('DOMContentLoaded', async () => {
  try{ const r=await fetch('/api/admin/session', { cache: 'no-store' }); if(r.ok){ lastSessionRenewal = Date.now(); setMsg('已登录（会话保持中）', 'ok'); load(); } }catch(e){}
  document.getElementById('btn-up').addEventListener('click', up);
  document.getElementById('btn-gb-export').addEventListener('click', exportGuestbook);
  document.getElementById('btn-consistency').addEventListener('click', checkConsistency);
  document.querySelectorAll('.visit-range-btn').forEach((b) => {
    b.addEventListener('click', () => {
      const r = b.dataset.visitRange;
      if (r !== visitRange) visitRange = r;
      loadVisit();
    });
  });
  document.getElementById('btn-mat-toggle').addEventListener('click', () => {
    matListExpanded = !matListExpanded;
    applyMatListCollapsed();
  });
  document.getElementById('btn-gb-toggle').addEventListener('click', () => {
    gbListExpanded = !gbListExpanded;
    applyGbListCollapsed();
  });
  document.getElementById('f').addEventListener('change', () => {
    confirmedDuplicate = false;
    syncTitleFromFile();
  });
  document.getElementById('title').addEventListener('input', () => { confirmedDuplicate = false; });
  applyMatListCollapsed();
  applyGbListCollapsed();
  const settingsBtn = document.getElementById('settings-btn');
  if (settingsBtn) settingsBtn.addEventListener('click', () => {
    const panel = document.getElementById('settings-panel');
    setSettingsOpen(!(panel && !panel.hidden));
  });
  document.addEventListener('keydown', (e) => {
    if (e.key !== 'Escape') return;
    const panel = document.getElementById('settings-panel');
    if (panel && !panel.hidden) {
      setSettingsOpen(false);
      if (settingsBtn) settingsBtn.focus();
    }
  });
  document.addEventListener('pointerdown', (e) => {
    const menu = document.querySelector('.settings-menu');
    const panel = document.getElementById('settings-panel');
    if (menu && panel && !panel.hidden && !menu.contains(e.target)) setSettingsOpen(false);
  });
  // 主题开关：浅/深实色开关（高44px），点击经 js-init 定主题并重渲 GSI
  syncThemeSwitchUi();
  const lightBtn = document.getElementById('theme-light-btn');
  const darkBtn = document.getElementById('theme-dark-btn');
  if (lightBtn) lightBtn.addEventListener('click', () => { if (window.sleepywhaleTheme) window.sleepywhaleTheme.set('light'); syncThemeSwitchUi(); renderGsiButton(); });
  if (darkBtn) darkBtn.addEventListener('click', () => { if (window.sleepywhaleTheme) window.sleepywhaleTheme.set('dark'); syncThemeSwitchUi(); renderGsiButton(); });
  window.addEventListener('sleepywhale:themechange', () => { syncThemeSwitchUi(); renderGsiButton(); });
  // 动态引入 GSI，避免依赖内联 onload 属性（便于开启严格 CSP）
  const s = document.createElement('script');
  s.src = 'https://accounts.google.com/gsi/client';
  s.async = true;
  s.defer = true;
  s.onload = initG;
  s.onerror = () => setMsg('登录组件加载失败，请检查网络后刷新页面重试', 'error');
  document.head.appendChild(s);
});
