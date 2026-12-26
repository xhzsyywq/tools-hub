let gbBusy = false;
let lastSessionRenewal = 0;
let sessionRenewalPending = null;

function setMsg(text) {
  document.getElementById('msg').textContent = text;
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
    try {
      const d = await r.json();
      if (d && typeof d.error === 'string') msg = d.error;
    } catch (e) {}
    throw new Error(msg);
  }
  renewSessionAfterActivity();
  return r.json();
}

function renderList(items) {
  const ul = document.getElementById('list');
  ul.replaceChildren();
  if (!Array.isArray(items) || !items.length) {
    const li = document.createElement('li');
    li.textContent = '暂无';
    ul.appendChild(li);
    return;
  }
  for (const x of items) {
    const li = document.createElement('li');
    // 全部走 textContent，避免 title/category 中的恶意 HTML 被执行
    li.textContent = `${x.title ?? ''}（${x.category ?? ''} · ${Number(x.size_kb) || 0}KB）`;
    ul.appendChild(li);
  }
}

async function load() {
  try {
    const q = await api('/api/admin/quota');
    document.getElementById('panel').style.display = 'block';
    document.getElementById('gb-panel').style.display = 'block';
    setMsg('已登录');
    const quotaEl = document.getElementById('quota');
    quotaEl.replaceChildren();
    const dbs = Array.isArray(q.databases) ? q.databases : [{ name: 'Turso 主库', status: 'ok', count: q.count, used_mb: q.used_mb, limit_mb: q.limit_mb }];
    for (const db of dbs) {
      const line = document.createElement('div');
      line.textContent = db.status === 'ok'
        ? `${db.name}：已用约 ${db.used_mb} MB / 容量 ${db.limit_mb} MB（${db.count} 条）`
        : `${db.name}：${db.status === 'unconfigured' ? '未配置' : '查询失败'}`;
      quotaEl.appendChild(line);
    }
    if (q.note) { const n = document.createElement('div'); n.textContent = q.note; quotaEl.appendChild(n); }
    renderList(await api('/api/admin/list'));
    loadGuestbook();
  } catch (e) {
    setMsg('无权访问');
  }
}

function renderGuestbook(items) {
  const ul = document.getElementById('gb-list');
  const badge = document.getElementById('gb-pending-count');
  ul.replaceChildren();
  const pending = (Array.isArray(items) ? items : []).filter((x) => x.status === 'pending').length;
  badge.textContent = pending ? `（待审 ${pending}）` : '';
  if (!Array.isArray(items) || !items.length) {
    const li = document.createElement('li');
    li.textContent = '暂无留言';
    ul.appendChild(li);
    return;
  }
  for (const x of items) {
    const li = document.createElement('li');
    // 全部走 textContent，避免留言正文中的恶意 HTML 被执行
    const label = document.createElement('span');
    label.className = 'gb-label';
    const statusText = { pending: '待审核', approved: '已通过', rejected: '已拒绝' }[x.status] || x.status || '';
    const geo = [x.geo_country, x.geo_region, x.geo_city].filter(Boolean).join(' / ') || '未知';
    label.textContent = `${x.nickname ?? ''}：${x.content ?? ''}（${statusText} · ${x.created_at ?? ''} · IP ${x.client_ip || '未知'} · 地理位置 ${geo}）`;
    li.appendChild(label);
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
}

async function loadGuestbook() {
  try {
    renderGuestbook(await api('/api/admin/guestbook'));
    return true;
  } catch (e) {
    document.getElementById('gb-msg').textContent = '留言加载失败：' + e.message;
    return false;
  }
}

async function gbAction(id, action) {
  if (gbBusy) return;
  if (action === 'delete' && !confirm('硬删除这条留言？将永久删除，不可恢复，确认继续？')) return;
  const msg = document.getElementById('gb-msg');
  gbBusy = true;
  document.querySelectorAll('#gb-list button').forEach((b) => { b.disabled = true; });
  msg.textContent = '处理中…';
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
    msg.textContent = refreshed ? label + '。' : label + '，但列表刷新失败，请重新加载页面。';
  } catch (e) {
    msg.textContent = '操作失败：' + e.message;
  } finally {
    gbBusy = false;
    document.querySelectorAll('#gb-list button').forEach((b) => { b.disabled = false; });
  }
}

async function up() {
  const file = document.getElementById('f').files[0];
  if (!file) return alert('选文件');
  const fd = new FormData();
  fd.append('file', file);
  fd.append('title', document.getElementById('title').value || file.name);
  fd.append('category', document.getElementById('cat').value);
  try {
    await api('/api/admin/upload', { method: 'POST', body: fd });
    alert('上传成功');
    load();
  } catch (e) {
    alert('失败：' + e.message);
  }
}

async function exportGuestbook() {
  const out = document.getElementById('ops-out');
  out.textContent = '导出中…';
  try {
    const r = await api('/api/admin/guestbook-export', { method: 'POST' });
    out.textContent = JSON.stringify(r, null, 2);
    loadGuestbook();
  } catch (e) {
    out.textContent = '导出失败：' + e.message;
  }
}

async function checkConsistency() {
  const out = document.getElementById('ops-out');
  out.textContent = '检查中…';
  try {
    const r = await api('/api/admin/consistency');
    out.textContent = JSON.stringify(r, null, 2);
  } catch (e) {
    out.textContent = '检查失败：' + e.message;
  }
}

function initG() {
  google.accounts.id.initialize({
    client_id: '967120186435-fnmn21ima3bqfeutr64oabsvno7bhu0d.apps.googleusercontent.com',
    callback: async (r) => {
      try {
        const session = await fetch('/api/admin/session', { method: 'POST', headers: { Authorization: 'Bearer ' + r.credential } });
        if (!session.ok) throw new Error('session failed');
        lastSessionRenewal = Date.now();
        await load();
      } catch (e) {
        setMsg('登录会话建立失败，请重试');
      }
    },
  });
  google.accounts.id.renderButton(document.getElementById('g'), { theme: 'filled_blue', size: 'large' });
}

document.addEventListener('DOMContentLoaded', async () => {
  try{ const r=await fetch('/api/admin/session', { cache: 'no-store' }); if(r.ok){ lastSessionRenewal = Date.now(); setMsg('已登录（会话保持中）'); load(); } }catch(e){}
  document.getElementById('btn-up').addEventListener('click', up);
  document.getElementById('btn-gb-export').addEventListener('click', exportGuestbook);
  document.getElementById('btn-consistency').addEventListener('click', checkConsistency);
  // 动态引入 GSI，避免依赖内联 onload 属性（便于开启严格 CSP）
  const s = document.createElement('script');
  s.src = 'https://accounts.google.com/gsi/client';
  s.async = true;
  s.defer = true;
  s.onload = initG;
  document.head.appendChild(s);
});
