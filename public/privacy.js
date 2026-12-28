(function () {
  "use strict";
  var bl = document.getElementById("btnLight");
  var bd = document.getElementById("btnDark");
  function sync(theme) {
    if (bl) bl.setAttribute("aria-pressed", theme === "light" ? "true" : "false");
    if (bd) bd.setAttribute("aria-pressed", theme === "dark" ? "true" : "false");
  }
  function apply(theme) {
    var root = document.documentElement;
    if (theme === "dark") root.setAttribute("data-theme", "dark");
    else root.removeAttribute("data-theme");
    root.setAttribute("data-theme-resolved", theme);
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", theme === "dark" ? "#0A141F" : "#F5F5F7");
    sync(theme);
  }
  function current() {
    var saved = null;
    try { saved = localStorage.getItem("sw-theme"); } catch (e) {}
    if (saved === "dark" || saved === "light") return saved;
    return window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  }
  if (bl) bl.addEventListener("click", function () {
    try { localStorage.setItem("sw-theme", "light"); } catch (e) {}
    apply("light");
  });
  if (bd) bd.addEventListener("click", function () {
    try { localStorage.setItem("sw-theme", "dark"); } catch (e) {}
    apply("dark");
  });
  apply(current());

  /* 四节统一折叠：默认收起只露标题行；页脚锚点直达（#cookie 等）加载时自动展开对应节并保持展开，hashchange 同样处理 */
  var privacySections = ["privacy", "cookie", "prohibited", "resources"];
  function privacyApply(sid, expanded) {
    var btn = document.getElementById("btn-" + sid + "-toggle");
    var wrap = document.getElementById(sid + "-collapse-wrap");
    var inner = document.getElementById(sid + "-collapse-inner");
    if (!btn || !wrap || !inner) return;
    btn.setAttribute("aria-expanded", expanded ? "true" : "false");
    var title = btn.querySelector(".fold-head-title");
    var titleText = title ? title.textContent : sid;
    var lbl = expanded ? ("收起" + titleText) : ("展开" + titleText);
    btn.setAttribute("aria-label", lbl); btn.title = lbl;
    wrap.classList.toggle("is-collapsed", !expanded);
    inner.setAttribute("aria-hidden", expanded ? "false" : "true");
    inner.inert = !expanded;
  }
  function privacyExpandForHash() {
    var hash = (window.location.hash || "").replace(/^#/, "");
    if (privacySections.indexOf(hash) === -1) return;
    privacyApply(hash, true);
    var sec = document.getElementById(hash);
    if (sec && sec.scrollIntoView) {
      /* 展开后内容高度变化，下一帧再对齐锚点落点，避免被收起态高度带偏 */
      requestAnimationFrame(function(){ sec.scrollIntoView(); });
    }
  }
  privacySections.forEach(function (sid) {
    var btn = document.getElementById("btn-" + sid + "-toggle");
    if (!btn) return;
    privacyApply(sid, false);
    btn.addEventListener("click", function () {
      var expanded = btn.getAttribute("aria-expanded") !== "true";
      privacyApply(sid, expanded);
    });
  });
  privacyExpandForHash();
  window.addEventListener("hashchange", privacyExpandForHash);
})();
