# 隐私页口径核查存档（001，2026-12-27）

> 用途：供 002 编写 `/privacy.html` 时对齐登录态等实际说法。本文只存档代码核查结论，不改业务代码、不合 `main`、正式站不动。
> 核查范围：远端 `main` 代码（`public/` 前端与 `functions/` 接口），逐项按代码实际核查；拿不准或代码看不出的统一写“未确认”，不猜测、不套模板。

## 所核基线

- 远端 `main` HEAD：`e264acce99fb9c79b2219c21c8fabb7c13039b8b`
- 说明：暂停前对齐基线与本轮开工时远端 `main` 一致（均为 `e264acc`，本轮 `fetch` 后未再前进）。工作区以该 HEAD 只读核查，`git status` 干净。

## 登录态

- **可进隐私页表述**：本站后台使用 Google 登录验证身份；登录成功后，浏览器仅保留一个有效期 30 分钟的后台会话 Cookie，用于保持登录状态，页面脚本无法读取该 Cookie 内容。
  - 出处：GSI 回调把 Google 返回的凭证一次性发给本站接口换取会话 Cookie，不在前端保存（`public/admin/admin.js` `initG()` 第 662–681 行，重点第 671 行 `Authorization: Bearer + r.credential`）；服务端签发 Cookie（`functions/api/admin/session.js` 第 2、4–17 行）。
- **可进隐私页表述**：刷新后台页面时，本站会用已有会话 Cookie 检查登录状态，仍有效则直接进入后台，无需重新点击 Google 登录；会话会在使用过程中自动续期，连续 30 分钟无有效会话后需重新登录。
  - 出处：页面加载即请求会话接口并在成功时进入后台（`public/admin/admin.js` 第 684 行）；每次后台接口成功后触发续期（第 114–142 行，`renewSessionAfterActivity`/`api`）；续期与初次签发一致（`session.js` 第 11–17 行）。
- **可进隐私页表述**：本站没有设置“退出登录”按钮，也没有在前端清除登录凭证的逻辑；登录状态随会话 Cookie 过期而结束，过期后需重新使用 Google 登录。
  - 出处：全仓 `public/`、`functions/` 检索 `logout/signOut/disableAutoSelect/revoke/退出登录` 无前端实现（仅 `_auth.js` 第 14 行注释提到“退出短时间回来不重登”）；过期后接口返回 403 并收起后台面板、恢复登录按钮（`public/admin/admin.js` 第 122–130 行 `api()`、`setLoggedInUi` 第 52–60 行）。**注**：用户在浏览器中手动清除 Cookie 或退出 Google 账号后本站会话同样失效，属浏览器行为，代码未单独处理，隐私页如写此点需注明为浏览器机制。
- **本站自设 Cookie 明细（供隐私页或内部说明）**：名称 `admin_session`；用途为后台登录会话；有效期 30 分钟滑动续期；属性 `Path=/api/admin; HttpOnly; Secure; SameSite=Lax`（无 `Domain`、`Expires`，靠 `Max-Age=1800`）；内容为“邮箱 + 过期时间”的签名载荷（HMAC-SHA256 签名）。
  - 出处：`functions/api/admin/_auth.js` 第 13–14 行常量、第 23–28 行 `makeSessionCookie`、第 29–43 行 `checkSession`。
- **前端 Cookie 读写**：前端脚本不读取、不写入 `document.cookie`（全仓检索 0 命中）；Google 登录凭证（ID token）仅在内存中经回调参数短暂使用，用后不写入 localStorage/sessionStorage/Cookie。
  - 出处：`public/admin/admin.js` 第 669–675 行回调仅将 `r.credential` 发往本站会话接口；服务端校验时才向 Google 核验该 token（`_auth.js` 第 45–70 行 `requireOwner`，含受众、签发方、邮箱、已验证标记与过期校验）。

## Cookie 与本地存储

