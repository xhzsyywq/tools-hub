# 私有搜索后端部署包（Altare 容器内）

任务书：Cue 任务书-私有搜索正文代理-20261228（2026-12-28 老板定版 + 翻译最小可用版补充）。
本包只新增后端服务代码，不改 `deploy/altare-health/proxy.py`、`start.sh` 与主站 `public/` 文件。
单端口分流、入口直连性、五步部署清单与合入由 Cue 审计后另行安排（004 对接点见文末）。

## 组成

| 文件 | 说明 |
|---|---|
| `server.py` | 私有搜索后端（纯 Python 标准库，`http.server`），无 pip 依赖 |
| `index.html` | 唯一页面文件（002 的登录/搜索/阅读/管理单页，归 002 分支交付；后端与分流都引用这一份，不另设 `pages/`） |
| `private-search-data.json` | 运行时生成：只存凭证哈希与备注/有效期/最后使用，不存明文，不入仓 |

## 运行方式（本地/容器内通用）

```sh
# 环境变量只写变量名，值由站长在容器控制台自填，不入仓
PRIVATE_ADMIN_TOKEN=... \
PRIVATE_SEARCH_UPSTREAM_HOST=127.0.0.1 \
PRIVATE_SEARCH_UPSTREAM_PORT=<RustXNG 容器内监听端口，与反代 RUSTXNG_UPSTREAM_PORT 一致> \
python3 server.py
```

- 默认监听 `127.0.0.1:18100`（Cue 定版与 004 三分流统一端口；`PRIVATE_SEARCH_HOST` / `PRIVATE_SEARCH_PORT` 环境变量仍可覆盖），只接受容器内反代按路径 `/private-search` 转发，不直接对外。
- 搜索上游走容器内 `http://127.0.0.1:<端口>/search?q=..&format=json`（`PRIVATE_SEARCH_UPSTREAM_HOST/PORT`，其次读部署包既有 `RUSTXNG_UPSTREAM_HOST/PORT`；默认值 `8080` 仅占位，真实端口以站长确认值为准，禁止在不可改处写死猜测值）。
- 内存目标 ≤512MB：纯标准库实现，本地实测进程 RSS 约 27MB。

## 凭证存储取舍

选定**本地 JSON 文件**（`PRIVATE_SEARCH_DATA_FILE`，默认 `private-search-data.json`）：

- 只存 SHA-256 哈希、备注、档位、创建时间、过期时间、吊销标志、最后使用时间；明文仅颁发响应显示一次。
- 优点：吊销/续期状态跨重启生效，零额外依赖，可丢弃重建。
- 代价：数据文件丢了等于全部凭证失效需重颁（符合「只放可丢弃数据」约束）；并发量小（个人凭证），文件写足够。
- 会话本身只存内存（重启即需重新登录），但每次请求都实时复检凭证吊销/过期，所以吊销后旧会话立即失效。

## 页面落点与对接（002 / 004）

- 页面只有一份：`deploy/private-search/index.html`（002 分支交付）。后端 `GET /private-search` 直接读同目录 `index.html`；静态引用经 `/private-search/<相对路径>` 提供，但后端源码、README 与凭证数据文件显式拦截不对外。
- 未放页面时 `GET /private-search` 返回最小登录占位（后端自带），不影响接口联调。
- 004（部署包整合）需在单端口反代中把 `/private-search` 前缀转给本服务（`127.0.0.1:18100`），其余路径与 `/health` 逻辑不动；`start.sh` 拉起顺序建议：RustXNG → 健康监测 → 私有搜索 → 反代（由 004 落码，本包不碰既有文件）。

## 接口契约（定版）

基址：`/private-search`。用户接口走会话 Cookie（`ps_session`，HttpOnly/Secure/SameSite=Lax，Path=/private-search，会话时长不超过凭证剩余期，上限 12 小时）；无凭证/过期/吊销一律 401。管理接口走 `X-Admin-Token` 请求头（不是 Cookie），令牌来自环境变量 `PRIVATE_ADMIN_TOKEN`，未设置时后台返回 503 拒绝使用。

