(function(){
  "use strict";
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
    navClock.textContent = hms;
    navDate.textContent = dateStr;
    heroClock.textContent = hms;
    heroClock.setAttribute("datetime", now.toISOString());
    heroDate.textContent = dateStr + " · 酒馆时间";
  }
  tick();
  setInterval(tick, 1000);

  /* ---------- 烛光浮尘（确定性分布，避免每次刷新跳动） ---------- */
  var moteBox = document.getElementById("motes");
  var seed = 20261226;
  function rand(){ seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; }
  for (var i = 0; i < 38; i++){
    var s = document.createElement("span");
    var size = 1.5 + rand() * 2.5;
    s.style.width = size + "px";
    s.style.height = size + "px";
    s.style.left = (rand() * 100) + "%";
    s.style.top = (rand() * 100) + "%";
    s.style.opacity = (0.08 + rand() * 0.26).toFixed(2);
    moteBox.appendChild(s);
  }

  /* ---------- 吸顶导航状态 + 视差 + 羽毛进度 ---------- */
  var nav = document.getElementById("nav");
  var hero = document.getElementById("hero");
  var layers = Array.prototype.slice.call(document.querySelectorAll("[data-parallax]"));
  var featherFill = document.getElementById("featherFill");
  var featherRider = document.getElementById("featherRider");
  var ticking = false;

  function onScroll(){
    var y = window.scrollY || window.pageYOffset;
    nav.classList.toggle("scrolled", y > 8);

    var doc = document.documentElement;
    var max = doc.scrollHeight - window.innerHeight;
    var progress = max > 0 ? Math.min(1, Math.max(0, y / max)) : 0;
    featherFill.style.transform = "scaleY(" + progress + ")";
    featherRider.style.top = (progress * 100) + "%";

    if (!reduceMotion && y < hero.offsetHeight + 200){
      layers.forEach(function(el){
        var speed = parseFloat(el.getAttribute("data-parallax")) || 0;
        el.style.transform = "translateY(" + (y * speed).toFixed(1) + "px)";
      });
    }
    ticking = false;
  }
  window.addEventListener("scroll", function(){
    if (!ticking){ ticking = true; window.requestAnimationFrame(onScroll); }
  }, { passive: true });
  window.addEventListener("resize", onScroll);
  onScroll();

  /* ---------- 滚动渐显 + 背景逐段变沉 ---------- */
  var revealEls = Array.prototype.slice.call(document.querySelectorAll(".reveal"));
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

  var depthSections = document.querySelectorAll("[data-depth-section]");
  if ("IntersectionObserver" in window){
    var depthIO = new IntersectionObserver(function(entries){
      entries.forEach(function(entry){
        if (entry.isIntersecting){
          document.documentElement.setAttribute("data-depth", entry.target.getAttribute("data-depth-section"));
        }
      });
    }, { rootMargin: "-45% 0px -45% 0px" });
    depthSections.forEach(function(el){ depthIO.observe(el); });
    var heroIO = new IntersectionObserver(function(entries){
      entries.forEach(function(entry){
        if (entry.isIntersecting) document.documentElement.removeAttribute("data-depth");
      });
    }, { rootMargin: "-45% 0px -45% 0px" });
    heroIO.observe(hero);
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
        emptyText.textContent = "没有找到匹配的资料，换个关键词、分类或标签试试。";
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
        mStatus.textContent = "正在重试 — 重新读取资料列表";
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
          mStatus.textContent = "暂无资料 — 添加后会自动出现在这里";
          mCount.textContent = "";
          mHasItems = false;
          mExpanded = true;
          applyMatHomeCollapsed();
          renderFilters();
          renderTagFilters();
          return;
        }
        mHasItems = true;
        mStatus.textContent = "已加载 — 点击标题打开资料";
        renderFilters();
        renderTagFilters();
        renderMaterials();
        if (isRetry && mSearch) mSearch.focus();
      }).catch(function(){
        loadingMaterials = false;
        mStatus.textContent = "加载失败 — 可点下方重试，或刷新页面";
        renderTagFilters();
        renderMaterialsLoadFailed(!!isRetry);
      });
    }
    if (mSearch) mSearch.addEventListener("input", function(){ expandMatHomeForFilter(); renderMaterials(); });
    if (mClear) mClear.addEventListener("click", function(){ clearFilters(); });
    loadMaterials(false);
  }

  /* ---------- 访问计数：同源上报一次页面加载，失败静默 ---------- */
  try {
    fetch("/api/visit", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ path: window.location.pathname }),
      keepalive: true
    }).catch(function(){});
  } catch (e) {}
})();
