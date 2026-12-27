/* 关于独立页：仅吸顶导航滚动态（与 /now、/art 一致） */
(function () {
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
})();