| 方法与路径 | 说明 | 主要字段 |
|---|---|---|
| `GET /private-search` | 入口（002 页面或后端占位） | HTML |
| `POST /private-search/login`（别名 `/api/login`） | 凭证登录，入参 `{"token": "..."}` | `{ok, note, credential_expires_at, session_max_age_seconds}` + Set-Cookie |
| `POST /private-search/logout`（别名 `/api/logout`） | 登出，销毁会话 | `{ok:true}` |
| `GET /private-search/api/me` | 当前会话与凭证信息 | `{ok, id, note, tier, expires_at, last_used_at}` |
| `GET /private-search/api/search?q=` | 搜索透传（容器内 RustXNG JSON 接口，不经 25834） | 上游原样 JSON：每条含 `title/url/snippet/source/date`（页面按纯文本渲染） |
| `GET /private-search/api/article?url=` | 正文代理（已消毒 HTML + 纯文本双份） | `{title, author, date, html, text, mode(html/text/error), source_url, final_url, truncated, truncated_note?}`；失败 502 同结构并保留 `source_url` 原文链接 |
| `GET /private-search/api/image?url=` | 图片代理（仅图片类型，约 5MB 上限） | 图片二进制直出 |
| `POST /private-search/api/translate` | 翻译（最小可用版，见下） | `{mode, scene, target_lang, upstream_configured, translated_count, cached_count, results[]}` |
| `GET /private-search/api/admin/credentials`（别名 `/api/admin/list`） | 凭证列表（无明文/无哈希，仅尾号辨识） | `{ok, credentials[]}`，每条含 `id/note/tier/tail/created_at/expires_at/revoked/expired/status/last_used_at` |
| `POST /private-search/api/admin/credentials`（别名 `/api/admin/issue`） | 颁发凭证 | 入参 `{note, tier}`，`tier` ∈ `3d/7d/15d/30d/6m/1y`；响应含 `token`（明文仅此一次）、`tail`（token 后 4 位）与 `ok:true` |
| `POST /private-search/api/admin/credentials/{id}/revoke`（别名 `/api/admin/revoke` 入参 `{id}`） | 吊销（旧会话立即失效） | 凭证公开字段 + `ok:true` |
| `POST /private-search/api/admin/credentials/{id}/renew`（别名 `/api/admin/renew` 入参 `{id}`） | 续期（在原到期日或当前时间较晚者上叠加档位，并恢复可用） | 凭证公开字段 + `ok:true` |
| `POST /private-search/api/admin/credentials/{id}/rotate` | 换发（吊销旧凭证并签发新凭证，旧会话立即失效） | 入参可选 `{tier}`（缺省沿用旧档位，`note` 沿用旧备注）；响应含新 `token`（明文仅此一次）、新 `id`、`tail`、`expires_at` 与 `ok:true`；旧凭证不存在 404 |
| `DELETE /private-search/api/admin/credentials/{id}` | 硬删除（仅已吊销/已过期记录可删，生效中先吊销再删） | 成功 200：凭证公开字段 + `ok:true` + `deleted:true`；不存在 404；生效中 409 `credential_active` |

兼容说明：002 页面用相对路径 `/api/...`（基址 `/private-search`）与 `{days}` 颁发/续期。后端已兼容：`/api/login`、`/api/logout` 别名；管理别名 `/api/admin/list|issue|revoke|renew`；`{days}` 就近映射六档（≤3→3d、≤7→7d、≤15→15d、≤45→30d、≤240→6m、其余→1y）。**定版路径以上表 `/private-search/api/admin/...` 为准**，别名仅为减少 002 改动。

正文契约二选一结果：`html` 为**后端已消毒**的 HTML（去 script/iframe/object/embed/svg/form、事件属性与 `javascript:` 链接，链接/图片改写走本站代理），页面可直接插入；同时提供 `text` 纯文本段落版供降级。搜索结果与正文文本字段页面按纯文本渲染。

## 翻译接口（最小可用版）

`POST /private-search/api/translate`，需登录会话。入参：

```json
{"mode": "none|smart|single", "scene": "search|article", "target_lang": "zh",
 "query": "搜索词", "full": false,
 "items": [{"id": 0, "kind": "title|summary|heading|paragraph|caption|domain|url|code",
            "text": "...", "rank": 0, "is_first": false}]}
```

选取逻辑（服务端做，页面只传原文与场景）：

