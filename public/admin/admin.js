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
    setMsg('已登录');
    document.getElementById('quota').textContent =
      `已用 ${q.used_mb} MB / 限额 ${q.limit_mb} MB（${q.count} 个文件）`;
    renderList(await api('/api/admin/list'));
  } catch (e) {
    setMsg('无权访问');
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
  // 动态引入 GSI，避免依赖内联 onload 属性（便于开启严格 CSP）
  const s = document.createElement('script');
  s.src = 'https://accounts.google.com/gsi/client';
  s.async = true;
  s.defer = true;
  s.onload = initG;
  document.head.appendChild(s);
});