- **可进隐私页表述**：本站仅在浏览器本地保存一项偏好：浅色/深色主题选择（键名 `sw-theme`，值为 `light` 或 `dark`），用于下次打开时保持显示主题；该偏好只保存在您的设备上，不会发送到本站服务器。
  - 出处：写入仅发生在用户手动切换主题时（`public/js-init.js` 第 10、38–43 行 `sleepywhaleTheme.set`；首页 `public/home.js` 第 78、82 行）；读取见 `js-init.js` 第 12、35 行、`home.js` 第 31、88 行。无保存值时跟随系统深浅（`js-init.js` 第 13–14、45–54 行）。
- **完整清单（代码为准）**：`localStorage` 仅 `sw-theme` 一个键；`sessionStorage` 0 个键；`document.cookie` 前端读写 0 处；`IndexedDB`/Cache API/Service Worker 注册 0 处。
  - 出处：对 `public/` 与 `functions/` 的 `*.js`/`*.html` 全量检索 `localStorage/sessionStorage/document.cookie/indexedDB/caches./serviceWorker`，仅命中上列 `sw-theme` 读写。**未确认**：浏览器或 Google 登录组件自身在 `accounts.google.com` 源下保存的内容不在本站代码内，本站无法核实，不应写入本站清单。

## 留言收集

- **可进隐私页表述**：留言表单仅收集您填写的昵称（选填，不填显示“匿名访客”）和留言正文（最多 500 字）；提交后先进入待审核状态，站主审核通过后才会公开显示。
  - 出处：表单字段（`public/index.html` 第 474–485 行）；前端提交体仅含昵称、正文及防刷校验字段（`public/guestbook.js` 第 203–215 行）；服务端清洗、限长并以待审状态入库（`functions/api/guestbook.js` 第 174–188、230–250 行，返回 `pending: true`）。
- **可进隐私页表述**：为防止刷屏和重复提交，服务器还会记录提交来源的 IP 地址哈希，以及由网络边缘服务提供的国家/地区/城市信息；这些信息仅供站主在登录后台进行审核与防刷，不会公开显示原始 IP。
  - 出处：IP 取自 `cf-connecting-ip` 或转发头并计算 SHA-256 截断哈希（`functions/api/guestbook.js` 第 22–37 行）；国家/地区/城市取自 Cloudflare 请求信息（第 49–62 行 `adminGeoFromRequest`）；写入字段含哈希、原始 IP 与地理字段（第 231–241 行）。
- **可进隐私页表述**：留言审核通过并公开展示时，仅显示昵称、留言内容、提交城市和时间；不公开 IP 地址、IP 哈希、国家/地区详情或审核状态。
  - 出处：公开接口只返回已通过留言的编号、昵称、正文、城市与时间（`functions/api/guestbook.js` 第 115–127 行）；前端仅渲染昵称、城市、正文与时间（`public/guestbook.js` 第 96–137 行，重点第 116–131 行）。
- **后台可见范围（内部知悉，隐私页可酌情简化表述）**：仅站主登录后台可查看全部留言的原始 IP、国家、地区、城市与状态；已通过留言导出到归档时不包含 IP 或 IP 哈希。
  - 出处：后台列表接口（`functions/api/admin/guestbook.js` 第 7–10 行，需站主鉴权）；导出接口只选编号、昵称、正文、状态、时间且不查哈希列（`functions/api/admin/guestbook-export.js` 第 69–95 行附近）。

## 第三方（Google 登录、Cloudflare 托管）

- **可进隐私页表述**：后台登录按钮由 Google 登录组件（GSI）提供，浏览器会加载 Google 的登录脚本；点击登录后，Google 向本站返回登录凭证，本站服务器向 Google 核验该凭证以确认站主身份。
  - 出处：动态加载 `https://accounts.google.com/gsi/client`（`public/admin/admin.js` 第 710–717 行）；初始化与官方按钮渲染（第 667–681 行、第 36–51 行 `renderGsiButton`，参数为大尺寸、288 宽、胶囊形状）；服务端向 Google 核验 token（`functions/api/admin/_auth.js` 第 1、54 行）。**未确认**：Google 在登录过程中自身收集/保存哪些信息，不在本站代码范围内，本站无法核实。
