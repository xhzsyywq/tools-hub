/* 站内同步脚本：在样式前定主题防闪白（CSP 禁内联脚本，加载方式不变）。
   本文件只负责同步确定主题（saved > 系统），不触碰图片：
   首页 <picture> 在静态 HTML 中不带 src/srcset（空 source + 无 src 的 img），
   因此浏览器预扫描不会先行请求任何一张图；body 末尾的 home.js 执行时，
   主题已由本文件确定，home.js 按该主题写入当前主题单套 WebP source + JPEG img，
   系统深色首载直接请求深色图，不先下浅色图。其他页面只定主题。 */
(function () {
  var root = document.documentElement;
  root.classList.add("js");
  var saved = null;
  try { saved = localStorage.getItem("sw-theme"); } catch (e) { saved = null; }
  var isDark = false;
  if (saved === "dark") isDark = true;
  else if (saved === "light") isDark = false;
  else {
    try { isDark = window.matchMedia("(prefers-color-scheme: dark)").matches; } catch (e) { isDark = false; }
  }
  if (isDark) root.setAttribute("data-theme", "dark");
  else root.removeAttribute("data-theme");
  root.setAttribute("data-theme-resolved", isDark ? "dark" : "light");
  try {
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", isDark ? "#0A141F" : "#F5F5F7");
  } catch (e) {}
})();
