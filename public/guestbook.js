(function () {
  "use strict";
  var listEl = document.getElementById("guestbookList");
  var statusEl = document.getElementById("guestbookStatus");
  var formEl = document.getElementById("guestbookForm");
  var nickEl = document.getElementById("guestbookNickname");
  var contentEl = document.getElementById("guestbookContent");
  var countEl = document.getElementById("guestbookCount");
  var honeyEl = document.getElementById("guestbookWebsite");
  if (!listEl || !formEl || !contentEl) return;

  var renderedAt = Date.now();
  var MAX_CONTENT = 500;

  function pad(n) { return (n < 10 ? "0" : "") + n; }
  function formatTime(s) {
    // 服务端 created_at 为 UTC 的 "YYYY-MM-DD HH:mm:ss"，按 UTC 格式化为 "YYYY-MM-DD HH:mm"。
    var m = /^(\d{4})-(\d{2})-(\d{2})[ T](\d{2}):(\d{2})/.exec(String(s || ""));
    if (!m) return String(s || "");
    return m[1] + "-" + m[2] + "-" + m[3] + " " + m[4] + ":" + m[5];
  }

  function setStatus(text) {
    if (statusEl) statusEl.textContent = text;
  }

  function updateCount() {
    if (!countEl) return;
    var n = Array.from(contentEl.value).length;
    countEl.textContent = n + " / " + MAX_CONTENT;
  }

  function render(rows) {
    while (listEl.firstChild) listEl.removeChild(listEl.firstChild);
    if (!Array.isArray(rows) || !rows.length) {
      var empty = document.createElement("li");
      empty.className = "gb-empty";
      empty.textContent = "还没有留言，来留第一句吧";
      listEl.appendChild(empty);
      return;
    }
    rows.forEach(function (row) {
      var li = document.createElement("li");
      li.className = "gb-item";
      var head = document.createElement("div");
      head.className = "gb-head";
      var name = document.createElement("span");
      name.className = "gb-name";
      name.textContent = String(row.nickname || "匿名访客");
      var time = document.createElement("time");
      time.className = "gb-time";
      time.textContent = formatTime(row.created_at);
      head.appendChild(name);
      head.appendChild(time);
      var body = document.createElement("p");
      body.className = "gb-content";
      // 只用 textContent：留言里的 HTML 一律按纯文本显示，不执行。
      body.textContent = String(row.content || "");
      li.appendChild(head);
      li.appendChild(body);
      listEl.appendChild(li);
    });
  }

  function load() {
    return fetch("/api/guestbook")
      .then(function (r) {
        if (!r.ok) throw new Error(r.status);
        return r.json();
      })
      .then(function (rows) {
        render(rows);
      })
      .catch(function () {
        var li = document.createElement("li");
        li.className = "gb-empty";
        li.textContent = "留言加载失败，请刷新重试";
        while (listEl.firstChild) listEl.removeChild(listEl.firstChild);
        listEl.appendChild(li);
      });
  }

  contentEl.addEventListener("input", updateCount);
  updateCount();

  formEl.addEventListener("submit", function (e) {
    e.preventDefault();
    var content = contentEl.value.trim();
    if (!content) {
      setStatus("留言不能为空");
      return;
    }
    if (Array.from(content).length > MAX_CONTENT) {
      setStatus("留言太长了（最多 500 字）");
      return;
    }
    var payload = {
      nickname: nickEl ? nickEl.value.trim() : "",
      content: content,
      website: honeyEl ? honeyEl.value : "",
      ts: renderedAt,
    };
    setStatus("提交中…");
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
          renderedAt = Date.now();
          updateCount();
          setStatus("已提交，站主审核后显示");
        } else {
          setStatus(String(res.data.error || "提交失败，请稍后再试"));
        }
      })
      .catch(function () {
        setStatus("提交失败，请检查网络后重试");
      });
  });

  load();
})();
