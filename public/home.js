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
})();