- 三档：`none` 全不翻；`smart` 只翻重点；`single` 翻传入条目。全文翻译必须 `full:true` 且由用户主动触发，智能模式不自动全文。
- 搜索场景：只处理前 10 条（`rank>=10` 跳过，`skipped_reason=beyond_first_10`）；标题直翻；摘要只翻含搜索词的句子或第一句（单条上限约 200 字）；域名/链接/日期/引擎名等受保护类型不翻。
- 阅读场景：只自动翻标题层级、开头首段（`is_first`）、含搜索词段落、图片说明（`caption`）；导航/广告/评论/代码块/页脚/参考文献等靠 `kind` 标记跳过，其余段落 `skipped_reason=not_priority`。
- 通用跳过：已是中文（目标中文时）、代码样文本、纯数字/符号；URL/邮箱/代码片段/数字先占位保护，译后还原，品牌名/人名/代码/命令/URL/数字保持原样。
- 服务端总量上限：`PRIVATE_TRANSLATE_MAX_TEXTS`（默认 50 条/次）、`PRIVATE_TRANSLATE_MAX_CHARS`（默认 20000 字/次），超限条目标记 `over_limit`；同文本重复请求走内存缓存（`cached:true`）。
- 翻译源走环境变量 `PRIVATE_TRANSLATE_URL`（+ 可选 `PRIVATE_TRANSLATE_API_KEY`），未配置或调用失败时返回原文并标记 `is_translated:false` + `skipped_reason=upstream_not_configured/upstream_error`，不假成功、不白屏；每条保留 `original`，页面可切回原文。
- 翻译源契约：`POST PRIVATE_TRANSLATE_URL`，JSON `{"texts":[...], "target_lang":"zh", "system_hint":"..."}`，期望响应 `{"translations":[...]}` 与入参等长；密钥只走 `Authorization: Bearer` 头（环境变量），不入仓。

## 环境变量清单（只写名）

| 变量 | 默认 | 说明 |
|---|---|---|
| `PRIVATE_ADMIN_TOKEN` | 未设置=后台禁用 | 站长管理令牌（X-Admin-Token 比对） |
| `PRIVATE_SEARCH_HOST` / `PRIVATE_SEARCH_PORT` | `127.0.0.1` / `18100` | 本服务监听（Cue 定版与三分流统一 18100，环境变量可覆盖） |
| `PRIVATE_SEARCH_DATA_FILE` | `./private-search-data.json` | 凭证哈希存储文件 |
| `PRIVATE_SEARCH_UPSTREAM_HOST` / `PRIVATE_SEARCH_UPSTREAM_PORT` | 回退 `RUSTXNG_UPSTREAM_*`，占位 `8080` | RustXNG 容器内上游 |
| `PRIVATE_SEARCH_UPSTREAM_TIMEOUT` | `20` | 搜索上游超时（秒） |
| `PRIVATE_SEARCH_FETCH_TIMEOUT` | `15` | 正文抓取超时（秒） |
| `PRIVATE_SEARCH_MAX_BYTES` | `5242880`（约 5MB） | 抓取大小上限，超限截断并提示 |
| `PRIVATE_SEARCH_MAX_REDIRECTS` | `5` | 重定向上限（逐跳复检） |
| `PRIVATE_SEARCH_RATE_PER_MIN` | `60` | 单凭证接口限速（次/分钟） |
| `PRIVATE_SEARCH_SESSION_MAX_SECONDS` | `43200` | 会话最长 12 小时（且不超过凭证剩余期） |
| `PRIVATE_SEARCH_LOGIN_FAIL_MAX` / `PRIVATE_SEARCH_LOGIN_FAIL_WINDOW` | `5` / `600` | 登录失败限速（次/窗口秒，按来源 IP） |
| `PRIVATE_SEARCH_ALLOW_PRIVATE_TEST` | `0` | 仅本地测试允许抓回环假上游，生产必须为 0 |
| `PRIVATE_TRANSLATE_URL` / `PRIVATE_TRANSLATE_API_KEY` | 空=未配置 | 翻译源地址与密钥（不入仓） |
| `PRIVATE_TRANSLATE_TIMEOUT` / `PRIVATE_TRANSLATE_MAX_TEXTS` / `PRIVATE_TRANSLATE_MAX_CHARS` / `PRIVATE_TRANSLATE_CACHE_MAX` | `15` / `50` / `20000` / `5000` | 翻译超时与总量/缓存上限 |

## 安全口径

- 仅 http/https；拒绝私网/回环/链路本地/容器元数据/保留网段与单标签主机名；DNS 解析后逐 IP 复检并直连已校验 IP（防 rebinding），重定向逐跳复检。
- 正文 HTML 消毒后才返回；图片仅代理图片类型；响应约 5MB 上限截断提示；抓取超时 15 秒明确报错并保留原文链接。
- 凭证库只存哈希与 `tail`（token 后 4 位，供控制台列表辨识）；列表/公开记录不返回明文 token 与完整哈希。存量旧凭证无 `tail` 时返回 `****`，不编造。
- 硬删除只作用于已吊销/已过期记录：生效中记录返回 409 `credential_active` 拒绝删除（先吊销再删，防误删在用凭证）；删除后记录从库中彻底移除，列表不再出现，单条接口一律 404。
- 凭证只存哈希，明文仅颁发显示一次；登录失败限速 + 单凭证接口限速；日志不记录请求行。
- 密钥/口令只写环境变量名，值由站长在控制台自填；本包不含任何真实密钥。
