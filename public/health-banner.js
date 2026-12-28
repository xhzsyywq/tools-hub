/* 服务异常弹窗：平时隐藏；页面关键资源或本站接口加载失败时居中弹出小页面。
   健康检查直达 Altare 容器自身地址，不经主站域名，主站全挂时收藏直达照样能进。 */
(function () {
  var HEALTH_URL = 'https://deepsleep.go.altare.global/health';
  var ADMIN_EMAIL = 'deepysleep@muse.ai';
  var shown = false;
  var dismissed = false;

  function hideModal() {
    var overlay = document.getElementById('health-modal-overlay');
    if (overlay && overlay.parentNode) overlay.parentNode.removeChild(overlay);
    dismissed = true;
  }

  function showModal() {
    if (shown || dismissed) return;
    shown = true;
    var overlay = document.createElement('div');
    overlay.className = 'health-modal-overlay';
    overlay.id = 'health-modal-overlay';
    var card = document.createElement('div');
    card.className = 'health-modal';
    card.setAttribute('role', 'alertdialog');
    card.setAttribute('aria-modal', 'true');
    card.setAttribute('aria-labelledby', 'health-modal-title');

    var text = document.createElement('p');
    text.className = 'health-modal-text';
    text.id = 'health-modal-title';
    text.textContent = '你仍可浏览部分页面，可能会出现部分问题，详情请查看健康检查';

    var link = document.createElement('a');
    link.className = 'health-modal-primary';
    link.href = HEALTH_URL;
    link.textContent = '健康检查';

    var closeBtn = document.createElement('button');
    closeBtn.type = 'button';
    closeBtn.className = 'health-modal-close';
    closeBtn.textContent = '继续浏览';
    closeBtn.addEventListener('click', hideModal);

    var mail = document.createElement('a');
    mail.className = 'health-modal-mail';
    mail.href = 'mailto:' + ADMIN_EMAIL;
    mail.textContent = '联系网站管理员：' + ADMIN_EMAIL;

    card.appendChild(text);
    card.appendChild(link);
    card.appendChild(closeBtn);
    card.appendChild(mail);
    overlay.appendChild(card);
    document.body.appendChild(overlay);
    try { link.focus(); } catch (e) {}
  }

  function sameOrigin(url) {
    try {
      var u = new URL(url, location.href);
      return u.origin === location.origin;
    } catch (e) {
      return false;
    }
  }

  /* 本站接口请求失败（网络错误或 5xx）时显示 */
  if (window.fetch) {
    var origFetch = window.fetch;
    window.fetch = function () {
      var args = arguments;
      var url = '';
      try { url = typeof args[0] === 'string' ? args[0] : (args[0] && args[0].url) || ''; } catch (e) {}
      return origFetch.apply(this, args).then(function (res) {
        if (url && sameOrigin(url) && res && res.status >= 500) showModal();
        return res;
      }).catch(function (err) {
        if (url && sameOrigin(url) && !(err && err.name === 'AbortError')) showModal();
        throw err;
      });
    };
  }

  /* 本站同源关键脚本/样式加载失败时显示；跨域脚本（如边缘统计 beacon）失败不弹 */
  document.addEventListener('error', function (e) {
    var t = e.target;
    if (!t) return;
    var url = '';
    if (t.tagName === 'SCRIPT') url = t.src || '';
    else if (t.tagName === 'LINK') url = t.href || '';
    else return;
    if (url && sameOrigin(url)) showModal();
  }, true);

  window.sleepywhaleHealthBanner = { show: showModal, url: HEALTH_URL };
})();
