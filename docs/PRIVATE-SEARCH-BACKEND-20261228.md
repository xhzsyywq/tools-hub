# 私有搜索后端（001）本地实测记录 — 2026-12-28

基线：`ops/altare-health-monitor-20261228@317151c`。分支：`feat/private-search-backend-20261228`（本地开发，未合 main、未部署容器）。只新增 `deploy/private-search/` 后端代码与本文档，未改 `proxy.py`/`start.sh`/`public/` 主站文件。

## 交付文件

| 文件 | 说明 |
|---|---|
| `deploy/private-search/server.py` | 私有搜索后端（纯标准库）：凭证登录/会话、搜索透传、正文代理（消毒+SSRF 防护）、图片代理、翻译选段接口、管理接口 |
| `deploy/private-search/README.md` | 接口契约定版、环境变量清单、启停命令、002/004 对接点 |
| `docs/PRIVATE-SEARCH-BACKEND-20261228.md` | 本文档：契约要点与本地实测结果表 |
| `docs/CUE.md` | 末尾追加一条带时间戳记录 |

页面（登录/搜索/阅读/管理页 HTML）归 002，落点 `deploy/private-search/pages/`（入口 `index.html`）；本后端在无页面文件时返回最小登录占位。单端口反代分流与 `start.sh` 拉起归 004。

## 接口契约定版（供 002/004 复核）

- 用户接口：`POST /private-search/login`（别名 `/private-search/api/login`）、`POST /private-search/logout`（别名 `/api/logout`）、`GET /private-search/api/me`、`GET /private-search/api/search?q=`、`GET /private-search/api/article?url=`、`GET /private-search/api/image?url=`、`POST /private-search/api/translate`。会话 Cookie `ps_session`（HttpOnly/Secure/SameSite=Lax），401 时页面回登录页。
- 管理接口定版：`/private-search/api/admin/credentials`（列表/颁发）、`/private-search/api/admin/credentials/{id}/revoke|renew`，口令放 `X-Admin-Token` 头（不是 Cookie），未设环境变量 `PRIVATE_ADMIN_TOKEN` 时返回 503 禁用。兼容 002 已交形状：别名 `/api/admin/list|issue|revoke|renew` 与 `{days}` 入参后端已支持，002 可不改直接对接；如 002 后续改版，以定版路径为准。
- 字段形状：搜索透传 RustXNG JSON，每条 `title/url/snippet/source/date`；正文返回 `{title, author, date, html, text, mode, source_url, final_url, truncated}`，其中 `html` 为后端已消毒 HTML（链接/图片已改写走本站代理），`text` 为纯文本降级版。阅读页所需标题/作者/日期/来源/段落/图片/内链均可由此组装（来源链接为 `source_url`/`final_url`）。
- 翻译契约见 `deploy/private-search/README.md`：三档模式、搜索只翻前 10 条重点、阅读只自动翻重点段落、全文须主动触发、未配置翻译源返回原文标记。

## 本地实测方法

沙箱本地启动：假 RustXNG 上游（`/search` JSON、文章页、图片、重定向、超大页、慢响应）+ 假翻译源（前缀标记译文，仅验证链路）。后端以测试开关允许抓回环假上游跑主用例，另起生产开关实例（`PRIVATE_SEARCH_ALLOW_PRIVATE_TEST=0`）单独验 SSRF 拦截；过期用例通过把测试数据文件到期时间置于过去后重启实例验证。测试中出现一次同 IP 登录失败限速污染后续用例的问题，已调整用例顺序复跑通过（属测试编排，非服务缺陷）。

## 实测结果表

