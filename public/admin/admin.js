let token = '';

function setMsg(text) {
  document.getElementById('msg').textContent = text;
}

async function api(p, o = {}) {
  o.headers = { ...(o.headers || {}), Authorization: 'Bearer ' + token };
  const r = await fetch(p, o);
  if (!r.ok) {
    let msg = '请求失败（' + r.status + '）';
    try {
      const d = await r.json();
      if (d && typeof d.error === 'string') msg = d.error;
    } catch (e) {}
    throw new Error(msg);
  }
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
    document.getElementById('quota').textContent =
      `已用 ${q.used_mb} MB / 限额 ${q.limit_mb} MB（${q.count} 个文件）`;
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
    label.textContent = `${x.nickname ?? ''}：${x.content ?? ''}（${x.status ?? ''} · ${x.created_at ?? ''} · IP ${x.ip_hash_masked ?? ''}） `;
    li.appendChild(label);
    const mkBtn = (text, action) => {
      const b = document.createElement('button');
      b.type = 'button';
      b.textContent = text;
      b.addEventListener('click', () => gbAction(x.id, action));
      return b;
    };
    if (x.status === 'pending') {
      li.appendChild(mkBtn('通过（公开显示）', 'approve'));
      li.appendChild(document.createTextNode(' '));
    }
    if (x.status !== 'rejected') {
      li.appendChild(mkBtn(x.status === 'approved' ? '拒绝（下架，不再公开显示）' : '拒绝（不公开）', 'reject'));
      li.appendChild(document.createTextNode(' '));
    }
    li.appendChild(mkBtn('硬删（永久删除）', 'delete'));
    ul.appendChild(li);
  }
}

async function loadGuestbook() {
  try {
    renderGuestbook(await api('/api/admin/guestbook'));
  } catch (e) {
    document.getElementById('gb-msg').textContent = '留言加载失败：' + e.message;
  }
}

async function gbAction(id, action) {
  if (action === 'delete' && !confirm('硬删除这条留言？将永久删除，不可恢复，确认继续？')) return;
  try {
    const numericId = Number(id);
    if (!Number.isSafeInteger(numericId) || numericId <= 0) throw new Error('无效的留言 ID');
    await api('/api/admin/guestbook/' + action, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ id: numericId }),
    });
    loadGuestbook();
  } catch (e) {
    document.getElementById('gb-msg').textContent = '操作失败：' + e.message;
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
    callback: (r) => {
      token = r.credential;
      load();
    },
  });
  google.accounts.id.renderButton(document.getElementById('g'), { theme: 'filled_blue', size: 'large' });
}

document.addEventListener('DOMContentLoaded', () => {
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
