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
