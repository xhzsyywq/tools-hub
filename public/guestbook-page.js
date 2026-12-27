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
  var listEl = document.getElementById("guestbookList");
  var statusEl = document.getElementById("guestbookStatus");
  var formEl = document.getElementById("guestbookForm");
  var nickEl = document.getElementById("guestbookNickname");
  var contentEl = document.getElementById("guestbookContent");
  var countEl = document.getElementById("guestbookCount");
  var honeyEl = document.getElementById("guestbookWebsite");
  var internalEl = document.getElementById("guestbookInternal");
  if (!listEl || !formEl || !contentEl) return;

  var renderedAt = Date.now();
  var MAX_CONTENT = 500;
  var MAX_NICK = 20;
  var submitBtn = formEl.querySelector('button[type="submit"]');
  var submitting = false;
  var lengthError = false;
  var loadSequence = 0;
  var toggleBtn = document.getElementById("btn-gb-toggle-home");
  var wrapEl = document.getElementById("guestbook-collapse-wrap");
  var innerEl = document.getElementById("guestbook-collapse-inner");
  var gbExpanded = true;
  var gbHasItems = false;

  function applyGbCollapsed() {
    if (!toggleBtn || !wrapEl || !innerEl) return;
    toggleBtn.hidden = false; // 同时控制留言表单，空列表时也可收起
    toggleBtn.setAttribute("aria-expanded", gbExpanded ? "true" : "false");
    var label = gbExpanded ? "收起留言" : "展开留言";
    toggleBtn.setAttribute("aria-label", label);
    toggleBtn.title = label;
    wrapEl.classList.toggle("is-collapsed", !gbExpanded);
    innerEl.setAttribute("aria-hidden", gbExpanded ? "false" : "true");
    innerEl.inert = !gbExpanded;
  }
  if (toggleBtn) {
    toggleBtn.addEventListener("click", function () {
      gbExpanded = !gbExpanded;
      applyGbCollapsed();
    });
  }

  // 服务端 created_at 为 UTC 的 "YYYY-MM-DD HH:mm:ss"（SQLite datetime('now')），
  // 须按 UTC 解析再转浏览器本地时区显示；旧写法直接截取字符串会慢 8 小时（UTC+8）。
  // 越界值（如 2026-13-40 25:99:99）经 Date.UTC 会进位成错误日期，须先按真实日历校验，
  // 校验不过回退原文显示、datetime 属性不输出，避免显示进位后的假日期。
  function parseUtcTime(s) {
    var m = /^(\d{4})-(\d{2})-(\d{2})[ T](\d{2}):(\d{2})(?::(\d{2}))?/.exec(String(s || ""));
    if (!m) return null;
    var year = +m[1], month = +m[2], day = +m[3], hour = +m[4], minute = +m[5], second = +(m[6] || 0);
    if (month < 1 || month > 12 || day < 1 || day > 31 || hour > 23 || minute > 59 || second > 59) return null;
    var d = new Date(Date.UTC(year, month - 1, day, hour, minute, second));
    // 回读校验：进位（如 2 月 30 日滚到 3 月）一律判无效。
    if (isNaN(d.getTime()) || d.getUTCFullYear() !== year || d.getUTCMonth() !== month - 1 || d.getUTCDate() !== day ||
        d.getUTCHours() !== hour || d.getUTCMinutes() !== minute || d.getUTCSeconds() !== second) return null;
    return d;
  }

  function formatTime(s) {
    var d = parseUtcTime(s);
    if (!d) return String(s || "");
    function pad(n) { return (n < 10 ? "0" : "") + n; }
    return d.getFullYear() + "-" + pad(d.getMonth() + 1) + "-" + pad(d.getDate()) + " " + pad(d.getHours()) + ":" + pad(d.getMinutes());
  }

  function timeDateTimeAttr(s) {
    var d = parseUtcTime(s);
    return d ? d.toISOString() : null;
  }

  // kind: "" 普通 / "ok" 成功待审 / "warn" 被限流 / "error" 校验或网络失败，四种状态文案与配色分明。
  function setStatus(text, kind) {
    if (!statusEl) return;
    statusEl.textContent = text;
    statusEl.className = "gb-status" + (kind ? " is-" + kind : "");
    lengthError = false;
  }

  function setSubmitting(on) {
    submitting = on;
    if (submitBtn) {
      submitBtn.disabled = on;
      submitBtn.textContent = on ? "提交中…" : "提交留言";
    }
  }

  function updateCount() {
    if (!countEl) return;
    var n = Array.from(contentEl.value).length;
    var atLimit = n >= MAX_CONTENT;
    countEl.textContent = n + " / " + MAX_CONTENT + (n > MAX_CONTENT ? " · 已超出上限，请删减" : atLimit ? " · 已达上限" : "");
    countEl.classList.toggle("is-near", n > MAX_CONTENT - 50 && !atLimit);
    countEl.classList.toggle("is-limit", atLimit);
  }

  function render(rows) {
    while (listEl.firstChild) listEl.removeChild(listEl.firstChild);
    if (!Array.isArray(rows) || !rows.length) {
      gbHasItems = false;
      gbExpanded = true;
      var empty = document.createElement("li");
      empty.className = "gb-empty";
      empty.textContent = "还没有留言，来留第一句。";
      listEl.appendChild(empty);
      applyGbCollapsed();
      return;
    }
    gbHasItems = true;
    rows.forEach(function (row) {
      var li = document.createElement("li");
      li.className = "gb-item";
      var head = document.createElement("div");
      head.className = "gb-head";
      var name = document.createElement("span");
      name.className = "gb-name";
      name.textContent = String(row.nickname || "匿名访客");
      var city = document.createElement("span");
      city.className = "gb-city";
      city.textContent = row.geo_city ? "城市 " + String(row.geo_city) : "";
      var time = document.createElement("time");
      time.className = "gb-time";
      time.textContent = formatTime(row.created_at);
      var dt = timeDateTimeAttr(row.created_at);
      if (dt) time.setAttribute("datetime", dt);
      head.appendChild(name);
      if (row.geo_city) head.appendChild(city);
      head.appendChild(time);
      var body = document.createElement("p");
      body.className = "gb-content";
      // 只用 textContent：留言里的 HTML 一律按纯文本显示，不执行。
      body.textContent = String(row.content || "");
      li.appendChild(head);
      li.appendChild(body);
      listEl.appendChild(li);
    });
    applyGbCollapsed();
  }

  function renderLoadFailed() {
    while (listEl.firstChild) listEl.removeChild(listEl.firstChild);
    gbHasItems = true;
    gbExpanded = true;
    var li = document.createElement("li");
    li.className = "gb-empty";
    li.appendChild(document.createTextNode("留言加载失败，"));
    var retry = document.createElement("button");
    retry.type = "button";
    retry.className = "gb-retry";
    retry.textContent = "点击重试";
    retry.addEventListener("click", function () {
      load();
    });
    li.appendChild(retry);
    listEl.appendChild(li);
    applyGbCollapsed();
  }

  function load() {
    var sequence = ++loadSequence;
    return fetch("/api/guestbook", { cache: "no-store" })
      .then(function (r) {
        if (!r.ok) throw new Error(r.status);
        return r.json();
      })
      .then(function (rows) {
        if (!Array.isArray(rows)) throw new Error("invalid response");
        if (sequence === loadSequence) render(rows);
      })
      .catch(function () {
        if (sequence === loadSequence) renderLoadFailed();
      });
  }

  contentEl.addEventListener("input", function () {
    updateCount();
    if (lengthError && Array.from(contentEl.value).length <= MAX_CONTENT) setStatus("");
  });
  updateCount();

  formEl.addEventListener("submit", function (e) {
    e.preventDefault();
    if (submitting) return;
    var rawContent = contentEl.value;
    var content = rawContent.trim();
    // 前端先拦：空正文 / 超长 / 昵称超长，文案与服务端校验结果一致。
    if (Array.from(rawContent).length > MAX_CONTENT) {
      setStatus("留言太长了（最多 500 个 Unicode 码点），内容已保留，请删减后再提交。", "error");
      lengthError = true;
      contentEl.focus();
      return;
    }
    if (!content) {
      setStatus("留言不能为空，请先写一句话再提交。", "error");
      contentEl.focus();
      return;
    }
    var nickname = nickEl ? nickEl.value.trim() : "";
    if (Array.from(nickname).length > MAX_NICK) {
      setStatus("昵称太长了（最多 20 字），请缩短后再提交。", "error");
      if (nickEl) nickEl.focus();
      return;
    }
    var payload = {
      nickname: nickname,
      content: content,
      website: honeyEl ? honeyEl.value : "",
      ts: renderedAt,
    };
    var isInternal = !!(internalEl && internalEl.checked);
    if (isInternal) payload.internal = true;
    setSubmitting(true);
    setStatus("提交中，请稍候…");
    fetch("/api/guestbook", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    })
      .then(function (r) {
        return r.json().then(function (d) {
          return { ok: r.ok, status: r.status, data: d || {} };
        });
      })
      .then(function (res) {
        if (res.ok) {
          contentEl.value = "";
          if (nickEl) nickEl.value = "";
          if (honeyEl) honeyEl.value = "";
          if (internalEl) internalEl.checked = false;
          renderedAt = Date.now();
          updateCount();
          if (isInternal) {
            setStatus("站内留言已提交，仅站长可见，不会公开显示。", "ok");
          } else {
            setStatus("已提交，等站主审核通过后会显示在这里。", "ok");
          }
        } else if (res.status === 429) {
          if (isInternal) {
            setStatus("今日已发送，明日再试。你填写的内容已保留，不用重填。", "warn");
          } else {
            setStatus("提交太频繁了，已被限流，请稍后再试。你填写的内容已保留，不用重填。", "warn");
          }
        } else if (res.status >= 500) {
          setStatus("服务器暂时不可用，请稍后再试。你填写的内容已保留，修改后直接重提即可。", "error");
        } else {
          setStatus("校验未通过：" + String(res.data.error || "提交失败，请稍后再试") + "。你填写的内容已保留，修改后直接重提即可。", "error");
        }
      })
      .catch(function () {
        setStatus("网络异常，提交失败，可能是网络暂时不可用。你填写的内容已保留，检查网络后直接重提即可。", "error");
      })
      .then(function () {
        setSubmitting(false);
      });
  });

  load();
  // 已打开的页面在站主审核后也应更新；仅可见时定期复查，恢复页面时立即复查。
  document.addEventListener("visibilitychange", function () {
    if (document.visibilityState === "visible") load();
  });
  window.addEventListener("pageshow", function (event) {
    if (event.persisted) load();
  });
  window.setInterval(function () {
    if (document.visibilityState === "visible") load();
  }, 30000);
})();
