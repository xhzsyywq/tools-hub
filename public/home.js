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


	  /* ---------- 学习资料（Turso via /api/materials） ---------- */
	  /*__filterMaterials_start__*/
  /* 前台标签口径（Mousa 定版 03:31 第 3/4 项）：服务端是规范化唯一裁决方，
     前台只做展示匹配与本地容错显示——全角逗号同样作分隔、拉丁字母小写折叠匹配
     （中文不变），不自行改服务端上限口径。标签单选，与分类、关键词叠加。
     OBS-2 对齐（2026-12-27）：服务端 _tags.js 用整串 toLowerCase() 折叠
     （含 Ä→ä 等非 ASCII 拉丁），前台改用同一 toLowerCase()，不再仅折 [A-Z]；
     中文无大小写、toLowerCase 下不变，显示文本（display）仍保留原文。 */
  function foldTagKey(value){
    return String(value == null ? "" : value).toLowerCase();
  }
	  function parseTags(raw){
	    var seen = {};
	    var tags = [];
	    String(raw == null ? "" : raw).split(/[,，]/).forEach(function(part){
	      /* 与服务端规范化对齐（Q3）：先剔除 C0 控制字符，再 trim，剔除后为空丢弃 */
	      var display = part.replace(/[\u0000-\u001F]/g, "").trim();
	      if (!display) return;
	      var key = foldTagKey(display);
	      if (seen[key]) return;
	      seen[key] = true;
	      tags.push({ display: display, key: key });
	    });
	    return tags;
	  }
	  function deriveTags(rows){
	    var seen = {};
	    var tags = [];
	    (rows || []).forEach(function(row){
	      parseTags(row && row.tags).forEach(function(tag){
	        if (seen[tag.key]) return;
	        seen[tag.key] = true;
	        tags.push(tag);
	      });
	    });
	    return tags;
	  }
	  function filterMaterials(rows, query, category, tagKey){
	    var normalizedQuery = String(query || "").trim().toLowerCase();
	    var selectedCategory = category || "全部";
	    var selectedTagKey = tagKey ? foldTagKey(String(tagKey).trim()) : "";
	    return rows.filter(function(row){
	      if (selectedCategory !== "全部" && row.category !== selectedCategory) return false;
	      if (selectedTagKey){
	        var rowTags = parseTags(row.tags);
	        var hit = false;
	        for (var i = 0; i < rowTags.length; i++){ if (rowTags[i].key === selectedTagKey){ hit = true; break; } }
	        if (!hit) return false;
	      }
	      if (!normalizedQuery) return true;
	      return [row.title, row.category, row.tags, row.type].some(function(value){
	        return String(value == null ? "" : value).toLowerCase().indexOf(normalizedQuery) !== -1;
	      });
	    });
	  }
	  /*__filterMaterials_end__*/
	  var mList = document.getElementById("materialsList");
	  var mStatus = document.getElementById("materialsStatus");
	  var mCount = document.getElementById("materialsCount");
	  var mSearch = document.getElementById("materialsSearch");
	  var mClear = document.getElementById("materialsClear");
	  var mFilters = document.getElementById("materialsFilters");
	  var mTagFilters = document.getElementById("materialsTagFilters");
	  var mTagWrap = document.getElementById("materialsTagWrap");
			  var mToggle = document.getElementById("btn-mat-toggle-home");
			  var mWrap = document.getElementById("materials-collapse-wrap");
			  var mInner = document.getElementById("materials-collapse-inner");
			  var mExpanded = true;
			  var mHasItems = false;
		  function applyMatHomeCollapsed(){
		    if (!mToggle || !mWrap || !mInner) return;
		    mToggle.hidden = !mHasItems;
		    mToggle.setAttribute("aria-expanded", mExpanded ? "true" : "false");
		    var lbl = mExpanded ? "收起资料" : "展开资料";
		    mToggle.setAttribute("aria-label", lbl);
		    mToggle.title = lbl;
		    mWrap.classList.toggle("is-collapsed", !mExpanded);
		    mInner.setAttribute("aria-hidden", mExpanded ? "false" : "true");
		    mInner.inert = !mExpanded;
		  }
		  if (mToggle) mToggle.addEventListener("click", function(){
		    mExpanded = !mExpanded;
		    applyMatHomeCollapsed();
		  });
		  function expandMatHomeForFilter(){
		    if (!mExpanded){ mExpanded = true; applyMatHomeCollapsed(); }
		  }
  if (mList) {
    var allRows = [];
    var activeCategory = "全部";
    var activeTagKey = "";
    var loadingMaterials = false;
    function setFilterButtonState(){
      if (!mFilters) return;
      Array.prototype.forEach.call(mFilters.querySelectorAll(".mat-filter-btn"), function(button){
        var active = button.getAttribute("data-category") === activeCategory;
        button.classList.toggle("active", active);
        button.setAttribute("aria-pressed", active ? "true" : "false");
      });
    }
    function setTagButtonState(){
      if (!mTagFilters) return;
      Array.prototype.forEach.call(mTagFilters.querySelectorAll(".mat-tag-btn"), function(button){
        var active = button.getAttribute("data-tag-key") === activeTagKey;
        button.classList.toggle("active", active);
        button.setAttribute("aria-pressed", active ? "true" : "false");
      });
    }
    function renderTagFilters(){
      if (!mTagFilters) return;
      while (mTagFilters.firstChild) mTagFilters.removeChild(mTagFilters.firstChild);
      var tags = deriveTags(allRows);
      /* 无标签数据时整区隐藏，不显示空标签区 */
      if (mTagWrap) mTagWrap.hidden = !tags.length;
      if (!tags.length){
        activeTagKey = "";
        return;
      }
      tags.forEach(function(tag){
        var button = document.createElement("button");
        button.type = "button";
        button.className = "mat-tag-btn";
        button.setAttribute("data-tag-key", tag.key);
        button.textContent = tag.display;
        button.addEventListener("click", function(){
          /* 单选：点已选标签取消，其余互斥切换 */
          activeTagKey = activeTagKey === tag.key ? "" : tag.key;
          setTagButtonState();
          expandMatHomeForFilter();
          renderMaterials();
        });
        mTagFilters.appendChild(button);
      });
      setTagButtonState();
    }
    function renderFilters(){
      if (!mFilters) return;
      while (mFilters.firstChild) mFilters.removeChild(mFilters.firstChild);
      var categories = [];
      allRows.forEach(function(row){
        var name = String(row.category == null ? "" : row.category).trim();
        if (name && categories.indexOf(name) === -1) categories.push(name);
      });
      ["全部"].concat(categories).forEach(function(category){
        var button = document.createElement("button");
        button.type = "button";
        button.className = "mat-filter-btn";
        button.setAttribute("data-category", category);
        button.textContent = category;
        button.addEventListener("click", function(){
          activeCategory = category;
          setFilterButtonState();
          expandMatHomeForFilter();
          renderMaterials();
        });
        mFilters.appendChild(button);
      });
      setFilterButtonState();
    }
    function clearFilters(){
      if (mSearch) mSearch.value = "";
      activeCategory = "全部";
      activeTagKey = "";
      setFilterButtonState();
      setTagButtonState();
      expandMatHomeForFilter();
      renderMaterials();
    }
    function renderMaterials(){
      while (mList.firstChild) mList.removeChild(mList.firstChild);
      if (!allRows.length){
        mCount.textContent = "";
        mHasItems = false;
        mExpanded = true;
        applyMatHomeCollapsed();
        return;
      }
      mHasItems = true;
      var query = mSearch ? mSearch.value : "";
      var filteredRows = filterMaterials(allRows, query, activeCategory, activeTagKey);
      mCount.textContent = filteredRows.length + " / " + allRows.length + " 份";
      applyMatHomeCollapsed();
      if (!filteredRows.length){
        var empty = document.createElement("li");
        empty.className = "mat-empty";
        var emptyText = document.createElement("span");
        emptyText.textContent = "没有找到匹配的资料。换个关键词，或者点下面的按钮清掉筛选再看看。";
        var emptyClear = document.createElement("button");
        emptyClear.type = "button";
        emptyClear.className = "mat-clear";
        emptyClear.textContent = "清除筛选";
        emptyClear.addEventListener("click", function(){
          clearFilters();
          if (mSearch) mSearch.focus();
        });
        empty.appendChild(emptyText);
        empty.appendChild(emptyClear);
        mList.appendChild(empty);
        return;
      }
      filteredRows.forEach(function(row){
        var li = document.createElement("li");
        var a = document.createElement("a");
        var rawHref = row.file_url;
        a.href = typeof rawHref === "string" && /^\/materials\/[A-Za-z0-9._\-%\u4e00-\u9fa5【】]+$/.test(rawHref) ? rawHref : "#";
        a.target = "_blank"; a.rel = "noopener";
        a.className = "type-name"; a.textContent = String(row.title || "未命名").trim();
        var meta = document.createElement("span");
        meta.className = "type-desc";
        meta.textContent = [row.category, row.type && String(row.type).toUpperCase()].filter(Boolean).join(" · ");
        var rowTags = parseTags(row.tags);
        if (rowTags.length){
          var tagsWrap = document.createElement("span");
          tagsWrap.className = "mat-row-tags";
          rowTags.forEach(function(tag){
            var chip = document.createElement("button");
            chip.type = "button";
            chip.className = "mat-chip";
            chip.setAttribute("data-tag-key", tag.key);
            /* 安全展示：仅 textContent 写入标签文本，标签内 HTML 不解析 */
            chip.textContent = tag.display;
            chip.setAttribute("aria-pressed", activeTagKey === tag.key ? "true" : "false");
            if (activeTagKey === tag.key) chip.classList.add("active");
            chip.addEventListener("click", function(){
              activeTagKey = activeTagKey === tag.key ? "" : tag.key;
              setTagButtonState();
              expandMatHomeForFilter();
              renderMaterials();
            });
            tagsWrap.appendChild(chip);
          });
          li.appendChild(tagsWrap);
        }
        var size = document.createElement("span");
        size.className = "type-count";
        var kb = parseInt(row.size_kb, 10);
        size.textContent = kb ? (kb >= 1024 ? (kb/1024).toFixed(1) + " MB" : kb + " KB") : "";
        li.appendChild(a); li.appendChild(meta); li.appendChild(size);
        mList.appendChild(li);
      });
    }
    function renderMaterialsLoadFailed(focusRetry){
      while (mList.firstChild) mList.removeChild(mList.firstChild);
      mCount.textContent = "";
      mHasItems = true;
      mExpanded = true;
      var li = document.createElement("li");
      li.className = "mat-empty";
      var text = document.createElement("span");
      text.textContent = "资料加载失败，可能是网络暂时不可用。";
      var retry = document.createElement("button");
      retry.type = "button";
      retry.className = "mat-clear";
      retry.textContent = "重试";
      retry.addEventListener("click", function(){
        loadMaterials(true);
      });
      li.appendChild(text);
      li.appendChild(retry);
      mList.appendChild(li);
      applyMatHomeCollapsed();
      if (focusRetry) retry.focus();
    }
    function loadMaterials(isRetry){
      if (loadingMaterials) return;
      loadingMaterials = true;
      if (isRetry){
        mStatus.textContent = "正在重试 — 再读一遍资料列表";
        var existingRetry = mList.querySelector("button");
        if (existingRetry){ existingRetry.disabled = true; existingRetry.textContent = "重试中…"; }
      }
      fetch("/api/materials").then(function(r){
        if (!r.ok) throw new Error(r.status);
        return r.json();
      }).then(function(rows){
        loadingMaterials = false;
        allRows = Array.isArray(rows) ? rows : [];
        if (!allRows.length){
          mList.textContent = "";
          mStatus.textContent = "暂时没有资料 — 有新的会放进来";
          mCount.textContent = "";
          mHasItems = false;
          mExpanded = true;
          applyMatHomeCollapsed();
          renderFilters();
          renderTagFilters();
          return;
        }
        mHasItems = true;
        mStatus.textContent = "已加载 — 点标题就能打开";
        renderFilters();
        renderTagFilters();
        renderMaterials();
        if (isRetry && mSearch) mSearch.focus();
      }).catch(function(){
        loadingMaterials = false;
        mStatus.textContent = "加载失败 — 点下方重试，或者刷新页面";
        renderTagFilters();
        renderMaterialsLoadFailed(!!isRetry);
      });
    }
    if (mSearch) mSearch.addEventListener("input", function(){ expandMatHomeForFilter(); renderMaterials(); });
    if (mClear) mClear.addEventListener("click", function(){ clearFilters(); });
    loadMaterials(false);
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
  /* ---------- 美术欣赏：折叠（复用资料/留言同一套模式）+ 轮播 + 点图大图 ---------- */
  var artToggle = document.getElementById("btn-art-toggle-home");
  var artWrap = document.getElementById("art-share-collapse-wrap");
  var artInner = document.getElementById("art-share-collapse-inner");
  var artExpanded = true;
  function applyArtCollapsed(){
    if (!artToggle || !artWrap || !artInner) return;
    artToggle.setAttribute("aria-expanded", artExpanded ? "true" : "false");
    var lbl = artExpanded ? "收起美术欣赏" : "展开美术欣赏";
    artToggle.setAttribute("aria-label", lbl);
    artToggle.title = lbl;
    artWrap.classList.toggle("is-collapsed", !artExpanded);
    artInner.setAttribute("aria-hidden", artExpanded ? "false" : "true");
    artInner.inert = !artExpanded;
  }
  if (artToggle) artToggle.addEventListener("click", function(){
    artExpanded = !artExpanded;
    applyArtCollapsed();
  });
  applyArtCollapsed();
  var artTrack = document.getElementById("artCarouselTrack");
  var artControls = document.getElementById("artCarouselControls");
  var artPrev = document.getElementById("artCarouselPrev");
  var artNext = document.getElementById("artCarouselNext");
  var artStatus = document.getElementById("artCarouselStatus");
  if (artTrack && artControls && artPrev && artNext && artStatus) {
    var artSlides = artTrack.querySelectorAll(".art-item");
    function artIndex(){
      return Math.max(0, Math.min(artSlides.length - 1, Math.round(artTrack.scrollLeft / (artTrack.clientWidth || 1))));
    }
    function updateArtCarousel(){
      var index = artIndex();
      var link = artSlides[index] && artSlides[index].querySelector("[data-title]");
      artPrev.disabled = index === 0;
      artNext.disabled = index === artSlides.length - 1;
      artStatus.textContent = (index + 1) + " / " + artSlides.length + (link ? " \u00b7 " + link.getAttribute("data-title") : "");
    }
    var artScrollFrame = null;
    function cancelArtScroll(){ if (artScrollFrame) { cancelAnimationFrame(artScrollFrame); artScrollFrame = null; } }
    function goArtSlide(index){
      index = Math.max(0, Math.min(artSlides.length - 1, index));
      var target = index * artTrack.clientWidth;
      if (reduceMotion) { artTrack.scrollTo(target, 0); updateArtCarousel(); return; }
      cancelArtScroll();
      var start = artTrack.scrollLeft;
      var startAt = null;
      function step(now){
        if (startAt === null) startAt = now;
        var p = Math.min(1, (now - startAt) / 320);
        var eased = 1 - Math.pow(1 - p, 3);
        artTrack.scrollLeft = Math.round(start + (target - start) * eased);
        updateArtCarousel();
        if (p < 1) artScrollFrame = requestAnimationFrame(step);
        else { artScrollFrame = null; updateArtCarousel(); }
      }
      artScrollFrame = requestAnimationFrame(step);
    }
    if (artSlides.length) {
      artControls.hidden = false;
      artPrev.addEventListener("click", function(){ goArtSlide(artIndex() - 1); });
      artNext.addEventListener("click", function(){ goArtSlide(artIndex() + 1); });
      artTrack.addEventListener("scroll", updateArtCarousel, { passive: true });
      artTrack.addEventListener("keydown", function(e){
        if (e.key === "ArrowLeft" || e.key === "ArrowRight") {
          e.preventDefault();
          goArtSlide(artIndex() + (e.key === "ArrowRight" ? 1 : -1));
        }
      });
      window.addEventListener("resize", updateArtCarousel);
      updateArtCarousel();
    }
  }
  var artDialog = document.getElementById("artLightbox");
  var artDialogImg = document.getElementById("artLightboxImg");
  var artDialogWebp = document.getElementById("artLightboxWebp");
  var artDialogTitle = document.getElementById("artLightboxTitle");
  var artDialogClose = document.getElementById("artLightboxClose");
  var artLastTrigger = null;
  function openArtLightbox(btn){
    var imgEl = btn.querySelector("img");
    artLastTrigger = btn;
    artDialogWebp.setAttribute("srcset", btn.getAttribute("data-full-webp"));
    artDialogImg.setAttribute("src", btn.getAttribute("data-full-jpg"));
    artDialogImg.setAttribute("alt", imgEl ? (imgEl.getAttribute("alt") || "") : "");
    artDialogImg.setAttribute("width", imgEl.getAttribute("width"));
    artDialogImg.setAttribute("height", imgEl.getAttribute("height"));
    artDialogTitle.textContent = btn.getAttribute("data-title") || "";
    artDialog.showModal();
    artDialogClose.focus();
  }
  document.querySelectorAll("[data-art-open]").forEach(function(btn){
    btn.addEventListener("click", function(e){
      if (!artDialog || !artDialogImg || !artDialogWebp || !artDialogTitle || !artDialogClose || typeof artDialog.showModal !== "function") return;
      e.preventDefault();
      openArtLightbox(btn);
    });
  });
  if (artDialogClose && artDialog) artDialogClose.addEventListener("click", function(){ artDialog.close(); });
  if (artDialog) {
    artDialog.addEventListener("click", function(e){
      if (e.target === artDialog) artDialog.close();
    });
    artDialog.addEventListener("keydown", function(e){
      if (e.key === "Tab" && artDialogClose) {
        e.preventDefault();
        artDialogClose.focus();
      }
    });
    artDialog.addEventListener("close", function(){
      if (artLastTrigger) artLastTrigger.focus();
    });
  }
})();
