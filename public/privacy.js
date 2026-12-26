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
})();