| # | 用例 | 结果 |
|---|---|---|
| 1 | 无凭证访问搜索 | 401 拒绝 ✅ |
| 2 | 颁发六档凭证（3天/7天/15天/30天/6个月/1年） | 43 位随机串；3天与1年到期日计算正确 ✅ |
| 3 | 明文只显示一次、库中只有哈希 | 颁发响应含明文，数据文件含 SHA-256 且无明文，列表无 token/哈希字段 ✅ |
| 4 | 登录成功与 Cookie 属性 | `HttpOnly; Secure; SameSite=Lax; Path=/private-search`，会话 Max-Age 约 12 小时且不超过凭证剩余期 ✅ |
| 5 | 搜索接口透传 | 假上游 2 条结果原样返回，来源/摘要/链接字段齐全 ✅ |
| 6 | 正文提取成功路 | 标题/作者/日期正确，正文段落齐全，链接与图片改写为本站代理地址 ✅ |
| 7 | 正文消毒 | script 与事件属性均被去除 ✅ |
| 8 | 正文失败路 | 无正文页面返回明确错误并保留原文链接，不白屏 ✅ |
| 9 | 图片代理 | PNG 经代理返回且类型正确 ✅ |
| 10 | 超大页面 | 截断标记与提示文案返回 ✅（测试上限调小以便复现，生产默认约 5MB） |
| 11 | 超时 | 慢响应在设定超时后返回明确 timeout 错误 ✅ |
| 12 | SSRF（生产开关实例） | localhost、127.0.0.1、169.254 元数据、10.x、192.168 均被拒；重定向到私网被拒；非 http/https 被拒 ✅ |
| 13 | 吊销后旧会话失效 | 吊销后旧 Cookie 立即 401，重新登录也被拒 ✅ |
| 14 | 续期恢复 | 续期后恢复可用且档位更新 ✅ |
| 15 | 过期拒绝 | 到期时间已过时登录 401，列表标记 expired ✅ |
| 16 | 登录失败限速 | 连续失败后返回 429 并带重试等待 ✅ |
| 17 | 登出失效 | 登出后会话 401 ✅ |
| 18 | 入口占位 | 无页面文件时入口返回可用登录占位 ✅ |
| 19 | 翻译·不翻译档 | 全原文返回 ✅ |
| 20 | 翻译·智能档（搜索） | 前 10 条标题翻译、第 11 条不自动翻、中文跳过、域名不翻、摘要只翻含搜索词句子 ✅ |
| 21 | 翻译·单条与缓存 | 单条翻译可用，重复请求命中缓存 ✅ |
| 22 | 翻译·阅读场景 | 只自动翻标题层级/首段/含搜索词段落/图片说明，普通段落不自动翻，主动全文才翻 ✅ |
| 23 | 翻译源未配置 | 返回原文并标记未翻译原因，不假成功 ✅ |
| 24 | 002 契约联调 | 管理 list/issue/renew/revoke、login/me/search/article/logout 字段形状与 002 页面预期一致 ✅ |
| 25 | 内存 | 后端进程 RSS 约 27MB（目标 ≤512MB）✅ |

主测试 39/39、002 契约联调 10/10、补充验证（翻译源未配置 2/2、SSRF 生产开关 8/8、过期拒绝）全过。

## 与 002 的差异点（需 002 知悉，均已后端兼容，页面可不改）

1. 管理路径：002 用 `/api/admin/list|issue|revoke|renew`，定版为 `/private-search/api/admin/credentials...`；后端双路径都支持，`{days}` 入参自动映射六档。建议 002 后续改版时切定版路径与 `{tier}`。
2. 登录/登出：002 用 `/api/login`、`/api/logout`，定版为 `/private-search/login|logout`；后端双路径都支持。
3. 错误提示：002 把 `data.error`（错误码）当提示文案显示，后端中文文案在 `data.message`。建议 002 改读 `message` 优先（不改也能用，只是会显示错误码）。
4. 续期按钮：002 固定「续期30天」，后端按六档叠加续期，30 天对应 `30d` 档，无冲突。
5. 翻译控件：002 当前无翻译 UI，后端 `POST /private-search/api/translate` 已就绪，契约见 README，待 002 补控件对接。

## 未做事项（留清单，不在本单执行）

- 未合 main、未部署容器、未改单端口反代与 `start.sh`（004 整合时做：`/private-search` 转本服务、拉起顺序）。
- 未登录任何外部控制台、未填任何环境变量值、未发邮件/GitHub 评论。
- 真机验证留待部署后：容器内 RustXNG 真实端口确认、入口国内直连性、真实站点正文与图片、重启自恢复、内存实测（部署后由老板/Cue 按五步清单执行）。