- **Cloudflare 相关表述**：代码可核实的部分是请求经 Cloudflare 边缘传递（留言与访问计数读取边缘 IP/地理头），且站点安全响应头由托管侧返回；但“由 Cloudflare Pages 托管、使用其防护/分析等面板功能”的具体范围**未确认**（仓库代码本身看不出面板级设置，`public/_headers` 仅含安全头与 CSP）。
  - 出处：边缘头使用见 `functions/api/guestbook.js` 第 23–62 行、`functions/api/visit.js` 第 81 行附近；`public/_headers` 全文仅为安全头/CSP/缓存与附件头，无托管或统计配置。隐私页如需写 Cloudflare 托管，须以站主面板实际配置为准另行确认，勿仅凭代码断言。

## 上传与资料、不收集项、访问计数

- **可进隐私页表述**：资料上传仅限站主登录后台使用，提交内容为文件本体、标题、分类与标签，不收集上传者个人资料；访客浏览资料时仅读取公开展示的标题、分类、标签、类型、文件链接、大小与时间。
  - 出处：前端提交字段仅文件、标题、分类、标签与重复确认标记（`public/admin/admin.js` 第 489–495 行）；服务端仅解析上述字段并写入资料表（`functions/api/admin/upload.js` 第 144–195、244–263 行附近，需站主鉴权）；公开读取字段固定为编号、标题、分类、类型、文件链接、标签、大小、时间（`functions/_materials.js` 第 3 行及各源查询、`functions/api/materials.js` 第 12–19 行）。文件本体存入 GitHub 仓库的 `/materials/` 路径并同步备份库的同组资料字段（`upload.js` 第 222–232、274 行附近；`functions/api/admin/_backup.js` 第 3、29、49 行）。**注**：文件内容本身如含个人信息，属上传者提供的内容，不在本条“表单字段收集”口径内。
- **可进隐私页表述**：本站不使用广告追踪、不接入第三方统计脚本、不加载外部字体或第三方 CDN 库；站内工具在本机浏览器中处理输入，不向外发送。
  - 出处（逐条代码核）：全仓检索追踪关键字（`gtag`/Google Analytics/Clarity/Hotjar/Matomo 等）与外部字体/CDN 关键字（Google Fonts/unpkg/jsDelivr/cdnjs 等）均 0 命中；各页面脚本与样式均为站内路径（`public/index.html` 第 23–30、521–522 行，`tools.html` 第 129 行，`now.html` 第 28、252 行，`admin/index.html` 第 8–10 行）；工具页脚本无任何网络请求（`public/tools.js` 全文 `fetch/XHR` 0 处）；全部前端请求均为同源接口（`/api/guestbook`、`/api/materials`、`/api/visit`、`/data/now.json`、`/api/admin/*`，见 `guestbook.js` 第 160、211 行、`home.js` 第 392、429 行、`now.js` 第 149 行、`admin.js` 第 116、123、671、684 行），唯一主动加载的第三方脚本是 Google 登录组件（见上）。页面中指向外部站点“小Git书”的链接仅为普通跳转链接（`public/index.html` 第 385 行），不加载其资源、不发送页面数据。
- **访问计数（如隐私页需提及统计口径，须如实写）**：本站首页与工具页加载时会向本站服务器上报一次页面路径用于按日计数；服务器只保存日期、路径与次数，不保存访客 IP 明细（IP 仅在服务器内存中短暂用于限流）。
  - 出处：前端仅上报路径（`public/home.js` 第 427–437 行）；服务端白名单路径、按日聚合写入（`functions/api/visit.js` 第 1、5、91–101 行）；IP 限流仅存内存映射（第 79–86 行）。此项不属于第三方统计，但与“不收集”表述相关，隐私页若写“无任何统计”须避开此口径，建议单列说明。

## 未确认项汇总

1. Google 登录组件在 Google 源下自身的存储与数据处理（不在本站代码内）。
2. Cloudflare 面板级托管/防护/分析配置（仓库代码不可见，须以站主面板实际配置为准）。
3. 浏览器手动清 Cookie、退出 Google 账号对本站会话的实际影响细节（属浏览器行为，代码未单独处理）。

以上三项均未猜测，002 写隐私页时请按站主面板/浏览器实测另行确认后再定表述。
