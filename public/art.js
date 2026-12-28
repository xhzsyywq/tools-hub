/* 美术欣赏独立页：轮播 + 点图大图（自首页欣赏区迁入，逻辑不变） */
(function(){
  "use strict";
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  /* 吸顶导航滚动态（与 /now、首页一致）：滚动后加磨砂底，避免文字透叠 */
  var navEl = document.getElementById("nav");
  function onScroll() {
    if (!navEl) return;
    var y = window.scrollY || window.pageYOffset || 0;
    navEl.classList.toggle("scrolled", y > 8);
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  window.addEventListener("resize", onScroll);
  onScroll();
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

  /* 图注折叠（例外）：图片保持可见，只折图注长文本——超两行才折只露首行+箭头，短图注保持展开。
     resize 后重新判断：缩窄变长应变为可折叠，加宽变短应恢复展开（保存原文以便还原）。 */
  var artCaptionSeq = 0;
  function artCaptionChevron() {
    var ns = "http://www.w3.org/2000/svg";
    var svg = document.createElementNS(ns, "svg");
    svg.setAttribute("class", "collapse-chevron"); svg.setAttribute("width", "16"); svg.setAttribute("height", "16");
    svg.setAttribute("viewBox", "0 0 24 24"); svg.setAttribute("fill", "none"); svg.setAttribute("stroke", "currentColor");
    svg.setAttribute("stroke-width", "2"); svg.setAttribute("stroke-linecap", "round"); svg.setAttribute("stroke-linejoin", "round");
    svg.setAttribute("aria-hidden", "true"); svg.setAttribute("focusable", "false");
    var path = document.createElementNS(ns, "path"); path.setAttribute("d", "M9 5l7 7-7 7"); svg.appendChild(path);
    return svg;
  }
  function artCaptionIsLong(cap) {
    var lh = parseFloat(window.getComputedStyle(cap).lineHeight);
    if (!lh || !isFinite(lh)) lh = 24;
    return cap.scrollHeight > lh * 2.35;
  }
  function artCaptionFoldOne(cap) {
    if (cap._artFoldBtn) return;
    var text = (cap.textContent || "").trim();
    if (!text) return;
    /* 保存原始节点以便加宽变短时还原（深克隆） */
    var origNodes = [];
    for (var n = 0; n < cap.childNodes.length; n++) origNodes.push(cap.childNodes[n].cloneNode(true));
    cap._artOrigNodes = origNodes;
    cap._artOrigText = text;
    if (!artCaptionIsLong(cap)) return;
    artCaptionSeq += 1;
    var wrapId = "art-caption-collapse-" + artCaptionSeq;
    var innerId = "art-caption-inner-" + artCaptionSeq;
    var bEl = cap.querySelector("b");
    var headTitle = bEl ? (bEl.textContent || "").trim() : "";
    var bodyText = headTitle ? text.slice(headTitle.length).replace(/^\s*[·・\-—]\s*/, "") : text;
    var wrapBox = document.createElement("div");
    wrapBox.className = "art-caption-fold";
    var head = document.createElement("div");
    head.className = "fold-head";
    var btn = document.createElement("button");
    btn.type = "button"; btn.className = "fold-head-btn";
    btn.setAttribute("aria-expanded", "false"); btn.setAttribute("aria-controls", wrapId);
    var lblCollapsed = headTitle ? ("展开说明：" + headTitle) : "展开说明";
    btn.setAttribute("aria-label", lblCollapsed); btn.title = lblCollapsed;
    var titleEl = document.createElement("span");
    titleEl.className = "fold-head-title";
    titleEl.textContent = headTitle ? ("说明 · " + headTitle) : "说明";
    btn.appendChild(titleEl); btn.appendChild(artCaptionChevron());
    head.appendChild(btn);
    var wrap = document.createElement("div");
    wrap.className = "collapse-wrap is-collapsed"; wrap.id = wrapId;
    var inner = document.createElement("div");
    inner.className = "collapse-inner"; inner.id = innerId;
    inner.setAttribute("aria-hidden", "true"); inner.inert = true;
    var bodyEl2 = document.createElement("div");
    bodyEl2.className = "art-caption-body"; bodyEl2.textContent = bodyText || text;
    inner.appendChild(bodyEl2); wrap.appendChild(inner);
    wrapBox.appendChild(head); wrapBox.appendChild(wrap);
    while (cap.firstChild) cap.removeChild(cap.firstChild);
    cap.appendChild(wrapBox);
    cap._artFoldBtn = btn;
    (function (btnEl, wrapEl, innerEl, titleText, collapsedLabel) {
      var expandedCap = false;
      btnEl.addEventListener("click", function () {
        expandedCap = !expandedCap;
        btnEl.setAttribute("aria-expanded", expandedCap ? "true" : "false");
        var lbl = expandedCap ? ("收起说明" + (titleText ? "：" + titleText : "")) : collapsedLabel;
        btnEl.setAttribute("aria-label", lbl); btnEl.title = lbl;
        wrapEl.classList.toggle("is-collapsed", !expandedCap);
        innerEl.setAttribute("aria-hidden", expandedCap ? "false" : "true");
        innerEl.inert = !expandedCap;
      });
    })(btn, wrap, inner, headTitle, lblCollapsed);
  }
  function artCaptionUnfoldOne(cap) {
    var nodes = cap._artOrigNodes;
    if (!nodes) return;
    while (cap.firstChild) cap.removeChild(cap.firstChild);
    nodes.forEach(function (nd) { cap.appendChild(nd.cloneNode(true)); });
    delete cap._artOrigNodes; delete cap._artOrigText; delete cap._artFoldBtn;
  }
  function enhanceArtCaptions() {
    var caps = document.querySelectorAll("figure.art-item figcaption");
    for (var i = 0; i < caps.length; i++) {
      var cap = caps[i];
      var folded = !!cap._artFoldBtn;
      if (!folded) { artCaptionFoldOne(cap); continue; }
      /* 已折叠：换回原文节点量测是否还超两行；变短则保持普通图注，仍长则重新折叠并恢复展开态 */
      var btn = cap._artFoldBtn;
      var wasExpanded = btn && btn.getAttribute("aria-expanded") === "true";
      artCaptionUnfoldOne(cap);
      if (artCaptionIsLong(cap)) {
        artCaptionFoldOne(cap);
        if (wasExpanded && cap._artFoldBtn) cap._artFoldBtn.click();
      }
    }
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", enhanceArtCaptions);
  else enhanceArtCaptions();
  var artCaptionResizeTimer = null;
  window.addEventListener("resize", function () {
    if (artCaptionResizeTimer) clearTimeout(artCaptionResizeTimer);
    artCaptionResizeTimer = setTimeout(enhanceArtCaptions, 180);
  });
