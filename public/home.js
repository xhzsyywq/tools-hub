(function(){
  "use strict";
  window.__swHomeReady = true;
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------- 实时时钟 ---------- */
  var navClock = document.getElementById("navClock");
  var navDate = document.getElementById("navDate");
  var heroClock = document.getElementById("heroClock");
  var heroDate = document.getElementById("heroDate");
  var WEEK = ["周日","周一","周二","周三","周四","周五","周六"];
  function pad(n){ return (n < 10 ? "0" : "") + n; }
  function tick(){
    var now = new Date();
    var hms = pad(now.getHours()) + ":" + pad(now.getMinutes()) + ":" + pad(now.getSeconds());
    var dateStr = (now.getMonth() + 1) + "月" + now.getDate() + "日 " + WEEK[now.getDay()];
    if (navClock) navClock.textContent = hms;
    if (navDate) navDate.textContent = dateStr;
    if (heroClock) { heroClock.textContent = hms; heroClock.setAttribute("datetime", now.toISOString()); }
    if (heroDate) heroDate.textContent = dateStr;
  }
  tick();
  setInterval(tick, 1000);

  /* ---------- 主题切换（浅/深，默认跟随系统，手动后记住） ---------- */
  var rootEl = document.documentElement;
  var sysDark = window.matchMedia("(prefers-color-scheme: dark)");
  var themeAnimTimer = null;
  function currentTheme(){
    var savedTheme = null;
    try { savedTheme = localStorage.getItem("sw-theme"); } catch (e) {}
    if (savedTheme === "dark" || savedTheme === "light") return savedTheme;
    return sysDark.matches ? "dark" : "light";
  }
  function applyPictureTheme(theme){
    document.querySelectorAll("picture[data-theme-picture]").forEach(function(pic){
      var kind = pic.getAttribute("data-theme-picture");
      var source = pic.querySelector("source");
      var img = pic.querySelector("img");
      if (!source || !img || !kind) return;
      if (kind === "hero") {
        source.setAttribute("srcset", "/assets/img/hero-" + theme + "-mobile-800.webp?v=20261227wm 800w, /assets/img/hero-" + theme + "-desktop-1600.webp?v=20261227wm 1600w, /assets/img/hero-" + theme + "-hidpi-3200.webp?v=20261227wm 3200w");
        img.setAttribute("src", "/assets/img/hero-" + theme + "-desktop-1600.jpg?v=20261227wm");
        img.setAttribute("srcset", "/assets/img/hero-" + theme + "-mobile-800.jpg?v=20261227wm 800w, /assets/img/hero-" + theme + "-desktop-1600.jpg?v=20261227wm 1600w, /assets/img/hero-" + theme + "-hidpi-3200.jpg?v=20261227wm 3200w");
        img.setAttribute("alt", theme === "dark" ? "主视觉插画：夜晚窗边，台灯下戴耳机的人影与窗外城市灯火" : "主视觉插画：浅色海岸浪花");
      } else if (kind.indexOf("card-") === 0) {
        source.setAttribute("srcset", "/assets/img/" + kind + "-" + theme + "-mobile-600.webp?v=20261227wm 600w, /assets/img/" + kind + "-" + theme + "-desktop-900.webp?v=20261227wm 900w, /assets/img/" + kind + "-" + theme + "-hidpi-1800.webp?v=20261227wm 1800w");
        img.setAttribute("src", "/assets/img/" + kind + "-" + theme + "-desktop-900.jpg?v=20261227wm");
        img.setAttribute("srcset", "/assets/img/" + kind + "-" + theme + "-mobile-600.jpg?v=20261227wm 600w, /assets/img/" + kind + "-" + theme + "-desktop-900.jpg?v=20261227wm 900w, /assets/img/" + kind + "-" + theme + "-hidpi-1800.jpg?v=20261227wm 1800w");
      }
      img.classList.remove("loaded");
      if (img.complete && img.naturalWidth > 0) img.classList.add("loaded");
    });
  }
  function syncThemeButtons(theme){
    var bl = document.getElementById("btnLight");
    var bd = document.getElementById("btnDark");
    if (bl) bl.setAttribute("aria-pressed", theme === "light" ? "true" : "false");
    if (bd) bd.setAttribute("aria-pressed", theme === "dark" ? "true" : "false");
  }
  function applyTheme(theme, animate){
    if (theme === "dark") rootEl.setAttribute("data-theme", "dark");
    else rootEl.removeAttribute("data-theme");
    rootEl.setAttribute("data-theme-resolved", theme);
    if (animate && !reduceMotion) {
      rootEl.classList.add("theme-anim");
      if (themeAnimTimer) clearTimeout(themeAnimTimer);
      themeAnimTimer = setTimeout(function(){ rootEl.classList.remove("theme-anim"); }, 260);
    }
    applyPictureTheme(theme);
    syncThemeButtons(theme);
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", theme === "dark" ? "#0A141F" : "#F5F5F7");
  }
  var btnLightEl = document.getElementById("btnLight");
  var btnDarkEl = document.getElementById("btnDark");
  if (btnLightEl) btnLightEl.addEventListener("click", function(){
    try { localStorage.setItem("sw-theme", "light"); } catch (e) {}
    applyTheme("light", true);
  });
  if (btnDarkEl) btnDarkEl.addEventListener("click", function(){
    try { localStorage.setItem("sw-theme", "dark"); } catch (e) {}
    applyTheme("dark", true);
  });
  if (sysDark && sysDark.addEventListener) {
    sysDark.addEventListener("change", function(){
      var savedTheme = null;
      try { savedTheme = localStorage.getItem("sw-theme"); } catch (e) {}
      if (savedTheme !== "dark" && savedTheme !== "light") applyTheme(currentTheme(), true);
    });
  }
  applyTheme(currentTheme(), false);
  /* ---------- 设置连点 5 次弹出登录控制台（仅内存计数，不持久化） ---------- */
  var settingsBtn = document.getElementById("settingsBtn");
  var adminLogin = document.getElementById("adminLogin");
  var settingsClicks = 0;
  var settingsLastAt = 0;
  if (settingsBtn && adminLogin) {
    settingsBtn.addEventListener("click", function(){
      var now = Date.now();
      if (now - settingsLastAt <= 2000) settingsClicks += 1;
      else settingsClicks = 1;
      settingsLastAt = now;
      if (settingsClicks >= 5) {
        adminLogin.classList.add("show");
        settingsClicks = 0;
        settingsLastAt = 0;
      }
    });
  }
  /* ---------- 图片淡入 ---------- */
  document.querySelectorAll(".art img, .card img.thumb").forEach(function(img){
    if (img.complete && img.naturalWidth > 0) img.classList.add("loaded");
    img.addEventListener("load", function(){ img.classList.add("loaded"); });
    img.addEventListener("error", function(){ img.classList.add("loaded"); });
  });
  setTimeout(function(){
    document.querySelectorAll(".art img, .card img.thumb").forEach(function(img){ img.classList.add("loaded"); });
  }, 1200);

  /* ---------- 滚动渐显 + 背景逐段变沉 ---------- */
  var revealEls = Array.prototype.slice.call(document.querySelectorAll(".rv"));
  function revealAll(){ revealEls.forEach(function(el){ el.classList.add("in"); }); }
  if ("IntersectionObserver" in window && !reduceMotion){
    var revealIO = new IntersectionObserver(function(entries){
      entries.forEach(function(entry){
        if (entry.isIntersecting){
          entry.target.classList.add("in");
          revealIO.unobserve(entry.target);
        }
      });
    }, { threshold: 0.04, rootMargin: "0px 0px 14% 0px" });
    revealEls.forEach(function(el){ revealIO.observe(el); });
  } else {
    revealAll();
  }


	  /* ---------- Cookie 选择与访问计数 ----------
     首次打开显示底部横幅（接受/拒绝）；选择只存本地 localStorage 键 sw-cookie（accepted/rejected），
     清掉浏览器数据后重新询问。未选择或拒绝：不发访客 Cookie、不上传设备档，浏览/留言/切主题不受影响。
     接受后才上报粗粒度设备档（device/screen/dpr/touch/theme/lang，字段名为前端暂定语义命名，
     待与 001 后端分支最终接口对齐；后端就绪前多余字段会被忽略，计数照常）。
     只报档位，不报完整 UA/精确 IP/型号/指纹。失败静默。 */
  var CK_KEY = "sw-cookie";
  function ckStored() { try { return localStorage.getItem(CK_KEY); } catch (e) { return null; } }
  /* 字段与枚举对齐 001 后端定版（feat/visitor-cookie-20261227）：consent 仅 "accepted" 算同意，
     后端据此发 sw_visitor Cookie（90天/HttpOnly/Secure/SameSite=Lax）并按设备档汇总；
     stay/browser 已对齐 001 补定版（stay=lt10|10to60|gt60，browser=chrome|safari|firefox|edge|samsung|other）。 */
  function stayBucket(ms) {
    var sec = ms / 1000;
    return sec < 10 ? "lt10" : (sec <= 60 ? "10to60" : "gt60");
  }
  function browserClass() {
    var ua = navigator.userAgent || "";
    if (/Edg\//.test(ua)) return "edge";
    if (/SamsungBrowser\//.test(ua)) return "samsung";
    if (/OPR\/|Opera/.test(ua)) return "other";
    if (/Chrome\//.test(ua) || /CriOS\//.test(ua)) return "chrome";
    if (/Firefox\/|FxiOS\//.test(ua)) return "firefox";
    if (/Safari\//.test(ua)) return "safari";
    return "other";
  }
  /* 同一次访问只在离开或切到后台时上报一次，带真实停留粗档；sendBeacon 优先（页面隐藏时可靠发送），
     不支持时回退 fetch keepalive。去重保留：再次触发不双计。崩溃/强杀报不上可接受，不为它双计。 */
  var _visitStart = Date.now();
  var _visitReported = false;
  function reportVisitOnLeave() {
    if (_visitReported) return;
    if (ckStored() !== "accepted") return;
    _visitReported = true;
    try {
      var _w = window.innerWidth || 0;
      var _dpr = window.devicePixelRatio || 1;
      var _lang = (navigator.language || "").toLowerCase();
      var payload = JSON.stringify({
        path: window.location.pathname,
        consent: "accepted",
        device: _w <= 760 ? "mobile" : (_w <= 1100 ? "tablet" : "desktop"),
        width: _w <= 480 ? "le480" : (_w <= 768 ? "le768" : (_w <= 1024 ? "le1024" : "gt1024")),
        dpr: _dpr <= 1 ? "le1" : (_dpr <= 2 ? "le2" : "gt2"),
        touch: (("ontouchstart" in window) || (navigator.maxTouchPoints > 0)) ? "touch" : "notouch",
        theme: document.documentElement.getAttribute("data-theme") || "light",
        lang: _lang.indexOf("zh") === 0 ? "zh" : (_lang.indexOf("en") === 0 ? "en" : (_lang.indexOf("ja") === 0 ? "ja" : (_lang.indexOf("ko") === 0 ? "ko" : "other"))),
        stay: stayBucket(Date.now() - _visitStart),
        browser: browserClass()
      });
      var sent = false;
      try {
        if (navigator.sendBeacon) sent = navigator.sendBeacon("/api/visit", new Blob([payload], { type: "application/json" }));
      } catch (e) { sent = false; }
      if (!sent) {
        fetch("/api/visit", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          credentials: "same-origin",
          body: payload,
          keepalive: true
        }).catch(function(){});
      }
    } catch (e) {}
  }
  document.addEventListener("visibilitychange", function () {
    if (document.visibilityState === "hidden") reportVisitOnLeave();
  });
  window.addEventListener("pagehide", reportVisitOnLeave);
  var _ck = ckStored();
  if (_ck === "accepted") {
    /* 已接受：等离开时报一次（带真实停留粗档），此处不立即上报。 */
  } else if (_ck !== "rejected") {
    var banner = document.getElementById("ckBanner");
    if (banner) {
      banner.classList.add("show");
      var acceptBtn = document.getElementById("ckAccept");
      var rejectBtn = document.getElementById("ckReject");
      if (acceptBtn) acceptBtn.addEventListener("click", function () {
        try { localStorage.setItem(CK_KEY, "accepted"); } catch (e) {}
        banner.classList.remove("show");
        /* 接受后不在此处立即上报，等离开/切后台时报一次（带真实停留粗档）。 */
      });
      if (rejectBtn) rejectBtn.addEventListener("click", function () {
        try { localStorage.setItem(CK_KEY, "rejected"); } catch (e) {}
        banner.classList.remove("show");
      });
    }
  }
  })();
