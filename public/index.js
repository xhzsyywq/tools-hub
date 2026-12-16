function tick() {
  document.getElementById('clock').textContent = new Date().toLocaleString('zh-CN', { hour12: false });
}
tick();
setInterval(tick, 1000);

function safeHref(raw) {
  // 只允许站内 /materials/ 相对路径，拒绝 javascript:、data:、协议相对等
  if (typeof raw !== 'string') return '#';
  if (!/^\/materials\/[A-Za-z0-9._\-%\u4e00-\u9fa5【】]+$/.test(raw)) return '#';
  return raw;
}

fetch('/api/materials')
  .then((r) => r.json())
  .then((d) => {
    const el = document.getElementById('list');
    el.replaceChildren();
    if (!Array.isArray(d) || !d.length) {
      const li = document.createElement('li');
      li.textContent = '还没有资料，慢慢往里添。';
      el.appendChild(li);
      return;
    }
    for (const m of d) {
      const li = document.createElement('li');
      const a = document.createElement('a');
      a.href = safeHref(m.file_url);
      a.textContent = String(m.title ?? '');
      li.appendChild(a);
      const meta = [m.category, m.type].filter(Boolean).join(' · ');
      if (meta) li.appendChild(document.createTextNode(' — ' + meta));
      if (m.tags) {
        const span = document.createElement('span');
        span.textContent = ' ' + m.tags;
        li.appendChild(span);
      }
      el.appendChild(li);
    }
  })
  .catch(() => {
    const el = document.getElementById('list');
    el.replaceChildren();
    const li = document.createElement('li');
    li.textContent = '资料列表暂时打不开，稍后再来看看。';
    el.appendChild(li);
  });
