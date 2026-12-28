/* 学习资料独立页：搜索/筛选/标签/列表渲染（自首页 home.js 迁入，数据接口与现行逻辑不变） */
(function(){
  "use strict";
  /* 吸顶导航滚动态（与 /now、/art 一致）：滚动后加磨砂底，避免文字透叠 */
  var navEl = document.getElementById("nav");
  function onScroll() {
    if (!navEl) return;
    var y = window.scrollY || window.pageYOffset || 0;
    navEl.classList.toggle("scrolled", y > 8);
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  window.addEventListener("resize", onScroll);
  onScroll();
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
			  var mExpanded = true;
  var mHasItems = false;
  var matItemSeq = 0;
  function applyMatHomeCollapsed(){ /* 区级折叠收编为条目折叠：列表常显，搜索/筛选不受影响 */ }
  function matChevronSvg(){
    var ns = "http://www.w3.org/2000/svg";
    var svg = document.createElementNS(ns, "svg");
    svg.setAttribute("class", "collapse-chevron"); svg.setAttribute("width", "16"); svg.setAttribute("height", "16");
    svg.setAttribute("viewBox", "0 0 24 24"); svg.setAttribute("fill", "none"); svg.setAttribute("stroke", "currentColor");
    svg.setAttribute("stroke-width", "2"); svg.setAttribute("stroke-linecap", "round"); svg.setAttribute("stroke-linejoin", "round");
    svg.setAttribute("aria-hidden", "true"); svg.setAttribute("focusable", "false");
    var path = document.createElementNS(ns, "path"); path.setAttribute("d", "M9 5l7 7-7 7"); svg.appendChild(path);
    return svg;
  }
  function applyMatItemCollapsed(btn, wrap, inner, expanded, titleText){
    btn.setAttribute("aria-expanded", expanded ? "true" : "false");
    var lbl = expanded ? ("收起" + titleText) : ("展开" + titleText);
    btn.setAttribute("aria-label", lbl); btn.title = lbl;
    wrap.classList.toggle("is-collapsed", !expanded);
    inner.setAttribute("aria-hidden", expanded ? "false" : "true");
    inner.inert = !expanded;
  }
  function expandMatHomeForFilter(){}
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
        var titleText = String(row.title || "未命名").trim();
        var li = document.createElement("li");
        li.className = "mat-item";
        matItemSeq += 1;
        var wrapId = "mat-item-collapse-" + matItemSeq;
        var innerId = "mat-item-inner-" + matItemSeq;
        var head = document.createElement("h3");
        head.className = "fold-head";
        var btn = document.createElement("button");
        btn.type = "button"; btn.className = "fold-head-btn";
        btn.setAttribute("aria-expanded", "false"); btn.setAttribute("aria-controls", wrapId);
        btn.setAttribute("aria-label", "展开" + titleText); btn.title = "展开" + titleText;
        var titleEl = document.createElement("span");
        titleEl.className = "fold-head-title type-name"; titleEl.textContent = titleText;
        var kb0 = parseInt(row.size_kb, 10);
        var sizeText0 = kb0 ? (kb0 >= 1024 ? (kb0/1024).toFixed(1) + " MB" : kb0 + " KB") : "";
        var metaText = [row.category, row.type && String(row.type).toUpperCase(), sizeText0].filter(Boolean).join(" · ");
        var meta = document.createElement("span");
        meta.className = "fold-head-summary type-desc"; meta.textContent = metaText;
        btn.appendChild(titleEl); btn.appendChild(meta); btn.appendChild(matChevronSvg());
        head.appendChild(btn); li.appendChild(head);
        var wrap = document.createElement("div");
        wrap.className = "collapse-wrap is-collapsed"; wrap.id = wrapId;
        var inner = document.createElement("div");
        inner.className = "collapse-inner"; inner.id = innerId;
        inner.setAttribute("aria-hidden", "true"); inner.inert = true;
        var detail = document.createElement("div"); detail.className = "mat-item-detail";
        var detailMeta = document.createElement("div"); detailMeta.textContent = metaText || "学习资料";
        detail.appendChild(detailMeta);
        var rowTags = parseTags(row.tags);
        if (rowTags.length){
          var tagsWrap = document.createElement("div"); tagsWrap.className = "mat-row-tags";
          rowTags.forEach(function(tag){
            var chip = document.createElement("button");
            chip.type = "button"; chip.className = "mat-chip";
            chip.setAttribute("data-tag-key", tag.key); chip.textContent = tag.display;
            chip.setAttribute("aria-pressed", activeTagKey === tag.key ? "true" : "false");
            if (activeTagKey === tag.key) chip.classList.add("active");
            chip.addEventListener("click", function(){
              activeTagKey = activeTagKey === tag.key ? "" : tag.key;
              setTagButtonState(); renderMaterials();
            });
            tagsWrap.appendChild(chip);
          });
          detail.appendChild(tagsWrap);
        }
        var a = document.createElement("a");
        var rawHref = row.file_url;
        a.href = typeof rawHref === "string" && /^\/materials\/[A-Za-z0-9._\-%\u4e00-\u9fa5【】]+$/.test(rawHref) ? rawHref : "#";
        a.target = "_blank"; a.rel = "noopener"; a.className = "mat-open"; a.textContent = "打开资料";
        detail.appendChild(a);
        inner.appendChild(detail); wrap.appendChild(inner); li.appendChild(wrap);
        var itemExpanded = false;
        btn.addEventListener("click", function(){
          itemExpanded = !itemExpanded;
          applyMatItemCollapsed(btn, wrap, inner, itemExpanded, titleText);
        });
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
})();
