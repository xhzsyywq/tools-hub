(function () {
  "use strict";
  var bodyEl = document.getElementById("nowBody");
  var updatedEl = document.getElementById("nowUpdated");
  var footerEl = document.getElementById("nowFooter");
  var navEl = document.getElementById("nav");
  if (!bodyEl) return;

  /* 吸顶导航滚动态（与首页一致） */
  function onScroll() {
    if (!navEl) return;
    var y = window.scrollY || window.pageYOffset || 0;
    navEl.classList.toggle("scrolled", y > 8);
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  window.addEventListener("resize", onScroll);
  onScroll();

  var loading = false;

  function isPlainObject(v) {
    return !!v && typeof v === "object" && !Array.isArray(v);
  }

  function textOf(v) {
    return typeof v === "string" ? v.trim() : "";
  }

  function clearChildren(el) {
    while (el.firstChild) el.removeChild(el.firstChild);
  }

  function featherSvg() {
    var ns = "http://www.w3.org/2000/svg";
    var svg = document.createElementNS(ns, "svg");
    svg.setAttribute("width", "22");
    svg.setAttribute("height", "22");
    svg.setAttribute("viewBox", "0 0 24 24");
    svg.setAttribute("fill", "none");
    svg.setAttribute("stroke", "currentColor");
    svg.setAttribute("stroke-width", "1.6");
    svg.setAttribute("stroke-linecap", "round");
    svg.setAttribute("stroke-linejoin", "round");
    svg.setAttribute("aria-hidden", "true");
    svg.setAttribute("focusable", "false");
    svg.setAttribute("class", "feather");
    var p1 = document.createElementNS(ns, "path");
    p1.setAttribute("d", "M20.24 12.24a6 6 0 0 0-8.49-8.49L5 10.5V19h8.5z");
    var l1 = document.createElementNS(ns, "line");
    l1.setAttribute("x1", "16"); l1.setAttribute("y1", "8");
    l1.setAttribute("x2", "2"); l1.setAttribute("y2", "22");
    var l2 = document.createElementNS(ns, "line");
    l2.setAttribute("x1", "17.5"); l2.setAttribute("y1", "15");
    l2.setAttribute("x2", "9"); l2.setAttribute("y2", "15");
    svg.appendChild(p1); svg.appendChild(l1); svg.appendChild(l2);
    return svg;
  }

  function chevronSvg() {
    var ns = "http://www.w3.org/2000/svg";
    var svg = document.createElementNS(ns, "svg");
    svg.setAttribute("width", "16"); svg.setAttribute("height", "16");
    svg.setAttribute("viewBox", "0 0 24 24"); svg.setAttribute("fill", "none");
    svg.setAttribute("stroke", "currentColor"); svg.setAttribute("stroke-width", "2");
    svg.setAttribute("stroke-linecap", "round"); svg.setAttribute("stroke-linejoin", "round");
    svg.setAttribute("aria-hidden", "true"); svg.setAttribute("focusable", "false");
    svg.setAttribute("class", "collapse-chevron");
    var path = document.createElementNS(ns, "path");
    path.setAttribute("d", "M9 5l7 7-7 7");
    svg.appendChild(path);
    return svg;
  }
  var nowFoldSeq = 0;
  function applyNowFold(btn, wrap, inner, expanded, titleText) {
    btn.setAttribute("aria-expanded", expanded ? "true" : "false");
    var lbl = expanded ? ("收起" + titleText) : ("展开" + titleText);
    btn.setAttribute("aria-label", lbl); btn.title = lbl;
    wrap.classList.toggle("is-collapsed", !expanded);
    inner.setAttribute("aria-hidden", expanded ? "false" : "true");
    inner.inert = !expanded;
  }
  function bindNowStaticSection(section) {
    var btn = section.querySelector("[data-now-toggle]");
    if (!btn || btn.getAttribute("data-now-bound") === "1") return;
    var wrapId = btn.getAttribute("aria-controls");
    var wrap = wrapId ? document.getElementById(wrapId) : null;
    var inner = wrap ? wrap.querySelector(".collapse-inner") : null;
    if (!wrap || !inner) return;
    btn.setAttribute("data-now-bound", "1");
    var span = section.querySelector("[data-now-title]");
    var titleText = span ? span.textContent : "现在";
    var expandedNow = btn.getAttribute("aria-expanded") === "true";
    applyNowFold(btn, wrap, inner, expandedNow, titleText);
    btn.addEventListener("click", function(){
      expandedNow = !expandedNow;
      applyNowFold(btn, wrap, inner, expandedNow, titleText);
    });
  }
  function enhanceNowSection(section, titleText) {
    var ul = section.querySelector("ul.now-list");
    if (!ul) return;
    if (section.querySelector("[data-now-toggle]")) { bindNowStaticSection(section); return; }
    nowFoldSeq += 1;
    var wrapId = "now-collapse-" + nowFoldSeq;
    var innerId = "now-inner-" + nowFoldSeq;
    var h2 = section.querySelector("h2");
    var btn = document.createElement("button");
    btn.type = "button"; btn.className = "fold-head-btn";
    btn.setAttribute("data-now-toggle", "");
    btn.setAttribute("aria-expanded", "false"); btn.setAttribute("aria-controls", wrapId);
    btn.setAttribute("aria-label", "展开" + titleText); btn.title = "展开" + titleText;
    if (h2) {
      while (h2.firstChild) btn.appendChild(h2.firstChild);
      h2.className = "fold-head";
      h2.appendChild(btn);
    }
    btn.appendChild(chevronSvg());
    var wrap = document.createElement("div");
    wrap.className = "collapse-wrap is-collapsed"; wrap.id = wrapId;
    var inner = document.createElement("div");
    inner.className = "collapse-inner"; inner.id = innerId;
    inner.setAttribute("aria-hidden", "true"); inner.inert = true;
    if (ul.parentNode) ul.parentNode.removeChild(ul);
    inner.appendChild(ul); wrap.appendChild(inner); section.appendChild(wrap);
    var expandedNow = false;
    btn.addEventListener("click", function(){
      expandedNow = !expandedNow;
      applyNowFold(btn, wrap, inner, expandedNow, titleText);
    });
  }
  function enhanceAllNowSections() {
    var sections = bodyEl.querySelectorAll(".now-section");
    for (var i = 0; i < sections.length; i++) {
      var span = sections[i].querySelector("[data-now-title]");
      enhanceNowSection(sections[i], span ? span.textContent : "现在");
    }
  }
  /* 数据不可用时：保留静态兜底，只补一条可重试的提示，不整页清空 */
  function showLoadFailed() {
    if (bodyEl.querySelector("[data-now-fallback]")) return;
    var p = document.createElement("p");
    p.className = "now-failed";
    p.setAttribute("data-now-fallback", "");
    enhanceAllNowSections();
    p.textContent = "最新内容暂时没读到，先看这里已有的版本。";
    var btn = document.createElement("button");
    btn.type = "button";
    btn.className = "now-retry";
    btn.textContent = "重试";
    btn.addEventListener("click", function () {
      load(true);
    });
    p.appendChild(btn);
    bodyEl.appendChild(p);
  }

  function render(data) {
    if (!isPlainObject(data) || !Array.isArray(data.sections) || !data.sections.length) {
      showLoadFailed();
      return;
    }
    var updated = textOf(data.updated);
    if (updatedEl && updated) {
      updatedEl.textContent = updated;
      if (/^\d{4}-\d{2}-\d{2}$/.test(updated)) {
        updatedEl.setAttribute("datetime", updated);
      } else {
        updatedEl.removeAttribute("datetime");
      }
    }
    var footerText = textOf(data.footer);
    if (footerEl && footerText) {
      footerEl.textContent = footerText;
    }

    clearChildren(bodyEl);
    var anyItem = false;
    data.sections.forEach(function (sec) {
      if (!isPlainObject(sec)) return;
      var title = textOf(sec.title);
      var items = [];
      if (Array.isArray(sec.items)) {
        sec.items.forEach(function (it) {
          var t = textOf(it);
          if (t) items.push(t);
        });
      }
      /* Q1：某类无内容时整段隐藏，不留空标题；note 仅留 JSON 字段备维护者补，不上页面 */
      if (!items.length) return;

      var section = document.createElement("section");
      section.className = "now-section";
      var id = textOf(sec.id);
      if (id) section.setAttribute("data-now-section", id);

      var h2 = document.createElement("h2");
      h2.appendChild(featherSvg());
      var titleSpan = document.createElement("span");
      /* 纯文本渲染：标题与每句都只走 textContent，HTML 按原文显示不执行 */
      titleSpan.textContent = title;
      h2.appendChild(titleSpan);
      section.appendChild(h2);

      var ul = document.createElement("ul");
      ul.className = "now-list";
      if (items.length) {
        anyItem = true;
        items.forEach(function (t) {
          var li = document.createElement("li");
          li.textContent = t;
          ul.appendChild(li);
        });
      }
      section.appendChild(ul);
      enhanceNowSection(section, title);
      bodyEl.appendChild(section);
    });

    if (!anyItem) {
      var emptyAll = document.createElement("p");
      emptyAll.className = "now-empty";
      emptyAll.textContent = "这里还没记内容。";
      bodyEl.appendChild(emptyAll);
    }
  }

  function load(isRetry) {
    if (loading) return;
    loading = true;
    fetch("/data/now.json", { cache: "no-store" })
      .then(function (r) {
        if (!r.ok) throw new Error(String(r.status));
        return r.json();
      })
      .then(function (data) {
        loading = false;
        render(data);
        if (isRetry) {
          var retryBtn = bodyEl.querySelector(".now-retry");
          if (retryBtn) retryBtn.focus();
        }
      })
      .catch(function () {
        loading = false;
        showLoadFailed();
      });
  }

  enhanceAllNowSections();
  load(false);
})();
