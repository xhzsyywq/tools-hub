/* 服务异常置顶条：平时隐藏；页面关键资源或本站接口加载失败时显示。
   健康检查直达 Altare 容器自身地址，不经主站域名，主站全挂时收藏直达照样能进。 */
(function () {
  var HEALTH_URL = 'https://deepsleep.go.altare.global/health';
  var shown = false;

  function showBanner() {
    if (shown) return;
    shown = true;
    var bar = document.createElement('div');
    bar.className = 'health-banner';
    bar.setAttribute('role', 'alert');
    var text = document.createElement('span');
    text.className = 'health-banner-text';
    text.textContent = '网站服务出现错误，请查看';
    var link = document.createElement('a');
    link.href = HEALTH_URL;
    link.textContent = '健康检查';
    var tail = document.createElement('span');
    tail.className = 'health-banner-text';
    tail.textContent = '，详情请联系网站管理员 ';
    var mail = document.createElement('a');
    mail.href = 'mailto:asiamarier245@gmail.com';
    mail.textContent = 'asiamarier245@gmail.com';
    bar.appendChild(text);
    bar.appendChild(link);
    bar.appendChild(tail);
    bar.appendChild(mail);
    document.body.insertBefore(bar, document.body.firstChild);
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
        if (url && sameOrigin(url) && res && res.status >= 500) showBanner();
        return res;
      }).catch(function (err) {
        if (url && sameOrigin(url)) showBanner();
        throw err;
      });
    };
  }

  /* 关键脚本加载失败时显示（脚本在文档流中排在置顶条脚本之后时生效） */
  document.addEventListener('error', function (e) {
    var t = e.target;
    if (t && (t.tagName === 'SCRIPT' || t.tagName === 'LINK') && t.src) showBanner();
  }, true);

  window.sleepywhaleHealthBanner = { show: showBanner, url: HEALTH_URL };
})();
