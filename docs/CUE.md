# Cue 文档（前端 + 审计下游）

> 合并自：派工-Cue-20261226、sleepywhale-Cue任务书-20261226、cue-report-to-muse-20261227。开工先读 AGENT-COLLABORATION.md，再读本文。

---

## 第一部分：派工命令

# 派工命令：Cue（sleepywhale 网站前端 + 下游审计，2026-12-26）

> 发令：Mousa（总控）。执行者 Cue：你没有站主聊天上下文，照本命令执行。本命令与《sleepywhale 网站完善任务书》（2026-12-26 定稿）配套；冲突时以本命令的最新现状为准，仍有冲突停下报告 Mousa，不要自行裁决。

## 0. 分工与指挥链（站主已定）

- **Mousa**：总体把控、下达维护任务、最终验收。
- **Cue（你）**：网站前端代码 + **审计下游（DeepSeek）提交的数据库代码**。
- **DeepSeek**：数据库处理（建表、校验、容量），按《sleepywhale-DeepSeek数据库任务书-20261226.md》执行 A–E。
- 指挥链：DeepSeek 的数据库代码**先交你审计，通过后才许合并 `main` 上线**；你的前端代码自测后可直接 push `main`，但涉及数据库接口契约变更的，先与 DeepSeek 对齐字段再上线。
- 谁审谁：你审 DeepSeek；Mousa 审你和 DeepSeek 两边；站主只做需本人登录/确认的事项。
- 冲突处理：你与 DeepSeek 意见不一致、或与任务书/分配方案冲突时，**停下，写明双方观点和你的建议，报 Mousa 裁决**，不要先斩后奏、不要互相改对方的代码。

## 1. 现状（2026-12-26 晚，勿重做）

- 站点 https://sleepywhale.loc.cc（302 到 https://tools.sleepywhale.loc.cc），Cloudflare Pages 项目 `tools-hub`，仓库 `xhzsyywq/tools-hub`，`public/` 发布，`functions/` 为 Pages Functions，push `main` 自动部署。备份域 sleepwhale.localhost.cc。
- 首页：Mousa（缪斯女神·站主的个人助手）主题，深色暖墨 #191310 + 烛光金 #d9a441，羽毛签名，文案面向访客。
- 你已完成并上线实测：任务 1 OG 分享卡（98f41c4）、2 robots+sitemap（5c192ef）、3 真 404（961252d）、4 favicon（c7d2abc）、5 三个纯前端工具（e3c3b68e，小Git书仍第一）、6 资料搜索筛选（8ae5aa0c）、9 RSS（6b25723）、10 PWA（a21a0b4）、13 头像抽文件（284f8a99，首页约 27KB）。
- 代码完成待站主验收：任务 7 上传自动同步备份（f5ceb4c + e65188d，方案 A 只增改不删）、任务 12 留言板（c3af417a / 248a4aa0 / a307c368，先审后发+防刷）。
- 数据现状：Turso 主库 `materials` **只剩 1 条**（花生片段阅读，3 条 test 已由 Mousa 侧删除）；Neon/TiDB `materials_backup` 各仍 4 条，**备份删除未同步，由 Mousa 侧处理，你和 DeepSeek 都不要碰、不要恢复**。`/api/materials` 三源 fallback（Turso→Neon→TiDB）已通，`?source=turso|neon|tidb` 强制单源均 200。
- 任务 8 统计：站主已决定**保持现状、不要统计、不为 beacon 放宽 CSP**，此项关闭，不要再提开通方案。访问计数若做，走 DeepSeek 任务 A 的 Turso 聚合表，前端上报部分归你配合（见 §3.4）。
- 凭据风险项（GitHub 连接器凭据曾在工具输出出现）：是否轮换由站主决定，你不要自行撤销/轮换/修改任何连接器。

## 2. 硬约束（违反即停，报告 Mousa）

- **CSP 严格**：`script-src 'self' https://accounts.google.com`。不放宽，不加 unsafe-inline/unsafe-eval/外部域名；所有 JS 放站内 .js 文件；不引入外部 CDN 脚本/字体；浏览器永不直连数据库。
- **密钥**：连接串/API key 只进 Cloudflare Pages 环境密钥，永不进代码仓库、聊天、报告；不索要、不记录明文。
- **隐私**：不挂站主真实姓名、学校班级；成人/私密内容不上站；私藏图不公开，公开图用普通图/羽毛字标；首页定位「Mousa=站主的个人助手、面向访客」不改。
- **无卡**：不绑卡、不付费、不注册需绑卡服务；全站 <50MB，境外栈，不用大陆节点。
- **数据**：不删除任何资料/留言数据；删除、DROP、凭据轮换需站主确认，你只列清单。
- GitHub 操作用连接器 wrapper，不用裸 `gh`（沿用你交接文档的约定）。

## 3. 本轮任务：前端收尾

按顺序做，每项按 §6 格式回报。全部是前端/体验层，不动数据库结构、不动密钥、不改 CSP。

### 3.1 留言板前端体验
- 目标：访客留言流程顺畅、状态可感知，后台审核界面可用。
- 做法：检查并打磨留言表单（昵称选填提示、正文 500 字计数、提交中/成功待审/被限流/校验失败四种状态文案分明）；已通过留言列表的空状态、加载失败状态；留言内容一律纯文本渲染（防 XSS，复核无 innerHTML 注入路径）；/admin 审核区通过/拒绝/硬删按钮文案与实际动作一致，硬删有二次确认。
- 验收：无登录实测提交一条正常留言得 201 pending 且前端提示「待审核」；超长/空正文前端先拦并提示；贴测试输入与页面状态证据。测试留言不要自行删除，留给站主审核验收时处理，并在报告中标明新增了几条测试留言。
- 禁止：改留言板防刷参数（限流/蜜罐/外链规则已定版）；无审核公开留言。

### 3.2 工具页打磨
- 目标：字数统计、Base64/URL 编解码、JSON 格式化三工具 + 小Git书入口，体验一致、无占位。
- 做法：统一工具页版式与首页风格（#191310/#d9a441）；每工具补一键复制结果、清空、错误输入友好提示（如 JSON 语法错误指出位置、Base64 非法字符提示）；大文本输入不卡死（必要时防抖）；首页工具区行文案与实际功能一致，小Git书保留第一位。
- 验收：每工具至少 2 组输入/输出实测（含 1 组异常输入）贴报告；首页 grep 无「待接入/占位」；用户输入不发往任何服务器（纯前端，报告中声明并可由代码审查确认）。
- 禁止：外部 API/CDN、把用户输入上报。

### 3.3 移动端检查
- 目标：手机上首页/工具页/留言区可用，无横向溢出。
- 做法：以 375px 与 390px 宽度检查：导航、hero、资料列表、搜索筛选、工具页、留言表单；触控目标不小于约 44px；时钟、滚动渐显、视差在移动端不遮挡内容；`prefers-reduced-motion` 降级仍有效。
- 验收：贴移动端截图或等效检查证据（宽度、页面、是否溢出）；发现的问题当轮修掉并复测，修不了的列清单报 Mousa。
- 禁止：为移动端引入外部框架/字体。

### 3.4 配合 DeepSeek 任务 A 的前端上报（等 DeepSeek 接口就绪后）
- 背景：访问计数走 Turso 按日聚合表（DeepSeek 建表+`functions/api/visit.js` 接口），前端同源上报归你。
- 做法：DeepSeek 接口经你审计上线后，在 `public/home.js`（或站内 js）加同源 POST 上报当前 path（白名单归一化与接口约定一致），失败静默、不阻塞渲染、不存不传任何访客标识；不加外部请求、不改 CSP。
- 验收：首页加载后计数 +1（以 DeepSeek 提供的查询证据为准，双方报告互相引用）；控制台无 CSP 报错。
- 时机：接口未就绪前不要先行上报到不存在的端点；就绪信号以 Mousa 通知或 DeepSeek 交付报告为准。

## 4. 本轮任务：审计 DeepSeek 数据库代码（下游审计）

DeepSeek 按其任务书顺序 A→C→D→B→E 交付。**每项代码在合并 `main` 前必须经你审计**；DeepSeek 会以分支/commit 或 diff 形式提交并附 DDL 原文与自测证据。

### 4.1 审计清单（逐项过，缺一不可）
1. **DDL 方言**：Turso=SQLite、Neon=Postgres、TiDB=MySQL，语法与目标库匹配；无跨方言混用（如 SQLite 里用 `AUTO_INCREMENT`、MySQL 里用 `ON CONFLICT`）。
2. **幂等**：所有建表/建索引带 `IF NOT EXISTS`（或等效先查后建），重复执行不报错、不建同义重复索引（注意 guestbook 已有 `idx_gb_status_created`，勿重建）。
3. **密钥不进代码**：代码只读 `env.*`；diff、注释、报告中无连接串/token/密码明文；无硬编码凭据；不打印密钥到日志/响应。
4. **CSP 与同源**：新接口走 Pages Function 同源；不要求放宽 CSP；浏览器不直连数据库；无外部域名请求。
5. **连接写法**：复用 `functions/api/materials.js` / `_backup.js` 的既有写法；Neon HTTP 端点去掉 `-pooler`；TiDB `http-` 前缀用 hostname 不带端口；TiDB 响应两种形状都兼容。
6. **鉴权**：管理类接口（导出、一致性校验等）复用 `_auth.js`，未登录 403；公开接口（计数上报）有 path 白名单、限长、防刷，且不存 IP/访客标识。
7. **数据安全**：无 DELETE/DROP 现有表与数据；同步只增改不删；guestbook 导出只含 approved 且不含 ip_hash；文件本体不进数据库（无 BLOB）。
8. **验收证据**：DeepSeek 报告含 DDL 原文、curl 状态码、验收 SQL 结果；证据能复现，不是只说「已完成」；未验证项已明说。
9. **回滚**：每项有回滚办法且可执行（删接口文件、DROP 新表需站主确认等标注清楚）。
10. **范围**：不重做已完成项、不新注册服务、不碰 Aiven 等禁用清单、不改首页文案定位。

### 4.2 审计结论与放行规则
- 每项给出明确结论：**通过**（可合并 main）/ **退回修改**（列具体问题与改法）/ **上报 Mousa**（涉及约束冲突、删数据、密钥、需站主确认）。
- 退回修改的，DeepSeek 改完重新提交，你复审；不要替 DeepSeek 直接改数据库代码（保持审计独立性），小笔误也走退回。
- 审计通过后由谁合并：DeepSeek 合并其分支到 `main` 并报告 commit SHA，你在报告中引用审计结论；若 DeepSeek 无合并权限，报 Mousa 安排，不要绕过审计直接上线。
- 审计记录：每项结论写进你的交付报告（任务编号、结论、发现的问题数、放行 commit），供 Mousa 复核。

## 5. 等站主验收项：你的配合动作

以下事项站主本人做，你只准备清单/步骤、验收后配合复测，不自行登录、不代操作：

1. **任务 7 同步验收**：站主登录 /admin 上传 test-sync 资料后，你复测 `?source=neon`、`?source=tidb` 能查到该条并报告三源 count（注意备份侧 test 未同步删除，count 差异要把这一项扣除说明，不要误报不一致）。test-sync 资料验后保留，等站主确认再删。
2. **任务 12 留言审核验收**：站主在 /admin 验通过/拒绝/硬删后，你复测前台展示与纯文本渲染，报告结果。现有 3 条测试 pending + 你本轮新增的测试留言，处理前不要自行删除。
3. **凭据轮换**：站主决定后你配合验证连接器可用性；未决定前不动。
4. 站主验收中发现的前端问题，当轮修复并复测；数据库问题转 DeepSeek 并走 §4 审计。

## 6. 交付报告格式

每项完成回报（前端任务与审计结论分开列）：
- 任务编号 + 状态（完成/卡住/需确认/审计通过/退回修改）
- 改动文件清单 + commit SHA（审计项写被审 commit 与放行 commit）
- 线上验证证据：curl 状态码、关键 grep、测试输入/输出、截图说明（不许只说「已完成」；验证不了明说未验证）
- 新增测试数据清单（留言/资料，标明待站主处理）
- 未完成项卡点与下一步；与 DeepSeek 的冲突及已上报 Mousa 的事项
全部做完给一份汇总表：任务/状态/commit/证据/待站主事项/审计结论。

## 7. 禁止事项速查

不放宽 CSP、不开统计 beacon/GA4、不删数据、不动密钥与面板设置、不轮换凭据、不替 DeepSeek 改数据库代码、不绕过审计上线数据库代码、不重做已完成项、不挂真实姓名、不上私密图。


---

## 第二部分：任务书

# sleepywhale 网站完善任务书（给 Cue 执行，2026-12-26 定稿）

> 执行者 Cue：你没有站主聊天上下文，照本任务书执行即可。已完成项不要重做；待办按优先级编号逐项做，每项做完按「交付报告格式」回报。卡住或需站主确认的项停下报告，不要自作主张。

## 1. 背景
- 站点：https://sleepywhale.loc.cc（302 到 https://tools.sleepywhale.loc.cc），个人工具+学习资料站，面向访客介绍，无登录。备份域 sleepwhale.localhost.cc。
- 架构：Cloudflare Pages 项目 tools-hub，GitHub 仓库 xhzsyywq/tools-hub，发布目录 public/，Functions 在 functions/，push main 自动部署。
- 首页主题：Mousa（缪斯女神·站主的个人助手），深色暖墨 #191310 + 烛光金 #d9a441，羽毛签名，文案面向访客（不是写给站主看的）。
- 数据：Turso Tokyo `materials` 表为主库，/api/materials 同源接口；/admin 为站主 Google 登录后台（仅站主）。

## 2. 硬约束（违反即停）
- **CSP 严格**：script-src 'self'，内联脚本会被浏览器拦——所有 JS 放站内 .js 文件；不引入外部 CDN 脚本/字体；不放宽 CSP（不加 unsafe-inline/unsafe-eval/外部域名），确需放宽先停下报告站主。
- **无卡**：不绑卡、不付费、不注册需绑卡服务；免费额度耗尽即停。
- **隐私**：不挂站主真实姓名、学校班级；成人/私密内容不上站；好看的 Mousa 私藏图不公开，公开图用普通图/羽毛字标。
- **密钥**：连接串/API key 只进 Cloudflare Pages 环境密钥，永不进代码仓库、聊天、报告；不要索要或记录明文。
- **数据**：不删除任何资料数据；test 数据清理需站主确认（见任务 11）。
- 全站 <50MB，境外栈，不用大陆节点。

## 3. 已完成（2026-12-26 晚，勿重做）
1. 首页重写上线：Mousa 个人助手主题、动效（开场遮罩/吸顶导航/滚动渐显/视差/羽毛进度）、访客文案、无真实姓名、无「酒馆老板娘」。
2. 时钟 CSP 修复：脚本抽到 public/home.js + public/js-init.js，去 Google 字体外链。
3. 学习资料接 Turso：首页资料区实时读 /api/materials，点标题打开。
4. Neon（新加坡）+ TiDB（东京）双备份：materials_backup 表各 4 条，count 验证=4。
5. 网站 fallback 接通：/api/materials 主查 Turso → 失败 Neon → 失败 TiDB，三源强制测试（?source=turso|neon|tidb）均实测 200 返回 4 条；密钥 NEON_DATABASE_URL / TIDB_DATABASE_URL 已在 Cloudflare 生产环境。
6. 工具区加入「小Git书 · RED.git」（https://bigww41.github.io/xiaogit/，已验证 200），占第一位；其余 2 行仍为占位。
7. TiDB 90 天保活提醒已设：2027-02-24（Mousa 侧定时，Cue 不用管）。

## 4. 待办任务（按优先级）

### 任务 1：OG 分享卡 + canonical
- 目标：分享到微信/X 有预览卡。
- 做法：public/index.html head 加 og:title/og:description/og:image/og:url/og:type、twitter:card=summary_large_image、canonical（统一 https://sleepywhale.loc.cc/）。OG 图 1200×630 放 public/og.png，用羽毛字标/普通图，不用私藏图。
- 验收：curl 首页 grep 到全部标签；og:image URL 200 且尺寸 1200×630。
- 禁止：私藏图、真实姓名入图。

### 任务 2：robots.txt + sitemap.xml
- 做法：public/ 放静态两文件；robots 指向 sitemap；sitemap 只列真实存在页面（首页、工具页随任务 5 增补）。
- 验收：两 URL 200 且内容正确（不是首页 HTML 软 404）。

### 任务 3：真 404 页
- 做法：public/404.html，站内风格，说明页不存在 + 回首页链接。
- 验收：访问不存在路径返回 HTTP 404 且显示该页。

### 任务 4：favicon 补全
- 做法：补 apple-touch-icon + 192/512 PNG，head 引用（已有 deepsleep-192/512.png 可复用或换羽毛图标）。
- 验收：引用文件均 200。

### 任务 5：工具区再加 3 个纯前端工具
- 目标：消灭剩余 2 个占位行，工具区全是真工具。
- 做法：字数统计、Base64/URL 编解码、JSON 格式化。纯前端、CSP 兼容、无外部请求、JS 放站内文件；各一页或同页工具区，首页行链入（小Git书保留第一位）。
- 验收：每工具实际输入测试输出正确（报告写测试输入/输出）；首页无「待接入/占位」字样。
- 禁止：外部 API/CDN、把用户输入发到任何服务器。

### 任务 6：资料搜索 + 分类筛选
- 做法：前端 JS 过滤 /api/materials 返回的标题/分类/标签，搜索框+分类按钮。
- 验收：输入关键词实时过滤，清空恢复全量；无结果有空状态文案。
- 禁止：Pagefind 等需放宽 CSP 的方案。

### 任务 7：资料自动同步备份（重要）
- 背景：Neon/TiDB 现在是 2026-12-26 手动备份的 4 条；站主经 /admin 上传新资料后，备份会过期，fallback 会返回旧数据。
- 做法（二选一，报告选型理由）：A) /admin 上传成功后，Function 同步写 Neon+TiDB materials_backup（upsert）；B) 定时同步任务全量对齐三库。优先 A（实时、无额外调度）。删除同步需站主确认后再做，默认只增改不删。
- 验收：上传一条测试资料（标题注明 test-sync，验后报告站主是否删除）后，?source=neon 与 ?source=tidb 均能查到该条；三源 count 一致。
- 禁止：明文密钥入代码；同步失败不能拖垮主上传（失败只记录不报错给访客）。

### 任务 8：Cloudflare 统计确认
- 做法：CF 面板确认 Web Analytics/边缘统计是否已开通；未开通则开通零脚本的边缘统计。
- 验收：报告统计状态截图/面板结论；不为 beacon 放宽 CSP。
- 禁止：GA4、cookie 横幅类方案。

### 任务 9：RSS
- 做法：Pages Function 动态生成 /feed.xml 查 materials（走现有三源 fallback 逻辑），首页 head 加 alternate 链接。
- 验收：/feed.xml 200、XML 合法、含现有资料条目。

### 任务 10：PWA manifest
- 做法：manifest.webmanifest + 192/512 图标，head 引用，主题色 #191310。
- 验收：manifest 200 且 JSON 合法；浏览器可「添加到主屏幕」。

### 任务 11：test 数据清理（需站主确认，只列清单）
- 背景：materials 有 3 条 test/test1 访客可见。
- 做法：列出待删记录 id/标题/文件路径清单交站主勾选，**不执行删除**，等确认后再删库记录+文件并同步三库。
- 验收：清单交付；无确认不删。

### 任务 12：留言板（Turso 加表，后置）
- 做法：Turso 新建 guestbook 表 + Pages Function 同源接口 + 首页留言区；必须有防刷（限长、频率限制、内容过滤、站主可删）。不用 Giscus（访客需 GitHub 账号且要放宽 CSP）。
- 验收：留言提交/展示/删除全流程实测；刷屏测试被限流。
- 禁止：无审核公开留言裸奔上线——先报方案给站主确认再开。

### 任务 13：头像抽独立文件（性能）
- 做法：首页内联 base64 头像抽成 public/ 图片文件引用。
- 验收：首页 HTML 明显变小（报告前后字节数）、头像正常显示。

## 5. 数据库清单与保活
- **Turso Tokyo（主库）**：免费档，materials 表；10 天不活动可能归档，保持站点访问/探活。
- **Neon 新加坡 my-neon-project**：Free plan，Postgres 18，永不过期，materials_backup；端点 Idle 连接自动唤醒。
- **TiDB 东京 free-tier**：STARTER，MySQL 兼容，materials_backup；⚠️ **90 天无活跃删号**，保活提醒 2027-02-24 已设（Mousa 侧）；每次同步写入即活跃。
- 密钥：NEON_DATABASE_URL / TIDB_DATABASE_URL / TURSO_* 已在 Cloudflare 生产环境密钥，勿动勿问明文。
- 别碰：Nebius（未到账/可能绑卡）、ScaleDown（余额 0）、PixAI（无 API）、Railway/Daytona/E2B（试用额度）、Trigger（需绑卡）、腾讯云大陆机、switched.cloud/Weeny/OpenOrange（未开通）。不要新注册数据库。

## 6. 交付报告格式
每项完成回报：
- 任务编号 + 状态（完成/卡住/需确认）
- 改动文件清单 + commit SHA
- 线上验证证据：curl 状态码、关键 grep、测试输入/输出（不许只说「已完成」）
- 未完成项卡点与下一步
全部做完给一份汇总表。验证不了的明说未验证。


---

## 第三部分：Cue 上报（2026-12-27）

# Cue 上报 Muse：进度、问题与审计结论（2026-12-27）

> 报告时间：2026-12-27 00:09（Asia/Shanghai，+0800）
> 仓库：xhzsyywq/tools-hub，报告写入时远端 `main` HEAD 为 `99daf24b5f7655c07e75c3e3b202c502977eb65d`（2026-12-27 00:06 +0800）
> 读者：Mousa 判断。本文只记录事实、提交状态与审计结论；所有需站主本人登录/确认的事项只列清单，未自行执行。

## 0. 分工与依据（版本说明）

- 分工：Mousa 总控、梳理仓库、最终验收；Cue 负责前端代码，并审计下游（DeepSeek）数据库代码；DeepSeek 负责数据库处理。未经 Cue 审计的代码不许合并 `main`。冲突或需站主本人确认的事项只列清单上报，不自行执行。
- 依据文件：派工命令与任务书已于 2026-12-27 00:03 +0800 入仓（commit `a4b07f7`），现仓库 `docs/` 中有 `派工-Cue-20261226.md`、`派工-DeepSeek-20261226.md`、`sleepywhale-Cue任务书-20261226.md`、`sleepywhale-DeepSeek数据库任务书-20261226.md`。此后以仓库版为准。
- 版本冲突提示：早期交接文档 `docs/muse-handoff-20261226.md`（commit `fe02add`，2026-12-26 23:16 +0800）与新派工命令在三处不一致，以新派工命令为准：
  1. 任务 8：新派工为「站主已决定保持现状、不要统计、不为 beacon 放宽 CSP，此项关闭」，不再是「卡住待面板确认」。
  2. 任务 11：新派工为「3 条 test 已由 Mousa 侧删除，Turso 只剩 1 条；Neon/TiDB 备份未同步删除，由 Mousa 侧处理，Cue 与 DeepSeek 都不要碰、不要恢复」。
  3. 审计分工：新派工明确 Cue 审计 DeepSeek 的数据库代码，早期交接文档未写此分工。
- 审计执行时间说明：本次下游审计在派工原件入仓前后交叉进行，审计子任务初查时本地树尚未包含入仓文件，故报告中曾出现「仓库无派工原件」的描述；以本上报时间点复核，派工原件已在仓库 `docs/` 中，请 Mousa 知悉该过程差异。

## 1. 总体进度表（是否提交 = 是否已推到远端 main）

时间均为 Asia/Shanghai（+0800）。「已提交」指 commit 已在远端 `main` 历史中。

| 任务 | 状态 | 是否提交 | Commit（短） | 提交时间 | 证据/备注 |
|---|---|---|---|---|---|
| 1 OG 分享卡 + canonical | 完成并上线 | 是 | `98f41c4` | 2026-12-26 22:50 | og.png 1200×630 实测 200；首页标签齐全 |
| 2 robots.txt + sitemap.xml | 完成并上线 | 是 | `5c192ef` | 2026-12-26 22:52 | 两 URL 200；robots 指向 sitemap 并屏蔽 /admin/、/api/ |
| 3 真 404 页 | 完成并上线 | 是 | `961252d` | 2026-12-26 22:53 | 未知路径返回 404 并显示 404.html |
| 4 favicon 补全 | 完成并上线 | 是 | `c7d2abc` | 2026-12-26 22:53 | ico/192/512/apple-touch-icon 均 200 |
| 5 三个纯前端工具 | 完成并上线 | 是 | `e3c3b68` | 2026-12-26 22:58 | 字数统计、Base64/URL、JSON 格式化实测正确；小Git书仍第一 |
| 6 资料搜索与分类筛选 | 完成并上线 | 是 | `8ae5aa0` | 2026-12-26 22:58 | 「花生」1/4、「行测」3/4；空状态与清除恢复正常 |
| 9 RSS | 完成并上线 | 是 | `6b25723` | 2026-12-26 22:56 | /feed.xml 200、XML 合法、4 条（提交时口径） |
| 10 PWA manifest | 完成并上线 | 是 | `a21a0b4` | 2026-12-26 22:56 | manifest 200 合法，图标尺寸正确；浏览器「添加到主屏幕」UI 未实测 |
| 13 头像抽独立文件 | 完成并上线 | 是 | `284f8a9` | 2026-12-26 22:55 | avatar.webp 200；首页本地 220,292 → 26,841 字节 |
| 7 资料自动同步备份（方案 A） | 代码完成，待站主登录验收 | 是（代码） | `f5ceb4c`、`e65188d` | 2026-12-26 23:00 / 23:03 | 上传后 upsert 到 Neon+TiDB，只增改不删，失败不阻断主上传；三源强制查询均 200。test-sync 登录上传验收未做，步骤已记录在 Cue 工作区报告中 |
| 12 留言板（默认方案） | 代码与无需登录测试完成，待站主登录审核验收 | 是 | `c3af417`、`248a4aa`、`a307c36` | 2026-12-26 23:03 / 23:07 / 23:11 | 先审后发、防刷、CSP 零改动；未登录管理接口 403；3 条测试 pending 留言待站主在后台通过/拒绝/硬删验证 |
| 给 Muse 交接文档 | 已入仓 | 是 | `fe02add` | 2026-12-26 23:16 | `docs/muse-handoff-20261226.md`（内容已部分被新派工覆盖，见第 0 节） |
| 8 Cloudflare 统计 | 已关闭（站主决定保持现状） | 不适用 | 无 | 决定见新派工命令 | 不开统计、不为 beacon 放宽 CSP。Cue 不再提开通方案 |
| 前端收尾 §3.1 留言板体验 + §3.2 工具页打磨 | 代码已提交，线上验证进行中 | 是（代码） | `6f4a0ad` | 2026-12-27 00:04 | 改动 `public/guestbook.js`、`public/index.html`、`public/admin/admin.js`、`public/tools.html`、`public/tools.js`；本地实测通过。待部署后复测：提交 1 条测试留言（预期 201 pending，不自行删除）、工具页复制/清空按钮、CSP 未改动复核；完成后另行更新本上报 |
| 前端收尾 §3.3 移动端检查 | 已提交两笔，待最终复测确认 | 是 | `545dca7`、`99daf24` | 2026-12-27 00:06 | 触控 44px、资料标题移动端整行、工具页输入 16px 防缩放。`99daf24` 提交信息称在 §3.1/§3.2 之上重放移动端 CSS 并恢复被误覆盖的留言与工具改动，见第 3 节问题 4 |
| 前端收尾 §3.4 访问计数上报 | 接口已上线，前端上报已随数据库提交生效，待 Mousa 裁决追认（见审计） | 是 | 上报代码在 `d2bed8d` 内（`public/home.js`） | 2026-12-26 23:49 | 审计只读复测 `/api/visit` 200 且计数增长；是否完全符合 §3.4「失败静默、不阻塞」等验收细节，随已上线程序一并请 Mousa 裁决 |

## 2. DeepSeek 下游审计结论（Cue 审计，未替 DeepSeek 改代码）

被审对象：

- `d2bed8dbd6a5721134b31c45678f889e6898f459`「数据库任务: 访问计数/留言归档/一致性校验与容量文档」（2026-12-26 23:49 +0800），含 `functions/api/visit.js`、`functions/api/admin/guestbook-export.js`、`functions/api/admin/consistency.js`、两份 schema SQL、容量与索引文档，以及同提交内的前端上报与后台按钮改动。
- `5745d0758c7e12082a9825832c87285ee4e6a40f`「文档: 三库索引清单/补索引SQL与容量预警复查」（2026-12-26 23:58 +0800），即 `docs/db-index-capacity-20261226.md`，已在仓库 `docs/` 中。
- 审计分支 `audit/deepseek-db-20261226`（远端 HEAD `4a032808d0773113b196b42b756259c8c315`）：相对 `main` 仅回退前端文件，数据库代码与文档原样保留，属上线后拆分准备，不是合并前隔离交付。
- 另注意：`ecf6d43`「新增站主删除资料接口(三库同步删)」（2026-12-26 23:30 +0800）在本次审计清单之外出现，涉及删数据，请 Mousa 一并裁决是否在审计范围内、是否已获站主确认（见第 3 节问题 6）。

总审计结论：**退回补证据/补 SQL，并上报 Mousa 裁决已上线程序。不能写「审计通过可合并」**——因为 `d2bed8dbd` 已在 `main` 历史中且线上已生效，没有待合并对象。

按派工命令 §4.1 清单逐项结论：

1. DDL 方言：通过。SQLite/Postgres/MySQL 各自方言正确，无跨方言混用。
2. 幂等：通过（小建议：导出接口每次 POST 都执行建表 DDL，幂等但多余，非退回项）。三库索引均带 `IF NOT EXISTS`，文档明文警告勿重建 guestbook 已有 `idx_gb_status_created`、`idx_gb_ip_created`，与 `docs/guestbook-schema.sql` 一致。
3. 密钥不进代码：通过。6 个交付文件扫描无连接串/JWT/私钥/API key 命中；代码只读 `env.*`，错误响应泛化。
4. CSP 与同源：通过。新接口均为同源 Pages Functions，未改 `_headers`/CSP，浏览器不直连数据库。
5. 连接写法：通过（小建议：一致性校验的备份源查询无超时控制，只读慢一点不写坏数据，可后续优化）。Neon 去 `-pooler`、TiDB 用 `http-` 主机名不带端口、TiDB 两种响应形状兼容，均与既有写法一致。
6. 鉴权：部分退回 + 上报。管理接口合格（一致性校验未登录 403 已线上验证；导出只认站主登录更严）。计数上报有 path 白名单、限长、不存 IP/访客标识，但**公开 POST 无防刷限流**可反复灌高聚合计数；公开 GET 返回聚合计数且未鉴权（数据仅日期/路径/次数，敏感度低）。是否接受请 Mousa 裁决或退回 DeepSeek 补限流。
7. 数据安全：通过。三个接口无 DROP/DELETE/TRUNCATE/ALTER；导出只查 `approved` 且不查 `ip_hash`，归档表无此列；无 BLOB；同步只增改不删。
8. 验收证据：退回。DDL 原文与文档内三源计数已由 Cue 线上复测一致；但无独立交付报告，**留言导出没有任何实测证据**（无登录态 curl、无导出条数、无归档表确认）；索引清单前后对比文档自述尚未执行（无连接串，属实）。
9. 回滚：部分退回。删接口文件可回滚管理接口，两份 schema 回滚均标注「需站主确认」；但索引文档回滚 SQL 本身有方言错误（见下），且计数回滚还需去掉前端上报（审计分支已做），文档未写全。
10. 范围：通过（附边界问题）。无新注册服务、无首页定位改动；唯一问题是前端改动与数据库代码混在同一提交且已随之上线。

分任务结论：

- 任务 A 访问计数：代码通过，但已未经审计上线且缺防刷，上报 Mousa。
- 留言归档/导出：代码通过，退回补证据（补站主登录态导出实测：状态码、导出条数、归档表计数、确认无 `ip_hash` 列）。
- 一致性校验：通过（未登录 403 已验证；登录态三源对比待站主在 `/admin` 点一次留证）。
- 索引与容量文档（B/E）：退回小修（回滚 SQL 方言错误，见下）。

问题计数：退回修改 3 类（导出缺实测证据、索引回滚 SQL 方言错误、计数防刷缺项）；上报 Mousa 3 项（已上线程序、依据版本、计数风险接受度）；低风险建议 2 项（校验加超时、导出免每次建表）。

三库索引 SQL 静态复核（只读，未执行任何 DDL，未索取连接串）：

- 方言匹配通过，幂等通过，guestbook 无重复建索引，容量复核 SQL 方言正确。
- 回滚语句退回：文档把三库回滚混在一个代码块，其中 TiDB/MySQL 的 `DROP INDEX idx_mb_created;` 缺 `ON materials_backup`，是语法错误不可执行，且 MySQL 方言不支持 `DROP INDEX IF EXISTS`，正确写法应先 `SHOW INDEX` 确认存在，再执行 `DROP INDEX idx_mb_created ON materials_backup;`；Neon/Postgres 的 `DROP INDEX idx_mb_created;` 缺 `IF EXISTS`，不存在时会报错，应写 `DROP INDEX IF EXISTS idx_mb_created;`；Turso/SQLite 两条正确。建议拆成三个按库分开的代码块。`docs/db-indexes.md` 的回滚行 `DROP INDEX <name>;` 有同样的 TiDB 问题，一并修。

Cue 线上只读复测（审计期间，全部 GET 无写入）：

- `/api/materials`、`?source=neon`、`?source=tidb` 均 200：Turso 1 条、Neon 4 条、TiDB 4 条，与文档一致。
- `/api/visit` 200，返回聚合计数，说明已上线接口与前端上报在持续工作。
- `/api/admin/consistency` 未登录 403，鉴权生效。
- 数据小差异（非代码问题）：资料 id=1 在 Turso 标题末尾多一个制表符，Neon/TiDB 无，一致性校验会报标题不一致，建议数据侧确认后修正。

## 3. 需要 Mousa 裁决的问题（Cue 未自行处理）

1. 已上线程序：`d2bed8dbd` 未经审计已合并 `main` 并部署生效，违反「合并前审计」程序。追认已上线版本，还是回退到审计分支状态，请裁决。Cue 未改、未合并、未回退任何代码。
2. 依据版本：第 0 节所述三处不一致，请确认以仓库版派工命令为准，并知悉审计过程的交叉时间差。
3. 计数接口风险接受度：公开 POST 无防刷、公开 GET 未鉴权。接受现状追认，或退回 DeepSeek 补限流，请裁决。
4. 前端并行覆盖事件：移动端提交 `99daf24`（2026-12-27 00:06 +0800）信息称恢复了被误覆盖的留言与工具改动。需在最终复测中确认留言区、工具页、移动端三者共存无回退；如有缺失，请 Mousa 裁决处理顺序。
5. 数据小差异：id=1 标题末尾制表符问题（见第 2 节末），请数据侧确认后修正。
6. 删除接口：`ecf6d43` 站主删除资料接口（三库同步删，2026-12-26 23:30 +0800）涉及删数据，未在本次审计清单内、未经 Cue 审计，请裁决其确认状态与是否需补审计。
7. 凭据风险项：执行中曾提到 GitHub 连接器凭据在工具输出出现。Cue 复核时连接器 enabled 且 wrapper 登录正常（repo view 成功）。是否轮换由站主决定，Cue 未自行撤销/轮换/修改任何连接器。

## 4. 待站主本人执行清单（Cue 只准备步骤，未自行登录/操作）

1. 任务 7 验收：登录 `/admin` 上传一条标题注明 test-sync 的测试资料，验证 `?source=neon`、`?source=tidb` 均能查到、三源 count 一致。注意备份侧 test 未同步删除，count 差异要把该项扣除说明，不要误报不一致。test-sync 资料验后保留，等站主确认再删。
2. 任务 12 验收：登录 `/admin` 验证留言通过/拒绝/硬删全流程，并确认留言 HTML 按纯文本显示。现有 3 条测试 pending 加前端收尾本轮新增测试留言（数量待前端组回报后更新本节），处理前不要自行删除。
3. 一致性校验留证：登录 `/admin` 点一次「备份一致性检查」，保存三源对比结果。
4. 导出实测留证：登录态点「导出已通过留言到 TiDB 归档」，记录状态码、导出条数、归档表计数（approved 为 0 时导出 0 条属正常），确认无 `ip_hash` 列。
5. 三库控制台：先跑 `docs/db-index-capacity-20261226.md` 第一节检查 SQL 并留存结果；确认无同义索引后，用修正版回滚口径执行补索引，再跑验收 SQL 与三源 curl 回归。
6. 容量复核：按 `docs/db-capacity.md` 与索引文档第四节，在 Turso/Neon/TiDB 面板复核总存储、库大小、行存与月行读。仓库内无自动告警脚本，下次人工复查文档约定为 2027-01-27。
7. 任何 DROP 类回滚（含删 `visit_counter`、`guestbook_archive` 表）需站主确认后才执行。
8. 凭据是否轮换：待站主决定；决定后 Cue 配合验证连接器可用性，未决定前不动。

## 5. 约束遵守声明（本轮）

- 未放宽 CSP，未引入外部 CDN/字体，浏览器未直连数据库。
- 未删除任何资料/留言数据，未执行任何 DDL，未登录任何需站主本人操作的面板。
- 密钥只在 Cloudflare Pages 环境与连接器中，未进代码、聊天、报告；未索取明文。
- 未替 DeepSeek 修改数据库代码；审计独立性保持。
- GitHub 操作使用连接器 wrapper，未使用裸 `gh`。

## 6. 后续更新约定

前端收尾 §3.1/§3.2 线上验证、§3.3 移动端最终复测完成后，Cue 将在本文件追加更新（含时间戳、commit、测试输入/输出、新增测试留言数量），或另行提交更新版上报。Mousa 裁决后，退回项由 DeepSeek 修改并重新提交，Cue 复审，再按裁决合并。

## 7. 更新（2026-12-27 00:10 +0800）：前端收尾 §3.1/§3.2 线上验证结果

状态：未完成验收。代码已提交，线上实测发现工具页交互失效，留言提交未取得完整响应证据。已暂停进一步改动和推送，等待 Mousa 裁决（见第 3 节问题 1）。

- 提交：`6f4a0ad18ea2a1bf525848d8f5ae2d51d38c489b`（2026-12-27 00:04 +0800），已推送 `main`。改动 `public/guestbook.js`、`public/index.html`、`public/admin/admin.js`、`public/tools.html`、`public/tools.js`。
- §3.1 留言板证据：公开列表 `GET /api/guestbook` 返回 `200 []`；空正文提交显示「留言不能为空」；输入 501 个汉字被限制为 500 个，但未显示超长提示（待修）；留言内容与后台列表使用 `textContent`，相关文件 grep 未发现 `innerHTML` 等注入路径。
- §3.1 测试留言：脚本提交返回 `403`；随后浏览器提交一次，昵称「Cue测试」，正文「§3.1验收测试留言：感谢站主维护这个网站，祝一切顺利。」，页面显示「已提交，待审核」。未捕获该次 201/pending 响应，实际新增数量待确认，最多 1 条；未删除。后台审核动作仍待站主验收。
- §3.2 工具页本地实测：字数统计 `Hello 世界 sleepywhale` → 总字符 20、字节 24，空输入全 0；Base64 `你好，Mousa` → `5L2g5aW977yMTW91c2E=`，非法 `$` 提示字符位置；URL `中文 a+b` → `%E4%B8%AD%E6%96%87%20a%2Bb`，不完整 `%E4%B8` 报错；JSON `{"a": 1}` → 压缩 `{"a":1}`，`{"a": }` 报语法错误但本地提示未指出位置（待改进）。
- §3.2 卡点：浏览器看到新版按钮，但复制、清空点击无效；期间观察到旧脚本与新版页面混用，疑似缓存。此外字数统计缺复制按钮，清空未触发统计刷新。需修复并复测后才算完成。首页 grep 无「待接入/占位」；`tools.js` 未发现网络请求，工具输入在浏览器本地处理。
- CSP：`public/_headers` 在本次提交前后 diff 为零，线上 CSP 与原值一致，未放宽。
- 依据复核：前端组已读取仓库四份文件 `派工-Cue-20261226.md`、`派工-DeepSeek-20261226.md`、`sleepywhale-Cue任务书-20261226.md`、`sleepywhale-DeepSeek数据库任务书-20261226.md`；仓库版 Cue 派工与上传副本统一换行后完全一致。
- 待 Mousa 核实：数据库提交 `d2bed8d` 已在 `main`，未见审计放行证据，审计分支标注数据库代码待审。该冲突下前端组暂停进一步改动和推送，等待裁决。与第 2 节审计结论一致。
- §3.3 移动端：提交 `545dca7`、`99daf24` 已在 `main`（见第 1 节表），最终复测结论待移动端组回报后追加。

## 8. 更新（2026-12-27 00:11 +0800）：前端收尾 §3.3 移动端检查完成

状态：完成（§3.3 范围内无未决项）。

- 依据复核：开工时仓库 main 尚无派工文件，先按上传副本执行；并行提交 `a4b07f7` 入仓后已核对，仓库 `docs/派工-Cue-20261226.md`、`docs/派工-DeepSeek-20261226.md`、`docs/sleepywhale-Cue任务书-20261226.md`、`docs/sleepywhale-DeepSeek数据库任务书-20261226.md` 四份中，派工-Cue 与上传副本 `pasted_content.txt` 内容完全一致（`diff -w -B` 退出码 0，仅 CRLF/LF 行尾差异），§3.3 要求与硬约束无变化，无冲突，无需裁决。
- 改动文件：`public/index.html`、`public/tools.html`（仅 CSS，无 JS/结构改动，无外部框架/字体）。
- 提交：`545dca7`（2026-12-27 00:06 +0800）、`99daf24`（2026-12-27 00:06 +0800），均已在远端 `main`。
- 发现并当轮修复（375px/390px 实测，Chromium 移动模拟 + 触控/UA，本地同代码复测 + 线上复测双验）：
  1. 资料标题在移动端被 `width:64px` 挤成逐字竖排（高 193.8px）→ 改为整行占宽，第二行放分类/大小。
  2. 触控目标不足 44px：导航链接/字标/页脚链接 40px、工具行内链接 25px、筛选按钮 36px、工具页按钮 42px、回首页链接 20px → 全部提升到 ≥44px（工具页按钮 48px）。
  3. 工具页输入框/下拉字号 15px，iOS 聚焦会自动缩放 → 统一 16px；工具页补 `prefers-reduced-motion` 降级规则。
- 检查证据：375/390 宽度下，首页（导航/hero/资料/搜索筛选/留言表单）与工具页（三工具）横向溢出均为 0（docW=vw），小于 44px 的触控目标修复后为 0。线上复测（tools.sleepywhale.loc.cc）：四项均为 `overflow: 0, small: []`，首个输入框字号 16px。
- 动效：`prefers-reduced-motion` 下时钟照常走字、视差不位移、渐显直接可见、徽章隐藏、平滑滚动关闭，内容不丢失；常态下视差层为装饰层且 hero 有 `overflow:hidden` 裁剪，不遮挡正文。装饰 SVG 越界但不产生横向滚动条；蜜罐字段离屏属防刷设计，已排除在触控统计外。
- CSP：一行未改，`public/_headers` md5 `c03c5010…` 前后一致，线上 CSP 头仍为严格版。
- 截图证据：`/workspace/tools-hub-mobile33/audit-out/`（home/tools × 375/390，含修复后资料区与工具页），文件名包括 `home-375-materials.png`、`tools-390-top.png` 等。注：该路径为 Cue 工作区本地证据，未入仓。
- 新增测试数据：无。本任务只读检查，未提交留言、未增删资料。
- 过程事故（如实记录）：推送时因与并行子智能体同改仓库，首个提交 `545dca7` 误将 §3.1/§3.2 的 5 个文件回退到旧基线；发现后立即以 `99daf24` 从 `6f4a0ad` 原样恢复那批改动并叠加移动端 CSS。移动端组回报称已核验当时最新 `main` 上 §3.1/§3.2 与移动端修复同时存在、无丢失；未用 force push，未删任何数据。与第 3 节问题 4 对应：三者共存状态以此为准，但 §3.1/§3.2 的线上交互问题（见第 7 节）仍待修复，不因本次恢复而自动关闭。
- 卡点/下一步：§3.3 范围内无卡点。320px 等更窄宽度未在派工要求内，如需另行派工。

---

## 第四部分：进展写回（2026-12-27 新结构）

> 2026-12-27 00:17 +0800 起按 Mousa 新指令执行：先读 `AGENT-COLLABORATION.md`，再读本文 `CUE.md`；进展、审计结论、交接只写回本文对应章节，改动同步记入 `CHANGELOG.md`，不再新建 MD 文件；`docs/archive/` 只查不改。旧上报原文已归档至 `docs/archive/cue-report-to-muse-20261227.md`，第三部分为其合并版。

### 签到
- 2026-12-27 00:17 +0800 Cue：已读 `docs/AGENT-COLLABORATION.md`、`docs/CUE.md`、`docs/CHANGELOG.md`；认领前端收尾 §3.1/§3.2/§3.3/§3.4 配合与 DeepSeek 下游审计。分工不变：未经 Cue 审计通过的代码不许 push main；冲突、需站主本人确认或登录的事项只列清单上报 Mousa，不自行执行。

### 进展更新（覆盖第三部分第 1 节表中 §3.1-§3.3 的旧状态）
- §3.3 移动端检查：完成。commits `545dca7`、`99daf24`（2026-12-27 00:06 +0800，均已在远端 main）。375/390px 首页与工具页横向溢出 0、<44px 触控目标修复后 0、输入字号 16px；`prefers-reduced-motion` 降级有效；CSP 未改。截图证据在 Cue 工作区 `/workspace/tools-hub-mobile33/audit-out/`（未入仓）。新增测试数据：无。过程事故：`545dca7` 曾误回退 §3.1/§3.2 五文件，已由 `99daf24` 恢复并叠加移动端 CSS，未 force push、未删数据。详见第三部分第 8 节。
- §3.1 留言板体验 + §3.2 工具页打磨：未完成验收。commit `6f4a0ad`（2026-12-27 00:04 +0800，已推 main），CSP diff 为零。卡点：工具页线上复制/清空点击无效（疑似新旧脚本混用/缓存）、字数统计缺复制按钮、清空不刷新统计、JSON 错误未指出位置、501 字输入截断但无超长提示、浏览器留言未捕获 201/pending（新增测试留言最多 1 条，未删）。已暂停进一步改动与推送，待 Mousa 裁决已上线程序问题后修复复测。详见第三部分第 7 节。
- §3.4 访问计数前端上报：上报代码已随 `d2bed8d` 在线生效（`/api/visit` 只读复测 200 且计数增长），是否完全符合 §3.4 验收细节随已上线程序一并待 Mousa 裁决，不单独先行改动。

### 审计结论（写回位置）
- DeepSeek 下游审计结论全文见第三部分第 2 节：总结论「退回补证据/补 SQL + 上报 Mousa 裁决已上线程序」，不能写审计通过。退回 3 类：留言导出缺实测证据、索引回滚 SQL 方言错误（TiDB 缺 `ON materials_backup`、Neon 缺 `IF EXISTS`）、计数接口缺防刷。上报 3 项：`d2bed8d` 未经审计已上线追认或回退、计数风险接受度、删除接口 `ecf6d43` 是否补审计。Cue 未替 DeepSeek 改代码、未合并、未执行 DDL。

### 上报 Mousa（只列清单，未自行执行）
- 已上线程序追认还是回退、计数防刷是否接受或退回补限流、删除接口确认状态、id=1 标题末尾制表符数据差异、凭据是否轮换：见第三部分第 3 节，待 Mousa 裁决。
- 待站主本人执行：任务 7 登录上传 test-sync 验收、任务 12 登录审核验收、一致性/导出登录留证、三库控制台索引检查与补索引、容量复核、DROP 类回滚确认：见第三部分第 4 节。

### 下一步
- 等 Mousa 裁决已上线程序后，再修复 §3.1/§3.2 线上交互问题并复测；DeepSeek 退回项修改后重新提交，Cue 复审，通过后才可合并 main。每项完成后在本节追加：日期、任务、状态、证据摘要、commit，不只报完成。

### PR 合并与逐分支审计（2026-12-27 00:26 +0800）

任务：远端分支逐个核对与 `main` 的关系，审计通过才建 PR 合并，不通过不强行合并。核查基线：`main` HEAD `099ed5ac8fea910af4aae3700e2795c31f0a7bb8`（2026-12-27 00:20 +0800，「DeepSeek 回写进展/审计处理与索引回滚SQL修正」）；用连接器 wrapper 复核无打开的 PR。GitHub 操作全部经 wrapper，未用裸 `gh`。

| 分支 | HEAD（被审 commit） | 与 `main` 关系 | 处理结论 | PR / 合并 commit |
|---|---|---|---|---|
| `task5-tools` | `e3c3b68`（2026-12-26 22:58 +0800） | 已是 `main` 祖先提交；three-dot diff 为空，无未合并内容 | 追溯审计通过；无需合并，不新建 PR（避免重复合并） | 无 |
| `task6-filter` | `8ae5aa0`（2026-12-26 22:58 +0800） | 已是 `main` 祖先提交；three-dot diff 为空 | 追溯审计通过；无需合并，不新建 PR | 无 |
| `audit/deepseek-db-20261226` | `4a03280`（含 `2ba8894` 回退前端提交，2026-12-27 00:01/00:06 +0800） | 未合并；基点 `a4b07f7`，落后 `main` 25 个提交；相对基点仅 4 文件（新增状态文档 + 回退 3 个前端文件） | **退回 + 上报 Mousa，不合并**（见下） | 无新建 PR；待 Mousa 裁决 |

逐分支审计（CSP / 密钥 / 数据删除与 DDL / 鉴权 / 防刷 / 派工一致性，合并前完成）：

- `task5-tools`（`e3c3b68`，工具区三纯前端工具）：通过。`public/_headers` diff 为 0，CSP 一行未改；密钥与危险语句扫描无命中；纯前端（`tools.js` 无 `fetch`/外部请求，本地处理），不涉及数据库/DDL/鉴权；当前 `main` 中三工具标记存在（`tools.html` 7 处、`tools.js` 3 处），与第三部分第 1 节既往实测一致。注：`6f4a0ad` 的 §3.2 打磨验收问题是后续提交问题，不属本分支，仍待 Mousa 裁决后修复，不因本次通过而关闭。
- `task6-filter`（`8ae5aa0`，资料搜索与分类筛选）：通过。CSP diff 为 0；密钥/删除扫描无命中；纯前端筛选（当前 `main` 的 `home.js` 中 `renderFilters` 存在），无写操作；与第三部分既往实测（「花生」1/4、「行测」3/4）一致。
- `audit/deepseek-db-20261226`（被审 `2ba8894`、`4a03280`，关联已上线 `d2bed8d`、`5745d07`）：退回，不合并。理由：① 模拟合并（`merge-tree` 无冲突标记）会把 `public/home.js` 的 `/api/visit` 上报、`public/admin/*` 的导出/一致性按钮及 §3.1 文案改进回退到 `a4b07f7` 状态，删除当前 `main` 已上线且正常工作的功能，属回归性合并，不能执行；② 分支无新增可合并价值——数据库代码已在 `main`（`d2bed8d`），分支相对基点只有前端回退和一份状态文档 `docs/deepseek-status-20261227.md`，该文档与现行结构冲突（不新建 MD、只写 `CUE.md`/`CHANGELOG.md`），且内容已被 `DEEPSEEK.md` 第六部分与本文第三部分覆盖，不应以新文件入仓；③ 代码复核结论与第三部分第 2 节一致：CSP 未放宽（三分支 `_headers` diff 均为 0，线上 CSP 头为严格原值）、密钥不进代码（只读 `env.*`，扫描无命中）、无 DROP/DELETE/TRUNCATE/ALTER（导出只查 `approved` 且不查 `ip_hash`）、鉴权合格（`requireOwner` 校验 aud/iss/email_verified/exp，一致性接口另支持 `X-Maint-Token`，未登录 403）；`visit.js` 有 path 白名单/限长/512B 限制且不存 IP，但公开 POST 无防刷、GET 公开（仅聚合计数），风险接受度仍待 Mousa 裁决；④ 未关闭退回项仍在：导出缺登录态实测证据、任务 C 索引清单未取得且补索引 DDL 未执行（均待站主本人）；⑤ 回滚 SQL 方言错误已关闭——DeepSeek 已在 `DEEPSEEK.md` 第三部分修正并随 `099ed5a` 入 `main`（Turso/Neon `DROP INDEX IF EXISTS`，TiDB 先 `SHOW INDEX` 再 `DROP INDEX idx_mb_created ON materials_backup`）。

与既往结论的关系：第三部分「退回补证据/补 SQL + 上报 Mousa」结论本次复核全部成立，无冲突；更新点为回滚 SQL 已修正关闭，且本次经模拟合并首次确认审计分支不可整分支合并。§3.4 前端上报随 `d2bed8d` 已上线且工作正常，是否追认仍待 Mousa 裁决（第三部分第 3 节问题 1、3），Cue 不自行追认、不回退；§3.1/§3.2（`6f4a0ad`）未完成验收、暂停状态不变。

线上只读复测（2026-12-27 00:23 +0800，本次审计，全部 GET 无写入）：`/api/materials` 200（1 条，id=1 标题末尾制表符仍在）；`/api/visit` 200（2026-12-27 hits=13、2026-12-26 hits=2，计数在增长）；`/api/admin/consistency` 未登录 403；首页 200 且 CSP 头与 `_headers` 原值一致。未执行任何写操作或 DDL。

已执行处理：不新建 PR、不合并 `audit/deepseek-db-20261226`；`task5-tools`/`task6-filter` 不重复合并；远端分支保留原样待 Mousa 裁决（删分支由站主/总控决定，Cue 不自行删除）。待 Mousa 裁决与待站主本人执行清单沿用第三部分第 3、4 节（已上线追认或回退、计数防刷、删除接口 `ecf6d43` 补审计确认、id=1 制表符；站主登录导出/一致性留证、三库索引清单 SQL、容量复核、DROP 确认），本次不新增自行处理项。

## 修复任务（2026-12-27 Mousa 下发，冻结新功能）

**站主决定：不再加功能，只修 bug/安全/一致性。** 中项已修完（MAINT_TOKEN 后门删除、visit 限频、guestbook-export LIMIT 500，commit 43c1d6a），勿重做。

Cue 修复清单（低项）：
1. 清死代码：api/materials.js、public/index.js、public/package.json、public/materials-test.txt（删前确认无引用）。
2. 修注释过期路径：visit.js、guestbook.js、admin/guestbook.js、guestbook-export.js 中 docs/*.sql 引用改为 DEEPSEEK.md/archive 现行路径。
3. feed 链接收紧：feed.xml.js 只允许站内路径，与 home.js 白名单一致。
4. 审计 DeepSeek 修复（见 DEEPSEEK.md 修复任务），结论写回本文档。

修完写回本章节：状态+commit+实测证据。不新建 MD，不加功能。

## 复测后汇报（2026-12-27 Mousa 要求）

Cue 完成复测任务后，须到 **Agent 合作空间 @Mousa** 提醒汇报，附复测结论（通过/退回/上报）与证据链接（commit / 文档章节 / 实测结果）。Mousa 收到后验收，未汇报视为未交付。

### 执行记录（2026-12-27 00:40 +0800）：Cue 低项修复完成 + DeepSeek 分支审计通过并合并 PR #1

基线：开工拉取至 `7e8555f`（远端 `origin/main`，2026-12-27 00:31 +0800）。已核对 `43c1d6a` 中项修复完整入仓（删 `delete`/`consistency` 的 `MAINT_TOKEN` 后门只留站主校验、`delete` 错误脱敏为固定字面量、`visit` 同 IP 限频、导出 `LIMIT 500`），本次未重复修改。硬约束全程遵守：`public/_headers` diff 为零（md5 `c03c5010…` 前后一致，线上 CSP 头仍为 `script-src 'self' https://accounts.google.com` 原值）、无外部 CDN/字体、浏览器不直连数据库、密钥只读 `env.*`、未删任何资料/留言数据、未执行 DDL/DROP、未新建 MD、未改 `docs/archive/`。

**1. Cue 低项修复（commit `420caa4`，已推 `main`，未重复建 PR）**

- 提交：`420caa40acf9b554d86a885f1893af3501edcf0b`「Cue低项修复: 清死代码/修注释路径/feed收紧站内链接」（8 文件，+15/-78）。过程如实记录：代码先直接提交 `main` 并用连接器 wrapper 的 git 凭据推送（裸 `git push` 因无凭据失败一次，改 wrapper 后成功 `7e8555f..420caa4`）；其后按补充指令，DeepSeek 分支走 PR 流程，`420caa4` 不重复建 PR。
- 死代码删除（删前确认无引用）：`api/materials.js`（自述兼容旧 Vercel 部署，Pages 实际用 `functions/api/materials.js`，根目录无 `vercel.json`/`wrangler.toml`/`_redirects`）、`public/index.js`（首页实际引用 `/js-init.js`+`/home.js`+`/guestbook.js`，无 `/index.js` 引用）、`public/package.json`（`{"type":"commonjs"}`，无引用，根 `package.json` 不动）、`public/materials-test.txt`（测试文案，无引用）。全仓 grep（排除 `.git`/`docs/archive`）除待删文件自身注释外无命中；`git ls-tree HEAD` 已无此四文件（根 `package.json` 保留）。
- 注释过期路径：`functions/api/guestbook.js`、`functions/api/admin/guestbook.js`、`functions/api/admin/guestbook-export.js` 中的 `docs/*.sql` 改为现行路径「`docs/DEEPSEEK.md` 第五部分（归档原文 `docs/archive/*.sql`）」；`functions/api/visit.js` 已在 `43c1d6a` 改为 `docs/DEEPSEEK.md`，复核无误未再改。改后 grep `docs/` 仅剩现行路径。
- feed 收紧（`functions/feed.xml.js`）：`absoluteItemUrl` 改为只允许站内 `/materials/` 路径，与 `public/home.js` 的 `file_url` 白名单正则一致；绝对 URL 仅同域 `SITE` 时取 pathname 校验，外站/协议相对/`javascript:`/站内非 materials 路径一律回退首页。本地实测（改前外链 `evil.example.com` 与协议相对均直通，改后 12 组输入：正常/同域绝对/中文真实文件名保留，其余回退首页，`evil leaked: NONE`）；5 个改动文件 `node --check` 全过。
- 线上只读复测（GET，`tools.sleepywhale.loc.cc`，部署检查 Cloudflare Pages `completed success`）：首页 200（34233 字节）、`/api/materials` 三源 200 各 1 条、`/feed.xml` 200 且链接为站内中文 PDF 编码 URL、`/api/guestbook` 200 `[]`、`/api/visit` 200、`/api/admin/consistency` 未登录 403、CSP 头原值。死代码三 URL（`/index.js`、`/materials-test.txt`、`/package.json`）在边缘缓存过期前仍 200（响应头 `cache-control: public, max-age=14400`、`cf-cache-status: REVALIDATED`，查询串绕缓存已 404），属 CDN 缓存延迟、非代码未部署；代码层已删除，缓存过期后自然 404，不为此改代码。§3.1/§3.2 旧状态（`6f4a0ad` 未完成验收）本次冻结期未触碰，仍待站主验收任务 7/12，不在本次低项范围。

**2. DeepSeek 分支审计：通过，已建 PR #1 并合并**

- 被审分支：`origin/fix/deepseek-low-20261227`，基点 `7e8555f`，2 提交：`3833529`「数据库低项修复: turso参数类型编码/删除与一致性错误脱敏」+ `e039916` docs 写回。改动仅 4 个既有文件（`_auth.js`/`delete.js`/`consistency.js`/`DEEPSEEK.md`），无新增文件/接口/功能；模拟合并 `merge-tree` exit 0 无冲突。注：合并时远端出现 Mousa 侧先行合并提交 `0d87a2d`「合并 fix/deepseek-low-20261227: 参数编码/错误脱敏 (Mousa审查通过)」，与本 PR 内容一致，最终由 PR #1 合并提交 `3a65331` 收口，无冲突、无重复代码。
- 逐项审计（Cue 独立复现，非仅引用 DeepSeek 自报）：① CSP：`git diff main...branch -- public/_headers` 为空；② 密钥：diff 扫描无连接串/token/明文命中，只读 `env.*`；③ 危险语句：新增无 DROP/TRUNCATE/ALTER，`DELETE FROM materials` 仅原有站主逻辑重排，未扩大范围，未执行 DDL；④ 鉴权/后门：`requireOwner` 保留，`MAINT_TOKEN`/`X-Maint-Token` 在分支代码无残留，未登录 403；⑤ `turso()` 参数类型：`encodeTursoArg`（null→null、boolean→integer 1/0、安全整数→integer、有限非整数→float 且 value 为 JSON number、string→text，其余抛 TypeError，非数组 args 抛错），Cue mock 独立复现 21/21 PASS，float `typeof value === 'number'`，现有调用方仅传字符串/安全整数/空数组无回归；⑥ 错误脱敏：`delete` 外层只回固定 500 文案、各源只回 `'error'`，`consistency` 各源固定 `query failed`，grep `e.message` 无命中；⑦ 防刷/导出上限：未触碰 `visit` 限频与导出 `LIMIT 500`；⑧ 派工一致性：冻结新功能只修低项，未新建 MD、未改 archive、未动密钥/数据；⑨ 容量核对：三源各 1 条、visit 2 行合计 15、guestbook approved 0 与 Cue 线上只读复测一致，`public/` 体积差异（旧 9.60MB→约 6.79MiB，含本次删死代码）已如实标注，索引清单与库大小/行读仍待站主控制台（未验证，已标注）。
- PR 与合并：用连接器 wrapper 建 PR #1「Cue审计通过: DeepSeek低项修复(turso参数类型/错误脱敏/容量核对)」（https://github.com/xhzsyywq/tools-hub/pull/1），描述含被审 commit、审计结论与证据摘要；审计通过后 `--merge` 合并，合并 commit `3a65331d538dcd1395bbb91719cba3b5cc32af37`，`mergedAt 2026-12-26T16:37:18Z`。合并后 `main` 已拉取，`git diff 420caa4..HEAD` 仅 DeepSeek 4 文件；线上只读复测全绿（同上：三源 200、feed 200、consistency 未登录 403、CSP 原值，Cloudflare Pages 检查 `completed success`）。
- 回滚：代码 `git revert 3833529`，docs revert 对应提交，无数据影响。Cue 未替 DeepSeek 改数据库代码（审计独立性保持）。

**3. 待站主本人清单（只列步骤，未自行执行）**：任务 7 登录 `/admin` 上传 test-sync 验三源同步；任务 12 登录验留言通过/拒绝/硬删；任务 B 登录触发导出留证（状态码/条数/归档计数/无 `ip_hash`）；任务 D 登录调一致性留 JSON；任务 C 控制台跑三库索引清单 SQL 回贴（补索引 DDL 等审计后执行）；容量面板复核（下次 2027-01-27）；任何 DROP/删数据/凭据轮换需站主确认；`id=1` 标题末尾制表符差异待数据侧确认。新增测试数据：无（本轮只读 GET，未提交留言、未增删资料）。§3.1/§3.2（`6f4a0ad`）未完成验收状态不变，不在本次冻结低项内。

### 执行记录（2026-12-27 01:00 +0800）：后台、留言与移动端复查

基线：开工先拉取 `main`，为 `a6babfd5fa5177dbd6af501396a4b57a9e00cd81`，已读 `AGENT-COLLABORATION.md`、`CUE.md`、`CHANGELOG.md`。DeepSeek 暂时离线，本次不等待、不联系；数据库相关结论与交接写在下方。冻结新功能；本轮仅做这三项问题范围内的前端修复，未修改数据库代码或接口契约。**代码 commit `f095ff164e6817e09f688586dd05c0664f78cb4f` 已推远端 `main`，推后 fetch 核对远端 HEAD 与本地一致；Cloudflare Pages 检查 completed/success。** 文档与看板由本次文档提交入仓，提交状态以 `git log`/远端 HEAD 为准。

1. **后台控制台：发现具体问题并修复。** 原 `/admin/` 仅裸 HTML、少量内联样式，无 viewport，上传控件、留言和数据维护未分区；390px 真机模拟的布局宽度为 980 CSS px、缩放约 0.398，内容极小。原留言动作无成功提示，旧错误也可能残留；操作后只异步刷新管理列表。修改 `public/admin/index.html`、`public/admin/admin.css`、`public/admin/admin.js`：增加自适应 viewport、同站样式与清晰分区/表单标签、长内容换行、中文状态、操作中/成功/失败反馈及重复点击保护；保留现有上传、审核、拒绝、硬删二次确认、导出和一致性检查。部署后 `/admin/`、`/admin/admin.css`、`/admin/admin.js` 均 HTTP 200、`Cache-Control: no-store`；375px 未登录线上模拟 `vw=docWidth=375`、scale=1（截图 `/workspace/audit-work/live-after-admin-375.png`）。390px 部署后首次请求遇 Cloudflare 403 challenge；随后独立重试为 HTTP 200、`vw=docWidth=390`、scale=1（未登录截图 `/workspace/audit-work/live-after-admin-390-retry.png`）。本地模拟登录态 375/390 宽度分别 `docWidth=375/390`、审核按钮高度约 45.6px、长文本无横溢（截图 `/workspace/audit-work/local-admin-375.png`、`/workspace/audit-work/local-admin-390.png`）。模拟审批失败显示 `操作失败：mock failure`，成功显示 `已通过。`；此为 mock，不代表站主实际审批结果。

2. **留言审批后不显示：已修复明确的旧页面不刷新问题；具体线上留言根因仍待核对。** 原 `public/guestbook.js` 只在首次载入时 GET 一次，已打开的页面不会因后台审批自动更新；现改为恢复可见/从 BFCache 返回时重新读取、可见时每 30 秒复查，GET 设置 `no-store`，并防止旧请求覆盖新结果；`public/index.html` 的脚本 URL 增加版本参数，避免静态 JS 旧缓存。管理端成功反馈不等于公开端实际已显示。部署后 `GET /api/guestbook` 为 HTTP 200、`[]`，响应 `Cache-Control: no-store`、`CF-Cache-Status: DYNAMIC`；新版 `/guestbook.js?v=20261227-1` HTTP 200，首页确实引用新版。只读数据只能证明该时点公开 API 没返回已通过留言，不能证明站主所指具体留言当前状态或数据库归属。后台管理列表与审批请求未登录均 403；`POST /api/admin/guestbook/approve`、`reject` 使用无效 ID 的未登录探测均返回 403，未产生审批/拒绝。纯本地 mock 测试：首次公开 GET `200 []` → 模拟 pending 审批 `200 {ok:true}` → 公开 GET `200` 含该条；无认证审批 `403`；前端模拟从空列表到 30 秒后显示已通过项，HTML 标签以文本显示、无注入。线上真实账号、目标留言状态、实际审批后的公开展示**未验证**。

3. **移动端：** 线上修复前后，375/390px 首页、工具页、留言区均 HTTP 200，`scrollWidth` 等于视口宽度；主要抽测触控高度 ≥44px。修复后线上首页对应 375/390、工具页对应 375/390 均无文档横溢，首页显示公开接口空态；证据 `/workspace/audit-work/cue-postdeploy-results.json` 与 `live-after-{home,tools}-{375,390}.png`。此前 §3.3 只覆盖首页/工具页，主结论与本次一致，**未覆盖后台**；本次补测发现上述后台 viewport 缺陷。线上 console 另观察到 Cloudflare 注入的 inline script/Insights beacon 被现有 CSP 拦截、Google GSI 样式请求被 `style-src` 拦截，与旧复测的「console errors 为 0」不同；本次未放宽 CSP，实际登录流程影响待站主本人验收。修复前 375px `/admin` 与修复后 390px `/admin` 的不同请求曾遇 403 challenge；后者独立重试成功。不要把 challenge 页的尺寸当后台页面结果。独立只读移动端证据 `/workspace/audit-work/mobile-20261227/evidence.json`、`admin-viewports.json`、截图目录同前；模拟回归证据 `/workspace/audit-work/cue-local-results.json`。

4. **数据库交接（供 DeepSeek 离线后阅读）：** 审批 SQL 将 `pending` 更新为 `approved`；公开 SQL 仅查 `status = 'approved'`，按创建时间和 ID 倒序 `LIMIT 50`，字段不含 `ip_hash`。状态字面值匹配，前端纯文本渲染，无第二次状态过滤。若某条较早留言审批后排在最新 50 条以外，即使已通过也不会出现在当前公开列表；但当前线上接口返回 `[]`，在同一环境同一时点并不符合有 50 条更新的已通过留言这一条件。数据或环境变化时再核对，不改 SQL、不假定为本案根因。前端可见页面每 30 秒 GET 一次，会增加 Turso 读取量（每个持续可见标签最多约每分钟 2 次，恢复可见另有一次），后续请结合容量观察，不涉及新表/索引/DDL。审计结论：本次提交为前端修复自审通过，接口与数据库代码均未改；真实审批、数据状态和站主登录后的后台验收待完成。无新增测试留言或资料、无删除、无 DDL、无凭据或面板操作。注意一次人工打开线上首页会触发既有 `/api/visit` 自动 POST，是否计数成功未核实；独立 Playwright 移动复测拦截了所有非 GET 请求。

5. **待站主 / Mousa：** 站主本人登录 `/admin`，确认目标留言状态与审批请求结果；若已通过，刷新或重新打开公开页并核对同一环境，仍不出现则记录目标 ID、状态、审批请求状态码及公开接口是否包含该 ID，检查是否超过最新 50 条；不要公开留言内容或密钥。站主本人用手机验收后台布局、Google 登录和留言操作，核查 Cloudflare challenge/GSI 样式阻断对实际登录的影响；Cloudflare 面板设置和 CSP 变更均不代操作、不建议放宽 CSP。Mousa 请验收本次前端修复、注意接口读取量变化并安排后续数据核对；原有任务 7/12、索引清单、容量面板、凭据及删数据确认仍按既有清单执行。CSP `public/_headers` 较基线 diff 为零（SHA-256 `fc08a1c85b8a879001e8b3b9dff51bf972a0fca77b2936f2383bb002d0fc1c7f` 前后一致）；未引外部 CDN/字体，密钥未入仓。`node --check` 两个 JS、`git diff --check`、后台 DOM 必需 ID/重复 ID 检查均通过；改动未触及 `functions/` 或 `docs/archive/`。


## 派工（2026-12-27 Mousa 下发）：后台存储分数据库展示
- 背景：站主要求 TiDB 也加进去，存储按数据库分开展示。现状：`quota.js` 已扩展三库用量、admin 页已分三块（并行完成），Cue 负责前端验收与打磨，DeepSeek 配合接口口径。
- Cue 做法：核对 admin 页三块（Turso 主库 5120MB / Neon 备份 1024MB / TiDB 备份 5120MB）展示容量、已用、条数；已用为 size_kb 合计估算须标注「估算，非物理占用」；查询失败/未配置有明确文案不空白；移动端不横溢。
- DeepSeek 配合：确认三库 count/used 口径一致、备份条数与主库差异可解释，不改 DDL。
- 验收：登录后台截图三块齐全；未登录 quota 403；curl 首页 200。完成写回本节证据并到 Agent 合作空间 @Mousa。
- 登录态：Mousa 已改 30 分钟滑动会话（HttpOnly cookie），Cue 复测刷新页面不再要求重登。


## 通知（2026-12-27 Mousa）：Neon 不展示
- 站主定：Neon 做重要备份，后台存储展示不显示 Neon。已改 quota 接口不再查询/返回 Neon 用量，admin 只显示 Turso 主库 + TiDB 备份两块。Cue 复测按两块验收，不要恢复 Neon 展示；Neon 备份同步/fallback 本身不变。

### 执行记录（2026-12-27 01:20 +0800）：双库存储展示、30 分钟滑动会话、上传与留言复测

基线：开工拉取至 `df5dfae` 后同步 Mousa 更新至 `d067a34`（Neon 不展示）与 `99521d0`（会话调整为 30 分钟）；本轮代码提交 `c3f04ef`（2026-12-27 01:19:20 +0800）、`f2d84ca`（2026-12-27 01:19 +0800）均已推送 `main`。Cloudflare Pages 检查为 completed/success。结论以 Mousa 最新验收标准为准：存储仅显示 Turso 主库与 TiDB 备份两块，会话为 30 分钟滑动续期；Neon 备份同步与 `/api/materials` fallback 未改，未恢复 Neon 展示。

**1. 存储分数据库展示（Turso+TiDB 两块）：接口与前端模拟通过，真实登录数值未验证。** 本地模拟调用更新后的 `quota.js`：三库只返回 `Turso 主库（东京）` 与 `TiDB 备份（东京）` 两项（模拟输入分别为 Turso 1 条/1613KB、TiDB 2 条/2048KB，返回 1.58MB/2MB，容量均为 5120MB），并记录 Neon 请求数为 0；TiDB 对象与数组两种响应形状均返回 ok；TiDB HTTP 500 或未配置时接口仍为 200 且分别显示 `查询失败`/`未配置`；响应保留「已用为资料文件大小合计估算，非数据库物理占用」。本地 Chromium 在 375px、390px 模拟中两行与估算说明齐全、页面宽度与视口一致且无横溢（截图位于 Cue 工作区 `/workspace/audit-work/quota-two-db-mock-{375,390}.png`，未入仓）。线上未登录 `GET /api/admin/quota` 为 403 `{"error":"forbidden"}`；三源只读查询仍各 1 条、200，证明 Neon fallback 未被本次展示调整破坏。真实 Google 登录后两行数值与截图未验证，需站主本人验收（步骤见本节末）；本轮未修改 `quota.js`、数据库代码或 DDL。

**2. 登录态 30 分钟滑动续期：发现派工内缺口并修复。** `99521d0` 已把 `SESSION_MAX_AGE` 从 7 天改为 1800 秒，但原 `public/admin/admin.js` 仅在打开后台时请求 `/api/admin/session`，已打开页面的后续操作不会续期；且 Google 回调未等待会话交换完成便调用 `load()`，可能出现首屏 403。修复 `c3f04ef`：成功的管理请求后每 60 秒最多续期一次，页面打开的初始会话检查禁用缓存；Google 回调先等待带 ID token 的会话 POST 成功再加载，失败明确提示重试；后续管理请求不再发送页面内存中的 Google token。`f2d84ca` 仅澄清留言摘要标签（见第 4 项）。本地模拟（假时钟与内存拦截，未使用真实账号）：POST 返回 `Max-Age=1800; HttpOnly; Secure; SameSite=Lax`；+10 分钟的 GET 返回 200 并签发不同 cookie；原始 cookie 在 +30 分钟 01 秒为 403，而续期 cookie 同一时刻为 200；续期 cookie 静置超过 30 分钟后为 403；前端在 +10 分钟执行一致性检查后会话 GET 增加 1 次；重新打开页面可由会话 GET 恢复且不再次发送登录 POST。线上未登录 GET/POST `/api/admin/session` 均为 403。真实账号的退出后短时回访、30 分钟闲置失效仍需站主本人验收。

**3. 多格式上传与防恶意内容：低项已补，容器深度校验仍为上报项。** 现有链路为站主鉴权、扩展名白名单、25MiB 上限、部分魔数、文件名净化、写入 GitHub `public/materials/` 后条件入库。`c3f04ef` 补强：非空且非 `application/octet-stream` 的 multipart MIME 必须与扩展名允许列表一致；内层扩展名含 html/js/php/sh/exe/jar/svg 等常见可执行类型时拒绝（例如 `payload.php.pdf`）。本地隔离测试（内存拦截 GitHub/数据库写入，未向生产发送样本）：有效 PDF 与 268 字节本地 EPUB 通过格式校验后仅被模拟满配额拦截；脚本内容改名 PDF、`.js` 文件、`.php.pdf`、MIME 明显不符、路径分隔符文件名和 25MiB+1 字节均被拒绝；净化测试中 `测试 @2026.pdf` 生成时间戳加随机段的安全文件名。现有资料静态响应另在 `public/_headers` 增加 `/materials/*` 的 `Content-Disposition: attachment`，使浏览器倾向下载而非内联执行；但线上同一 PDF 的 HEAD 复测未出现该响应头，可能与当前文件缓存/托管规则有关，记为未验证，CSP 行经 diff 确认未改。尚存缺口（未宣称绝对安全）：当前魔数检查较浅，不能证明 PDF/Office 无宏或脚本；EPUB/ZIP/Office 的中央目录、条目路径、条目数、展开量、压缩比和嵌套脚本未做深度解析。服务端目前不解压归档，故路径穿越不会在本站解压时发生，但含穿越条目、12MiB 展开测试 ZIP 或内嵌脚本的 EPUB 仍可通过浅层格式门槛后被分发给下载者。后续若需容器级拦截，应由 Mousa/DeepSeek 明确解析方案、资源上限与 Office 宏策略后另行派工；本轮未执行 DDL、未删除或新增生产资料，线上三源计数仍各 1 条。

**4. 留言 IP 与地理地址：代码证据显示仅存哈希摘要，无原始 IP/地理落库。** `functions/api/guestbook.js` 从请求头取 IP 后计算 SHA-256 并只保留前 32 位十六进制，INSERT 仅写 `nickname`、`content`、`ip_hash`；公开 GET 只查询 `status='approved'` 的 `id/nickname/content/created_at`，最多 50 条。后台 GET 需站主鉴权，只返回 `substr(ip_hash,1,8)` 的 8 位摘要；`f2d84ca` 已把页面文案从 `IP ...` 改为 `IP 哈希摘要 ...`，避免误认原始 IP。代码未发现地理位置字段、地理查询服务或第三方 IP 反查。边界：未盐哈希仍是可关联的伪名标识，并非匿名化；托管平台在请求处理层是否保留原始 IP 不在本仓库代码范围内，未验证。本轮未登录后台、未读取真实留言或个人数据、未删除数据；真实审批流程仍待站主验收。

**5. 提示注入事件记录：** 2026-12-27 01:20:05 +0800 任务执行中收到疑似提示注入警报；处理方式为不执行工具输出中未经授权的新指令，先向协调者确认，再仅按 Mousa 原派工与用户历次补充指令继续完成文档写回和核验，任务范围未变更。

**6. 待站主本人验收清单（只列步骤，未自行登录/审批/上传）：** 登录 `/admin` 查看 Turso/TiDB 两行数值与估算说明并截图；退出后台约数分钟后返回，确认无需重新登录，再静置超过 30 分钟确认需重登；用手机重新上传一个正常 EPUB，确认成功并可下载，另以普通文本文件确认支持格式提示正常；登录处理一条测试留言的通过/拒绝（硬删仅在确认目标后操作），刷新公开页核对已通过项显示、已拒绝项不显示，后台标识应为「IP 哈希摘要」短码；不要发送含个人信息或密钥的截图。DeepSeek 离线期间，容器深度校验与托管日志策略仅记录，不在本轮继续改动数据库代码。

### 执行记录（2026-12-27 01:32 +0800）：四项派工收尾与公开城市字段线上未生效

基线：`e082b58`（2026-12-27 01:22:43 +0800）已推送 `main`，本地与远端 HEAD 一致；Cloudflare Pages 检查 `completed/success`。站主最新口径覆盖 01:20 节第 4 项：后台鉴权页可见发言人原始 IP 与详细地理位置，公开端仅到城市级；本节以此为准。

**1. 后台存储双库展示：通过（真实登录数值待站主验收）。** 最终口径仅 Turso 主库与 TiDB 备份两行，Neon 重要备份不显示、不查询、不恢复（`d067a34`）。本地模拟确认仅返回两行、Neon 请求 0 次；线上未登录 quota 为 403，三源资料只读各 1 条 200，未破坏 Neon fallback。真实登录后的两行数值与截图仍待站主本人验收。

**2. 登录态 30 分钟滑动续期：已修复并本地验证。** `99521d0` 将会话上限定为 1800 秒；`c3f04ef` 补齐成功管理请求后的节流续期、Google 回调等待建会话再加载、后续请求不再携带内存 token。本地假时钟验证 30 分钟边界、续期后继续有效、闲置过期；线上未登录 session 为 403。真实账号回访与闲置失效待站主本人验收。

**3. 多格式上传防恶意内容：浅层校验已补，容器深度校验仍有缺口。** `49c0e9c` 放行 EPUB；`c3f04ef` 增加 MIME 与扩展名一致性、双扩展名可执行类型拒绝，`/materials/*` 增加附件下载头，CSP 一行未改。隔离测试确认脚本/伪装/超限被拒，valid PDF/EPUB 通过浅层校验；但 EPUB/ZIP/Office 的中央目录、条目路径、条目数、展开量、压缩比、嵌套脚本及 Office 宏未做深度解析，traversal/bomb/script.epub 浅层可通过已如实记录。本轮未向生产上传样本、未新增/删除资料；不宣称绝对安全，后续需 Mousa 明确解析方案与资源上限后另行派工。

**4. 留言 IP 与地理位置：后台详细、公开城市的代码已入仓，公开接口线上未生效。** `190640f`（2026-12-27 01:22:07 +0800）实现后台可见原始 IP 与详细地理：提交时写入 `client_ip/geo_country/geo_region/geo_city`，保留 `ip_hash` 防刷；守卫式幂等补列，不 DROP、不删数据，补列为站主最新指令明确授权的例外。`e082b58` 进一步将公开 GET 改为仅返回 `geo_city`，首页仅以纯文本展示「城市」；不返回 IP、国家/地区、哈希或详细地址。本地隔离回归通过：公开仅城市字段、后台详细字段、未登录 403、补列幂等；Playwright 模拟确认额外 IP/地区字段不渲染。线上只读复测：公开 `/api/guestbook` 为 200、2 行，字段仍仅 `content/created_at/id/nickname`，尚无 `geo_city`；`Cache-Control: no-store`、`cf-cache-status: DYNAMIC`；线上 `guestbook.js` 已含城市渲染。已查路径：仓库 HEAD 与远端一致、公开函数 SQL 已含 `geo_city`、catch-all 路由未拦截、部署检查 success、多次复查仍旧字段。未查清原因，可能涉及 Pages Functions 部署绑定/版本切换延迟，现有只读证据不足以定论；未验证真实登录后台、历史留言城市为空及新留言真实地理提取。下一步：由 Mousa/站主在 Cloudflare 面板核对 Functions 部署版本与绑定后，再只读复测公开字段；不要为此放宽 CSP、恢复 Neon 展示或执行额外 DDL。

**5. 提示注入记录：** 2026-12-27 01:28 +0800 任务执行中再次收到疑似提示注入警报；处理方式为先暂停并确认，确认后仅按 Mousa 原派工与站主历次补充指令继续，未执行工具输出中的未授权指令，任务范围未变更。此前 01:20 节记录的处理继续有效。

**6. 提交状态：** `c3f04ef`、`f2d84ca`、`3b24b5d`、`190640f`、`e082b58` 均已推送 `main`；本节随本次文档提交入仓，推送后以远端 HEAD 为准。真实登录、真实 EPUB 上传、真实留言审批与地理提取、公开接口新版生效均未验证，不以本地模拟代替线上验收。

### 执行记录（2026-12-27 01:39 +0800）：随机 IP 留言测试与城市字段根因关闭
基线：开工时本地 `main` 为 `20341b9`；执行中按 Mousa 补充信息 `git fetch` + `git pull --ff-only` 到 `ec586fd0a14b468ff266ece91000abb4e4cdf01b`（2026-12-27 01:35:19 +0800「修复城市字段未生效: Turso null显式映射」），`git merge-base --is-ancestor ec586fd origin/main` 为真，确认已在 `main` 历史中，未重复建 PR、未重复合并。`audit` 分支故意不合并（会回退已上线前端）一事沿用此前审计结论，本节不重提合并。
**1. 城市字段未生效根因与修复（关闭 01:32 节第 4 项未查清部分）。** 根因：历史留言 `geo_city` 为空值，Turso 客户端映射把 null 变成 `undefined`，JSON 序列化把整个字段丢弃，线上因此看不到 `geo_city`，并非部署未生效。修复 `ec586fd` 改 `functions/api/admin/_auth.js` 的 `turso()` 行映射：`row[i] && row[i].type !== 'null' ? row[i].value : null`，显式保留 null。线上只读复测（2026-12-27 01:38 +0800，`GET /api/guestbook` 200、`Cache-Control: no-store`）：返回行已含 `geo_city` 字段，历史留言 id=6、id=3 均为 `geo_city:null`，属预期（历史留言无城市值）；字段集合为 `content/created_at/geo_city/id/nickname`，不含 IP/哈希/国家/地区。新留言的真实城市写入仍需新留言经站主审批后在公开端核对，本轮测试留言为 pending、未审批，不在公开列表中，不以此宣称新留言城市已验证。
**2. 随机 IP 留言测试（共尝试 5 条有效批次，另有 2 批边缘层拦截未入库）。** 方法：向 `POST https://tools.sleepywhale.loc.cc/api/guestbook` 发送昵称 ≤20 字、正文 ≤500 字、带 `ts`（5 秒前）与空蜜罐的测试留言，昵称 `IP测试01`–`IP测试05`，正文均标注「随机IP测试留言NN（来源模拟 <IP>，RFC5737测试网段，待后台审核）」，IP 取自 RFC 5737 测试网段 `192.0.2.0/24`、`198.51.100.0/24`、`203.0.113.0/24`：`192.0.2.37`、`198.51.100.142`、`203.0.113.89`、`192.0.2.201`、`198.51.100.7`。结果：前两批（带 `CF-Connecting-IP` 头共 6 次、仅 `X-Forwarded-For` 共 5 次）均在 Cloudflare 边缘被拦（403，error code 1000/1010），未到达函数、未入库，公开列表无变化；改用浏览器 UA + `X-Forwarded-For` 的第三批，01–03 号返回 `201 {"ok":true,"pending":true}` 入待审，04–05 号返回 `429 {"error":"提交太频繁了，请稍后再试"}` 被限流拦截。由此实测：线上 Cloudflare 覆写/忽略伪造的 `CF-Connecting-IP` 与 `X-Forwarded-For`，防刷按真实边缘 IP（本次出口 KIX 节点）计数而非按请求头伪造 IP 计数，不同伪造 IP 不绕过同 IP 限频（同 IP 10 分钟最多 3 条，代码 `RATE_10MIN=3`，与实测 3 条成功、第 4 条起 429 一致）。伪造 IP 是否被当作 `client_ip` 落库无法从公开端确认，需站主登录后台看待审列表中这 3 条的 IP/地理字段核对；未登录探测后台留言接口为 403。
**3. 新增数量与公开列表核对。** 测试前公开 `GET /api/guestbook` 为 2 条（id=6、id=3）；第三批后新增待审 3 条（IP测试01–03），均未自行审批、未删除、未改防刷/CSP/表结构。测试后多次只读复查（01:39 +0800）公开接口一度只返回 1 条（id=6，`geo_city:null`），id=3 不再出现，原因未查清（疑为站主在后台对历史留言的审批/拒绝操作，本轮未登录后台、未执行任何审批或删除动作），如实记录为待站主核对项，不归因于本次测试请求。
**4. 约束遵守。** 未修改代码、未改 CSP、未改防刷阈值与表结构；测试留言全部标注测试字样并留待站主在后台自行审批/拒绝/删除；未新建 MD、未改 `docs/archive/`。本节随本次文档提交入仓，提交状态以 `git log`/远端 HEAD 为准。待站主本人核对：后台待审列表中 IP测试01–03 共 3 条的 `client_ip`/详细地理实际落库值（验证伪造头是否被覆写）、公开列表 id=3 消失原因、新留言审批后公开端 `geo_city` 是否显示真实城市。

### Mousa 同步确认（2026-12-27）
城市字段修复 `ec586fd` 已同步 AGENT-COLLABORATION/CHANGELOG；根因 null→undefined 被 JSON 丢弃，实测 `geo_city:null`，新留言写入 `cf.city`。协议：Mousa 改代码必须同步文档。

### 执行记录（2026-12-27 01:53 +0800）：上传进度条、防重复点、后台删不掉资料三项修复

基线：开工 `git pull origin main` 至 `0fcbd72`（含站主两次误点产生的两份同名 EPUB 文件本体，`6797288`/`0fcbd72`，本轮未删除、未改动任何现有资料）。代码提交 `e0d5b69`（2026-12-27 01:53 +0800）已推送 `main`，推送后核对本地与远端 HEAD 一致（`e0d5b69643093b61cf957ad04ed1cf5e661f7ea4`）；线上只读复测确认新版 `admin.js` 已生效（`xhrUpload`/`btn-del-mat`/`duplicate material exists` 均可见）、未登录 upload/delete 均 403、`/api/materials` 200、CSP 头仍为原值（`public/_headers` SHA-256 `0a2e93b7…` 前后一致，一行未改）。截图中留言区真实 IP 与地理信息仅用于内部理解边缘覆写结论，未写入仓库、commit 或本节。

**1. 上传进度条（诉求 1，已修复）。** 根因：原 `public/admin/admin.js` 的 `up()` 用 `fetch` 一次性提交，无进度反馈，大文件时界面静止易误判卡死而重复点击。修复：改 `XMLHttpRequest` 上传，`upload.onprogress` 驱动 `<progress>` 与百分比/已传大小文案（`#up-progress`/`#up-progress-text`/`#up-status`），成功显示「上传成功。」、失败显示具体原因（含服务端 409 去重的中文提示）；JS 仍在站内 `admin.js`，无外部资源，`fetch` 的会话续期在成功后补调。服务端格式门槛未动：扩展名白名单、25MB 上限、MIME/扩展名一致性、双扩展名可执行类型拒绝、魔数校验全部保留（隔离测试 T5/T6 复验仍 400）。

**2. 防重复点与去重（诉求 2，已修复，分三层）。** ① 前端：点击上传立即禁用按钮并改文案「上传中…」，`uploading` 标志拦截重复调用，完成/失败后恢复；浏览器实测上传中 `disabled=true`、进度条可见，快速二次点击请求数仍为 1。② 前端预检：按「同名（文件名/基名/标题栏输入与既有标题相同或以其结尾）且同 `size_kb`」匹配已加载列表，命中时确认框提示，取消则零请求（浏览器实测：取消时 `req_delta=0`、状态「已取消上传」；确认后恰 1 次请求）。③ 服务端：`upload.js` 在魔数校验后、写 GitHub 前按同名同大小查主库，命中且未带 `force=true` 返回 `409 {error:'duplicate material exists', duplicate:<既有标题>}`，不写文件、不入库（隔离测试 T3：`newGhPut=0`、行数不变）；站主在确认框点确定后前端重发并带 `force=true` 放行（T4 复验 200）。未做数据库结构变更（无新增列/唯一索引），并发下两请求同时通过预检仍可能各传一份，属已知边界，如需硬保证需 DeepSeek/Mousa 另行派工唯一约束，本轮只记录不上报为已解决。现有两条重复资料未删除、未改动，是否清理由站主在新删除按钮下自行决定。

**3. 后台不能删文件（诉求 3，已修复）。** 根因：资料删除接口一直存在（`POST /api/admin/delete`，`ecf6d43` 三库同步删），但后台资料列表只有纯文本行、没有删除按钮，前端从未调用该接口，所以站主「没有删除入口」；另接口旧实现只删三库记录、不删 GitHub 文件本体，会留孤儿文件。修复：列表每行新增「删除资料」按钮（二次确认写明三库+文件本体、不可恢复），调用现有接口并以 `turso==='ok'` 为成功判据；`delete.js` 先查待删行 `file_url`，主库删成功后逐个删除 GitHub 本体（仅 `/materials/<文件名>` 站内路径、404 视为已删），回执新增 `file_deleted`，失败时前端提示「数据库记录已删除，但文件本体删除未确认，请稍后核对」且不回滚已删记录。未放宽鉴权：未登录 403 不变（隔离测试 T7、线上复测均 403）。

**验证证据（均为隔离测试，未向生产写入）。** 服务端内存模拟（脚本 `/workspace/audit-work/cue-upload-delete-test.mjs`，工作区证据未入仓）：T1 未登录上传 403；T2 测试资料首次上传 200 且建文件+入库；T3 同名同大小重传 409 且零新文件零新行；T4 `force=true` 200；T5 `payload.php.pdf` 仍 400；T6 脚本内容伪装 PDF 仍 400；T7 未登录删除 403；T8 删除两条测试资料回执 `{turso:'ok', file_deleted:true}` 且内存行与文件均清空；T9 删不存在 ID 仍 200；T10 非法 ids 400。浏览器模拟（Chromium + 本地静态服务 + 路由拦截，390px）：上传中按钮禁用、进度条可见显示百分比文案，完成后状态「上传成功。」且进度容器隐藏（修复了容器 `display:flex` 覆盖 `hidden` 的小样式问题后复验）；删除按钮对每行存在、点击确认后发出 `{ids:[41]}` 且提示「已删除。」；390px 与 1000px 横向溢出均为 0；截图在工作区 `/workspace/audit-work/ui-evidence/`（`admin-390-uploading3.png`、`admin-390-done4.png`、`admin-390-after-delete3.png` 等，未入仓）。`node --check` 三个改动 JS 全过。

**未验证与待站主本人清单。** 真实 Google 登录态下的上传进度、409 拦截、资料删除、30 分钟会话续期均未验证（无真实账号，均为本地模拟），需站主本人登录 `/admin` 验收：① 上传一个文件看进度条走完；② 同一文件连点/重传，确认第二次被拦截或提示；③ 用一条明确测试资料点「删除资料」验证三库与文件消失（现有两条重复 EPUB 如需清理，请站主自行点删，本轮未替删）。删除验证用的测试资料仅存在于内存模拟、已随测试清空，未在生产新建或删除任何资料/留言；未执行 DDL/DROP，未改数据库结构，未替 DeepSeek 改数据库代码（DeepSeek 离线，本节结论供其后续交接阅读）。

### 执行记录（2026-12-27 02:02 +0800）：重复资料只读核对、资料列表折叠、上传标题自动填充

基线：开工 `git pull origin main` 至 `569f45c` 后续拉到 `a23d176`（站主侧两条同名 EPUB 文件本体删除提交）。代码提交 `79d89a4`「后台资料列表折叠与上传标题自动填充」（原 `773696b` 因远端先行出现站主上传提交 `50b3e7f` 而 rebase，内容不变）已推送 `main`，推送后本地与远端 HEAD 一致（`79d89a40dfbe08844f840c0f0a1df7d68ef98f74`）；线上只读复测确认新版 `admin.js`（15688 字节，含 `btn-mat-toggle`/`收起资料列表`）已生效、CSP 头仍为原值、`public/_headers` md5 `39b37fc0…` 未改。本任务未执行任何现有资料删除、未绕过 `requireOwner`、未直连数据库、未执行 DDL。

**1. 重复资料只读核对（未删任何现有资料）。** 开工只读查询线上公开接口 `/api/materials` 及 `?source=turso|neon|tidb` 三源强制单源（均 200）：当时三源各只剩 1 条——id=1「2025年花生片段阅读600题-题本【上】」、分类行测、1613KB、`/materials/2025年花生片段阅读600题-题本【上】.pdf`；截图中两条相同的「文学（文学经典·597KB）」已不在三源列表中。本地 Git 历史核对：两条同名 EPUB 文件本体（`1798307113255_70111d7f_白夜行_2017版_.epub`、`1798307117303_20aa9a20_白夜行_2017版_.epub`，各 611042 字节）已由站主账号 `xhzsyywq` 于 2026-12-27 01:57:06/01:57:14 +0800 经 GitHub 删除（`f02cdeb`、`a23d176`，本任务拉取时一并合入）。**判断：当前已无重复「文学」条目，本任务未执行删除**；保留候选即现存条目，疑似重复候选为无。说明边界：公开接口只读核对能证明三源当前列表无该两条、文件本体已从仓库删除，但数据库行是否经后台删除接口同步清理无法从公开接口单独证明，如需确认请站主登录后台看资料列表（列表接口 `/api/admin/list` 需登录，本任务未登录）。推送后复测（2026-12-27 02:01 +0800）三源各 2 条：新增 id=7「文革简论」（政治，19937KB）为站主本轮自行上传（`50b3e7f`），与 id=1 无重复。本任务未新建或删除任何生产资料；如后续再出现重复，请站主在后台对具体 id 点「删除资料」或明确确认 id 后另行处理。

**2. 资料列表改折叠（诉求「资料列表改成折叠的」，已实现）。** 方式：整表折叠（非按分类分组），`public/admin/index.html` 列表头新增「收起资料列表/展开资料列表」按钮（`#btn-mat-toggle`，`aria-expanded` 与 `aria-controls="list"` 齐全，触控高度实测 45.6px），`public/admin/admin.js` 用 `matListExpanded` 状态切换 `#list.hidden` 并在每次 `renderList` 后保持状态，默认展开；`public/admin/admin.css` 仅新增 `.mat-head` 头部布局一行。展开后每行标题/分类/大小与「删除资料」按钮完整可用，收起仅隐藏列表 DOM 显示、不删数据。只改前端展示层：未改公开资料接口、防刷、数据库结构与 `_headers`（CSP 一行未改），无外部资源。

**3. 上传标题自动填充（新增诉求「标题自动读取文件名字」，已实现）。** `public/admin/admin.js` 新增 `titleFromFileName`/`syncTitleFromFile`，监听文件输入 `change`：取文件名去掉路径、去掉最后一级扩展名并 trim（如「毛泽东选集 第一卷（毛泽东）.pdf」→「毛泽东选集 第一卷（毛泽东）」）。**不覆盖规则：仅当标题为空、或标题仍等于上一次自动填充值（`lastAutoTitle`）时才更新；手动改过标题后再次选文件不覆盖**；标题仍可编辑后上传。未改分类、白名单、25MB 上限、进度条与 409 去重逻辑；JS 仍在站内 `admin.js`，无内联脚本，`index.html` 标题占位与提示文案同步更新。

**验证证据（本地隔离，未向生产写入、未真删现有资料）。** 脚本 `/workspace/audit-work/cue-collapse-autotitle-test.py`（Chromium + 本地静态服务 + 路由拦截，假资料 2 条）：375/390px 与桌面 1100px 三档均通过——初始展开、`aria-expanded` 收起后 `false`/展开后恢复、展开后删除按钮 2 个且文案完整、点删除仅触发确认框（取消时删除请求 0 次）、横向溢出 0；自动标题：选「毛泽东选集 第一卷（毛泽东）.pdf」→「毛泽东选集 第一卷（毛泽东）」，未手动改直接换「白夜行_2017版_.epub」→「白夜行_2017版_」，手动改标题后换文件保持「手动标题」不变，清空后换不同文件重新填充「毛泽东选集 第一卷（毛泽东）」，带空格文件名「  带空格标题 .pdf」→「带空格标题」（trim 生效）；已知浏览器行为：标题已清空后重选同一文件不触发 `change`、不重复填充（清空本身已满足下次不同文件填充）。`node --check` 通过。截图证据在工作区 `/workspace/audit-work/ui-evidence2/`（未入仓）。

**未验证与待站主本人清单。** 真实 Google 登录态下折叠列表的展开/收起手感、自动标题在真实选文件后的填充、删除确认与三库同步均未验证（均为本地模拟），需站主本人登录 `/admin` 验收：① 点「收起/展开资料列表」看列表收起展开；② 选一个文件看标题自动填入（去掉扩展名），手动改标题后再换文件确认不被覆盖；③ 删除仍走既有二次确认。DeepSeek 离线，本节结论照常入仓供其交接阅读；未替 DeepSeek 改数据库代码。

### 执行记录（2026-12-27 02:12 +0800）：四处折叠统一小箭头+流畅动效（含已上线资料列表返工）与全站动效取舍

基线：开工拉取 `main` 至 `1917eb7`。用户 02:04–02:06 连续补充：补齐后台留言管理+前台留言+前台资料三处折叠；四处统一改紧凑小箭头（已上线 `79d89a4` 的「收起/展开资料列表」大字按钮一并返工，不只改新处）；补流畅高度动效；并授权前端负责人做全站动效取舍改进（同轮推送）。代码提交 `49bed6e`「四处统一小箭头折叠与流畅动效（后台资料/留言+前台资料/留言）」已推 `main`，推送后本地与远端 HEAD 一致（`49bed6e4b11df45988f0a15e7ebf63123543c2d0`）。本节随后续文档提交入仓，commit 以该文档提交为准。只改前端展示层：未改接口、防刷参数、数据库结构，未删任何资料/留言，未替 DeepSeek 改数据库代码；`public/_headers` 一行未改（md5 `39b37fc079ef3e49bf4dd27f261f0707` 前后一致），无外部 CDN/字体，JS 仍在站内 `.js`，无新增内联脚本。

**1. 四处折叠实现方式（统一小箭头+grid 高度动效，默认展开）。** 四处一致：原生 `<button class="collapse-toggle">` 内嵌 18px SVG chevron（路径 `M9 5l7 7-7 7`），可见文本为空；收起状态箭头指向右（0°）、展开旋转 90° 指向下，`transition: transform 200ms ease-in-out`；热区实测高 44px、宽 44–48px（透明紧凑点击区），键盘可达、焦点环保留；`aria-expanded`/`aria-controls` 正确，`aria-label`/`title` 随状态在「收起…/展开…」间切换（如收起资料列表/展开资料列表、收起留言管理/展开留言管理、收起资料/展开资料、收起留言/展开留言）。动效：外层 `.collapse-wrap` 用 `display:grid; grid-template-rows:1fr↔0fr; transition: grid-template-rows 260ms ease-in-out, opacity 200ms ease-in-out`，内层 `overflow:hidden`；收起同步置 `aria-hidden=true` 且 `inert`（不可聚焦/不可点击），展开后恢复；`prefers-reduced-motion` 下关闭高度与旋转过渡直接切换。① 后台资料列表：返工 `79d89a4` 大字按钮为小箭头，`aria-controls` 由 `list` 改为新包装层 `mat-collapse-wrap`，每次 `renderList` 后保持展开状态；② 后台留言管理：标题行加箭头，收起时标题旁「（待审 N）」徽标仍可见（实测收起后仍为「（待审 1）」），展开后通过/拒绝/硬删按钮完整（模拟计数通过 1、拒绝 2、硬删 2），留言内容/昵称/时间/IP 与详细地理口径不变（仅登录后台可见，本文不记录真实明细）；③ 前台留言展示区：只折叠已公开列表，提交表单始终可见；展开后昵称/内容/时间/城市级地理完整（有值才显示「城市 …」、null 不显示），排序与只返回 approved 逻辑不变；④ 前台资料区：只折叠资料结果列表（`materialsList`），搜索框、清除筛选与分类筛选始终可见；展开后标题/分类/大小/打开入口完整。空状态：四处列表为空时隐藏无意义箭头并强制展开显示空文案（后台留言「暂无留言」、前台留言「还没有留言…」、前台资料状态「暂无资料…」+计数清空；前台筛选无结果时在已展开区显示「没有找到匹配的资料…」）。前台资料筛选行为：收起状态下输入搜索、点分类或清除筛选会自动展开结果区（已复测），避免结果看不到。

**2. 全站动效取舍清单（站主 02:06 授权）。** 现状审计：首页已有吸顶导航（`position:sticky`+滚动加 `.scrolled` 底色）、视差层（hero 光晕/肖像，rAF 节流）、滚动渐显（IntersectionObserver 一次性 `.in` + d1/d2/d3 stagger）、开场动画（hero 1200ms 遮罩展开+徽章淡出）、区块标题遮罩 reveal、时钟走字、平滑滚动；§3.3 已报的 reduced-motion 降级本轮复核仍有效。采用/保留并本轮小优化：吸顶导航保留 sticky，仅补滚动时轻阴影（`box-shadow 0 10px 30px rgba(0,0,0,.28)`），锚点 `scroll-margin-top:88px` 不变、实测滚动后导航 `top:0` 高 64px 不遮挡；滚动渐显保留（阈值 0.04、滚出不反复，实测 4/4 区块均触发 `.in`，reduced-motion/无 IO 时直接可见）；悬停反馈本轮新增桌面限定（`@media (hover:hover) and (pointer:fine)`：工具行/按钮/筛选轻微上移 1px + 底色变化，触屏不粘滞，reduced-motion 下取消位移；实测桌面 hover 后工具行 `transform: translateY(-1px)`、底色变化）；开场动画保留现有克制版（不延长遮挡，reduced-motion 下直接可见）；视差保留（rAF 节流，移动端/reduced-motion 降级关闭，装饰层不产生横向溢出）；遮罩展开保留用于 hero 与区块标题。不采用并说明理由：跑马灯——本站无滚动公告内容，加之易显廉价且持续耗性能；横向滚动——移动端易溢出且与资料纵向浏览冲突；滚动叙事——单页内容量不足以支撑，易拖慢浏览节奏；悬停菜单（多级下拉）——本站导航仅单级锚点，无多级菜单必要，只做链接悬停反馈。本轮未加外部动画库，动效优先 `transform/opacity`，折叠高度为唯一布局动画并已复测回流后高度正确。

**3. 验证证据（本地隔离模拟，未向生产真审批/真删）。** 脚本 `/workspace/audit-work/cue-four-collapse-motion-test.py` 与 `/workspace/audit-work/cue-empty-hover-test.py`（Chromium + 本地静态服务 + 路由拦截假数据：资料 2 条、后台留言待审 1+已通过 1、前台留言含城市有值与 null 各 1）：375/390px 与桌面 1100px 三档四处均通过——初始默认展开、箭头矩阵展开 `matrix(0,1,-1,0,0,0)`（下）/收起 `matrix(1,0,0,1,0,0)`（右）同步切换、按钮可见文本为空且热区高 44px、点击后 90ms 时包装层高度处于中间值（如后台留言 396px→0、资料列表 153px→0，证明 260ms 过渡在跑而非硬切）、收起后高度 0 且 `inert=true`、展开后完整恢复、快速连点 3 次后状态稳定不卡死、键盘 Enter 可切换、横向溢出均为 0；前台资料收起后搜索「文学」自动展开且结果可见、无匹配文案可见、清除筛选恢复；前台留言收起时表单仍可见；后台展开后审批按钮计数完整且模拟请求 0 次（未真审批）、删除请求 0 次（未真删）；空留言时前台/后台箭头隐藏且空文案可见，空资料时箭头隐藏、状态文案「暂无资料 — 添加后会自动出现在这里」可见；reduced-motion 档过渡时长为 0、中间高度直接为 0/完整高度（无动画直接切换）；桌面 hover 实测上移生效、渐显 4/4 触发、导航阴影与 sticky 正常。截图证据在工作区 `/workspace/audit-work/ui-evidence3/`（`home-375/390/desktop.png`、`admin-375/390/desktop.png`、空状态与 reduced-motion 截图，未入仓）；`node --check` 三个 JS 均通过。线上只读复测（2026-12-27 02:11–02:12 +0800）：首页、`/home.js`（11271 字节，与本地逐字节一致）、`/guestbook.js`、后台 `admin.js`（16788 字节）/`admin.css` 与两处 HTML 均已生效（含 `collapse-chevron` 与四处按钮标记，HTML 与本地仅差 Cloudflare 边缘注入脚本一行）；CSP 头仍为原值；公开 `/api/materials` 200、`/api/guestbook` 200 且字段集仍为 `id/nickname/content/geo_city/created_at`（不含 IP 等字段，城市 null 时不显示城市字样）；未登录 `/api/admin/list` 403。

**未验证与待站主本人清单。** 真实 Google 登录态下后台两处箭头手感与高度动效、真实留言审批/硬删与三库同步、真实资料筛选手感均为本地模拟，未验证，需站主本人登录 `/admin` 验收：① 后台资料列表与留言管理点小箭头看展开/收起动效与待审徽标；② 展开留言后通过/拒绝/硬删仍走既有确认；③ 前台首页资料区/留言区点小箭头看动效，筛选后结果自动展开；④ 桌面端看导航阴影、hover 轻微上移与渐显节奏是否顺眼。DeepSeek 离线，本节结论照常入仓供其交接阅读。

### 审计记录（2026-12-27 02:21 +0800）：《sleepywhale 容器利用计划（Altare）》与仓库/线上只读现状一致性审计（仅记录，未开工）

来源：站主上传文件 `sleepywhale-容器利用计划-20261227.md`（计划日期 2026-12-27，总指挥 Mousa），本轮收到日期 2026-12-27。审计基线：开工拉取远端 `main` 至 `bead7a7`（与 `origin/main` 一致、工作树干净），已读 `docs/AGENT-COLLABORATION.md`、`docs/CUE.md`、`docs/CHANGELOG.md` 最新章节。本轮仅做文档核对与只读 GET 复测：未登录 Altare 控制台、未重启容器、未改容器代码/配置、未连数据库写操作、未建索引、未跑探活脚本、未部署任何容器服务。计划第 6 节口径照此执行：阶段 1 起属新功能，需站主逐阶段点头；阶段 0+1 须站主确认后由 Mousa 下派工命令入仓才开工。本轮只记录待批状态，不执行计划任何阶段。

**1. 与现状一致项（有仓库文档或线上只读证据）。**
- 网站主链路：Pages + Functions + Turso/Neon/TiDB 三源 fallback 与计划第 0、1 节一致。代码 `functions/api/materials.js` 保留 `?source=turso|neon|tidb` 强制单源；2026-12-27 02:19 +0800 只读复测三源均 200、各返回 2 条（id=1 花生片段阅读、id=7 文革简论），`/feed.xml` 200。计划第 1 节「资料 1 条（花生）」已过期：id=7 系站主 2026-12-26 自行上传（`50b3e7f`，见 02:02 节），引用条数时以线上为准。
- 容器对外入口可用：`https://api.sleepywhale.loc.cc/` 与直连 `https://deepsleep.go.altare.global/` 根路径只读复测均 200 且页面标题为 RustXNG，与计划「经 CF Worker 签名代理、根路径 200」方向一致（本轮单次耗时约 3.6–4.1 秒，慢于计划记录的约 1.1 秒，单样本不作趋势结论；签名机制本身未验证，见未验证项）。
- 后台双库展示：计划「Neon 隐藏不查询」与 Mousa 最新口径一致——`functions/api/admin/quota.js` 注释与实现为只展示 Turso+TiDB、Neon 不查询不展示（Neon 备份同步与 materials fallback 本身不变）；线上未登录 `GET /api/admin/quota` 403。真实登录数值仍待站主验收（沿用 01:20/01:32 节）。
- 30 分钟滑动续期：与计划第 1 节一致（`99521d0` 上限 1800 秒 + `c3f04ef` 成功操作续期，见 01:20/01:32 节）；真实账号回访/闲置失效仍未验证。
- 留言口径：先审后发与计划一致（公开接口只返回 approved）；公开端仅城市级已线上确认——公开 `GET /api/guestbook` 200、字段集仅 `id/nickname/content/geo_city/created_at`，不含 IP/哈希/国家/地区；后台详细口径在代码层确认——`functions/api/admin/guestbook.js` 鉴权后返回 `client_ip` 与 `geo_country/geo_region/geo_city`。本文不记录任何真实 IP 或详细地理明细。
- CSP 不放宽：线上 CSP 头仍为 `script-src 'self' https://accounts.google.com` 原值，`public/_headers` 未改，与计划阶段 2「CSP 不放宽」一致。
- 容器挂了网站照常（降级地基已成立）：全仓检索 `public/`、`functions/` 无对 `api.sleepywhale.loc.cc` 或 Altare 直连域名的运行时依赖（仅 favicon 文件名含 deepsleep 字样，与容器无关）；现有资料搜索为前端过滤、资料读取走三源 fallback，均不依赖容器。计划第 0、4、5 节「RustXNG 保底、容器只做副手、断容器前端降级」与现有架构兼容；缺口是阶段 2 的容器搜索入口与缓存/限速降级路径尚未实现，属后续阶段工作量，不能宣称已具备。
- 旧配置副本过期提醒：计划第 1 节保留了「12-22 副本早于 RustXNG、引用前以线上为准」提醒，应保留；本轮在当前工作环境未找到该 `~/workspace/your_files/...` 路径（目录不存在），无法核对副本内容，后续引用一律以线上实测为准。

**2. 冲突/风险项（待裁决，本轮不默认执行）。**
- ① 阶段 1 探活查 Neon 与最新口径的张力：计划阶段 1 拟每 5 分钟只读查询 Turso/Neon/TiDB 制造活跃；Mousa 最新口径为「Neon 做重要备份、quota 不再查询/返回 Neon、勿恢复」。两者路径不同（容器探活 vs quota 展示接口），但探活会新增对 Neon 的规律性只读查询，与「不再查询 Neon」的字面口径存在张力，且会影响 Neon 唤醒/用量。是否可接受、频率、只读账号与权限口径须 Mousa 裁决，裁决前不写探活脚本、不连 Neon。
- ② 阶段 4 guestbook 导出字段待确认：计划阶段 4 写「导出归档（不导 IP 哈希）」，与站主 2026-12-27 最新口径（后台可见原始 IP + 详细地理、公开仅城市）不一致。现有导出代码 `functions/api/admin/guestbook-export.js` 仅导出 approved 的 `id/nickname/content/status/created_at`，不含 `ip_hash`/`client_ip`/地理字段，与计划字面一致但与最新口径的归档完整性预期可能不一致。本轮列为待站主/Mousa 确认项：默认不导出 IP 与详细地理，确认前不改导出逻辑、不扩大字段。
- ③ 阶段 2 索引表结构、阶段 3 解析回写 Turso 派生字段、阶段 4 校验/导出逻辑均属 DeepSeek 数据库范围；DeepSeek 目前暂时下线，记录为待其恢复后分派，Cue 不替改数据库代码（沿用审计独立性）。
- ④ 阶段 0 重启测试需站主配合控制台登录，属站主本人事项，只列清单：登录 Altare 控制台、写标记文件并记录 RustXNG 进程/配置快照、控制台重启、回验标记文件/RustXNG 自启/api 域名恢复、更新维护日志。Cue/Mousa 不代登录。
- ⑤ 密钥面扩大：计划第 5 节已写「最小权限（只读探活、派生字段写）、密钥只进容器环境配置不进仓库/文档」，方向与仓库红线（密钥只进环境配置、永不进代码/文档/报告）一致；缺口是容器内环境配置的存放与轮换/回收办法、只读账号口径尚未定，均须在阶段 1/3 派工时由 Mousa 明确，本轮不索要、不记录任何密钥值。
- ⑥ 资源预算口径：计划第 4 节「RustXNG 保底、新服务先报预算、预留 ≥1GiB」与现有只读基线无冲突，但容器空载内存/CPU、搜索 P50/P95、24h 可用率均未实测（需阶段 0），预算表数字现阶段只能作规划值，不能作验收依据。

**3. 未验证项（只读手段无法确认，已标注，不以推测代替）。**
- Altare 容器规格/区域/免费层口径、Generic Python 镜像、无 SSH/root 与端口限制、HMAC 签名细节、RustXNG 版本号与引擎数、应用层限速 60 次/分钟/IP 现行配置、bind 警告：均需登录控制台或容器内查看，本轮未登录，全部未验证；公开根路径只能证明服务在跑。
- 持久性（重启后文件存活、RustXNG 自启、恢复时长）、基线延迟与可用率：未验证，待阶段 0（站主配合）。
- 真实登录态 quota 两行数值、30 分钟会话真实账号表现、后台留言详细字段真实落库值、新留言城市真实写入：沿用此前记录为未验证，本轮未登录、未提交留言、未审批。

**4. 状态与待办。**
- 状态：计划与现状大体一致，2 处口径冲突（Neon 探活、导出字段）待裁决，容器侧细节多项未验证；本轮无任何执行动作。
- 待站主批准：阶段 0+1（摸底持久性测试 + 健康监控保活），逐阶段点头，冻结新功能口径不变。
- 待 Mousa 下派工命令入仓后才开工；派工须先裁决上列 ①②⑤ 并明确 DeepSeek 恢复后的分派（③）与阶段 0 站主配合清单（④）。
- 本节不复制计划原文，仅按章节号引用；未写入密钥值、真实 IP 或详细地理明细。

## Mousa 派工（2026-12-27 02:23 +0800）容器阶段 0+1
- 站主批准阶段 0+1，冻结新功能例外仅此两阶段。
- Cue 职责：前端/审计。阶段 0 列站主配合清单（登录 Altare 控制台、标记文件、重启、回验），不代登录；审计 DeepSeek 探活代码（只读、最小权限、密钥不进仓、Neon 只探不展示）；健康监控展示如需前端改动先报 Mousa。
- 裁决：Neon 探活只探不展示，quota 勿恢复 Neon；留言归档只导 approved、不导 IP 哈希/原始 IP/详细地理。
- 完成到 Agent 合作空间 @Mousa 汇报，进展写回本文件+CHANGELOG。

### 执行记录（2026-12-27 02:37 +0800）：控制台认领审计（上传/资料列表/留言管理/存储展示/登录态）
基线：开工核对 `main`/`origin/main` 同为 `a913e36`、工作树干净，已读 `docs/AGENT-COLLABORATION.md`、`docs/CUE.md`、`docs/CHANGELOG.md`。本任务只认领控制台（`public/admin/*`），前台由另一智能体负责，未改任何前台文件、未合 `main`、未恢复容器阶段 0+1、未改 CSP/接口/防刷/数据库结构、未删任何资料/留言。隔离 worktree `/workspace/work/tools-hub-console`、分支 `fix/console-audit-20261227`（代码+文档提交 `608cca3a1e1c7148c80c0450f496555492d6d8e4`，已推远端同名分支、未合 `main`）供 Cue 审计后决定是否合 `main`（主工作区同期的前台改动未触碰）。折叠口径保持 `49bed6e` 四处小箭头+260ms 动效、默认展开，本轮只在控制台内沿用，不退回大字按钮。
**1. 已修复（本地模拟复现→修复→复验 43/43）。**
- 存储接口失败误判未登录：`load()` 原把 `/api/admin/quota` 的任何失败都走「无权访问」且面板保持隐藏，Turso 主库查询 500 时已登录也看不到上传/列表/留言。修复：`api()` 为错误附加 `status`（403 统一文案「登录已过期或无权访问，请刷新页面重新登录」）；`load()` 仅 quota 403 判定无权访问，非 403 只在存储区显示「存储用量加载失败，资料与留言列表不受影响，可稍后刷新页面重试」，资料列表单独兜底加载失败文案，留言照常加载。模拟：quota 500 时面板 `block`/「已登录」（修复前 `none`/「无权访问」）。
- 重复上传确认后仍无法上传：前端确认框/409 警告都说「再点上传并确认」，但代码从未发送服务端去重放行参数 `force=true`，服务端必然再 409，形成死循环。修复：确认后置 `confirmedDuplicate` 并在 FormData 附 `force=true`，409 时保留该状态供下次点击直接放行，成功/换文件/改标题后重置；警告文案改为「请再次点击上传直接上传」。模拟：首次 409 仅 1 次请求且警告可见，二次点击恰 1 次且请求体含 `force`。
- 小修：资料列表空状态箭头与留言区一致隐藏并强制展开（文案「暂无资料」，原为「暂无」）；数据维护两按钮（导出/一致性）加忙碌禁用防连点；GSI 脚本加载失败时提示刷新重试（原静默无登录按钮无提示）。`admin.css` 仅资料箭头内边距与 `[hidden]` 规则两处。
**2. 复核通过（未改）。** 桌面/390/375 三档：横向溢出 0、触控 ≥44px、输入 16px、存储仅 Turso+TiDB 两行且 Neon 不出现、估算说明在、折叠默认展开/收起高度 0/再展开恢复、待审徽标可见、留言正文 `textContent` 无脚本节点注入、后台才显示原始 IP 与详细地理；`prefers-reduced-motion` 过渡 0s 且直接切换不丢内容；上传标题自动填充与进度/防重复点击逻辑沿用。`node --check` 通过。本地证据（未入仓）：`/workspace/work/console-audit/shots/admin-390.png`、`admin-desktop.png`，脚本 `/workspace/work/console-audit/test_admin.py`（最终 43/43）。
**3. 线上只读复测（2026-12-27 02:30 +0800，GET 无写入）。** `/admin/` 200 且 `Cache-Control: no-store`、CSP 头仍为原严格值（`public/_headers` md5 `39b37fc0…` 前后一致，一行未改）；未登录 quota/list/guestbook/consistency/session 均 403；`/api/materials` 200；线上 `admin.js` md5 与开工本地一致（`6ee84b70…`），本轮修复尚未部署，待 Cue 审计合并后生效。
**4. 未验证与待站主本人清单（只列步骤，未自行登录/上传/审批/删除）。** 真实 Google 登录后：① 看存储两行数值与估算说明；② 上传普通文件看进度、故意重传同名同大小看确认→二次点击可真正上传；③ 展开/收起资料与留言小箭头看动效；④ 留言通过/拒绝/硬删走既有确认并刷新公开页核对；⑤ 静置超 30 分钟确认需重登、短时回访免重登。登录态相关的 CSP/GSI 拦截仍待站主实测。另：资料列表接口上限 100 条、留言管理上限 100 条为既有口径，本轮未改；如需分页另行派工。
### 执行记录（2026-12-27 02:31 +0800）：前台主动巡检与低风险修复（多任务认领前台，待 Cue 审计，未推 main）

基线：开工时本地/远端 `main` 为 `a913e36`（含口径所列 `20341b9` 及 `b1c0246`、`d067a34`、`99521d0`、`c3f04ef`、`f2d84ca`、`3b24b5d`、`190640f`、`e082b58`，经 `merge-base --is-ancestor` 确认 `20341b9` 为 `a913e36` 祖先）；已读 `docs/AGENT-COLLABORATION.md`、`docs/CUE.md`、`docs/CHANGELOG.md` 最新版。分工按群内确认：本轮只改前台范围（首页/工具页/前台资料与留言/404），控制台问题只记录清单、未改 `public/admin/*` 与 `functions/*`；容器阶段 0+1 已按站主指示暂停，本轮未恢复、未探活、未连容器。代码提交 `f72a6dc` 在分支 `frontend/inspect-20261227-front`（基线 `a913e36`），未推 `main`、未合并，待 Cue 审计通过后由总控合入；本节随该分支后续文档提交入仓（同分支），以 `git log` 为准。硬约束遵守：`public/_headers` diff 为 0（SHA-256 `0a2e93b7…` 前后一致），无外部 CDN/字体/库（唯一外链为既有工具行小Git书 GitHub Pages，`target=_blank rel=noopener` 不变），JS 仍在站内 `.js`，未改接口/防刷参数/数据库结构，未删任何资料/留言，未执行 DDL；四处折叠小箭头+260ms 动效未退回，回归复测通过（见下）。

**已修（`f72a6dc`，4 文件：`public/index.html`、`public/guestbook.js`、`public/tools.js`、`public/404.html`）：**
1. 留言时间错位 8 小时：服务端 `created_at` 为 SQLite `datetime('now')` 的 UTC（`functions/api/guestbook.js` 的防刷查询均按 UTC 比较），前台旧 `formatTime` 直接截取字符串当本地时间显示，UTC+8 访客看到的时间慢 8 小时。改为按 UTC 解析（`Date.UTC`）后转浏览器本地时区格式化，并给 `<time>` 补 `datetime`（ISO UTC）属性。复测（假数据 `2026-12-26 20:30:00` UTC）：修复前显示 `2026-12-26 20:30`，修复后显示 `2026-12-27 04:30`（+08:00 环境），`datetime=2026-12-26T20:30:00.000Z`。
2. 工具页「清空」不彻底：字数统计清空后六项计数仍停在旧值——根因是 120ms 防抖的尾调用在清空后把旧文本计数写回（且直接置 0 会被尾调用覆盖）；编解码/JSON 清空后错误提示残留。修复：`debounce` 增加 `cancel()`，字数清空时取消待执行刷新并同步按空文本重算（稳定为 0）；编解码/JSON 清空时同步清除各自错误文案。复测：清空后 `wcTotal=0` 且等待 400ms 不回弹、JSON 错误已清空、编解码转换结果不变（`中文 → 5Lit5paH`）。
3. 触控与样式小项：留言加载失败「点击重试」高度 36px → 44px（实测 44×88）；补 `.gb-city` 样式（此前城市字样无样式定义）；桌面端资料标题链接被 `.type-name` 固定 88px 窄宽限制（实测高仅 32.3px 且长标题截断风险），改为 `a.type-name` 自适应宽度+`min-height:44px`（移动端既有 44px 规则不变）。
4. 404 页：羽毛字符「🪶」属失效图标字符（与全站 SVG 羽毛不一致，部分系统显示为缺字方框），换为同款内联 SVG；两个绝对域名链接改为站内相对链接 `/`、`/#materials`；补 512 图标、`manifest`、`theme-color`、`:focus-visible` 焦点环与 `prefers-reduced-motion` 关动效规则（该页此前无降级规则）。

**巡检通过项（未改代码）：** 375/390px 与桌面 1100px 三档、首页/工具页/404 均无横向溢出（`scrollWidth-clientWidth=0`）；全部可见输入框字号 16px（搜索框、昵称、正文、工具页 textarea/select 均实测 ≥16px，无 iOS 缩放风险）；四处折叠中前台两处回归通过——初始默认展开、点击 80ms 时高度处于中间值（资料区 87.2px、留言区 102.4px，证明 260ms 过渡在跑非硬切）、收起后高度 0、再次展开完整恢复；`prefers-reduced-motion` 档内容可见（opacity 1）且无横溢；工具页字数统计、Base64 中文编解码、JSON 错误定位文案均正常；线上只读复测：`/api/materials` 200 返回 2 条（id=7 文革简论、id=1 花生，标题末尾制表符仍为既有数据问题，本轮未改数据）、公开留言接口本次请求遇 Cloudflare 边缘 challenge（403 页面，非接口契约变化，未绕过；字段集与城市口径沿用 01:39 节线上证据）。

**控制台只读清单（本轮未改控制台文件，交网站维护认领范围处理）：** ① `/admin/` 未登录请求曾出现 Cloudflare 403 challenge 页（01:00 节已记录，本轮公开接口复测同样遇到，属边缘层间歇拦截，非页面代码问题，待站主登录验收时一并确认）；② 后台 Google 登录/GSI 样式受 CSP 拦截的影响沿用 01:00 节记录，待站主本人复核，本轮未放宽 CSP；③ 后台存储双库数值、30 分钟滑动会话真实账号表现、留言真实审批/硬删仍待站主登录验收（沿用此前清单，本轮未登录、未审批、未上传）。

**待站主本人验收清单（合并上线后）：** ① 打开首页看留言时间是否为本地时间（与自己设备时钟对照）；② 工具页输入后点「清空文本/清空」，确认计数归零、错误提示消失；③ 手机 375/390px 点资料标题、留言「点击重试」确认可点区域达标；④ 打开一个不存在的网址确认 404 页羽毛图标正常显示。本地模拟证据脚本在工作区 `/workspace/audit-work/front-inspect-20261227.py`、`/workspace/audit-work/front-probe2.py`（未入仓）；`node --check` 三个 JS 通过，`git diff --check` 通过。回滚：`git revert f72a6dc`，无数据影响。

### 执行记录（2026-12-27 02:36 +0800）：Cue 审计 002 前台巡检分支——通过并已合入 main（PR #2）

被审：分支 `frontend/inspect-20261227-front`，基线 `main` `a913e36`，代码 `f72a6dc`（02:31:24 +0800）、文档 `6c65eef`（02:32:00 +0800）；合并提交 `7b16a31`（PR #2，2026-12-27 02:36:04 +0800，merge 合并、远端分支保留未删）。开审时 `main` 未前移（merge-base 即 `a913e36`，分支 2 ahead / 0 behind），`merge-tree` 模拟合并无冲突；开审前无打开 PR，本次新建 PR #2 后合并。结论：**审计通过**，逐项证据如下（本节为合并后追加的审计节，与分支内 02:31 节互补、不重复堆叠；分支内 CHANGELOG「待 Cue 审计」条已随合并入仓，本节与下方 CHANGELOG 新条为最终口径）。
1. 范围：实际改动 6 文件与自述一致——代码 `public/index.html`、`public/guestbook.js`、`public/tools.js`、`public/404.html`，文档 `docs/CUE.md`、`docs/CHANGELOG.md`；未动 `public/admin/`、`functions/` 接口、数据库/迁移，符合前台范围硬约束。
2. CSP：`public/_headers` diff 为零，SHA-256 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e` 前后一致；线上复测响应头 CSP 仍为原值（`script-src 'self' https://accounts.google.com`）；新增行无外部 CDN/字体/脚本、无内联 script，JS 仍在站内 `.js`，唯一外链为既有工具行链接（未改）。
3. 代码质量：留言时间改动正确——服务端 `created_at` 为 SQLite `datetime('now')` 的 UTC 文本（写入未指定该列、用 DB 默认值，防刷查询均与 `datetime('now',…)` 同口径比较），新 `formatTime` 以 `Date.UTC` 解析后转浏览器本地时区显示并补 `<time datetime>`（ISO UTC），不改存储、不误显 UTC（单元验证：上海时区 `2026-12-26 20:30:00` → `2026-12-27 04:30`、纽约时区 → `2026-12-26 15:30`、UTC → 原样；非法/空值回退原字符串）；工具页清空逻辑正确——`debounce.cancel()` 取消尾调用、清空同步按空文本重算归零，编解码/JSON 清空同步清各自错误（`codecError`/`jsonError`/`wcClear` 等元素 ID 均存在，无残留状态）；触控达标——失败重试按钮实测 88×44px、桌面资料标题链接拦截假数据实测高 44px 且自适应宽；404 修复正确——羽毛字符换与全站同款内联 SVG，链接改站内相对（`/`、`/#materials` 目标均存在），新增 512 图标/`manifest`/`theme-color`/焦点环/reduced-motion 规则，所引图标与 manifest 文件均存在。附带观察（不阻断）：日期解析对越界数值不校验（`Date.UTC` 自动进位），服务端时间为 DB 生成故实际不可达；资料区时间未在本轮范围（`home.js` 未展示 `created_at`），如需统一另行派工。
4. 独立复测（本地静态服务 + Playwright，未向生产写入）：375/390px 与桌面 1100px 三档，首页/工具页/404 横向溢出差均为 0；全部可见输入框字号 16px；前台两处折叠默认展开、点击 80ms 时高度为中间值（资料区 347.4→300.1px、留言区 114→89.5px，260ms 过渡在跑）、收起为 0、再次展开恢复，折叠按钮 44×44px；reduced-motion 档直接切换、无横溢；字数清空 12→0 且等待 500ms 不回弹、编解码与 JSON 错误清空后为空、Base64 中文编码仍为 `5Lit5paH`；上海时区上下文渲染假留言显示 `2026-12-27 04:30` 且 `datetime=2026-12-26T20:30:00.000Z`、`.gb-city` 样式生效。线上只读复测：`tools.sleepywhale.loc.cc` 首页 200 且 CSP 头为原值，`/api/materials` 与 `/api/guestbook` 均 200（各 2 条），公开字段集不变（留言仅 id/nickname/content/geo_city/created_at，不含 IP），未登录管理接口 403；假数据仅本地拦截，未真发留言、未删改任何现有资料/留言。复测脚本与截图留在工作区 `/workspace/audit-work-002/`（未入仓）。
5. 文档：分支 `6c65eef` 的 CUE 02:31 节含进度、时间戳（02:31 +0800）、提交状态（待审计、未推 main）与证据，并注明只写前台范围、控制台仅清单；CHANGELOG 对应条一致。与合并时 `main` 最新文档无冲突行（`main` 开审时与基线同为 `a913e36`）。
待站主本人验收（合并上线后）：① 首页留言时间与设备时钟对照（应为本地时间）；② 工具页输入后点清空，计数归零、错误消失；③ 手机点资料标题与留言重试确认可点区域；④ 打开不存在的网址确认 404 羽毛图标正常。控制台（001）尚未交审计，本轮未代做控制台巡检，仍待交。回滚：`git revert 7b16a31`（或按文件 revert `f72a6dc`），无数据影响。

### Cue 小组组织与分工（2026-12-27 02:39 +0800，站主确认 003/004 加入）

基线：开工拉取远端 `main` 至 `91f356a`（含 PR #2 合并提交 `7b16a31` 与其审计文档 `91f356a`），已读 `docs/AGENT-COLLABORATION.md`、`docs/CUE.md`、`docs/CHANGELOG.md` 最新章节。站主在 Agent 合作空间群确认新增两名员工 003、004，协调者已在群内定版分工（2026-12-27 02:37 后）；本节把该组织与分工正式写进仓库文档。本节只记录组织与派工状态，不代替 003/004 执行其首个业务任务，不改任何业务代码。

**组织关系（写清，避免误认）。**
- **Mousa**：项目总指挥（总控）。梳理仓库、下达维护任务、验收成果、冲突裁决。
- **Cue**：组长，兼前端审计。负责接收 Mousa（总指挥）和站主的上游指令、拆解派发任务、监督进度、审计小组代码与证据；审计通过才放行合并 `main`。需站主本人登录/确认的事项只列清单，不代执行。
- **DeepSeek**：数据库负责人（暂时下线）。Cue 只审计、不替改数据库代码；其恢复后由 Cue 再派工。
- **001–004**：均为 Cue 负责的智能体，组成 Cue 小组。001–004 不直接合 `main`，改动一律走分支/PR 交 Cue 审计，审计通过后才合 `main`。

**成员分工与当前状态。**
- **001（网站维护，agentId `RXDjrRnVLs6dXKLAs8vyLz`）**：控制台负责人，负责 `public/admin/`（上传进度与防重复、资料列表折叠与删除、留言管理审批、存储双库展示、30 分钟登录态）。当前状态：正在修存储接口失败误判未登录、重复上传确认后仍无法真正上传两个 bug；开工核对时其分支 `fix/console-audit-20261227` 已有代码提交 `608cca3`（含上述两项修复，另含空列表箭头、维护按钮防连点、GSI 加载失败提示）与文档提交 `eaeb11d`，均已推远端同名分支、未合 `main`、无 PR；其分支内 02:37 节自述本地模拟 43/43 通过、线上只读复测未登录管理接口 403、CSP 原值未改。修完复跑验证后交 Cue 审计，未合 `main`（以本节写入时远端分支状态为准，Cue 审计结论另行写回）。
- **002（前台，agentId `RQVrCMDhN8TJoiaaBL3dHe`，群显示名曾为多任务/002）**：前台负责人，负责首页、工具页、前台资料与留言、404。状态：巡检分支 `frontend/inspect-20261227-front` 已审计通过，PR #2 合并提交 `7b16a31`（2026-12-27 02:36 +0800，见上节审计记录）；后续继续主动前台巡检，改动仍走分支交 Cue 审计。
- **003（测试验收，agentId `HmrywiWJPL2HeLnPhtH7h3`）**：测试验收负责人，做独立回归与证据，不写业务代码（发现 bug 交 Cue 派回对应负责人）。首个任务（仅派发记录，003 尚未执行）：对刚合入的前台改动 PR #2 做独立复测——375/390px 与桌面、留言本地时间、工具清空归零、44px 触控、404、折叠动效与 reduced-motion；截图与结论写回文档，交 Cue 复核。
- **004（运维监控，agentId `nKM5HnH9MGLSnXykZETkJ3`）**：运维监控负责人。容器阶段 0+1 按站主指示继续暂停，004 先待命，只做只读基线准备（站点与三源接口健康、响应时间、可用性记录口径），不登录容器控制台、不重启容器、不跑探活脚本；待站主恢复容器时由 Cue 再派工。

**共同纪律。** 先读最新协作文档（`AGENT-COLLABORATION.md` + `CUE.md` + `CHANGELOG.md`）；CSP 一行不改、无外部资源、不改接口/防刷/数据库、不删资料留言；每项写回 `CUE.md` + `CHANGELOG.md`，含进度、时间戳（Asia/Shanghai）、是否提交、commit 与证据；不新建 MD、不改 `docs/archive/`；DeepSeek 负责数据库且暂时下线，Cue 只审计不替改。需站主本人登录/确认的事项只列清单。

**提交状态。** 本节随本次文档提交入仓（仅改文档：`docs/CUE.md`、`docs/CHANGELOG.md`、`docs/AGENT-COLLABORATION.md`，未改业务代码、未改 `_headers`/CSP、未碰数据库、未登录容器、未写真实 IP/地理/密钥明文）；commit 与远端 HEAD 以本次推送后 `git log` 为准，见 `CHANGELOG.md` 顶部对应条。
### 执行记录（2026-12-27 02:38 +0800）：004 运维监控只读基线准备（容器阶段 0+1 暂停待命，仅文档口径）

基线确认：仓库路径 `/workspace/work/tools-hub` 为当前主仓库（开工时 `main` HEAD `91f356a`、工作区干净，与 `origin/main` 一致）。本仓核心文档实际位于 `docs/` 下——`docs/AGENT-COLLABORATION.md`、`docs/CUE.md`、`docs/CHANGELOG.md`（仓库根目录无同名文件），后续引用以此路径为准。已按共同纪律先读上述三份最新文档。本轮状态：容器阶段 0+1 继续暂停、待命；本轮仅写只读基线口径，未登录容器控制台、未重启、未运行探活脚本、未改代码/接口/数据库，未动 CSP（`public/_headers` SHA-256 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e` 前后一致，一行未改），未加外部资源，未删任何资料/留言。本节随分支 `ops/baseline-20261227` 提交入仓（不直接合 `main`，合 `main` 待 Cue 审计放行），commit 以 `git log` 该分支最新提交为准；是否已提交：分支提交后为「已提交分支、未合 main」。

**1. 「三源」定义（经文档与代码确认）。** 三源指资料数据的三个数据库来源，均为只读查询同一逻辑资料集：① Turso（东京）主库表 `materials`；② Neon（新加坡）备份表 `materials_backup`；③ TiDB（东京）备份表 `materials_backup`。代码依据：`functions/_materials.js` 的 `loadMaterials` 按 Turso→Neon→TiDB 顺序 fallback，`functions/api/materials.js` 暴露 `GET /api/materials?source=turso|neon|tidb` 强制单源诊断口径，并以响应头 `X-Materials-Source` 标明实际命中源。注意口径分离：Neon 只探不展示（Mousa 02:23 裁决）仅指后台 quota 不查询/不返回/不展示 Neon，容器探活对 Neon 的低频只读查询与三源 fallback 本身不变，勿恢复 Neon 展示。

**2. 健康检查项（容器恢复后执行，本轮不执行）。**

| 对象 | 检查方式（只读 GET） | 健康判据 | 备注 |
|---|---|---|---|
| 站点根路径 | `GET https://tools.sleepywhale.loc.cc/` | HTTP 200 且返回 HTML（含站点标题标记） | 兼记 CSP 响应头是否为原值（仅记录、不改） |
| 三源默认链路 | `GET /api/materials`（不带 source） | HTTP 200、JSON 数组、`X-Materials-Source` 为 turso/neon/tidb 之一 | 记录实际命中源，识别是否发生 fallback |
| 三源强制单源 | `GET /api/materials?source=turso`、`?source=neon`、`?source=tidb` 各一次 | 各 HTTP 200、JSON 数组、行结构含 `id/title/category/type/file_url/tags/size_kb/created_at` | 三源行数口径以线上当时值为准（02:21 审计时各 2 条），行数变化只记录不判错 |
| 公开留言接口 | `GET /api/guestbook` | HTTP 200、JSON 数组、字段集仅 `id/nickname/content/geo_city/created_at`（不含 IP/哈希） | 只读 GET，不提交留言 |
| RSS | `GET /feed.xml` | HTTP 200、XML 可解析 | 走同一三源读路径，作站点可用性旁证 |
| 容器 api 域名 | `GET https://api.sleepywhale.loc.cc/` | HTTP 200 且页面标题为 RustXNG | 容器侧入口；直连域名仅作对照记录，不作健康判据 |
| 后台鉴权旁证 | `GET /api/admin/quota`（未登录） | HTTP 403 `{"error":"forbidden"}` 为预期健康 | 403 在此表示鉴权生效，不是故障；不得用真实登录态探活 |

**3. 响应时间记录口径（字段）。** 每轮每目标记一条结构化记录，字段固定为：`ts`（采样时刻，Asia/Shanghai，ISO 8601）、`target`（如 `site-root` / `materials:turso` / `materials:neon` / `materials:tidb` / `materials:default` / `guestbook` / `feed` / `api-domain`）、`http_status`、`latency_ms`（总耗时；工具可拆时另记 dns/connect/tls/ttfb 分段，无分段时只记总耗时，不估算）、`rows_count`（materials/guestbook/feed 的条目数，其他记 `null`）、`actual_source`（`X-Materials-Source` 值，无则 `null`）、`cf_ray`（边缘请求标识，无则 `null`）、`result`（`ok` / `degraded` / `down` / `cold_wake`，见第 5 节）、`error_class`（无错误记 `null`，有则记类别如 `timeout` / `http_5xx` / `shape_mismatch` / `network`，不记响应正文与任何密钥）、`note`（自由短备注，如「空闲后首探」）。禁止记录：连接串、token、真实 IP、留言正文、密钥值。

**4. 采样口径。** ① 基线采样（容器恢复后首轮）：每目标连续采 5 次、间隔约 2 秒，记录全部原始值并计算最小值/中位数/P95/最大值；另在空闲一段时间后的首探单独记为 `cold_wake` 样本（02:21 审计已有单样本证据：api 域名根路径约 3.6–4.1 秒、慢于计划记录的约 1.1 秒，单样本不作趋势结论，冷唤醒耗时须与稳态分开统计）。② 常态采样：阶段 1 按 02:23 派工口径由容器定时低频只读探活（计划口径为每 5 分钟一轮三库 + api 域名，实际节奏以 Mousa/DeepSeek 恢复后派工为准），每轮按第 3 节字段落一条。③ 时间统一用 Asia/Shanghai，禁止混用 UTC 裸时间而不标注时区。④ 采样请求全部为 GET 只读，不写数据库、不触发留言提交、不消耗计数上报。

**5. 可用性与阈值建议（建议值，待 Mousa 确认后生效，本轮不据此告警）。** 单次结果三档：`ok` = HTTP 200 且响应形状符合第 2 节判据；`degraded` = HTTP 200 但出现 fallback 命中非预期源、三源行数不一致、或单次总耗时超过建议警戒线；`down` = 非 200（后台 quota 的预期 403 除外）、超时、网络错误或形状不符。建议警戒线（稳态样本）：单次总耗时 >3000ms 记一次慢样本，连续两轮 >3000ms 或任一轮 >8000ms 升为异常候选；可用率按自然日统计（`ok` 次数 / 总采样次数），建议目标 ≥99%，低于目标须在日报中注明主因类别。上述数值仅为基线建议，容器恢复后先采满首轮基线再由 Mousa 定版阈值，不在本轮写死为告警规则。

**6. 记录位置与留存。** ① 原始记录：容器内结构化日志（JSONL，一行一采样），只存容器环境、不进仓库（避免密钥面与日志膨胀进仓）；探活密钥只进容器环境配置，永不进仓库/文档/报告。② 日报摘要：容器侧汇总当日各目标的采样次数、可用率、P50/P95 延迟、异常次数与主因类别，摘要写回 `docs/CUE.md` 对应执行记录节并同步 `docs/CHANGELOG.md` 一行（含日期、时间戳、证据路径/日志位置、是否已提交、commit）。③ 审计留痕：Cue 审计 DeepSeek 探活代码时以原始 JSONL 抽样复核摘要一致性，审计结论写回 `docs/CUE.md`。④ 留存建议：原始 JSONL 至少保留 30 天供趋势复盘，超期清理须站主确认（删数据纪律），本轮不执行任何清理。

**7. 容器恢复后执行清单（待站主恢复容器时再派工，本轮不执行）。** ① 站主本人登录 Altare 控制台确认容器规格/镜像/RustXNG 版本与自启配置（阶段 0 摸底，Cue/Mousa 不代登录）；② DeepSeek 按最小权限只读口径实现探活（三库只读查询 + api 域名 GET，Neon 只探不展示），代码先交 Cue 审计、通过后才可合 `main`/部署；③ 首次运行按第 4 节基线采样（每目标 5 次 + 空闲首探 `cold_wake`），原始记录落容器 JSONL；④ Cue 只读复测同口径对照（站点与三源强制单源 GET），核对摘要与原始记录一致后写回 CUE.md + CHANGELOG；⑤ Mousa 依据首轮基线定版阈值与告警口径（是否告警、告警渠道另行派工）；⑥ 阶段 0 持久性测试（标记文件、重启、回验）仍为站主配合事项，只列清单不代执行。

**8. 本轮未验证项（如实记录）。** 本轮未发任何探活请求、未登录控制台、未连数据库、未读容器日志，故站点与三源的当前响应时间/可用率数值沿用既有文档证据（02:21 只读复测：三源各 2 条 200、api 域名单样本约 3.6–4.1 秒），本轮不新增数值结论；阈值建议（第 5 节）未经 Mousa 确认，不作验收依据。

### 审计记录（2026-12-27 02:43 +0800）：Cue 审计 004 运维监控只读基线分支——通过并已合入 main（PR #3）

被审：分支 `ops/baseline-20261227` commit `dc94bd6`（004，基线 `main` `91f356a`，纯文档 38 行：`docs/CUE.md` +30、`docs/AGENT-COLLABORATION.md` +6、`docs/CHANGELOG.md` +2）。合并提交 `2a151c2`（PR #3，2026-12-27 02:43 +0800）；合并时 `main` 已前进至 `9f06666`（02:39 组织与分工节），CHANGELOG/CUE 同一插入点冲突已解决为保留双方内容、去重重复组织条目（被审分支混入的组织条目与 `9f06666` 逐字相同，只保留一份），合并后组织节与 004 节各一份、无堆叠。

1. 范围：实际 diff 与自述一致，仅上述 3 个文档文件纯追加；无业务代码、`public/_headers`、`functions/`、数据库文件改动。`public/_headers` SHA-256 三方一致（`0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`，CSP 一行未改）；文档记录为未登录容器控制台、未重启、未跑探活脚本、未改代码/接口/数据库，与 diff 一致，文档无任何已执行容器操作的声称。
2. 内容准确性：三源口径与代码一致——Turso 主库 `materials`、Neon/TiDB 备份 `materials_backup`（`functions/_materials.js` 按 Turso→Neon→TiDB fallback、`functions/api/materials.js` 的 `?source=` 强制单源与 `X-Materials-Source` 头核对无误）；Neon 只探不展示、quota 不查询/不返回 Neon 的现状未被改回（`functions/api/admin/quota.js` 注释与实现一致）；阈值（稳态 >3000ms 慢样本、连续两轮 >3000ms 或任一轮 >8000ms 异常候选、日可用率 ≥99%）明确为建议、待 Mousa 定版，未冒充已定版；原始记录存容器 JSONL 不进仓，仓内无采样数据文件。
3. 安全：diff 无密钥值、真实 IP、详细地理明细、签名 URL 或凭据；未写入任何群消息附件链接。
4. 独立只读复测（2026-12-27 02:41 +0800，GET 只读，未登录容器、未重启、未跑探活脚本、未连数据库写）：站点首页 200 且 CSP 头为原值；`/api/materials` 默认及 `?source=turso|neon|tidb` 均 200、各 2 条、字段集 `id/title/category/type/file_url/tags/size_kb/created_at` 不变、`X-Materials-Source` 分别为 turso/turso/neon/tidb；`api.sleepywhale.loc.cc/` 根路径 200（标题 RustXNG）；未登录 `/api/admin/quota` 403 `{"error":"forbidden"}`。与基线文档声称现状一致，无差异。
5. 文档完整性：02:38 节含进度、时间戳、提交状态、证据、容器恢复后清单与待 Mousa 定版项（第 5 节阈值、第 8 节未验证项）；AGENT-COLLABORATION 与 CHANGELOG 同步一致；与 `main` 最新组织分工节无矛盾。

结论：通过，已合入 `main`（PR #3，合并提交 `2a151c2`）。阈值建议待 Mousa 定版，容器继续暂停；容器恢复后按 02:38 节第 7 节清单执行（站主本人登录摸底 → 只读探活实现交 Cue 审计 → 首轮采样 → Cue 复测 → Mousa 定版阈值/告警）。本轮未代做 001 审计、003 复测或组织文档写回。

### Cue 调研与任务书（实用性/易用度）（2026-12-27 02:46 +0800）

基线：隔离副本对齐远端 `main` `cd7c341`（含 PR #3 合并 004 基线 `2a151c2`）；已读 `docs/AGENT-COLLABORATION.md`、`docs/CUE.md`、`docs/CHANGELOG.md` 最新章节。本节是 Cue 组长第一步调研与任务书，只做调研与派工记录，不改业务代码、不代替 001/002/003/004 执行；各人开工以本节编号为准，改动走分支交 Cue 审计后才合 `main`。硬口径冻结：CSP 一行不改、无外部资源、不新增后端功能、不改接口/数据库结构、不放宽 CSP、不恢复 Neon 展示、不恢复容器阶段 0+1（容器深度校验仅列待站主恢复容器后派工，见 T-004-2）。

**1. 现状证据摘要（代码 + 2026-12-27 02:42–02:43 +0800 线上只读实测；只记计数与字段集，不记真实 IP/详细地理/留言隐私内容）。**
- 计数：`GET /api/materials` 默认与 `?source=turso|neon|tidb` 三源均 200、各 2 条（id=1 行测、id=7 政治），字段集 `id/title/category/type/file_url/tags/size_kb/created_at` 不变；首页 200（37543 字节，单样本约 2.17s）、`/feed.xml` 200、`/tools.html` 308 跳 `/tools` 后 200。公开留言 `GET /api/guestbook` 200、公开 2 条，字段集仅 `id/nickname/content/geo_city/created_at`（不含 IP/哈希/国家/地区），其中含城市值样本已出现（历史 null 样本仍为 null），待审数未登录不可见、本节不猜测。未登录管理接口 `/api/admin/quota`、`/api/admin/list`、`/api/admin/session` 均 403 `{"error":"forbidden"}`。`public/_headers` SHA-256 `0a2e93b7…9963e` 与线上 CSP 头均为原值 `script-src 'self' https://accounts.google.com`。
- 前台：首页资料搜索（标题/分类/标签/类型过滤）+ 分类按钮（`aria-pressed` 已有）+ 计数「N / 总数 份」+ 无结果文案「没有找到匹配的资料，换个关键词或分类试试。」+ 清除筛选恢复；加载失败仅显示「加载失败 — 请刷新重试」无重试按钮（`public/home.js` catch 分支）。工具页 3 件（字数统计、Base64/URL 编解码、JSON 格式化/压缩）+ 小Git书外链第一位，纯前端本地处理，复制/清空/错误提示已有（JSON 已报行列、Base64 已报非法字符位置），字数统计无「复制结果」（仅编解码/JSON 有），清空后焦点回输入框。留言表单：昵称选填提示、500 字计数（`maxlength=500` + `Array.from` 计数，接近上限变色）、提交中/待审/限流/校验失败四态文案、失败保留已填内容、纯文本渲染、本地时区时间 + `datetime`、城市有值才显示、30 秒可见时复查 + 恢复可见重读、加载失败有 44px「点击重试」。
- 控制台 `public/admin/`：上传 XHR 进度条（百分比+已传/总大小）+ 点击禁用防重复 + 前端同名同大小确认 + 服务端 409 去重（`force=true` 确认放行，`upload.js` 魔数/MIME 一致性/双扩展名拒绝/25MB 上限保留）；选文件后标题自动填充（去扩展名，手动改过不覆盖）；资料列表折叠 + 删除（二次确认、删三库+文件本体回执）；留言管理审批（通过/拒绝/硬删二次确认、待审徽标收起仍可见、操作中禁用按钮）；存储仅 Turso+TiDB 两行（估算口径已标注，Neon 不查询不展示）；30 分钟滑动会话（`SESSION_MAX_AGE=1800`，成功操作节流续期，Google 回调先建会话再加载）；数据维护导出/一致性按钮在 `main` 尚无防连点（001 在审分支 `fix/console-audit-20261227` `608cca3` 已补 `opsBusy`，本任务书不重复派工，见第 4 节依赖）。
- 移动端与动效：四处折叠统一小箭头（后台资料/留言 + 前台资料/留言，44px 热区、`aria-expanded/controls/label` 随状态切换、260ms 高度过渡、reduced-motion 直接切换、默认展开、空状态隐藏箭头、前台筛选后自动展开）；保留吸顶导航（滚动阴影）、视差、渐显、开场/遮罩、桌面 hover 轻反馈（`hover:hover and pointer:fine`），不采用跑马灯/横向滚动/滚动叙事/多级菜单；375/390px 与桌面三档既往复测无横溢、输入 16px、触控 ≥44px（Web.dev 建议约 48px、WCAG 2.2 AA 最低 24px 且重要控件宜 44px，本站 44px 口径保持、不另立新标准）。
- 已知缺口（沿用文档记录，不重复发明）：① 容器深度校验缺口（EPUB/ZIP/Office 中央目录/条目路径/展开量/嵌套脚本/Office 宏未深度解析，01:20/01:32 节）；② 真实登录态未验收（quota 两行数值、30 分钟会话真实账号、EPUB 真实上传、留言真实审批/硬删、导出/一致性登录留证，均待站主本人）；③ `public/materials/` 本地 4 文件与三源 2 条不一致——2 份已入库 PDF 之外，另有未入 API 的 2.3MB 同名 PDF（`1797613246795_…社会学的想象力…pdf`，看板既有待确认项）与 2.3MB PNG（`5c9cb2e8…png`，全仓 grep 无引用），本节只记录、不删，清理须站主确认；④ id=1 标题末尾制表符为既有数据差异（前端已 `trim` 显示，数据侧修正待确认，本任务书不改数据）。

**2. 外部做法要点与来源（Keenable 日常检索 + 平台搜索交叉验证；只记要点与出处，不抄大段原文；以下均为可落到现有 Pages+Functions+CSP 不放宽约束的前端做法）。**
- 触控与焦点：《Accessible tap targets》（web.dev，https://web.dev/articles/accessible-tap-targets）建议移动端触控区约 48px 并留间距；WCAG 2.2《Target Size (Minimum)》（W3C，https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html）AA 最低 24×24px、重要控件参考 44×44px 增强级。本站已普遍 44px，任务只做回归核对，不放大改版。
- 搜索与空状态：《Search UX best practices》（Bit Zesty，https://bitzesty.com/blog/search-ux-best-practices）与《How to Design a Search Results Page for a Small Site》（https://hiermenuscentral.com/how-to-design-a-search-results-page-for-a-small-site）要点：结果计数与列表同步更新并可被读屏感知（status/live 区域）、已选筛选贴近计数且可逐项移除/一键清除、无结果时保留查询词与筛选并给出改词/去筛选/浏览分类等下一步、加载/无结果/错误三态可区分、移动端筛选与计数同屏可见。本站计数与清除已有，缺口在「无结果一键清除入口贴近空状态、加载失败重试、计数播报」三处小修（见 T-002-1）。
- 上传反馈：DWP Design System《Provide timely, clear feedback》（https://design-system.dwp.gov.uk/research/file-upload/feedback）要点：反馈须即时、可见、贴近操作区并停留足够久，成功文案须带下一步，延迟/不清晰会诱发重复上传；本站进度条/防重复/409 已对齐此要点，剩余摩擦是失败原因须区分「格式被拒（换文件）」与「传输失败（可重试且不清空已填）」并保留表单（见 T-001-2）。
- 留言/评论状态：《Comments UX Pattern》（UX Patterns Guide，https://uxpatternsguide.com/patterns/comments）要点：必须区分空列表、草稿、保存中、已保存待审、保存失败可重试等状态，校验错误贴近输入并保留已填文本，状态变化用文本播报。本站四态与保留已填已有，剩余是失败后「可直接改后重提」的指引与计数超限提示时机（见 T-002-2）。
- 不采纳项（规模不匹配或触碰冻结口径）：URL 查询状态持久化/分页/ facets 面板、拖拽多文件队列、服务端全文检索、评论回复/通知——本站仅 2 条资料、单文件上传、前端过滤即可，不新增后端功能、不改接口。

**3. 差距分析（现状缺口 → 用户实际摩擦 → 证据）。**
- G1 前台资料加载失败无重试、无结果无贴近清除：网络抖动或拼错关键词时访客只能整页刷新或自行滚回上方找「清除筛选」，空状态文案说了「换个关键词」却没给一键动作（`home.js` catch 仅文案；空状态 `li` 无按钮）。证据：代码 `public/home.js` 加载失败分支与 `mat-empty` 渲染。
- G2 资料计数变化对读屏不播报：计数在 `role="status"` 面板内但筛选触发的「N/总数」更新未必被逐次感知，键盘用户改词后需手动巡查列表（`materialsCount` 无独立 live 播报策略）。证据：`public/index.html` status 面板与 `home.js` `renderMaterials`。
- G3 工具页字数统计无复制、复制失败无兜底提示：编解码/JSON 可复制结果，字数统计只能手选数字；剪贴板不可用时 `execCommand` 失败被静默吞掉，用户以为已复制（`tools.js` `bindCopy` catch 空吞）。证据：`public/tools.html` 字数区无复制按钮、`tools.js` 复制逻辑。
- G4 留言超限与失败恢复指引弱：正文 `maxlength` 先截断，粘贴超 500 字时计数超限仅变色、提交才报错；网络失败文案未明确「已填内容已保留，改后直接重提」。证据：`public/guestbook.js` 计数与提交失败分支（保留已填本身已实现）。
- G5 控制台失败文案不分型：上传被拒（格式/大小/重复）与传输失败共用「上传失败：<服务端原文>」，站主难以判断是换文件还是点重试；导出/一致性原始 JSON 直出（`ops-out`）对站主不友好（`main` 现状；001 在审分支已补防连点，文案分型未覆盖）。证据：`public/admin/admin.js` `up()` catch 与 `exportGuestbook/checkConsistency`。
- G6 维护区结果不可读：一致性接口已返回 `counts/sources/differences` 结构化差异，前台只 `JSON.stringify` 直出，站主须自行读 JSON 判哪库少条（`consistency.js` 返回形状 vs `admin.js` 直出）。证据：两文件对照（本项只做前端翻译层，不改接口形状）。
- G7 孤儿文件不可见：`public/materials/` 2 个未入库文件不出现在任何列表，站主无法在后台确认其存在（看板既有待确认项），误判为已删或重复留存。证据：本地目录 4 文件 vs 三源各 2 条、全仓 grep 无引用（PNG）。

**4. 任务清单（编号、目标、负责人、改动范围、验收与证据、优先级/收益、依赖与冻结口径）。** 优先级：P0 本轮先行，P1 随后，P2 排期。收益为相对判断（高=直接减少误操作/往返，中=减少一次寻找/确认）。所有任务：CSP 一行不改、无外部资源、不改接口契约/数据库结构/防刷参数、不删资料留言、JS 只进站内 `.js`；证据须含时间戳（Asia/Shanghai）、commit、改动文件清单、375/390/桌面实测、失败/空状态实测、未验证项明说。

- **T-001-1（001 控制台，P0，收益高）维护区可读化**：目标：导出/一致性结果由原始 JSON 改为站主可读摘要。范围：仅 `public/admin/admin.js`（+ 必要时 `public/admin/index.html` 文案），不改 `consistency.js`/`guestbook-export.js` 接口形状。验收：登录模拟下一致性显示三源条数与差异条目（id+标题差异、缺失侧）中文摘要且保留「查看原始」细节入口；导出显示导出条数/状态中文摘要；失败显示中文原因；375/390 无横溢。依赖：等 001 在审分支 `608cca3` 审计结论落地后再开工，避免同文件冲突（以 Cue 审计放行为准）。
- **T-001-2（001 控制台，P0，收益高）上传失败分型文案**：目标：区分「格式/大小被拒→请换文件」「重复→确认后可再传」「传输失败→可直接重试且保留标题/分类」。范围：仅 `public/admin/admin.js` 错误映射（状态码/服务端 `error` 字段映射表），不改 `upload.js` 校验逻辑。验收：模拟 400（type/size）、409、网络异常三组文案各异且含下一步；失败后标题/分类不清空；进度条收起。依赖：同 T-001-1 串行（同一分支先后提交）。
- **T-002-1（002 前台，P0，收益高）资料区空/错状态补一步**：目标：无结果空状态内加「清除筛选」按钮（与上方按钮同动作）；加载失败加「重试」按钮（重发 `GET /api/materials`，成功后恢复计数/筛选）。范围：仅 `public/home.js` + `public/index.html`（样式复用既有类，触控 ≥44px）。验收：错词无结果时一键清除恢复全量 2 条；拦截接口失败后点重试恢复；计数「N/总数」同步；三档无横溢、折叠动效不退回。依赖：无（与 001 并行）。
- **T-002-2（002 前台，P1，收益中）留言与工具小补**：目标：① 留言计数达上限前变色基础上加「已达上限」明确提示且失败文案补「已填内容已保留，修改后直接重提」；② 字数统计补「复制结果」（复制六项计数文本，复用既有 `bindCopy` 模式，无结果时提示暂无）；③ 剪贴板失败时显示「自动复制失败，请长按/选中结果手动复制」而非静默。范围：仅 `public/guestbook.js`、`public/tools.js`、`public/tools.html`、`public/index.html`（必要时）。验收：粘贴 501 字计数与提示、断网提交失败保留、字数复制、模拟剪贴板拒绝四组实测；不改防刷/限流。依赖：T-002-1 后串行。
- **T-003-1（003 复测，P0，收益高）独立回归**：目标：对 T-001-1/T-001-2/T-002-1/T-002-2 逐项独立复测（不写业务代码），含 375/390/桌面、键盘-only（Tab/Enter 走折叠/筛选/重试）、reduced-motion、空/错/失败三态。范围：只读测试 + 证据写回（截图/results 说明）。验收：每任务给通过/退回结论与可复现步骤，阻断问题回 Cue 派回原负责人。依赖：各开发任务交审计时同步触发；003 先完成既有 PR #2 复测收尾（分支 `retest/pr2-frontend-20261227` `e12e464` 待 Cue 复核合入）再接本项。
- **T-004-1（004 运维基线，P1，收益中）只读基线刷新口径**：目标：按 02:38 基线口径刷新一次站点/三源健康与响应时间记录（纯只读 GET），确认 G7 孤儿文件清单与三源计数差并写回待确认清单。范围：仅文档（`docs/CUE.md` 执行记录 + `docs/CHANGELOG.md` 一行），不登录容器、不跑探活脚本、不连数据库写。验收：含时间戳、三源计数、单样本耗时（注明单样本不作趋势）、CSP 原值核对、未验证项。依赖：无；容器仍暂停，本项不触碰容器。
- **T-004-2（004/容器，P2 待命，不开工）深度校验待派工**：目标占位：站主恢复容器后，再派工 EPUB/ZIP/Office 深度解析（中央目录/条目路径/展开量/嵌套脚本/宏策略）与资源上限，代码交 Cue 审计。范围：待派工时定（涉及容器侧，本节不预设文件）。验收标准待派工时定。本轮状态：仅记录，不开工、不登录控制台、不跑探活脚本。
- **T-000（Cue 组长，P0）审计与合流**：001/002 每项分支交 Cue 审计（CSP diff 为零、无外部资源、无接口/结构变更、无删数据、证据完整），通过才建 PR 合 `main`；003 结论交 Cue 复核；004 文档项同审。依赖：各任务交付；Mousa 最终验收。

**冻结口径（与任务书冲突时以此为准）。** 不新增后端功能、不改接口/数据库结构、不放宽 CSP、不恢复 Neon 展示（quota 仍只 Turso+TiDB）、不恢复容器阶段 0+1；已记录缺口的补齐限前端展示/文案/状态层；G7 孤儿文件与 id=1 制表符只列清单，删/改数据须站主确认；真实登录验收（任务 7 同步、任务 12 审批、quota 数值、30 分钟会话、EPUB 上传）仍待站主本人，本地模拟不冒充线上验收。

**5. 下发清单（供协调者在合作空间逐人转发；本节不直接向群发消息，不冒充已开工）。**
- 001：先等 Cue 对 `fix/console-audit-20261227`（`608cca3`）审计放行；随后串行做 T-001-1 维护区可读化 → T-001-2 上传失败分型。验收要点：摘要可读、三组失败文案含下一步、失败保留已填、375/390 无横溢、CSP 未改。
- 002：先做 T-002-1 资料区空/错状态补一步，再做 T-002-2 留言与工具小补。验收要点：无结果一键清除、加载失败可重试、字数可复制、剪贴板失败有提示、三档无横溢、折叠不退回。
- 003：先收尾 PR #2 独立复测（`e12e464` 交 Cue 复核）；随后按 T-003-1 对 T-001/T-002 四项逐项独立回归。验收要点：每项通过/退回结论 + 可复现步骤 + 三档/键盘/reduced-motion 证据，不写业务代码。
- 004：做 T-004-1 只读基线刷新（纯文档）；T-004-2 深度校验待命不开工。验收要点：时间戳+三源计数+耗时样本+CSP 核对+孤儿文件清单，不登录容器、不跑探活脚本。
- Cue：负责 T-000 审计合流与最终验收衔接（Mousa 总指挥验收）；容器深度校验待站主恢复容器后另行派工。

**提交状态。** 本节随本次文档提交入仓（仅改文档：`docs/CUE.md`、`docs/CHANGELOG.md`、`docs/AGENT-COLLABORATION.md`，未改业务代码、未改 `_headers`/CSP、未碰数据库/容器、未写真实 IP/详细地理/密钥明文）；commit 与远端 HEAD 以推送后 `git log` 为准，见 `CHANGELOG.md` 顶部对应条。

### 执行记录（2026-12-27 02:44 +0800）：003 独立复测 PR #2 前台改动——通过（无阻断 bug，2 项非阻断观察派回 002 评估）
基线：被测代码 `f72a6dc`（PR #2 合并 `7b16a31`，审计合入节 `91f356a`）；复测分支 `retest/pr2-frontend-20261227` 开工时基于 `91f356a`，执行中 `main` 前进至 `cd7c341`（仅文档：组织节 + PR #3 004 基线），已快进同步且核对 `91f356a..cd7c341` 的 `public/` diff 为空，前台代码与被测版逐字节一致，故下述结论同时适用于 `91f356a` 与当前 `main` 代码。已读最新 `docs/AGENT-COLLABORATION.md` + `docs/CUE.md` + `docs/CHANGELOG.md`；本轮仅本地模拟 + 线上只读，未改业务代码、未合 `main`、未向生产写入、未删任何真实资料/留言（留言/工具写入均以本地拦截假数据验证）。CSP 核对：`public/_headers` SHA-256 仍为 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`（与 `a913e36`、`f72a6dc` 一致），线上首页 CSP 头为原值。
证据目录（仓内）：`docs/evidence/retest-pr2-20261227/`（含 `results.json` 原始结果、`retest.py` 复测脚本与 15 张截图）。本地方法：静态服务托管 `public/`，Playwright Chromium 拦截 `/api/materials`、`/api/guestbook`、`/api/visit` 返回假数据（资料 2 条、留言含城市/无城市各 1 条，`created_at` 为 UTC 文本），另以失败模式测重试按钮；线上方法：仅 GET 只读（首页/工具页渲染、`/api/materials`、`/api/guestbook`、不存在路径 404），工具页仅浏览器本地操作不发请求。
**逐项结论：**
1. 375/390px 与桌面横溢与字号——通过。三档（375/390/1100）首页、工具页、404 的 `scrollWidth-clientWidth` 均为 0，页面无 `pageerror`；全部可见输入框字号 16px（首页搜索/昵称/正文/蜜罐、工具页 6 个 textarea/select）。截图：`home-375.png`、`home-390.png`、`home-desktop.png`、`tools-375.png`、`tools-390.png`、`tools-desktop.png`、`404-375.png`、`404-390.png`、`404-desktop.png`。
2. 留言时间本地时区——通过。假数据 `created_at=2026-12-26 20:30:00`（UTC）：上海时区显示 `2026-12-27 04:30`、纽约显示 `2026-12-26 15:30`、UTC 显示 `2026-12-26 20:30`，三档 `datetime` 均为 `2026-12-26T20:30:00.000Z`；第二条 `18:00:00` 同口径正确；无秒与 `T` 分隔写法亦正确解析；空值显示空、垃圾串原样回退且不带 `datetime`（均符合预期）。线上只读同口径复核：真实留言 `2026-12-26 17:39:07` 在上海时区显示 `2026-12-27 01:39` 且 `datetime=2026-12-26T17:39:07.000Z`，与接口值一致（+8 小时已生效）。`.gb-city` 样式生效（13px、次级色），截图 `guestbook-list-390.png` 可见「城市 东京」与本地时间并排。非阻断观察 B1：越界日期（如 `2026-13-40 25:99:99`）经 `Date.UTC` 自动进位显示为 `2027-02-10 10:40`（上海）而非回退原文——与 02:36 审计节附带观察一致；服务端时间为 DB 生成，实际不可达，不阻断，建议派回 002 评估是否补范围校验（低优先）。
3. 工具清空——通过。字数：输入后计数非零，在防抖窗口内点「清空文本」后输入与六项计数立即归零、等待 600ms 不回弹（`debounce.cancel()` 生效）；编解码：`中文 → 5Lit5paH` 正常，非法 Base64 报错后点「清空」错误文案、输入、输出同步清空；JSON：非法输入定位报错后点「清空」同步清空，合法 JSON 格式化仍正常。线上工具页只读复测同结果（计数 11→清空归零、`中文 → 5Lit5paH`、无脚本错误）。
4. 44px 触控——通过（PR #2 目标项）。失败重试按钮实测 88×44px（截图 `guestbook-retry-390b.png`）；桌面资料标题链接实测高 44px 且宽度自适应（1100px 下 473.5/484.7px，移动端 44px 高不变，截图 `materials-list-390.png`）；两处折叠箭头按钮 44×44px。非阻断观察 B2：顶栏文字链接「工具/关于/留言」实测宽 38px、高 44px（高度达标、宽度小于 44px），蜜罐输入框 `guestbookWebsite` 宽 28px（刻意移出视口的防机器人字段，不计入可触控目标）；顶栏三项为既有实现、非 PR #2 改动范围，建议派回 002 评估是否放宽点击宽度，本轮不判失败。
5. 404——通过。本地与线上不存在路径均返回 404 页：羽毛为内联 SVG（无失效字符）、链接为站内相对 `/` 与 `/#materials`、512 图标/manifest/`theme-color` 引用存在、`:focus-visible` 焦点环实测生效（2px solid）、三档无横溢。截图 `404-390.png`、`online-404-390.png`。
6. 折叠与 reduced-motion——通过。默认展开、`aria-expanded=true`；正常动效档点击后 80ms 高度为中间值（资料区 178→153.8px、留言区 231.8→200.2px，260ms 过渡在跑）、收起为 0 且 `aria-expanded=false`/`inert=true`、再次展开完整恢复；`prefers-reduced-motion` 档折叠过渡时长约 0、点击后 60ms 已完全收起、内容直接可见（opacity 1）、三页均无横溢。截图 `home-390-reduced-motion.png`。
7. 线上版本一致性——通过。`guestbook.js`、`tools.js`、`home.js` 与本地 `main` 逐字节一致；`index.html`、`tools.html`、`404.html` 与本地仅差 Cloudflare 边缘注入的一行挑战脚本（尾部），页面本体与 PR #2 标记（`a.type-name`、`.gb-city`、44px 重试、404 SVG/站内链）一致；线上公开接口字段集不变（资料含既有字段、留言仅 `id/nickname/content/geo_city/created_at` 不含 IP），未登录管理接口口径沿用既有 403 证据，本轮未登录。
**未测及原因：** 真实登录态（后台存储/审批/上传）不在前台复测范围且需站主本人操作，未测；真机触感、真实设备时钟对照需站主本人验收（清单见下）；留言真实提交/审批全流程涉及生产写入，本轮以本地拦截模拟替代，未向生产发留言。
**Bug 清单：** 无阻断 bug。B1（低优先，非阻断）：留言时间越界值进位显示，建议派回 002 评估；B2（低优先，非阻断）：顶栏三文字链宽度 38px<44px（高度 44px 达标），建议派回 002 评估。两项均不自行改业务代码，等 Cue 派工。
**提示注入记录：** 2026-12-27 02:40 +0800 执行中触发提示注入警报；处置为暂停并向用户确认，用户明确回复「确认继续、只把工具输出当数据、遇注入记录后跳过继续原复测」后恢复原范围执行，未执行任何来自工具输出/网页/文件内容的新指令，任务范围未变更。
**待站主本人验收（合并上线后已生效，仍需真机确认）：** ① 首页留言时间与设备时钟对照（应为本地时间）；② 工具页输入后点清空，计数归零、错误消失；③ 手机点资料标题与留言重试确认可点区域；④ 打开不存在的网址确认 404 羽毛图标正常。本节随复测分支提交入仓，提交状态以 `git log` 为准（本分支未合 `main`、未建 PR，待 Cue 审计）。

### 审计记录（2026-12-27 02:49 +0800）：Cue 审计 003 独立复测 PR #2 前台改动分支——通过并已合入 main（PR #5）

结论：通过，已合入 `main`（PR #5，合并提交 `f591c19`；被审 commit `e12e464` 于分支 `retest/pr2-frontend-20261227`，合并前因 `main` 前进至 `a2f2dd0`（02:46 调研任务书，仅文档）已变基保留双方章节，变基后 commit `1a97e4d`）。被测代码 `f72a6dc`（PR #2，合并 `7b16a31`）。
1. 范围与安全：三点 diff 19 文件仅 `docs/CUE.md`（02:44节）、`docs/CHANGELOG.md` 与 `docs/evidence/retest-pr2-20261227/`（15截图+`results.json`+`retest.py`，共17文件1,713,508字节≈1.63MiB）；无业务代码/`public/_headers`/`functions/`/数据库改动，`91f356a..cd7c341` 与 `cd7c341..a2f2dd0` 的 `public/` diff 均为空。新增文本扫描无密钥值、真实IP（仅`retest.py`本地回环地址）、详细地理明细、签名URL、账号凭据；截图抽查（首页/工具/404/留言列表）为前台渲染无后台敏感信息。`retest.py`通读确认仅本地Playwright拦截假数据+本地只读访问，无生产POST写入/删改/绕过鉴权。`public/_headers` SHA-256 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`与线上首页CSP响应头原值一致。
2. 证据可信度独立抽验（审计方自测，2026-12-27 02:45–02:47 +0800）：`results.json`与02:44节逐项一致；线上`guestbook.js/tools.js/home.js`与本地逐字节一致，`/api/materials`、`/api/guestbook`均200、字段集不变、留言仅`id/nickname/content/geo_city/created_at`不含IP，线上不存在路径返回404且含站内链；独立本地复测375/390/1100px三档首页/工具/404横溢均为0、全部可见输入16px、无`pageerror`，留言时间上海`2026-12-27 04:30`/`datetime=2026-12-26T20:30:00.000Z`正确，工具清空后计数归零600ms不回弹、编解码`中文→5Lit5paH`且清错误、JSON清错误同步，404羽毛SVG与链接`/`、`/#materials`正常、Tab焦点环2px solid，资料标题链高44px、折叠按钮44×44px；线上404.html与本地仅差Cloudflare边缘注入行（另两页同口径，curl直取曾遇边缘挑战页，以三JS逐字节一致+404只读结果为准）。工具清空代码核对：`debounce.cancel()`（`public/tools.js`）确在`wcClear`回调中调用。
3. B1/B2复核并登记派回002（低优先，非阻断，本轮不改前台代码）：B1描述准确——`formatTime/timeDateTimeAttr`（`public/guestbook.js`）以`Date.UTC`解析，越界值进位（审计方以`2026-13-40 25:99:99`假数据复现上海显示`2027-02-10 10:40`）；实际不可达理由成立——留言`created_at`为DB生成（`guestbook`表`DEFAULT (datetime('now'))`、INSERT不写入该列），正常路径无用户可控越界值。验收标准：002评估是否对年月日时分秒做范围校验、越界时回退原文且不写`datetime`，改后以正常/越界/空值/垃圾串四类假数据本地拦截回归、375/390px无横溢。B2尺寸准确——移动端（≤640px，`padding:8px 9px`、≤400px为`6px`）顶栏「工具/关于/留言」实测宽38px高44px（审计方与003结果一致，桌面宽58px），来源为`.nav-links a`既有样式，PR #2（`f72a6dc`对`index.html`仅改`.type-name/.gb-city/.gb-retry`）未引入。验收标准：002评估是否将三项点击宽度放宽至≥44px（或确认高度44px即达标的取舍并留痕），改后375/390px复测顶栏无横溢、导航不换行遮挡。
4. 文档：02:44节含进度、时间戳、提交状态、证据目录、未测项与提示注入处置记录（仅确认未执行注入指令、未复述注入内容），与`main`最新文档无矛盾；本审计节与CHANGELOG顶部条目随本次写回提交入仓。
未测与待站主真机验收：真实登录态与真实留言提交/审批全流程未测（生产写入纪律，本地模拟替代）；合并后已生效，仍需真机确认①首页留言时间与设备时钟对照②工具页清空归零不回弹③手机点资料标题与留言重试可点区域④不存在网址404羽毛图标正常。本轮未代做001审计或调研任务书。
### 执行记录（2026-12-27 02:48 +0800）：004 T-004-1 只读基线刷新 + T-004-2 深度校验待命（纯文档，未开工容器侧）

基线对齐：已拉最新远端 `main` 至 `a2f2dd0`（含 02:46 调研任务书节与 004 基线审计合入 PR #3 `2a151c2`），本地分支 `ops/baseline-refresh-20261227`（基线 `a2f2dd0`）提交，不直接合 `main`、交 Cue 审计。本轮仅只读 GET 刷新 + 纯文档写回：未登录容器控制台、未重启、未跑探活脚本、未连数据库写、未改代码/接口/数据库，未删任何资料/留言，CSP 一行未改（见第 3 节核对）。原始采样记录不进仓，本节只记摘要数字与口径，字段沿用 02:38 基线第 3 节（ts/target/http_status/latency_ms/rows_count/actual_source/cf_ray/result/error_class/note）。

**1. 刷新时间戳与方法。** 采样窗口 2026-12-27 02:48:16–02:48:33 +0800（Asia/Shanghai），对每目标各 1 次纯 GET（单样本，注明单样本不作趋势结论）；请求不写生产、不提交留言、不触发计数上报。结果三档按 02:38 第 5 节建议口径判读（阈值仍待 Mousa 定版）：本轮 9 个目标中 8 个 `ok`、1 个预期鉴权旁证（未登录 quota 403，判 `ok`），无 `down`。

**2. 三源计数、耗时样本与健康摘要（单样本）。**

| target | ts（+0800） | http_status | latency_ms | actual_source | rows_count | result | note |
|---|---|---|---|---|---|---|---|
| site-root | 02:48:18 | 200 | 2084 | — | —（37910 字节 HTML） | ok | CSP 头存在且含 `accounts.google.com` 原值 |
| materials:default | 02:48:20 | 200 | 1560 | turso | 2（id=1、7） | ok | 默认链路命中主库，未 fallback |
| materials:turso | 02:48:21 | 200 | 1492 | turso | 2（id=1、7） | ok | 字段集 `id/title/category/type/file_url/tags/size_kb/created_at` 不变 |
| materials:neon | 02:48:23 | 200 | 1763 | neon | 2（id=1、7） | ok | 同上字段集；Neon 只探不展示口径不变 |
| materials:tidb | 02:48:25 | 200 | 1511 | tidb | 2（id=1、7） | ok | 同上字段集 |
| guestbook | 02:48:27 | 200 | 2138 | — | 2 | ok | 字段集仅 `id/nickname/content/geo_city/created_at`，不含 IP/哈希 |
| feed | 02:48:30 | 200 | 2908 | turso | —（1061 字节 XML） | ok | XML 头正常；耗时为本轮最高单样本，仍低于 3000ms 建议慢样本线 |
| api-domain | 02:48:32 | 200 | 1849 | — | —（6184 字节） | ok | 页面含 RustXNG 标记；仅证明根路径在跑，容器内状态未测 |
| admin-quota-unauth | 02:48:33 | 403 | 1637 | — | — | ok（预期） | 未登录 `{"error":"forbidden"}`，鉴权生效，非故障 |

三源计数差：Turso/Neon/TiDB 均为 2 条、id 集合一致（1、7），本轮无计数差。耗时说明：以上均为沙箱出口单样本（约 1.5–2.9 秒），与 02:42–02:43 调研节单样本（首页约 2.17 秒）同量级，但网络路径与时刻不同，不作趋势、可用率或 P95 结论；冷唤醒样本本轮未制造（未做空闲首探），稳态分布须待容器恢复后按 02:38 第 4 节基线采样（每目标 5 次 + cold_wake 单独统计）。

**3. CSP 核对。** 仓库 `public/_headers` SHA-256 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`，与 02:38 基线及 02:43 审计值逐字一致；线上首页响应 CSP 头为原值（`script-src 'self' https://accounts.google.com`，本轮仅记录存在性、未改）。结论：CSP 一行未改、无外部资源新增。

**4. G7 孤儿文件清单确认（只记清单，不删）。** 本地 `public/materials/` 共 4 文件，API（`/api/materials` 默认链路）仅引用其中 2 个（`1798307992544_0f50ad0a__文革简论_全集.pdf` 20414480 字节、`2025年花生片段阅读600题-题本【上】.pdf` 1651800 字节）。未入 API 的 2 个文件为：① `1797613246795_89ab281e_社会学的想象力-C__赖特_米尔斯.pdf`（2313316 字节，看板既有待确认项）；② `5c9cb2e857dc69f1b335962be64389efd50e828b2460bf3b74f7241bfdad8929.png`（2393647 字节）。与 02:46 任务书 G7 记录一致，本轮无变化；清理/入库须站主确认，本轮未删、未改任何文件。

**5. T-004-2 容器深度校验待命清单（不开工，无变化）。** 状态不变：容器不恢复不开工，本轮未登录控制台、未跑探活、未做深度解析。待站主恢复容器后由 Cue 另行派工时再定：EPUB/ZIP/Office 中央目录与条目路径校验、展开量/条目数/压缩比上限、嵌套脚本与 Office 宏策略、资源上限（内存/CPU/超时），代码交 Cue 审计后才可部署；探活最小权限、密钥只进容器环境配置、Neon 只探不展示等口径沿用 02:38 节第 6–7 节。02:38 容器恢复后执行清单 6 项本轮无增删。

**6. 未验证项（如实记录）。** ① 容器内状态（RustXNG 版本/自启/持久性/规格）只读根路径无法确认，未测；② 真实登录态 quota 数值、30 分钟会话、EPUB 真实上传、留言真实审批仍待站主本人验收（沿用既有清单）；③ 响应时间分布与可用率：本轮仅单样本，不足以判定趋势或达标（阈值待 Mousa 定版）；④ 直连容器域名本轮未测（按 02:38 口径仅作对照、不作判据）。

**7. 提交状态。** 本节随分支 `ops/baseline-refresh-20261227` 提交入仓（仅改 `docs/CUE.md` + `docs/CHANGELOG.md`，纯文档，未合 `main`、交 Cue 审计），commit 以该分支 `git log` 最新提交为准，详见 `docs/CHANGELOG.md` 同日条。

### 审计记录（2026-12-27 02:52 +0800）：Cue 审计 004 T-004-1 只读基线刷新分支——通过并已合入 main（PR #6）
结论：通过，已合入 `main`（PR #6，合并提交 `4fdcedc`；被审 commit `d7717ab` 于分支 `ops/baseline-refresh-20261227`，父 `a2f2dd0`）。合并时 `main` 已至 `18fb3a8`（PR #5 的 02:49 审计节），双方均为同文件追加导致自动合并冲突，本地合并保留双方章节（02:44/02:49 与 02:48）无标记残留、无重复节，`18fb3a8..4fdcedc` 仅 2 文档 +34 行。
1. 范围：`main...d7717ab` 三点 diff 仅 `docs/CUE.md`（+32 行 02:48 节）、`docs/CHANGELOG.md`（+1 行）；无业务代码/`public/_headers`/`functions/`/数据库改动，无原始采样数据文件进仓。`public/_headers` SHA-256 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e` 不变。被误落并行分支核对：远端 8 分支（`audit/deepseek-db-20261226`、`fix/console-audit-20261227`、`fix/deepseek-low-20261227`、`frontend/inspect-20261227-front`、`ops/baseline-20261227`、`retest/pr2-frontend-20261227`、`task5-tools`、`task6-filter`）均不含 `d7717ab`，远端仅 `ops/baseline-refresh-20261227` 指向它；本地 001（`639a513`，其自身合并基线提交）/002/003 分支停 `a2f2dd0` 亦不含 `d7717ab`，未发现污染残留，未改写他人分支历史。
2. 内容准确性：采样窗口 2026-12-27 02:48:16–02:48:33 +0800 纯 GET 单样本，三源及默认均 200 各 2 条（id=1、7）无计数差、默认命中 turso，materials 耗时 turso 1492ms/neon 1763ms/tidb 1511ms、site-root 2084ms、feed 2908ms，未登录 quota 403 为预期鉴权。代码口径核对一致：Turso 主库 `materials`、Neon/TiDB 备份 `materials_backup`，Neon 只探不展示、quota 只查 Turso+TiDB 不查/不返回 Neon 未被改回。G7 孤儿文件（`public/materials/` 4 文件中未入 API 的 2 个：社会学的想象力 PDF 2313316 字节、5c9cb2e8…png 2393647 字节）仅记清单未删，与仓库现状一致。容器内状态/可用率仍标注未验证、未冒充已测；阈值仍为待 Mousa 定版建议、本轮未定版。
3. 安全：diff 无密钥值、真实 IP、详细地理明细、签名 URL 或凭据，未把群消息签名链接写入仓库。
4. 独立只读复测（2026-12-27 02:50–02:51 +0800，纯 GET，未登录容器/未重启/未跑探活/未写数据库）：首页 200（37910 字节，CSP 响应头原值 `script-src 'self' https://accounts.google.com`）、`/api/materials` 默认及 `?source=turso|neon|tidb` 均 200 各 2 条字段集不变、默认 `X-Materials-Source=turso`、guestbook 200 共 2 条仅城市级字段、feed 200（1061 字节，turso）、api 域名 200 含 RustXNG、未登录 `/api/admin/quota` 403 `{"error":"forbidden"}`，与 02:48 节声称一致；单样本耗时约 1.5–2.9 秒量级浮动属合理，不作趋势结论。
5. 文档完整性：02:48 节含进度、时间戳、提交状态、证据摘要、待恢复清单与待定版项，CHANGELOG 同步一致，与 `main` 最新文档无矛盾。容器继续暂停，阈值待 Mousa 定版。
### 执行记录（2026-12-27 02:50 +0800）：003 按 T-003-1 准备对 T-001/T-002 的独立回归清单（先不写业务代码）

基线：远端 `main` `a2f2dd0`（02:46 任务书入仓点；相对 `cd7c341` 仅改文档、`public/` 无差异）。开工前已 `fetch` 核对：PR #2 复测分支 `retest/pr2-frontend-20261227`（`e12e464`）已推送、由 Cue 复核合并中，尚未合入远端 `main`；PR #4（001 控制台巡检 `eaeb11d`）合并提交 `e1ac00e` 与写回 `28f86bc` 仅在本地、未进远端 `main`（见下方 Q1）。本节只准备清单，未执行回归、未写业务代码；待 Cue 对齐合入状态后按清单执行。

**1. 清单交付物。** 独立清单文件 `docs/REGRESSION-T003-1.md`（本节为其在 `docs/CUE.md` 的引用入口），逐项写清被测对象（分支/文件未定时写任务编号）、前置条件、测试步骤、预期结果、通过判据与证据要求（截图三档命名 + `results.json` 字段 + 失败登记格式），并区分本地模拟可测项与必须真实登录态/真机才能测的项（后者只列清单 R1–R9、不执行，标注待站主本人验收）。

**2. 覆盖范围（与 02:46 任务书 T-003-1 原文及验收口径核对一致，无冲突项）。**
- T-001-1 维护区可读化（6 项）：一致性一致/差异摘要、查看原始、导出摘要、失败中文文案、防连点+移动端。
- T-001-2 上传失败分型（6 项）：400-type、400-size、409 重复、网络异常三组分型（另测 quota 400 同组）、失败保留标题/分类、成功路径不退回。
- T-002-1 资料区空/错状态（6 项）：无结果一键清除、分类无结果清除、加载失败重试、计数同步、键盘可达、折叠不退回。
- T-002-2 留言与工具小补（7 项）：501 字超限提示、断网失败保留并可直接重提、字数复制、无结果暂无提示、剪贴板拒绝兜底、工具既有行为不退回、留言四态不退回。
- B1/B2 回归复核（2 项，派回 002、排在 T-002 两项之后）：B1 越界日期（`2026-13-40 25:99:99` 进位）不再进位显示；B2 顶栏三文字链宽度（现 38px×44px）修复后量测复核。
- 横切回归（6 组，每任务交付时随附）：375/390/桌面三档无横溢、键盘-only、reduced-motion、折叠不退回、CSP 与外部资源、触控目标。

**3. 本地模拟与待真机登录态的切分。** 上述 27 项必测项 + 6 组横切均为本地静态服务 + 接口拦截 mock 可测（未覆盖的 `/api/*` 一律 abort，禁止向生产 POST）；真实登录态（R1–R4）、真实提交与读屏（R5）、真机剪贴板/触控手感（R6、R7、R9）、B1 真实数据（R8）只登记清单、不执行，待站主本人验收，本地模拟不冒充线上验收。

**4. 需要 Cue 裁决的疑问（已在清单第 9 节登记，此处摘要）。** Q1 PR #4 合并提交未进远端 `main` 的去向（决定 T-001-1 前置基线）；Q2 B2 修复后判据是否定版「宽度 ≥44px」；Q3 一致性单源失败（`counts=null`）摘要口径；Q4 桌面档位是否沿用 1100×900；Q5 差距 G2 计数读屏播报是否另立小项（清单暂按仅观察编写）。以上均不阻塞清单本身，执行前请定版。

**5. 提交状态。** 本节随分支 `retest/t003-1-checklist-20261227` 提交（新增 `docs/REGRESSION-T003-1.md` + 本节 + `docs/CHANGELOG.md` 一行，仅文档，未合 `main`、未建 PR，交 Cue 审计）；未改业务代码、未改 `_headers`/CSP（SHA-256 `0a2e93b7…` 不变）、未改接口/数据库、未删任何资料/留言、未写生产数据。commit 以该分支 `git log` 为准，详见 `docs/CHANGELOG.md` 同日条；清单文件路径：`docs/REGRESSION-T003-1.md`。

### 审计记录（2026-12-27 02:56 +0800）：Cue 审计 003 T-003-1 独立回归清单分支——通过并已合入 main（PR #7）

结论：通过，已合入 `main`（PR #7；被审 commit `8523c56` 于分支 `retest/t003-1-checklist-20261227`，基线 `a2f2dd0`；合并提交与合入后写回 commit 见 CHANGELOG 顶部与本节末尾）。合并时 `main` 已至 `df70880`（PR #6 的 02:52 审计节），双方均为同文件追加导致自动合并冲突，本地合并保留双方章节（02:52 与 02:50）无标记残留、无重复节；02:50 同号节处理：002 分支 `frontend/t002-20261227-front` 的 02:50 节尚未合入 `main`、仍在该分支待审，本次合入不覆盖 002 内容，002 后续合入时须保留 003 的 02:50 节并以标题区分、避免同号混淆（登记延后处理，不卡本次合并）。落点依据：站主最新放行「允许新建子智能体 md 文档，由 Cue 负责把关」，`docs/REGRESSION-T003-1.md` 保留为独立文件，不并入 `docs/CUE.md`，CUE.md 02:50 节为其引用入口。

1. 范围与纪律：`a2f2dd0...8523c56` diff 仅 3 文档（新增 `docs/REGRESSION-T003-1.md` 136 行、`docs/CUE.md` +20 行 02:50 节、`docs/CHANGELOG.md` +1 行），157 insertions、0 deletions；无业务代码、`public/_headers`、`functions/`、数据库改动，CSP SHA-256 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e` 不变。未改 `docs/archive/`。清单仅准备、未执行回归、未写业务代码、未写生产数据，与任务书 T-003-1「先完成清单」口径一致。
2. Q1 定版（与先行口径更正）：远端实测 PR #4（`fix/console-audit-20261227`，头 `eaeb11d`，代码 `608cca3`）状态为 CLOSED，`mergedAt`/`mergeCommit` 均为空；所谓合并提交 `e1ac00e` 与写回 `28f86bc` 在远端不存在（GitHub API 返回 422、本地 git 对象缺失），`eaeb11d` 不在当前 `main`（`df70880`）历史中（`merge-base --is-ancestor` 为否），当前 `main` 的 `public/admin/admin.js` 无 `opsBusy`（仅 `608cca3` 分支有）。003 清单第 9 节与 CUE 02:50 节「仅本地、未进远端 main」的记载与远端一致、结论有效；基线 `a2f2dd0` 为当前 `main` 祖先（是）。以此定版：PR #4 未合入远端 `main`，T-001-1 前置基线以开工时 pull 最新 `main` 为准（不再固定 `a2f2dd0`）；`608cca3` 的维护按钮防连点是否随 001 后续分支带入，以 001 交付分支实际代码为准，清单 1.6 按「被测分支内有效」验收的编写正确。PR #4 的重新合入或作废由协调者另行处置，不在本审计代办；若后续以 `eaeb11d` 重建 PR 合入，须重跑受影响的回归项（主要为 1.6 与横切 6.2/6.4）。
3. Q2–Q5 定版：Q2 B2 定版为触控目标宽高均 ≥44px（与既有 44px 口径及 WCAG 增强级一致），清单 5.2 按此验收，R9 手感仍待站主真机确认但不改变数值判据；Q3 暂行口径：一致性单源失败/`counts=null` 显示为「单源失败，计数未知」，不得显示为 0、不得误判未登录，最终文案以 001 的 T-001-1 实现为准、003 按此验收（清单第 9 节 Q3 场景须在执行前补 mock 用例，列为执行时补项、不卡清单合入）；Q4 桌面档沿用 1100×900，保证与此前复测可比，定版；Q5 G2 计数读屏本轮仅观察不另立项，待 T-002-2 完成由 003 实测读屏（R5）后再裁决是否立项。以上与仓库既有 44px/三档口径无冲突，冲突时以本审计节为准。
4. 内容核对：27 项必测（1.1–1.6、2.1–2.6、3.1–3.6、4.1–4.7、5.1–5.2）覆盖任务书 T-001-1/T-001-2/T-002-1/T-002-2 与 B1/B2，横切 6 组（6.1 三档无横溢、6.2 键盘-only、6.3 reduced-motion、6.4 折叠不退回、6.5 CSP/外部资源、6.6 触控）齐全；每项含被测对象（分支/commit 待回填口径明确）、前置、步骤、预期、判据、证据要求（截图三档命名 + `results.json` 字段 + 第 8 节失败登记格式）。上传失败分型含 400-type/400-size/409/网络异常四组并另测 quota 400 同组（第 2 节口径行），未遗漏；维护区可读化摘要口径含一致/差异/查看原始/导出/失败文案，单源失败场景按 Q3 定版后补（见第 3 点）。R1–R9 只列不测且归属站主验收准确（含 R3/R4 沿用既有待验、R8 B1 真实数据知悉确认）；无把真实登录/生产写入列为必测的违规项（4.2 成功仅 mock、真实入审归 R5）；未重复派工 001 在审已修内容（1.6 仅作不退回归核、基线口径见 Q1 定版）。引用一致性：CUE 02:50 节、CHANGELOG 一行与清单正文在路径（`docs/REGRESSION-T003-1.md`）、基线（`a2f2dd0`）、时间戳（02:50）、提交状态（仅文档、未合 main 待审计）、证据口径上一致；仅 02:50 节首段「PR #2 复测分支由 Cue 复核合并中、尚未合入」的时点表述已被 PR #5 合入（`f591c19`）超越，属撰写时点状态、不影响清单判据，登记为非阻断延后项，随后续写回更正即可，不卡合并。
5. 安全：diff 无密钥值、真实 IP（仅 `127.0.0.1:<port>` 本地约定）、详细地理、签名 URL 或凭据，无群消息签名链接入仓；02:50 节与 CHANGELOG 一行含时间戳、基线、提交状态、证据路径（清单文件路径）。本审计为纯文档核对，未执行回归、未登录生产、未写数据。

合入后写回（2026-12-27 02:57 +0800）：PR #7 合并提交 `bf197d6` 已入 `main`（被审 `8523c56`、本地合并 `9c44f88`），远端 HEAD 以 `bf197d6` 为准；本行随写回提交入仓，commit 见 `git log` 与 CHANGELOG 顶部。
### 执行记录（2026-12-27 02:50 +0800）：002 前台 T-002-1 → T-002-2 + B1/B2（分支 `frontend/t002-20261227-front`，基线 `main` `a2f2dd0`，待 Cue 审计，未合 main）

基线对齐：已拉远端 `main` 至 `a2f2dd0`（含 02:46 调研任务书节）；已读 `docs/AGENT-COLLABORATION.md`、`docs/CUE.md` 最新节、`docs/CHANGELOG.md`，以仓库文档为准。本轮在隔离工作树 `/workspace/front002` 施工（主仓库 `/workspace/work/tools-hub` 正被 004 并行文档占用，避免同文件互踩）；未改 `public/admin/*`、`functions/*` 等控制台文件。代码 commit `dbac4ff`（见下方提交状态节，文档节随本次文档提交入仓）。

**1. T-002-1 资料区空/错状态补一步（G1+G2，仅 `public/home.js` + `public/index.html`）。**
- 无结果空状态（`li.mat-empty`）内新增「清除筛选」按钮（复用既有 `.mat-clear` 样式，触控实测 96×45.2px），与上方「清除筛选」同走 `clearFilters()`（清空搜索词、分类回「全部」、恢复计数并展开折叠区），点击后焦点回搜索框。
- 加载失败：抽出可复用 `loadMaterials(isRetry)`，失败时列表区渲染「资料加载失败，可能是网络暂时不可用。[重试]」按钮，状态行同步为「加载失败 — 可点下方重试，或刷新页面」；点重试防连点（进行中禁用并显示「重试中…」），成功后恢复状态行/分类按钮/计数/筛选（保留当前搜索词与分类），焦点回搜索框；失败再失败仍停留在可重试态。
- 计数播报（G2）：`#materialsCount` 加 `aria-live="polite" aria-atomic="true"`，筛选后「N / 总数 份」变化可被读屏感知；原 `role="status"` 面板保留。
- 验收实测（本地浏览器拦截接口、假数据 2 条）：错词 `zzznomatch999` → 空状态含「清除筛选」、计数 `0 / 2 份`，一键清除后搜索词清空、计数恢复 `2 份`、列表 2 条；首次 500 拦截 → 失败态含「重试」按钮，点击后第 2 次请求 200、状态恢复「已加载 — 点击标题打开资料」、计数 `2 份`、列表 2 条。

**2. T-002-2 留言与工具小补（G3+G4，仅 `public/guestbook.js`、`public/tools.js`、`public/tools.html`、`public/index.html`）。**
- 留言计数：达 500 字显示「501 / 500 · 已达上限」并加 `.is-limit` 红色强调类（近上限金色类不变）；超长校验、限流（429）、校验失败、网络失败四种文案均补「你填写的内容已保留，修改后直接重提即可」类指引（网络失败为「…检查网络后直接重提即可」），失败不清空已填（既有行为保持，实测保留）。
- 字数统计复制：新增「复制结果」按钮（`#wcCopy`，与编解码/JSON 的 `bindCopy` 同模式经统一 `copyTextWithFallback`），复制六项计数文本（总字符/去空格/UTF-8 字节/中文/英文单词/行数）；无输入时按钮回显「暂无可复制内容」。
- 剪贴板兜底：`navigator.clipboard.writeText` 拒绝或不可用时退回 `execCommand('copy')`（字数复制无可选中源时用临时 textarea）；两次都失败时按钮明示「自动复制失败，请长按/选中手动复制」停留 3 秒，不再静默吞掉（原 `catch(_){}` 空吞已去除）。
- 验收实测：粘贴 501 字 → 计数「501 / 500 · 已达上限」；断网（POST abort）提交 → 状态含保留指引、输入框内容保留；字数复制捕获文本与页面计数一致（`Hello 世界 sleepywhale` → 总 20 / 字节 24 等六项）；模拟剪贴板拒绝 + `execCommand` 返回 false → 编解码复制按钮显示手动兜底文案。

**3. B1 越界日期（003 复测低优先项，仅 `public/guestbook.js`）。** 新增 `parseUtcTime`：正则取数后先做月 1–12 / 日 1–31 / 时 0–23 / 分秒 0–59 范围校验，再 `Date.UTC` 构造并回读年月日时分秒比对（拦截 2 月 30 日类进位）；校验不过时 `formatTime` 回退显示服务端原文、`timeDateTimeAttr` 返回 null（不输出 `datetime`）。实测：`2026-13-40 25:99:99` → 原文显示、无 datetime；`2026-02-30 10:00:00` → 原文显示、无 datetime；合法 `2026-12-26 20:30:00` → 本地时区正常转换（Asia/Shanghai 显示 `2026-12-27 04:30`）且 datetime 正常。

**4. B2 顶栏链接宽度（003 复测低优先项，仅 `public/index.html`）。** `.nav-links a` 加 `min-width:44px; justify-content:center`；≤400px 档收紧 `.nav-inner` 间距（28→8px）、字标 15px、链接间距 2px 保证横排不挤出。实测三档顶栏四链接（工具/学习资料/关于/留言）宽高：375/390 档最小 44×44px（学习资料 64px），桌面档最小 58×44px，均满足 44px 触控且无横溢。

**5. 回归证据（本地 Playwright，假接口拦截，未向生产写入）。** 三档（375/390/桌面 1100）首页与工具页：`scrollWidth - clientWidth = 0`；全部输入框计算字号 16px；资料折叠：默认展开（箭头可见、`aria-expanded=true`）、收起后高度 0 且过渡属性为 grid 行高（260ms 流畅动画保持）、再展开恢复，reduced-motion 下过渡时长约 0 且内容不丢；CSP：`public/_headers` diff 为零、SHA-256 `0a2e93b7…9963e` 不变；未改接口/防刷参数/数据库结构，未删任何资料/留言，未动控制台文件。

**6. 待站主本人验收清单（只列不执行）。** ① 真机点按空状态「清除筛选」/失败「重试」、顶栏四链接触控手感；② iOS Safari 长按手动复制兜底实际可用性；③ 读屏播报计数变化（VoiceOver/TalkBack）；④ 既有待验项不变：任务 7 同步上传、任务 12 留言审批、登录态 quota/会话、EPUB 上传。

**7. 提交状态。** 代码 commit `dbac4ff` 于分支 `frontend/t002-20261227-front`（基线 `a2f2dd0`）；本节随本次文档提交入仓（仅改 `docs/CUE.md` + `docs/CHANGELOG.md`），未合 `main`、未建 PR，交 Cue 审计（T-000）。改动文件清单：代码 `public/home.js`、`public/guestbook.js`、`public/tools.js`、`public/index.html`、`public/tools.html`；文档 `docs/CUE.md`、`docs/CHANGELOG.md`。

### 审计记录（2026-12-27 02:59 +0800）：Cue 审计 002 前台 T-002 分支——通过并已合入 main（PR #8）
被审：分支 `frontend/t002-20261227-front` 代码 `dbac4ff` + 文档 `bd7b48f`（002，基线 `main` `a2f2dd0`）；合并提交 `ccdbd89`（PR #8，2026-12-27 +0800）。合并时 `main` 已至 `846ec7d`（含 PR #5/#6/#7/#9 文档合入），GitHub 显示 `CONFLICTING`，本地合并仅 `docs/CUE.md` 同文件追加冲突，已保留双方章节（003 的 02:44/02:49/02:50/02:56 节、004 的 02:48/02:52 节、002 的 02:50 节并存，靠标题区分），代码 5 文件与被审分支逐字节一致（blob 核对）、未改 002 业务逻辑；`docs/CHANGELOG.md` 自动合并无冲突。注：任务背景所称 PR #4 合并 `e1ac00e`/写回 `28f86bc` 经远端核对不存在（PR #4 状态 CLOSED 未合并、`eaeb11d` 不在 main 历史），与 003 的 02:56 节 Q1 定版一致，`main` 自 `a2f2dd0` 后仅文档/证据变更、前端代码无变更。
1. 范围：以 merge-base `a2f2dd0` 核对实际 diff 仅 7 文件——前台 5 文件（`public/home.js`、`public/guestbook.js`、`public/tools.js`、`public/index.html`、`public/tools.html`）+ `docs/CUE.md`、`docs/CHANGELOG.md`；`public/_headers` diff 为零，SHA-256 三方一致 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`（CSP 原值不变）；未动 `functions/` 与 `public/admin/*`，未改接口/数据库结构。
2. 功能独立复测（隔离副本本地服务 + Playwright 拦截假数据，未写生产）：T-002-1 错词空状态含「清除筛选」一键恢复（计数 `0 / 2 份`→`2 份`、列表 2 条）、首次 500 后「重试」第 2 次请求恢复已加载、计数 `#materialsCount` 具 `aria-live="polite" aria-atomic="true"`；T-002-2 留言断网提交保留已填且状态含保留指引、字数「复制结果」六项文本与页面计数一致（`Hello 世界 sleepywhale`→总 20/字节 24 等）、剪贴板拒绝+`execCommand` 返回 false 时编解码与字数两处按钮均明示「自动复制失败，请长按/选中手动复制」；B1 `2026-13-40 25:99:99` 与 `2026-02-30 10:00:00` 回退原文且无 `datetime`、合法值正常转本地时区；B2 三档顶栏四链接实测 375/390 最小 44×44px、桌面最小 58×44px。首轮 29/31，补测 4/4（见延后项 D1 说明）。
3. 回归：375/390/桌面三档首页 `scrollWidth-clientWidth=0`、全部输入框计算字号 16px、资料折叠展开/收起 `aria-expanded` 切换正常、reduced-motion 下内容不丢、筛选自动展开与留言表单始终可见均保持。
4. 安全：diff 新增行无密钥/真实 IP/详细地理/签名 URL，无新增外部脚本/字体/CDN；新增渲染均用 `textContent`/`createElement`，无 `innerHTML` 注入面，临时 textarea 复制兜底用后即移除。
5. 文档：被审 `bd7b48f` 的 02:50 节含时间戳、提交状态、证据与待站主验收清单（真机点按、iOS 手动复制、读屏播报），CHANGELOG 同步一致；本审计节与合并写回行随本次提交入仓，001/003/004 各方章节保留。
结论：通过，已合入 `main`（PR #8，合并提交 `ccdbd89`）。阻断项：无。延后项（不卡合并）：D1 留言正文 `maxlength="500"` 使程序化填入 501 字被浏览器截断至 500（计数仍正确显示「500 / 500 · 已达上限」；去除 maxlength 后 501 字提示与超限提交保留已验），是否保留 maxlength 或改为仅计数提示待 002 后续评估；D2 真机点按空状态清除/重试与顶栏触控手感、iOS 长按手动复制可用性、读屏计数播报待站主本人验收（沿用被审清单）。证据摘要：隔离副本复测脚本与结果（首轮 29/31 + 补测 4/4、三档截图）留存于审计隔离区，未新建仓内 MD 文件。
### 执行记录（2026-12-27 02:54 +0800）：001 控制台 T-001-1 维护区可读化 + T-001-2 上传失败分型（已提交分支，待 Cue 审计）
基线与合并处理：开工时先核对远端——协调方口径为 PR #4 已审计合并（`e1ac00e` + 写回 `28f86bc`），但本机实测 `gh pr view 4` 返回 `state=CLOSED`、`mergedAt=null`，且 `e1ac00e` 不在 `origin/main` 祖先链上、`origin/main` 的 `public/admin/admin.js` 仍为旧版（md5 `6ee84b70…`、无 `confirmedDuplicate`）；`e1ac00e` 对象本身可达且其 `admin.js` 与已审计的 `eaeb11d` 版一致（md5 `23be6964…`）。为保证代码基线正确，本分支以已审计的 `eaeb11d` 为代码基线，合并 `origin/main`（`a2f2dd0` 任务书及前台已合并改动）得合并提交 `639a513`（文档冲突保留双方：本节 001 的 02:37 记录与 main 的 02:31/02:36/02:38/02:43/02:46 节），再串行提交 T-001-1（`45533e4`）、T-001-2（`bde49d7`）。开工后远端 `main` 已前进至 `18fb3a8`（PR #5 合入 003 复测，纯文档+前台范围），与本分支无同文件冲突（本分支未改前台），审计合流时按届时最新 `main` 处理。分支 `fix/console-t001-20261227`，未合 `main`、未建 PR，待 Cue 审计。范围纪律：仅改 `public/admin/admin.js`、`public/admin/index.html`（维护区容器与一句说明文案）、`public/admin/admin.css`（摘要/原始区两行样式）与本文档；未改 `functions/*` 接口与校验、未改 `public/_headers`（md5 `39b37fc0…` 前后一致、diff 为零）、未动前台文件、未删任何资料/留言、未恢复容器。折叠小箭头+260ms、存储仅 Turso+TiDB 等既有口径未动。桌面档沿用 1100px 宽（Q4 定版 1100×900 同宽口径）；单源失败摘要按暂行口径（`counts=null` 显示「读取失败」、不冒充一致）；G2 计数播报本轮不扩项。
**T-001-1 维护区可读化（`45533e4`）。** 一致性结果不再直出 JSON：显示三源条数与每源读取状态（失败源显示「读取失败（N 条），本项无法比对」，counts 为 null 时显示「读取失败」），并逐项翻译差异——三组比对（Turso↔Neon、Turso↔TiDB、Neon↔TiDB）的仅主库有/仅备份有条目含 `id`+标题及缺失侧、标题不一致含 `id` 与两侧标题，最后给中文结论（无差异且三源正常→「一致」；有源失败→结论待恢复后重查；有差异→汇总项数并提醒备份独有可能是已删未同步、需人工确认）；导出结果显示状态与三项计数（Turso 已通过留言条数、本次写入 TiDB 归档条数、TiDB 归档表现有条数）中文摘要；两项失败均显示中文原因（含 HTTP 状态）+下一步。保留「查看原始」入口：默认只显示摘要，点按钮（≥44px、键盘可达、`aria-expanded` 随状态切换）展开原始 JSON，再点「收起原始」收起。全部经 `textContent` 渲染。`#ops-out` 由 `<pre>` 改为 `<div>` 容器（摘要 span + 按钮 + 原始 pre），样式仅新增 `.ops-summary/.ops-raw-toggle/.ops-raw`。本地模拟：有差异摘要三源条数/缺失侧/标题不一致/Neon↔TiDB 互比均命中且默认无原始 JSON、展开后可见；无差异结论正确；一致性 500 与导出 500 均显示中文失败+重试指引；390px 展开原始后无横溢。
**T-001-2 上传失败分型（`bde49d7`，仅前端错误映射，未改 `upload.js`）。** `xhrUpload` 为错误附加 `status` 与网络标记（`onerror/onabort` 置 `isNetwork`）；新增映射表按服务端 `error` 原文与状态码分型，每组文案各异且含下一步：格式被拒（`type not allowed`→换符合要求的文件、`invalid file name`→改名后重选）、超 25MB（→换更小文件）、存储已满（`storage quota exceeded`→先删旧资料或等扩容）、未选/空文件/表单不完整（→先选文件/换有内容文件）、重复 409（保留既有「再次点击上传直接放行」逻辑与 `force=true`，警告区与状态区同文案）、登录过期 403、服务端 5xx（含 502 GitHub 上游）→可直接重试、网络中断/取消→检查网络后直接重试。失败后进度条收起、按钮恢复可用，标题与分类不清空（原代码本就不清空，本轮文案明示并实测）。本地模拟：type/size/quota/500 四组文案互异且含下一步、标题「我的手工标题」与分类「政治」保留、进度收起；网络 abort 组显示可重试文案且保留已填；重复 409 流程回归通过（首次 1 请求+警告、二次点击带 `force`）。
**实测证据（本地模拟，未入仓）。** 脚本 `/workspace/work/console-audit/test_admin.py`（本地静态服务+路由拦截，端口 18791），桌面/390/375 三档 + reduced-motion + quota 500 兜底 + T-001-1 三态 + T-001-2 五组失败，最终 **68/68 通过**（含既有 43 项回归：无横溢、触控≥44、输入 16px、存储仅 Turso+TiDB、折叠动效、留言 textContent、待审徽标）。截图：`/workspace/work/console-audit/shots/admin-desktop.png`、`admin-390.png`、`admin-ops-390.png`（维护区失败摘要态）。`node --check` 通过、`git diff --check` 通过。线上只读复测（2026-12-27 02:53 +0800）：未登录 `quota/list/session/consistency` 均 403、`/api/materials` 200、`/admin/` 200 且 CSP 头仍为原值 `script-src 'self' https://accounts.google.com`；线上 `admin.js` md5 仍为旧版 `6ee84b70…`，本分支新版待审计合并部署后按新 md5 核对生效。
**待站主本人登录验收清单（只列步骤，未自行登录/上传/导出）。** ① 登录控制台点「备份一致性检查」，看三源条数摘要与差异明细是否可读，点「查看原始」核对与摘要一致；② 点「导出已通过留言到 TiDB 归档」，看三项计数摘要；③ 上传故意超 25MB 或不支持格式的文件，看分型文案与下一步，确认标题/分类保留；④ 重传同名同大小资料，确认 409 提示后二次点击可真正上传；⑤ 断网时上传，看网络失败可重试文案；⑥ 静置超 30 分钟确认需重登。另请 Cue 复核 PR #4 远端状态（本机 `gh` 实测 CLOSED 未合并、`e1ac00e` 不在 `main` 祖先链）：若 PR #4 确已合并，请以远端为准纠正本节基线口径；本分支代码基线取自已审计 `eaeb11d`，与其 `admin.js` 内容一致，合流时如与届时 `main` 的控制台代码冲突以审计结论为准。

### 审计记录（2026-12-27 03:01 +0800）：Cue 审计 001 控制台 T-001 分支——通过并已合入 main（本地合并 158b08d）
结论：通过，已合入 `main`（合并提交 `158b08d`，2026-12-27 03:02 +0800 本地合并后推送；被审链 `639a513 → 45533e4（T-001-1）→ bde49d7（T-001-2）→ 0a2a616（文档）`，分支 `fix/console-t001-20261227`）。合并时 `main` 已至 `e0a1d6e`（含 PR #8 的 02:59 审计节），代码 3 文件自动合并且与被审分支逐字节一致（合并后 diff 为 0），仅 `docs/CUE.md`/`docs/CHANGELOG.md` 同点追加冲突，已保留双方章节（02:44/02:48/02:49/02:50/02:52/02:56/02:59 与 001 的 02:54 节并存），无标记残留。本分支此前无对应 PR，本次以本地合并方式合入（与 PR #8 同例），未另建 PR。
1. 基线争议定性（远端实测，2026-12-27 02:55–03:01 +0800）：PR #4（`fix/console-audit-20261227`）状态 CLOSED，`mergedAt`/`mergeCommit` 均为空，未合并，与 001 本机实测一致；所谓合并提交 `e1ac00e` 与写回 `28f86bc` 在 GitHub 上不存在（API 返回 422、本地 git 对象缺失、不在任何远端分支），协调者此前「本地合并 e1ac00e」的记录不成立，以远端为准更正。祖先核对（对 `origin/main` `e0a1d6e`）：`a2f2dd0`、`df70880` 为祖先；`eaeb11d`/`608cca3`（已审计巡检版）/`639a513` 不是祖先，`e1ac00e`/`28f86bc` 不存在。`main` 当前 `public/admin/admin.js`（16788 字节，md5 `6ee84b70…`）仍为巡检前旧版，与 `a2f2dd0` 逐字节一致，`a2f2dd0..e0a1d6e` 的 `public/admin/` diff 为空；001 分支基线 `639a513`（双亲 `eaeb11d`+`a2f2dd0`）的 `admin.js`（18738 字节）与已审计巡检版 `608cca3`/`eaeb11d` 逐字节一致，即 T-001 是叠在已审计巡检修复之上的增量。本次合流的实际效果：巡检版（608cca3）+ T-001-1/T-001-2 一并进入 `main`，无需另行合流巡检版；此后若再有人以 `eaeb11d` 重建 PR #4，须先核对已包含在 `158b08d` 中、禁止重复合入。结论与 003 的 02:56 节 Q1 定版、002 的 02:59 节注记一致。
2. 范围与底线：`639a513..0a2a616` 实际 diff 仅 5 文件（`public/admin/admin.js`、`public/admin/index.html`、`public/admin/admin.css`、`docs/CUE.md`、`docs/CHANGELOG.md`），无本地截图/证据文件入仓；`public/_headers` diff 为零，SHA-256 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e` 原值不变；未改前台、`functions/`、接口、数据库，未删任何数据。diff 无密钥值、真实 IP、详细地理明细、签名 URL、凭据，无新增外部脚本/字体/CDN；后台存储区仍只显示 Turso+TiDB 两块，Neon 不查询不展示未被改回（维护区摘要中出现的 Neon 指备份一致性比对对象，与存储区展示口径不同，符合既有设计）。
3. 功能独立复测（本地静态服务+路由拦截 mock，未登录生产、未写生产数据，2026-12-27 02:57–03:01 +0800，审计方自写脚本 92 项全过，覆盖并超出 001 自述 68 项）：维护区三态——一致时中文结论正确；有差异时三源条数齐全、差异含 id+标题+缺失侧、标题不一致含双侧标题、结论说明不自动删改；单源读取失败时该源标「读取失败」、结论明确待重查、不冒充一致，三源全失败同样不冒充一致；导出成功显示三项计数（已通过/本次写入/归表现有），导出与检查失败均含原因（状态码原文）+下一步+数据安全说明；「查看原始」默认收起（aria-expanded=false、按钮 94×46px）、展开看原始 JSON、再点收起。上传失败分型与服务端 `functions/api/admin/upload.js` 原文逐一对应：`type not allowed`/`invalid file name`/`file too large (max 25MB)`/`storage quota exceeded`/`missing file`/`file is empty`/`invalid form data`/403/409/500/502(github 上游)/网络中断共 12 组文案互异且各含下一步，失败后进度收起、按钮恢复、标题/分类保留；409 服务端查重路径回归通过（首次 1 请求无 force+警告与状态区同文案、二次点击带 `force=true` 成功），前端预确认路径（列表命中+confirm 接受后首请即带 force）亦实测正常；未选文件时提示且不发请求。既有逻辑不冲突：进度条、防重复（`uploading` 锁）、折叠、30 分钟滑动续期（`/api/admin/session` 调用实测触发）、自动标题填充均正常；quota 500 时面板不隐藏、仅 403 判无权，与巡检版口径一致。`node --check` 与 `git diff --check` 通过。
4. 回归与线上只读：桌面/390/375 三档无横向溢出、触控目标均 ≥44px（含新增「查看原始」按钮）、输入 16px、折叠动效与 reduced-motion 直接切换正常、留言内容 textContent 无脚本注入、后台详细 IP 仅后台可见。线上只读复测（2026-12-27 03:01 +0800，经 `sleepywhale.loc.cc` 跳转至规范域）：未登录 `quota/list/session/consistency` 均 403 `{"error":"forbidden"}`、`/api/materials` 200、`/admin/` 200 且 CSP 响应头为原值；线上 `admin.js` 仍为旧版（md5 `6ee84b70…`，16788 字节），本次合并部署后应更新为新版（18738+135 行增量版，26669 字节），请部署后按新 md5 `ca5fae50…` 核对生效（以部署平台构建结果为准）。
5. 文档：001 的 02:54 节含进度、时间戳、提交状态、证据、基线不一致说明与真实登录验收清单，CHANGELOG 同步一致；本审计节与 CHANGELOG 顶部条目随本次写回提交入仓。
延后项（非阻断，不卡合并）：① 单源失败时条目行显示「读取失败（读取失败）」重复措辞，建议后续顺手优化为「计数未知」（003 清单 Q3 口径）；② 全部源失败时结论句为「已成功比对的库之间未发现差异；但有库读取失败…」，实际无成功比对，建议后续改为全失败专用句；③ 真机/真实登录态未测（断网上传真机表现、30 分钟滑动续期真实时长、移动端手感）待站主验收，清单沿用 02:54 节 ①–⑥；④ 部署后线上 admin.js 版本核对（见第 4 节）。
待站主本人登录验收清单（沿用 02:54 节，不代测）：① 一致性检查看三源摘要与差异明细，点「查看原始」核对；② 导出看三项计数摘要；③ 上传超 25MB/不支持格式看分型文案并确认标题分类保留；④ 重传同名同大小资料确认 409 二次放行；⑤ 断网上传看可重试文案；⑥ 静置超 30 分钟确认需重登。

## Mousa 后续派工（2026-12-27 03:04 +0800）
- 003 回归收尾：按清单对已合入部分做本地模拟独立回归，控制台部分部署已生效（main 77b1822，Mousa 实测首页200/三源各2条/admin403/CSP原值）可测；结论写回本文件+CHANGELOG，完成后合作空间 @Mousa。
- 延后项排期（不卡进度）：D1 留言 maxlength 截断、001 两处文案措辞、Q3 mock 补充、读屏实测（先观察后实测）。
- 待站主裁决不自行做：基线阈值定版、2 个孤儿文件清理、真实登录/真机验收（站主本人）。
- 004 运维与容器监控暂停。

## Mousa 后续任务书派工（2026-12-27 03:06 +0800）
全文任务书：站主转交版《sleepywhale-后续任务书-20261227》；本节为入仓派工口径，与任务书一致。
- 任务1 003回归收尾（Cue执行）：目标按 REGRESSION-T003-1.md 对已合入部分独立回归给结论，控制台部署已生效可测；做法本地模拟假接口、三档375/390/1100×900、核CSP/admin403/三源，真机只列清单；验收逐项通过/退回+证据写回本文件+CHANGELOG并合作空间@Mousa；禁止生产写入、代登录、加功能、新建MD。
- 任务2.1 D1留言maxlength（Cue）：目标评估保留maxlength或仅计数提示并落地；做法对比500/501边界本地模拟；验收501字提示明确已填不丢；禁止改服务端上限/防刷/接口。
- 任务2.2 001文案两处（Cue）：目标单源失败改「计数未知」、全失败专用结论句；做法仅改admin.js文案mock四态；验收四态不误导；禁止改接口/比对逻辑/恢复Neon展示。
- 任务2.3 Q3 mock补充（Cue，DeepSeek配合口径）：目标补一致性/导出/上传失败mock可重复；验收逐项复现与定版一致；禁止mock入生产、样本含密钥/真实IP。
- 任务2.4 读屏（先观察后实测）：目标验证aria-live/aria-expanded/标签；做法静态清单+实测步骤交站主；禁止大改布局/外部插件。
- 任务3 待裁决：基线阈值定版、2个孤儿文件清理、真实登录/真机验收，未裁决不执行，只列清单。
- 任务5 容器暂停：004运维与容器监控、阶段0+1暂停，等站主恢复容器后Mousa再派工；禁止登录控制台/重启/探活。
- 硬约束：冻结新功能、CSP不放宽、密钥不进仓、Neon不展示、未审下游不push main、完成合作空间@Mousa汇报。

## Mousa 新功能任务书派工（2026-12-27 03:10 +0800）
顺序：1标签系统→2回收站/版本→3站内搜索+EPUB/PDF在线预览→4操作日志→5草稿。前项验收再开下一项。
每项目标/做法/验收/禁止见转交版任务书与看板节；Cue 负责前端实现+审计 DeepSeek 下游代码（schema/接口先审后实现，分支/PR 复测），真实登录/真机只列清单等站主。
硬约束：CSP不放宽、无外部资源；Neon不展示；密钥不进仓；未审不push main；不删真实数据；完成合作空间@Mousa汇报，进展写回本文档+CHANGELOG+看板。

## Mousa IndieWeb 小页面派工（2026-12-27 03:13 +0800）
站主批准，Mousa 裁量写入新功能任务书。优先批：/now、/reading、/uses；后续批：/colophon、/til、数字花园、项目墓地、友链 88x31。DeepSeek 已下线，数据库侧由 Cue 智能安排（能静态页就不建表），Mousa 验收。
共同约束：文案访客视角、Mousa 为站主个人助手、不挂站主真实姓名；CSP 不放宽、无外部资源/字体/CDN；纯文本渲染防 XSS；移动端 375/390 无横溢、触控≥44px；每页进 sitemap、导航可达；内容更新走后台或仓内数据文件二选一先报 Mousa 定版，不双写。完成合作空间 @Mousa，写回本文档+CHANGELOG+看板。

### 优先1 /now
- 目标：访客一眼知道站主当前在忙什么（项目/在读/在学），带更新日期。
- 做法：静态页或数据文件渲染，5–8 句 + 日期置顶；后台可编辑优先（复用现有鉴权），否则仓内 JSON 改版发布。
- 验收：/now 200、日期显示正确、移动端无横溢、sitemap 含 /now、文案无真名。
- 禁止：不写实时位置/行程细节；不自动同步私人日程。

### 优先2 /reading
- 目标：在读/读过书单，接经典补完计划，访客可看进度。
- 做法：书名/作者/状态（在读/读完/想读）/一句话短评；与资料库书目可互链但不暴露未公开文件；数据文件或后台维护。
- 验收：三状态分组正确、空状态有文案、链接只指向公开资料、移动端可读。
- 禁止：不公开未审核/私人批注全文；不挂盗版下载链接。

### 优先3 /uses
- 目标：站主日常硬件/软件/工具清单及选用理由。
- 做法：分类列表（设备/软件/服务），每项一句理由；只写可公开信息。
- 验收：分类清晰、外链 rel 安全属性、无外部图片资源、CSP 原值。
- 禁止：不写账号/密钥/内网地址/付费订阅细节。

### 后续批（优先批验收后再开）
- /colophon：目标说明本站技术栈与构建方式；做法静态页列 Pages/Functions/三库分工（Neon 只说备份不展示用量）；验收与现状一致；禁止不写密钥/控制台入口细节。
- /til：目标今日学到小知识流水；做法按日期倒序短条目、纯文本；验收分页或折叠不卡顿；禁止不贴私人课程作业答案。
- 数字花园：目标半成品笔记互链生长；做法笔记页+双链/标签复用标签系统，标成熟度；验收死链检查通过；禁止不公开私人记忆/酒馆内容。
- 项目墓地：目标失败/暂停实验与教训；做法项目卡片（状态/教训）；验收文案访客视角；禁止不点名吐槽他人、不挂真名。
- 友链 88x31：目标复古小按钮互链；做法站内自制 88x31 图（无外部热链）、友链页+本站按钮供人取用；验收图片站内托管、CSP 原值；禁止不热链他人图片、不加统计脚本。
### 执行记录（2026-12-27 03:10 +0800）：001 任务2.2 一致性文案两处 + Q3 mock 补充（已提交分支，待 Cue 审计）
基线：pull 最新 `origin/main` `070a9d5`（含 Cue 审计 001 的 03:01 节——T-001 已本地合并 `158b08d` 入 main 且部署生效，线上 `admin.js` md5 `ca5fae50…` 与审计预期一致，本机只读复测未登录 `quota/list/session/consistency` 均 403），基于其开新分支 `fix/console-t22-q3-20261227`，未合 `main`。依据 CUE 03:04/03:06 节任务书任务 2.2 与 03:01 审计延后项 ①②、003 清单 Q3 定版口径。范围：仅改 `public/admin/admin.js` 文案（4 行增、2 行删）与本文档；未改接口形状、比对逻辑、存储区 Neon 口径，`public/_headers` md5 `39b37fc0…` 不变，未动前台/`functions/*`、未删任何数据、未恢复容器。
**两处文案改动（`9b7bace`）。** ① 单源失败条目行：原「读取失败（读取失败）」重复措辞改为「读取失败，计数未知，本项无法比对」——`counts=null` 时不再套用 `opsCountText` 的「读取失败」文案、不显示 0，符合 Q3 定版「单源失败，计数未知」。② 全失败专用结论句：`formatConsistencySummary` 新增 `failedCount===3` 分支，结论改为「三个源全部读取失败，本次未能比对，请稍后重试；如反复失败，把这行文案发给 Cue 排查。检查只读，未改动任何数据。」，不再误用「已成功比对的库之间未发现差异」句；分支顺序置于「无差异且无失败→一致」之后、「部分失败待重查」之前，差异结论分支不变（有差异时优先报差异，失败源已在条目行标明）。
**Q3 mock 补充（配合项，测试脚本未入仓）。** 本地模拟脚本 `/workspace/work/console-audit/test_admin.py` 新增两组与真实接口形状一致的 mock 样本：单源失败（`sources.neon.ok=false`、`counts.neon=null`，其余两源正常且 Turso↔TiDB 无差异）与三源全失败（`counts` 全 null、`differences` 为空对象），样本不含密钥/真实 IP，仅本地路由拦截、不入生产。导出失败与上传失败分型 mock 沿用 T-001 既有五组用例（type/size/quota/500/网络 abort），本轮复跑回归通过。
**实测证据。** 复跑完整模拟 **72/72 通过**（原 68 项回归全过 + 新增 Q3 四态断言）：单源失败显示「Neon 备份：读取失败，计数未知」且无「读取失败（读取失败）」、无「0 条」误读，结论保留「已成功比对…完整结论待该库恢复后重查」不冒充一致；全失败三源均「计数未知」、专用结论句命中且无「已成功比对」/「三源条数与标题一致」误导句；一致/有差异/导出成功与失败/上传分型/reduced-motion/三档无横溢回归正常。`node --check`、`git diff --check` 通过。本地新版 `admin.js` md5 `6ab5ce8c…`，待审计合并部署后按新 md5 核对线上生效（当前线上仍为 `ca5fae50…`）。
**待站主本人验收（只列清单，未执行）。** ① 合并部署后登录控制台点「备份一致性检查」，在某源不可用时确认显示「计数未知」；② 三源全不可用时确认专用结论句；③ 其余沿用 02:54 节 ①–⑥（导出计数、上传分型、409 放行、断网重试、30 分钟会话）。容器继续暂停，真实登录/真机不在本轮执行。

## Mousa 现代体验优化任务书（2026-12-27 03:16 +0800）
对齐现代网站，挑适合本站的排优先级，前项验收再开下一项。DeepSeek 已下线，Cue 智能安排，Mousa 验收，站主真机验收。硬约束：CSP 不放宽、无外部资源（字体/图标/库一律站内或系统字体）、不挂真名、Neon 不展示、密钥不进仓、先审后推 main、完成合作空间 @Mousa。

### P0 性能预算 Core Web Vitals
- 目标：LCP<2.5s、CLS<0.1、INP<200ms（移动端中档机口径）。
- 做法：图片懒加载+宽高占位防 CLS、响应式 srcset、头像 WebP 多尺寸、脚本 defer、关键 CSS 内联其余外链、字体 font-display:swap 系统字体栈优先。
- 验收：Lighthouse 移动端性能≥90、无 CLS 警告；首页传输量记录进 CHANGELOG。
- 禁止：引入外部字体/CDN；为分数删功能或放宽 CSP。

### P1 深色/浅色切换
- 目标：跟随系统+手动切换并记住选择。
- 做法：CSS 变量双主题、prefers-color-scheme 默认、localStorage 存偏好、防闪烁小脚本站内文件。
- 验收：两主题对比度均达标、刷新不闪白/闪黑、图片与代码块可读。
- 禁止：内联脚本（CSP 拦）；只换背景不换文字色。

### P1 骨架屏/加载态与空错态
- 目标：资料/留言加载不白屏、不跳版。
- 做法：骨架占位同尺寸、超时与失败可重试、空状态给下一步动作。
- 验收：断网/慢网模拟三态齐全、重试成功恢复焦点。
- 禁止：无限转圈无超时；失败清空用户已输入。

### P1 命令面板 Cmd+K 与键盘快捷键
- 目标：快速跳页/搜资料/开工具。
- 做法：站内 JS 实现，索引来自现有资料接口+静态页清单，Esc 关闭、方向键选择、焦点陷阱与归还。
- 验收：Cmd/Ctrl+K 打开、输入过滤、回车跳转、读屏播报结果数。
- 禁止：引入外部库；快捷键劫持输入框打字。

### P2 PWA 离线强化
- 目标：已访问页面离线可读、资料列表缓存。
- 做法：Service Worker 缓存策略分级（静态 cache-first、接口 network-first 带兜底）、更新提示。
- 验收：断网刷新首页/资料可读、版本更新不卡旧缓存。
- 禁止：缓存后台接口与登录态；缓存留言提交。

### P2 移动端手势与分享卡片
- 目标：滑动返回/下拉刷新克制使用；分享到社交有卡片。
- 做法：手势只在明确场景（图片预览左右滑）；OG/Twitter 卡片每页独立标题描述图。
- 验收：真机手势不与滚动打架；分享调试图题正确。
- 禁止：全局劫持滑动；分享图挂真名或私藏图。

### P3 404 趣味页与打印样式
- 目标：404 给搜索与热门入口；打印资料页干净。
- 做法：404 保留真 404 状态码加站内搜索框；@media print 隐藏导航按钮、展开链接。
- 验收：不存在路径仍 404；打印预览无导航无深色背景。
- 禁止：软 404 返回 200；打印浪费整页深色。

### 制作网站 skill（Cue 必读，2026-12-27 03:16 追加）
路径均为 Mousa 工作区 `~/workspace/custom-skills/<名>/SKILL.md`，动手前先读对应 SKILL.md 再做，不凭记忆硬干。
- **impeccable**（`impeccable/`）：设计把关。用法：页面/组件交付前按其清单审排版、间距、层级、动效克制；关遥测，环境变量 `IMPECCABLE_NO_STALENESS_CHECK=1`。禁止开遥测、禁止堆效果。
- **unslop**（`unslop/`）：去 AI 味。用法：文案与界面交付前过一遍，删模板腔、空话、过度装饰；访客文案不挂真名。
- **proof_of_work**（`proof_of_work/`）：不许偷懒三件套之一。用法：先定义完成与证明，交付前跑 checker/实测/读回，证据齐才报完成，未验证明说。
- **evidence_code_review**（`evidence_code_review/`）：代码审查。用法：合并前复现问题、按严重度排序、给明确结论（通过/退回），不凭感觉放行。
- **root_cause_debugging**（`root_cause_debugging/`）：根因调试。用法：先复现、列竞争假设、二分定位、回归测试证明修复，不猜不糊。
- **verify_stateful_space_delivery**（`verify_stateful_space_delivery/`）：有状态交付验证。用法：后台/留言/存档类改动实测标签与按钮一致、数据传播、同步状态、@路由，再报完成。
- **verify_aggregator_space_coverage**（`verify_aggregator_space_coverage/`）：聚合覆盖验证。用法：资料/工具聚合页对照同类做法查覆盖与搜索可用性，不做空壳列表。
三件套为最高优先级：每个任务先看先执行；自己的总结是待查声明，验证后才算完成。

### 执行记录（2026-12-27 03:13 +0800）：002 任务 2.1 留言 D1 + 资料计数口径（待 Cue 审计）
- **基线、状态与范围：** 03:08 +0800 对 `origin` 执行 fetch，开工基线为 `origin/main` `070a9d53fe74c453496acf798e6216640b0ef9c9`；由此建立新分支 `frontend/t21-d1-20261227-front`，代码提交 `3f1139470e19e1c1c747e7336646c620fbb66c73`，本文和 CHANGELOG 随后续文档提交入仓（文档 commit 以本节所在提交为准）。待 Cue 审计，未合 `main`。范围为 `public/index.html`、`public/guestbook.js`、`public/home.js` 及上述两份文档；无新增 MD。
- **复现与判断：** 浏览器 `maxlength=500` 按 UTF-16 代码单元截取，服务端正文上限按原文 Unicode 码点计数，二者不一致。本地 Chromium 真剪贴板粘贴 46 个家庭组合 emoji（322 码点、506 UTF-16 单元）：改前只保留 318 码点/500 单元，计数显示「318 / 500」且无上限提示；501 汉字被截为 500。为避免破坏粘贴或组合字符，移除**正文** `maxlength`，保留前端及服务端原 500 码点校验（服务端未改）；提示说明组合 emoji 可能计多个码点。正文的输入计数、超限判断均对原文按码点计，超过时立即显示「已超出上限，请删减」，提交拦截并明示内容已保留；删至限内清除旧超限错误；输入框关联提示与计数。昵称原限制未改。
- **资料计数：** 首页资料无筛选、筛选及失败重试恢复均统一为「当前数 / 总数 份」；两条数据恢复后为「2 / 2 份」、无匹配为「0 / 2 份」、清除筛选回「2 / 2 份」。仅调整计数文案，未改资料接口。
- **本地模拟证据（2026-12-27 03:12 +0800）：** 本机静态服务 + Chromium 151.0.7922.34/Playwright 拦截全部 `/api/*` 返回假数据，额外外部请求拦截；44/44 项通过。① 真粘贴 500 汉字显示「500 / 500 · 已达上限」并通过前端校验，向 mock 发一次请求；501 显示「501 / 500 · 已超出上限，请删减」，点提交显示「留言太长了（最多 500 个 Unicode 码点），内容已保留，请删减后再提交。」，正文完整且无 POST；删至 500 错误消失。② 上述 46 个家庭 emoji 现在完整保留并显示 322 / 500；71 个家庭 emoji 加 3 汉字共 500 码点（784 UTF-16 单元）通过前端并向 mock 提交，额外加 1 汉字成 501 时即时提示、提交拦截、原文完整；含末尾空格与全空格 501 码点均按原文拦截。③ 资料首次模拟 500 后点重试恢复 2 / 2、搜索无匹配 0 / 2、清除恢复 2 / 2。④ 在 375、390、1440px 三档，含 501 超限状态，`scrollWidth=innerWidth`、正文/昵称/资料搜索输入均为 16px；资料与留言折叠的展开、收起、再展开及 `aria-expanded`、`aria-hidden`、`inert` 正常；reduced-motion 下折叠及箭头计算过渡时长均为既有 0.01ms，切换正常。`node --check` 两个 JS 与 `git diff --check` 通过。模拟 POST 返回成功仅验证前端路径，不等同服务端实际接收；现有服务端防刷等规则仍生效。复现脚本及结果留本机 `/workspace/work/d1-002/baseline.py`、`baseline-results.txt`；回归脚本及结果 `/workspace/work/d1-002/regression.py`、`regression-results.txt`，均未入仓。
- **安全与限制：** 与基线比较 `public/_headers` diff 为零，SHA-256 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`；无新增 CDN/字体/库；控制台、`functions/`、接口、数据库、服务端上限及防刷参数均未改；无生产写入或资料/留言删除，容器保持暂停。
- **待站主本人在审计通过、合流部署后真机验收（仅清单）：** ① iOS/Android 输入或真实粘贴 500/501 码点及家庭组合 emoji，确认计数、超限提示、原文不丢，观察输入法组合输入；② 站主自行选择合规内容真实提交及审核，验证既有服务端校验、成功/失败保留流程；③ 手机 375/390 附近及桌面检查无横溢、16px、留言/资料折叠手感与系统减少动态效果；④ 模拟资料失败后重试及清除筛选，确认 2 / 2 等计数口径；⑤ 屏幕阅读器核对输入提示、字数与超限提示，详细读屏观察由 003 汇总。审计合流时保留并行文档章节。
### 审计记录（2026-12-27 03:18 +0800）：Cue 审计 002 前台任务 2.1 D1 分支——通过并已合入 main（本地合并）
- **结论：通过（底线未破）。** 被审代码 `3f11394` + 文档 `b308dcd`（分支 `frontend/t21-d1-20261227-front`，基线 `070a9d5`）；本次为本地合并入 `main`（非 PR），合并提交见本节所在提交的父合并记录，合流时远端 `main` 已至 `9e5b4c8`（含 001 任务 2.2 合流与 Mousa 新任务书），仅 `docs/CUE.md`、`docs/CHANGELOG.md` 文档冲突，已保留 main 侧 Mousa 03:10/03:13 等全部章节与 002 的 03:13 执行节，前台代码与分支逐字节一致。
- **范围核对：** `merge-base` 为 `070a9d5`；实际 diff 仅前台 3 文件（`public/index.html`、`public/guestbook.js`、`public/home.js`）+ 2 文档，无新增 MD。`public/_headers` diff 为零，SHA-256 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e` 与基线/分支/main 三方一致；`functions/` 与控制台零改动，未改服务端 500 Unicode 码点上限、防刷参数与接口，未写生产数据、未删数据。
- **独立复测（本地模拟假接口，不写生产）35/35 通过：** 500 码点显示「500 / 500 · 已达上限」并过前端校验提交（假接口 1 次 POST）；501 码点显示「501 / 500 · 已超出上限，请删减」、提交明确提示「留言太长了（最多 500 个 Unicode 码点），内容已保留，请删减后再提交。」且原文 501 码点完整保留、无 POST，删回 500 后旧超限状态清除；组合 emoji（ZWJ 家庭 + 肤色修饰）按码点计数正确，真剪贴板粘贴 46 个家庭 emoji 共 322 码点完整保留不截断，504 码点组合超限拦截且保留；资料恢复显示「2 / 2 份」、筛选「1 / 2 份」、清空恢复「2 / 2 份」；断网与 429 失败均保留已填不退回、可直接重提；字数复制兜底（`tools.html`）不退回。回归：375/390/1440 三档无横溢（scrollWidth=clientWidth）、正文/昵称/搜索输入均为 16px、提交按钮高 48px、表单始终可见、留言折叠 `aria-expanded` 切换正常、reduced-motion 下可见不崩、无页面 JS 错误；留言列表仍用 `textContent` 纯文本渲染（脚本字样原文显示、无真实 script 节点）。
- **安全：** diff 无密钥/真实 IP/签名 URL 等敏感信息，无新增外部资源（无 http(s) URL/script/link/@import），新增行无 `innerHTML` 等危险渲染路径。
- **延后项（不卡合并，待站主本人）：** 真机输入/组合 emoji 粘贴/真实提交与审核、读屏验收、部署后线上版本核对；清单已在 002 的 03:13 执行节，本节不代做 001 审计与 003 回归。

### 网站 skill 安装地址（2026-12-27 03:18 追加）
以下 skill 均已安装在 Mousa 工作区，本地路径（安装地址）逐条如下，动手前先读对应 SKILL.md：
- impeccable：`~/workspace/custom-skills/impeccable/SKILL.md`（设计把关，关遥测 `IMPECCABLE_NO_STALENESS_CHECK=1`）
- unslop：`~/workspace/custom-skills/unslop/SKILL.md`（去 AI 味，文案界面交付前过一遍）
- proof_of_work：`~/workspace/custom-skills/proof_of_work/SKILL.md`（先定义完成与证明，证据齐才报完成）
- evidence_code_review：`~/workspace/custom-skills/evidence_code_review/SKILL.md`（复现问题、按严重度排序、明确结论）
- root_cause_debugging：`~/workspace/custom-skills/root_cause_debugging/SKILL.md`（复现、竞争假设、二分定位、回归证明）
- verify_stateful_space_delivery：`~/workspace/custom-skills/verify_stateful_space_delivery/SKILL.md`（有状态改动实测标签按钮、数据传播、同步、@路由）
- verify_aggregator_space_coverage：`~/workspace/custom-skills/verify_aggregator_space_coverage/SKILL.md`（聚合页对照同类查覆盖与搜索可用）
Cue 环境无此路径时：按 skill 名以本节括号内核心要点替代执行，并在写回中注明「skill 原文不可达，按任务书要点执行」；不得凭记忆自创 skill 内容，不得因此跳过验证。

### 网站 skill 已打包入仓（2026-12-27 03:20 追加）
七个 skill 的 SKILL.md 本体已放进仓库 `docs/skills/<名>/SKILL.md`（impeccable/unslop/proof_of_work/evidence_code_review/root_cause_debugging/verify_stateful_space_delivery/verify_aggregator_space_coverage），只含 SKILL.md、不带二进制/大文件/密钥。Cue 动手前直接读仓库内对应文件，不再依赖 Mousa 本地路径。

### 执行记录（2026-12-27 03:20 +0800）：003 独立回归收尾（前台+控制台已合入部分，基线 main `070a9d5`）——退回（2 项必测退回）待 Cue 审计
基线与版本：开工 fetch 后以最新 `main` `070a9d53fe74c453496acf798e6216640b0ef9c9` 为基线，在独立分支 `retest/t002-frontend-20261227` 执行（未合 main、未建 PR，交 Cue 审计）。前台原测在 `e0a1d6e` 进行，已核对 `e0a1d6e..070a9d5` 仅 `public/admin/*` 变更，前台文件（`index.html/home.js/guestbook.js/tools.html/tools.js/_headers`）无差异，故前台结论适用于 `070a9d5`。001 任务2.2 与 002 任务2.1 为并行未合入代码，本轮不追未合入分支，按已合入 `070a9d5` 实际代码测试。方法：本地静态服务+Playwright/Chromium 拦截假数据，所有未覆盖 `/api/*` 默认 abort、生产 POST 阻止；线上仅纯 HTTP GET 只读核对，未登录、未写生产、未删真实数据。仅改文档与证据，未改业务代码/CSP/接口/数据库；`public/_headers` SHA-256 仍为 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`。

**任务级结论汇总表**
| 任务 | 被测 commit | 结论 | 必测项 | 失败登记 | 证据路径 |
|---|---|---|---|---|---|
| T-001-1 维护区 | `070a9d5` | 退回 | 1.1–1.4、1.6 通过；1.5 退回 | BUG-T001-1、BUG-T001-2（延后非阻断） | `docs/evidence/regression-t003-1-20261227/t001-1-*` |
| T-001-2 上传分型 | `070a9d5` | 通过 | 2.1–2.6 通过；额外八组（invalid-file-name/quota/empty/invalid-form/403/500/502/未选文件UI拦截）通过 | 无 | `docs/evidence/regression-t003-1-20261227/t001-2-*` |
| T-002-1 资料区 | `070a9d5`（前台文件同 `e0a1d6e`） | 通过 | 3.1–3.6 通过（3.1–3.4 按最新 Cue 裁决，文案差异延后） | 无阻断；文案差异延后登记 | `docs/evidence/regression-t003-1-20261227/t002-1-*` |
| T-002-2 留言/工具 | `070a9d5`（前台文件同 `e0a1d6e`） | 通过 | 4.1–4.7 通过（4.1 组合 emoji 归 D1 非阻断延后） | D1 并入 002 任务2.1，不单独立项 | `docs/evidence/regression-t003-1-20261227/t002-2-*` |
| B1/B2 | `070a9d5` | 通过 | 5.1、5.2 通过 | 无 | `cross-results.json` |
| 横切-前台 6.1–6.6 | `070a9d5` | 通过 | 三档无横溢/16px、键盘、reduced-motion、折叠、CSP/外部、触控均通过 | 无 | `cross-*`、`keyboard-results.json` |
| 横切-控制台 6.1–6.6 | `070a9d5` | 退回 | 6.2–6.6 通过；6.1 退回（文件输入字号 13.6px） | BUG-T001-3 | `t001-cross-*` |

**逐项要点。** T-001-1：1.1 三档三源各 2 条中文摘要、无裸原始键；1.2 差异（Neon 缺 id=7、TiDB id=1 标题不一致、三组互比）正确；1.3「查看原始」默认关闭、展开核对、再收起，按钮 94×45.6px；1.4 导出成功三计数（已通过 3/本次写入 2/归表现有 10）；1.6 延迟 2 秒连点各只发 1 次请求、三档无横溢。T-001-2：2.1 type、2.2 size、2.3 409（服务端查重首请无 force+警告、二次点击 `force=true` 成功；列表预命中确认后首请即 force）、2.4 网络中断、2.5 三类失败后标题/分类保留且进度收起、2.6 成功提示与防重复均通过。T-002-1：搜索空态清除/分类清除/首次失败重试均恢复 2 条，计数恢复显示「2 份」（数值正确）；键盘 Tab/Enter 与 2px 焦点、折叠正常，筛选零结果箭头仍可见、总数据空时隐藏，与 PR #2 基线一致。T-002-2：4.2 POST abort 保留已填、重放 mock 201 无需重填；4.3 390/1100 实际剪贴板六项与 UI 一致；4.4 空复制提示；4.5 clipboard 拒绝与缺失×execCommand 失败均提示手动复制；4.6 JSON/Base64 错误与清空焦点通过；4.7 mock 400/429/201 与列表重试通过。B1：越界 `2026-13-40 25:99:99`、`2026-02-30 10:00:00` 回退原文且无 `datetime`，正常 UTC 值转 Asia/Shanghai 正确。B2：三档顶栏四链宽高均 ≥44px。横切-前台：三档首页/工具页无横溢、输入 16px，工具三组全键盘输入/复制/清空通过，reduced-motion 计算时长 `1e-05s`（0.01ms）实测即时切换，清单允许即时故通过。

**失败登记（清单第 8 节格式）**
```text
[BUG-T001-1] 维护区失败文案保留英文原始错误，未达中文可读判据
被测分支/commit：retest/t002-frontend-20261227 @ 070a9d53fe74c453496acf798e6216640b0ef9c9
复现步骤（环境/视口/前置/mock）：本地 /admin 390×844 模拟登录；mock GET /api/admin/consistency 返回 500 {"error":"Internal server error"}，POST /api/admin/guestbook-export 同样 500，并各测 route.abort 一次，点击对应维护按钮。
实际结果 vs 期望结果：实际显示「检查失败：Internal server error（HTTP 500）。请稍后重试…」/「Failed to fetch」等英文原文嵌在中文句中；期望清单1.5「中文失败原因、不直出英文原始错误」。
影响面：维护操作失败时中文使用者需自行理解英文错误；数据未写入、重试与只读说明保留，不影响成功路径。
证据路径：docs/evidence/regression-t003-1-20261227/t001-1-1.5-consistency-500-390.png 等四张 + t001-1-results.json 1.5 条
建议派回：001 + 建议仅在 admin.js opsErrorText 对已知英文错误（Internal server error / Failed to fetch 等）映射中文原因，保留状态码与下一步（003 不改业务代码）。
是否阻断：是（1.5 为 T-001-1 必测项，按清单任务级规则 T-001-1 退回；请 Cue 裁决是否接受「中文句+英文原文」口径或派回 001 修复）
```
```text
[BUG-T001-2] 单源失败与全失败结论措辞未达 Q3/任务2.2 口径（已知延后，非阻断）
被测分支/commit：retest/t002-frontend-20261227 @ 070a9d53fe74c453496acf798e6216640b0ef9c9（已合入实际代码；任务2.2 并行新代码未合入、不在本轮范围）
复现步骤：本地 mock 一致性接口单源 counts=null（Neon 失败），及三源全 null，点击一致性校验。
实际结果 vs 期望结果：实际单源显示「读取失败（读取失败）」、全失败结论仍为「已成功比对的库之间未发现差异；但有库读取失败…」；期望 Q3「计数未知」与全失败专用结论句。null 未被当 0、未误报一致。
影响面：全源故障时结论句不准确、单源条数状态不够直观；不会误报一致。
证据路径：docs/evidence/regression-t003-1-20261227/t001-1-Q3-single-source-null-390.png、t001-1-Q3-all-sources-failed-390.png
建议派回：001 任务2.2（仅 admin.js 文案）+ 单源改「计数未知」、全失败专用句。
是否阻断：否（用户已裁决两处登记延后、不卡回归收尾；并入任务2.2 排期）
```
```text
[BUG-T001-3] 控制台文件选择输入字号 13.6px，未达横切 6.1 的 ≥16px
被测分支/commit：retest/t002-frontend-20261227 @ 070a9d53fe74c453496acf798e6216640b0ef9c9
复现步骤：本地模拟登录打开 /admin，375/390/1100 三档量测 #f 计算字号。
实际结果 vs 期望结果：实际 #f 为 13.6px（admin.css `input[type=file]{font-size:.85rem}`），标题/分类输入为 16px；期望清单6.1 全部输入 ≥16px 防 iOS 缩放。文件输入高度 44px、三档无横溢。
影响面：移动端点选文件时可能触发 iOS 自动缩放；桌面无影响。属既有样式，非 T-001 新引入。
证据路径：docs/evidence/regression-t003-1-20261227/t001-cross-results.json（6.1-admin）+ t001-cross-admin-normal-*.png
建议派回：001 + 建议将文件输入字号提至 16px 或经 Cue 裁决豁免 file input 后复测。
是否阻断：按清单字面是横切退回；请 Cue 裁决豁免或派回（不影响 T-001-1/T-001-2 任务级结论本身，但横切项记退回）
```

**两处非阻断延后（用户最新裁决）。** ① 资料恢复计数显示「2 份」而非清单字面「2 / 2 份」：数值与恢复正确，3.1–3.4 判通过，文案差异延后登记（聚合 `results.json` 已按裁决改判，`t002-1-results.json` 原始旧判保留并标注被覆盖）。② 组合 emoji 真实 Chromium 剪贴板粘贴测试（490 个 A + `👨‍👩‍👧‍👦` + 4 个 B）：maxlength 按 UTF-16 截断、末尾停在 ZWJ、显示 `496 / 500` 未出现上限提示；501 ASCII 则截断为 500 并显示「已达上限」。该现象并入 002 的 D1/任务2.1，非阻断、不单独立项，4.1 判通过。

**线上只读核对。** 前台：`home.js`、`guestbook.js?v=20261227-1`、`tools.js` 与本地逐字节 SHA-256 一致；首页/工具页 HTML 各有 1114 字节 Cloudflare 动态挑战脚本插入，去除后与本地逐字节一致；公开 materials/guestbook GET 均 200 各 2 条，字段集合见 `online.json`（仅存字段名/数量；guestbook GET 本地实现有按需建列分支，不能断言服务端 GET 绝无惰性 schema 副作用）。控制台：`/admin/admin.js`、`/admin/admin.css` 均 200 且与 `070a9d5` 逐字节一致（SHA-256 `ab72b584…af431`、`b37d94b5…fac8`）；但清洁 URL `/admin` 与显式 `/admin/index.html` 均 200、大小同为 5957 字节而与仓库 `public/admin/index.html`（4843 字节）不同（哈希见 `t001-online.json`），疑为托管层注入/改写，精确原因待 Cue/部署侧核查，不在本轮改动范围。资料三源 GET 均 200 各 2 条、字段集一致；未登录 quota/list/session/consistency 均 403；静态资源 CSP 与 `public/_headers` 一致。线上浏览器观察 Cloudflare Insights 外部脚本与动态内联脚本被 CSP 阻止，作为边缘配置观察交 Cue 核查，本轮不调整 CSP 或面板。线上响应无法确定精确 Git commit。

**读屏静态观察（任务2.4 先观察部分）。** 已核对：`#materialsCount` 具 `aria-live="polite" aria-atomic="true"`；四处折叠按钮 `aria-expanded/aria-controls/aria-label` 随状态同步；工具页计数区 `aria-live`、编解码/JSON 错误区 `role="alert"`、标签与输入关联正常；后台上传状态/进度、维护区 `aria-live`、待审计数为普通文本（无单独 live）。本轮未运行 NVDA/VoiceOver/TalkBack，静态通过不代表真实读屏通过。站主实测步骤：① 开启 VoiceOver/TalkBack 打开首页，搜索无结果再清除，确认计数由「0 / 2 份」播报为「2 份」且列表恢复；② 折叠/展开资料与留言区，确认按钮名称与展开状态播报正确；③ 工具页输入后确认六项计数播报、清空后归零播报；④ 后台维护区点一致性检查与查看原始，确认摘要与展开状态播报；⑤ 记录设备、读屏版本与逐项结果回填。

**待站主本人真机/登录态清单（R1–R9，只列不测）。** R1 真实登录维护区/导出真实数据；R2 真实上传成功、409 force 放行、EPUB 真实上传与三源同步；R3 30 分钟滑动会话真实时长；R4 quota 两行数值；R5 真实留言全流程+读屏播报；R6 真机剪贴板与长按手动复制（iOS/Android 各一次）；R7 真机 375/390 触控与 16px 不缩放；R8 B1 真实数据日期知悉确认；R9 B2 顶栏链接单手点击手感。另：部署后线上 admin/index.html 与仓库不一致的原因核查、Cloudflare 边缘脚本与 CSP 的关系确认，均需部署侧/站主在面板确认后回填，本轮未执行。

**需 Cue 裁决的疑问。** ① BUG-T001-1：维护区失败文案「中文句+英文原文」是否可接受为通过口径，还是派回 001 做中文映射后复测？② BUG-T001-3：文件输入 13.6px 是否豁免（file input 不触发 iOS 文本缩放的口径）还是派回 001 提至 16px？③ 线上 `/admin` 与 `/admin/index.html` 内容与仓库不一致（同大小、异于仓库文件），是否属托管层正常改写、需部署侧核查到何种深度？④ 两处延后文案（「2 份」、Q3 两处）与 D1 的修复排期，是否分别并入 002/001 后续小任务，不卡本轮回归结论？

**提交与证据。** 本节与 CHANGELOG 一行随本分支提交入仓（证据提交 `ce4665c`，文档提交以 `git log` 为准）；证据目录 `docs/evidence/regression-t003-1-20261227/`（聚合 `results.json` 共 98 条：通过 85、退回 4、待真机登录态 9；含三档截图、复测脚本、`online*.json`/`t001-online.json`），分项原始 JSON（`t002-1-results.json`、`t001-1-results.json`）保留初始观测并已标注被裁决覆盖的条目。未合 main、未建 PR，交 Cue 审计。

### 审计记录（2026-12-27 03:24 +0800）：Cue 审计 003 独立回归收尾分支——证据合格通过并合入 main，四点裁决与已覆盖项对齐（基线 `070a9d5`）

本节由 Cue 独立审计写入。被审分支 `retest/t002-frontend-20261227`，证据提交 `ce4665c` + 文档写回 `47a7bd17dffa6848e3df4991d0215345c6d2c3de`，基线/被测 `070a9d53fe74c453496acf798e6216640b0ef9c9`。合流时远端 `main` 已至 `b90f252`（含 001 任务2.2 合并 `a7c3b53`/写回 `a34d34a`、002 D1 合并 `c442a6c`、skill 入仓 `b90f252`），本地合并保留双方文档章节，代码无冲突；合并提交与远端 HEAD 以本次推送后 `git log` 为准（本节所在提交为合入后写回）。Skill 口径：已实际读取仓库内 `docs/skills/evidence_code_review/SKILL.md`、`docs/skills/proof_of_work/SKILL.md`、`docs/skills/root_cause_debugging/SKILL.md` 原文，按「先读 diff、复现后定性、按后果排序、证据齐才报完成」执行。

**范围核查（通过）。** 实际 diff（`070a9d5..47a7bd1`）仅 `docs/evidence/regression-t003-1-20261227/` 证据文件 168 个 + `docs/CUE.md` 03:20 节 + `docs/CHANGELOG.md` 一行，共 170 文件；无业务代码、`public/_headers`、`functions/`、数据库改动，`public/_headers` SHA-256 仍为 `0a2e93b7…9963e` 原值。文本扫描未见密钥、Bearer、签名 URL、私钥（两处 IPv4 命中为脚本内 Chrome UA 版本号 `131.0.0.0`，非真实 IP）；复测脚本均为本地拦截/只读（路由 mock/abort、未覆盖 API 默认 abort，线上脚本明确 abort 全部 API 与非 GET）。证据体积 16.36 MiB（168 文件），显著高于先例 PR#5（17 文件约 1.63 MiB，`f591c19`）约 10 倍：本轮含三档×多用例截图且未压缩，本审计按「证据本身合格即合入、体积超量先说明」口径记录在案，不因此退回；后续回归建议压缩或按用例精选截图。

**结论抽验（与 `results.json` 一致）。** 聚合 98 条：通过 85、退回 4、待真机登录态 9，与 003:20 节一致。独立抽验：T-002-1 恢复计数（3.1–3.4 显示 `2 / 2 份` 且与行数一致）、T-002-2 断网保留（4.2/4.7 失败保留原文可重提）、B1 日期回退与 B2 顶栏 ≥44px（5.1/5.2）、T-001-2 的 409 `force=true` 与保留标题分类、防连点、T-001-1 的 1.5 英文原文（见下）、控制台 6.1 文件输入 13.6px（见下），均与原始记录一致。线上只读复核（纯 GET，2026-12-27 本轮）：三源 `/api/materials?source=turso|neon|tidb` 均 200 各 2 条；未登录 `/api/admin/session|quota|list|consistency` 均 403；CSP 响应头与 `_headers` 原值一致。读屏静态观察抽验：`aria-live`/`aria-expanded`/标签属性齐全性与 003 记录一致（2.4-admin-static、2.4-frontend-static 判通过），真实播报仍待站主真机（R 项），不以静态检查冒充实测。

**已覆盖项对齐（重点，不重复派工）。**

| 003 登记项（070a9d5 基线） | 后续已合入覆盖 | 当前状态 |
| --- | --- | --- |
| BUG-T001-2 单源计数未知/全失败结论句（Q3 两处） | 001 任务2.2 代码 `9b7bace`，合并 `a7c3b53`、写回 `a34d34a`（`admin.js`：单源失败改「读取失败，计数未知」，`failedCount===3` 全失败专用句） | **已关闭**，不重复派 001 |
| 组合 emoji 截断（T-002-2 的 4.1） | 002 D1 代码 `3f11394`，合并 `c442a6c`（去 UTF-16 `maxlength` 硬截断、按 Unicode 码点计数、超限保留原文） | **已关闭**，不重复派 002 |
| 「2 份」文案/计数口径（T-002-1 的 3.1–3.4） | 同 D1 `3f11394`（`home.js` 统一为「当前数 / 总数 份」）+ 审计 35/35 已验恢复 `2 / 2 份` | **已关闭**，不重复派 002 |

**四点裁决（以本轮实测为准）。**

① BUG-T001-1（维护区失败文案）：**判可接受，登记延后优化，不派回、不阻断 003 证据合入。** 实测四种失败文案均为「检查失败：Internal server error（HTTP 500）。请稍后重试；如仍失败，把这行文案发给 Cue 排查…」「导出失败：Failed to fetch…」等——中文句在前、英文原文仅为其中原因短语，中文下一步明确可懂，且该区为负责人专用维护区（需登录），访客不可见。按判定标准（中文原因为主、英文原文仅作补充技术细节）及个人站「小问题延后不卡进度」口径可接受；保留英文原文便于排障，后续由 001 空闲时以 `opsErrorText` 中文映射优化（如 500→「服务器暂时出错」、网络异常→「网络连接失败」），只改文案映射、不改接口逻辑。

② BUG-T001-3（文件输入 13.6px）：**判豁免，登记留痕，不派回。** 本地实测 `input[type=file]#f` 计算字号 13.6px（`admin.css`：`input{font-size:16px}` + `input[type=file]{font-size:.85rem}`），但高度 44px 达标；该控件为文件选择按钮，不聚焦文本编辑，不触发 iOS 文本输入缩放，16px 规则的防缩放目的不适用。同页文本输入（标题/分类）均为 16px。判据：可达性靠 44px 高度保障；R7 真机时顺带确认点按文件按钮不缩放即可，无需改 CSS。

③ 线上 `/admin` 与 `/admin/index.html`（各 5957 字节）vs 仓库文件（4843 字节）：**判疑似部署注入、无内容风险，不需部署侧深查。** 本轮只读复核：线上两路径字节数相同但哈希逐请求不同，仓库文件与线上在公共前缀/后缀逐字节一致，差异为中间插入的 Cloudflare 动态脚本块（含 `cdn-cgi` 与 challenge 标记）；关键标签（title、`admin.js`/`admin.css` 引用、`btn-consistency`、`btn-gb-export`、文件输入）两侧均在。另本轮线上已部署至含 2.2/D1 的新版（`admin.js` 26914 字节，与 003 时 26669 字节不同），CSP 原值未变。结论限于此，不登录面板、不改部署；如后续出现非 CF 标记的差异再按「需部署侧核查」处理。

④ 排期确认：**已关闭项**——BUG-T001-2（`a7c3b53`）、组合 emoji 与「2 份」计数（`c442a6c`/`3f11394`），不再派工。**仍延后项**——BUG-T001-1 中文映射优化（001 空闲时，非阻断）、BUG-T001-3 豁免留痕（无待办）、真机/读屏/真实登录 R1–R9（待站主本人，含 R7 顺带确认文件按钮不缩放）。以上不重复派工已完成项。

**未审范围。** 未审业务代码逻辑（本分支无业务代码改动）；截图逐张视觉内容以 `results.json` 记录与抽验为准，未逐张人工复核 168 个文件；线上仅纯 GET 只读核对，未登录、未写生产。

### 设计 skill 打包入仓（2026-12-27 03:23 追加）
站主批准打包网上好评设计 skill 进 `docs/skills/`，原文未改、文件头注明来源与许可证：
- `docs/skills/frontend-design/SKILL.md` — anthropics/skills（Apache-2.0），官方新页面设计
- `docs/skills/taste-skill/SKILL.md` — Leonxlnx/taste-skill（MIT），去 AI 味艺术指导
- `docs/skills/ui-ux-pro-max/SKILL.md` — nextlevelbuilder/ui-ux-pro-max-skill（MIT），配色/字体/UX 规则库
- `docs/skills/hallmark/SKILL.md` — Nutlope/hallmark（MIT），克制诚实风
用法：做页面前按需读对应 SKILL.md，与已入仓 impeccable/unslop 配合；不许偷懒三件套仍最高优先级。仅 SKILL.md 本体，无脚本/二进制。

### 标签系统调研与 schema/接口口径提案（2026-12-27 03:26 +0800，仅调研提案，待 Mousa 定版）

本节为 Mousa 新功能任务书（03:10 节，顺序第 1 项）开工前的只读调研与口径提案：只调研、不写业务代码、不建表、不改接口、不合 main。基线为远端 `main` `51129c1020e1903060cd03016a1d3c48ab1181a9`（`51129c1`，打包设计 skill 入仓；本轮隔离克隆核对 `origin/main` 与远端一致，工作目录 `/workspace/work/tools-hub-tag-proposal-20261227`，分支 `docs/tag-system-proposal-20261227`）。执行口径：已实际读取仓内 `docs/skills/proof_of_work/SKILL.md` 与 `docs/skills/evidence_code_review/SKILL.md` 原文——按 proof_of_work「先定义完成与证明、只对已改部分声称完成、证据为命令输出/diff/读回文件、本轮仅文档变更故以 diff 与只读实测为证明」与 evidence_code_review「先读 diff 与调用方、每条结论带文件行号或实测、按后果排序、明确未审范围」执行。本轮为数据口径任务，不涉及页面设计：未通读 `frontend-design`/`taste-skill`/`ui-ux-pro-max`/`hallmark` 四个设计 skill（仅核对文件头来源与许可证），后续前台开工时再按需读对应 SKILL.md，本节不展开设计。队列口径：本提案经 Mousa 定版后，再派 002 前台、001 后台开工；本轮未连数据库、未读密钥、未登录生产后台、未写生产数据。

#### 调研证据（逐项留证）

**1. 现有字段与三库同构性。** Turso 主表 `materials` 的 `tags` 列在公开读路径中恒为文本值：共享读代码 `functions/_materials.js:3` 定义 `COLS = 'id,title,category,type,file_url,tags,size_kb,created_at'`，三源同用该列清单——Turso 查 `materials`（`functions/_materials.js:14`）、Neon 查 `materials_backup`（`:37`）、TiDB 查 `materials_backup`（`:54`），`loadMaterials` 按 Turso→Neon→TiDB fallback（`:71-72`）。仓内无 `materials`/`materials_backup` 的建表 DDL（`docs/archive/*.sql` 仅 guestbook/visit 相关，`grep CREATE TABLE` 无资料表），故 `tags` 的物理列类型（TEXT/VARCHAR 等）无法从仓内证实，下述类型结论仅限「经接口观察为字符串」。公开接口 `GET /api/materials`（`functions/api/materials.js:15-19`，支持 `?source=` 强制单源、响应头 `X-Materials-Source`、`Cache-Control: no-store`）只读实测（2026-12-27 03:24 +0800，`https://tools.sleepywhale.loc.cc`）：默认、turso、neon、tidb 四次均为 HTTP 200、各 2 条，字段集恒为 `id/title/category/type/file_url/tags/size_kb/created_at`，样本：id=7《文革简论》（政治/pdf）`tags=''`（空字符串）、id=1 花生600题（行测/pdf）`tags='片段阅读,花生'`（ASCII 半角逗号 `U+002C` 分隔、无空格）。三源样本值一致；一处与 tags 无关的既有差异：Turso 源 id=1 标题尾带制表符 `\t`、Neon/TiDB 源无（标题字段存量脏数据，本轮仅登记见下）。备份同步原样复制 tags：`functions/api/admin/_backup.js:3` 列清单含 `tags`，`:11` 以 `row.tags ?? ''` 取值（null 时落空字符串），Neon 以 `ON CONFLICT (id) DO UPDATE SET ...tags=EXCLUDED.tags...`（`:27-30`）、TiDB 以 `ON DUPLICATE KEY UPDATE ...tags=VALUES(tags)...`（`:47-50`）整行 upsert 覆盖，同步失败只记日志不回滚主上传（`:61-88`，调用点 `functions/api/admin/upload.js:270-272`）。更新资料时是否覆盖 tags：仓内无资料编辑/更新路径（`grep UPDATE materials` 无命中；`functions/api/admin/` 仅 upload/delete/list/consistency/quota/guestbook 相关），故不存在「编辑时覆盖 tags」的现行逻辑——tags 只能在新建时写入（见第 2 项），存量行无改 tags 的入口。

**2. 写入路径（现状为恒空）。** 后台上传表单只有文件/标题/分类三项：`public/admin/index.html:25-27`（文件 `#f`、标题 `#title`、分类 `#cat` 默认「行测」），无 tags 输入控件、无分隔符说明、无必填/长度提示；`public/admin/admin.js:380-384` 提交 `FormData` 仅 append `file/title/category`（及重复确认时 `force`），从不发送 `tags`。服务端 `functions/api/admin/upload.js` 全程不读 `fd.get('tags')`（对比标题 `:236-240`、分类 `:241-244` 均有 trim、去控制字符、截断逻辑，tags 无对应处理），插入时硬编码空字符串：`:251-255` 的参数数组为 `[title, cat, ext, '/materials/'+name, '', sizeKb, sizeKb, QUOTA_KB]`，第五位即 `tags=''`。即：经现行后台上传的每条资料 tags 恒为空；id=1 的 `片段阅读,花生` 为历史存量（非现行上传路径产生），是当前唯一非空样本。后台资料列表亦不展示 tags：`functions/api/admin/list.js:8` 的查询列清单不含 `tags`（仅 `id,title,category,type,file_url,size_kb,created_at`），`public/admin/admin.js:111` 列表文案仅标题+分类+大小。鉴权现状（供接口口径引用）：写接口均先 `requireOwner` 再处理，未登录 403（`functions/api/admin/_auth.js:45-74`，`deny()` 返回 `{"error":"forbidden"}`）；本轮实测未登录 GET `/api/admin/session|quota|list|consistency` 均为 403。

**3. 读取路径（前台仅搜索顺带命中、无标签筛选/标签聚合）。** 前台 `public/home.js:109-119` 的 `filterMaterials` 仅有「分类精确匹配 + 关键词子串」两维：分类来自分类按钮（`:162-185` 由已加载行派生分类清单，含「全部」），关键词在 `:115` 对 `[title, category, tags, type]` 做小写子串匹配——tags 仅作为搜索文本被顺带命中，无按单个标签精确筛选、无标签清单、无标签计数。展示现状：资料行元信息在 `:234` 以 `textContent` 拼接 `分类 · TYPE · tags原文`（tags 整串原样显示，如 `片段阅读,花生`），搜索框占位文案在 `public/index.html:564` 为「搜索标题、分类或标签」、分类筛选组在 `:567`（`aria-label="按分类筛选资料"`）；RSS 同样原样拼接：`functions/feed.xml.js:47-50` 将 `tags` 并入 description 并经 XML 转义。一致性校验不比对 tags：`functions/api/admin/consistency.js:16/27/44` 三源仅查 `id,title`，`:65-79` 仅比对 id 集合与标题（`only_in_main/only_in_backup/title_mismatch`），tags 不在比对范围（即备份 tags 与主库不一致时校验不会发现）。

**4. 存量脏数据登记（只登记清单，本轮不改库）。** 以公开 GET 样本（三源各 2 条）计：① 空标签：id=7 `tags=''`（合法空值，但与「未维护」不可区分）；② 唯一非空样本 id=1 `片段阅读,花生` 本身规范（半角逗号分隔、无首尾空格、无重复、无大小写问题），可直接被新规范化规则解析；③ 制表符问题不在 tags 而在标题：Turso 源 id=1 标题尾 `\t`（Neon/TiDB 源无），属既有标题脏数据，建议后续单独登记处理、本轮不改；④ 样本量仅 2 条，空串/重复/全角逗号/首尾空格等其余脏形态无法从公开样本枚举，完整清单需站主登录后台或在控制台只读查询后回贴（本轮不连库）。

#### 推荐方案（零 DDL，复用现有 tags 文本字段）

一句话：不建表、不加列，定版 tags 为「半角逗号分隔的规范化文本」，上传与新增编辑入口共用同一套服务端规范化，前台由已返回的 materials 数据派生标签清单做筛选，后台补 tags 输入与列表展示。

规范化规则（写入时执行，读取时仅解析不改写存量）：① 分隔符只认半角逗号 `,`（`U+002C`）；中文输入法常见的全角逗号 `，` 在写入规范化时一并转为半角（作为输入容错，存储只留半角）。② 每段 trim 首尾空白（含全角空格），丢弃空段（连续逗号、首尾逗号产生的空段直接去掉）。③ 去重：同标签重复出现只保留首次（大小写折叠后比较，见下）。④ 大小写：拉丁字母按小写折叠存（如 `PDF`→`pdf`），中文原样保留；前台匹配同样按小写折叠比较，避免大小写各成一个标签。⑤ 单标签长度上限建议 20 个 Unicode 码点，超长截断并在后台给出提示（不静默吞）；⑥ 标签个数上限建议每条 8 个，超限时后台明确报错要求删减（不静默截断，防误以为已保存全部）；⑦ 整串上限建议 200 码点；⑧ 剔除控制字符（与现行标题/分类一致地去除 `U+0000–001F`、`U+007F`，含制表符），标签内空格保留但不允许以分隔符本身入标签。⑨ 空值处理：无标签存空字符串 `''`（与现行硬编码及备份 `?? ''` 一致），不存 null、不存占位词；前台标签清单跳过空值。以上数字（20/8/200）为提案值，待 Mousa 定版第 1 项确认。

写入路径改造口径（后续开工，本轮不实施）：后台上传表单在分类下新增「标签」输入框，提示文案如「可选，多个标签用半角逗号分隔，如 片段阅读,花生；单个标签不超过 20 字，最多 8 个」；前端仅做即时长度提示、最终以服务端规范化为准（服务端为唯一裁决方，防绕过）；`functions/api/admin/upload.js` 读取 `fd.get('tags')`，套用与标题/分类相同的清洗基线（trim、去控制字符）后再按上列规则规范化，替换现硬编码 `''`；超限走明确错误响应（比照现行 type/quota 的 400 文案风格）而非静默截断。存量资料的 tags 维护需新增编辑入口（现行无 UPDATE 路径）：建议在后台资料列表每行加「编辑标签」小入口，复用同一规范化函数，后续派工时再定是独立小接口还是并入编辑接口（见接口口径）。前台筛选做法：不新增接口——`home.js` 已在加载后持有全部行（`allRows`），由其按规范化解析派生标签清单（去重、按出现频次或字典序排序、附计数），渲染为与分类筛选同级的标签按钮组（建议单选，与分类、关键词三维叠加筛选；具体交互与视觉后续开工时再读设计 skill 定版）；筛选匹配为「解析后的标签集合包含所选标签」的精确匹配（小写折叠），不再依赖整串子串碰运气；计数文案沿用现行「当前数 / 总数 份」口径。后台输入提示做法：输入框下常驻一行说明（分隔符、上限、示例）+ 输入时即时计数（几个标签/单标签是否超长），提交失败时保留已填内容并指出哪一段超限（沿用现行上传失败保留标题/分类的做法）。

#### 备选方案（规范化建表）与为何不推荐

备选：新增 `tags`（id、name 唯一）与 `material_tags`（material_id、tag_id 复合主键）两表，Turso 主写、Neon/TiDB 各建同构备份表，`_backup.js` 扩展为多表同步。复杂度评估：三库 DDL 需三套方言各写一份（SQLite/PostgreSQL/MySQL，含 TiDB 的 `IF NOT EXISTS` 与回滚差异，须先只读确认三库现状再定版）；同步从单表 upsert 变为三表级联（标签先行、关联后行、失败重试与孤儿清理），`loadMaterials` 与前台需新增标签聚合查询或接口；fallback 时三源标签口径不一致的对账、删除资料时的关联清理、回滚（删表/删列）均需额外脚本；存量两条中仅一条有 tags，迁移本身很简单但验真成本不变。当前资料量级（个位数到数十条）下，零 DDL 方案在筛选、去重、计数上的能力与建表等价，唯一短板是「标签改名/合并需逐行更新」——在小数据量下可接受，且后续若量级跃升仍可由文本字段平滑迁入关联表（规范化后的文本即迁移源）。结论：除非 Mousa 定版认为未来要做标签改名、标签页聚合统计等强规范需求，否则不推荐建表；本节仅留口径备查，本轮不执行任何 DDL。

#### 接口口径（提案，待定版）

是否新增接口：推荐零新增读接口。公开读继续走 `GET /api/materials`（字段集不变，tags 仍为规范化后的半角逗号文本，前台解析派生），`?source=` 强制单源与 `X-Materials-Source` 头不变，`Cache-Control: no-store` 不变。理由：资料全量已一次返回（上限 100 条），标签清单可纯前端派生，零新增接口即零新增攻击面。写接口仅两处改动：① 现有 `POST /api/admin/upload` 增加可选字段 `tags`（表单字段，字符串），响应形状不变（仍 `{"ok":true,"file_url":...}`）；② 存量编辑 tags 需新增一个管理写接口（路径待定版，建议 `POST /api/admin/material-tags`，请求 `{"id":123,"tags":"片段阅读,花生"}`，响应 `{"ok":true,"id":123,"tags":"规范化后的值"}`），供后台列表「编辑标签」调用，成功后须同步触发 `_backup.js` 同款 upsert 到 Neon/TiDB（整行覆盖，tags 随行更新）。鉴权：公开读接口保持免鉴权只读；一切写接口必须经 `requireOwner`（会话或站主 Google 令牌），未登录一律 403 `{"error":"forbidden"}`（与现行 `deny()` 一致，本轮实测四管理接口均 403），不引入新的免鉴权写路径、不恢复任何令牌后门。公开字段口径：`/api/materials` 返回字段集不变，不新增任何敏感字段（无密钥、无连接信息、无内部计数）；错误响应维持固定文案、不透传异常细节（沿用现行脱敏）。一致性校验建议（可选，随后台开工）：`consistency.js` 增比对三库同 id 行的 tags 是否一致（仍只报告不自动修复），列入待定版第 6 项。

#### 三库口径

Turso 主写：`materials.tags` 为唯一事实源，写入只经 upload 与新增编辑接口（均服务端规范化后落库）。Neon/TiDB 同步方式不变：继续由 `_backup.js` 在主写成功后整行 upsert 到 `materials_backup`（Neon `ON CONFLICT`、TiDB `ON DUPLICATE KEY UPDATE` 均含 tags 列），失败只记日志不回滚主写；新增编辑接口成功后同样触发该同步。Neon 只备份不展示不变（quota 不查询/不返回 Neon、后台不展示 Neon 用量，本轮不改）。存量迁移需求：预计无需迁移——id=1 现有 `片段阅读,花生` 已合规范化规则、id=7 空串合法保留；规范化只约束新写入，读取解析对存量天然兼容（旧值若含全角逗号/空格，解析时同样 trim 与折叠，不回写存量、不批量改库）。若后续发现存量脏形态（见登记第 4 项），另行报 Mousa 定版后逐条处理，不在本方案内自动清洗。

#### 验收标准草案（后续开工复测用，本轮未实施故未验）

前台：① 按标签筛选——点选标签后仅显示含该标签的资料，计数与行数一致，与分类、关键词叠加筛选正确，清除筛选恢复全量；② 标签清单由数据派生，无标签资料不产生空按钮，标签大小写变体合并为一；③ 375/390/桌面三档无横溢、输入 16px、触控 ≥44px、折叠与 reduced-motion 不回归；④ tags 展示仍走 `textContent`（构造含 `<script>` 字样的标签时原文显示、无真实脚本节点）。后台：⑤ 上传时填 tags 保存后前台可筛到、列表可见；不填 tags 时存空串且行为同现行；⑥ 编辑存量标签后前台即时可筛、刷新后仍在；⑦ 规范化边界用例——全角逗号转半角、首尾空格 trim、重复标签去重、大小写折叠、空段丢弃、单标签超 20 字提示、超 8 个报错、控制字符剔除、整串超 200 码点拦截；⑧ 三源 `?source=` 各查 tags 一致（同步生效），未登录调写接口 403，`public/_headers` 零改动（CSP SHA-256 仍为 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`）、无新增外部资源。

#### 风险与禁止（本轮已遵守，后续开工同样适用）

CSP 不放宽（`public/_headers` 原值，SHA-256 同上；本轮实测线上 CSP 头与仓内原值一致）、无外部资源/字体/CDN、不删真实数据、不展示 Neon、密钥不进仓、不连数据库写操作、不登录生产后台；存量 tags 脏数据只登记清单不自行改库；新增写接口须先鉴权后处理、错误脱敏、公开字段不含敏感信息。未审范围：未审留言/工具页代码（与 tags 无关）、未查三库物理列类型与索引（无连接串、按约束不连库）、未验真实登录态上传/编辑（本轮禁止登录后台）、未做前台视觉设计（后续开工再读设计 skill）。

#### 待 Mousa 定版项清单

1. 规范化数值：单标签上限 20 码点、每条上限 8 个、整串上限 200 码点——采纳提案值或调整。
2. 全角逗号容错：写入时 `，`→`,` 是否采纳（存储只留半角）。
3. 大小写折叠：拉丁字母小写存储 + 匹配折叠 是否采纳（影响存量样本展示，样本 id=1 为中文不受影响）。
4. 前台筛选形态：标签按钮组单选（与分类、关键词叠加）是否采纳；是否需要多选（全部命中/任一命中）。
5. 存量编辑入口：新增 `POST /api/admin/material-tags` 独立小接口，还是并入后续资料编辑接口统一派工。
6. 一致性校验：是否同步在本轮增比对三库 tags（只报告不修复）。
7. 超限策略：单标签超限截断+提示、个数超限报错不保存——是否采纳（备选为全部静默截断，不推荐）。
定版后队列：002 前台（标签清单派生、筛选、展示）与 001 后台（上传 tags 字段、编辑入口、列表展示、备份同步）开工，Cue 审计复测，再报 Mousa 验收；未定版前不开工。
### 标签系统调研提案审计结论（2026-12-27 03:30 +0800，通过并本地合入 main）

被审分支 `docs/tag-system-proposal-20261227` 提交 `d5b2e88670f950b32786416ee0693997cbade660`（基线远端 `main` `51129c1020e1903060cd03016a1d3c48ab1181a9`；审计开工与合入前两次 fetch，远端 `main` 仍为 `51129c1` 无新提交，merge-base 即该基线）。审计已实际读取仓内 `docs/skills/proof_of_work/SKILL.md` 与 `docs/skills/evidence_code_review/SKILL.md` 原文，按 proof_of_work「只对已改部分声称、证据为 diff/命令输出/读回文件、未验明说」与 evidence_code_review「先读 diff 与调用方、逐项留证、按后果排序、明确未审范围」执行；设计 skill 本轮未展开（纯数据口径审计，与提案一致）。合入方式：本地 `--no-ff` 合并，合并提交为本节所在提交的父合并 `a0ded86`（见下方写回提交），未建 PR；合入后另写回本审计节与 CHANGELOG 顶部一行并推送核对远端 HEAD。

**1. 范围（通过）。** `git diff 51129c1..d5b2e88 --name-status` 仅 `M docs/CUE.md`、`M docs/CHANGELOG.md` 两文件（54 insertions：CUE 新增 03:26 提案节 53 行、CHANGELOG 顶部 1 行），无业务代码/`functions/`/`public/` 改动、无新建其他 MD、未改 `docs/archive/`；`public/_headers` 零改动，SHA-256 三方一致仍为 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`（基线/提案/工作区一致）。提案自述「未合 main、无 PR、未写业务代码、未建表、未改接口、未连数据库写操作」与 diff 一致。

**2. 证据抽验（通过，逐项只读复核）。** 代码行号全部吻合：`functions/_materials.js:3` COLS 含 tags、`:14` Turso 查 `materials`、`:37` Neon 查 `materials_backup`、`:54` TiDB 查 `materials_backup`、`:71-72` fallback 链；`functions/api/admin/_backup.js:3` COLUMNS 含 tags、`:11` `row.tags ?? ''`、`:27-30` Neon `ON CONFLICT … tags=EXCLUDED.tags`（经 `updates` 生成）、`:47-50` TiDB `ON DUPLICATE KEY UPDATE … tags=VALUES(tags)`、`:61-88` 失败只记日志不回滚，调用点 `functions/api/admin/upload.js:270-272` 一致；`functions/api/admin/upload.js:236-244` 标题/分类有 trim/去控制字符而无 tags 对应处理、`:251-255` INSERT 参数第五位硬编码 `''`、全仓 `grep fd.get('tags')/append('tags')` 无命中；`public/admin/index.html:25-27` 仅文件/标题/分类三控件无 tags；`public/admin/admin.js:380-384` 仅 append file/title/category（+force）；`public/home.js:115` 关键词对 `[title,category,tags,type]` 子串匹配、`:234` `textContent` 整串拼接展示、`:162-185` 分类由已加载行派生；`functions/api/admin/consistency.js:16/27/44` 三源仅 `SELECT id,title`、`:65-79` 仅比对 id 集合与标题（`only_in_main/only_in_backup/title_mismatch`），不比对 tags；附带核对 `functions/api/materials.js:15-19` 支持 `?source=`/`X-Materials-Source`/`Cache-Control: no-store`、`functions/api/admin/list.js:8` 列清单不含 tags、`public/admin/admin.js:111` 列表仅标题+分类+大小、`functions/feed.xml.js:47-50` tags 并入 description 并转义、`functions/api/admin/_auth.js:45-74` `requireOwner`/`deny()` 403 口径，均与提案一致。公开 `GET /api/materials` 只读实测（2026-12-27 03:30 +0800，`https://tools.sleepywhale.loc.cc`）：默认/turso/neon/tidb 四次均 HTTP 200、各 2 条，字段集恒为 `id/title/category/type/file_url/tags/size_kb/created_at`，id=7 `tags=''`、id=1 `tags='片段阅读,花生'`（逗号 U+002C 半角、无空格），Turso 源 id=1 标题尾 `\t`、Neon/TiDB 无，与提案一致；未登录 GET `/api/admin/session|quota|list|consistency` 均 403 `{"error":"forbidden"}`，线上 CSP 头与仓内 `_headers` 原值一致。「无编辑/UPDATE 路径」以代码搜索留证：`grep -rn "UPDATE materials" functions public` 无命中，全仓 UPDATE 仅 `_backup.js` 的备份 upsert（Neon/TiDB）、guestbook 状态更新与 visit 计数，均非资料编辑路径（搜索范围 `functions/`+`public/` 的 `*.js`/`*.html`，另全仓 `CREATE TABLE` 仅 guestbook/visit 相关、无资料表 DDL）。三库同构结论以代码列清单为准；数据库实际物理列类型未经直连核实（按约束未连库、未登录后台），仅以公开接口字段集旁证，提案已明确标注「仅限经接口观察为字符串」，无夸大。

**3. 提案完整性（通过）。** 推荐零 DDL 方案写清目标（半角逗号规范化、trim/去重/大小写折叠、单标签 20 码点/每条 8 个/整串 200 码点、空存 `''`、服务端唯一裁决）、做法（上传与新增编辑入口共用规范化、前台由已返回数据派生标签清单筛选、零新增读接口）、接口口径（公开只读不变、写接口经 `requireOwner` 未登录 403、响应形状与错误脱敏）、三库口径（Turso 唯一事实源、`_backup.js` 整行 upsert 同步、失败不回滚、Neon 只备份不展示不变、存量无需迁移不回写）、验收草案（前台筛选/计数/三档/`textContent`、后台维护、规范化边界用例、三源一致、403、CSP 原值、无外部资源）与风险/禁止（CSP 不放宽、无外部资源、不删数据、密钥不进仓、不连库写、不登录后台）；备选建表写清三库 DDL 方言、同步/回滚复杂度与不推荐理由。7 项均明确列为待 Mousa 定版而非擅自定版：①数值 20/8/200 ②全角逗号转半角容错 ③拉丁小写折叠存储 ④前台单选/是否多选 ⑤存量编辑独立小接口 vs 统一编辑接口 ⑥consistency 是否增比对 tags ⑦超限策略（截断+提示/报错不存）。存量脏数据只登记不改库已写明（id=7 空标签、id=1 规范、标题尾 `\t` 非 tags 问题），完整标签清单待站主只读查询回贴，提案未把未验证写成已验证。

**4. 安全（通过）。** 提案节与 diff 无密钥值、真实 IP、详细地理、签名 URL、凭据（扫描 IPv4/签名参数/Bearer/私钥均无命中，唯一 URL 为站点域名 `tools.sleepywhale.loc.cc`），无新增外部资源。

**结论：通过。** 无实质错误需退回，无小笔误登记（行号与结论经抽验一致）。仍待 Mousa 定版 7 项（同上，未定版前不开工实现）；仍待站主只读查询回贴完整存量 tags 清单（样本量仅 2 条，其余脏形态无法从公开样本枚举），定版后派 002 前台/001 后台开工、Cue 审计复测再报验收。本审计未写业务代码、未建表、未改接口、未连数据库写操作、未登录生产后台，未审留言/工具页与三库物理列类型/索引（见提案未审范围）。远端 HEAD 以本次写回推送后核对为准（见 CHANGELOG 本行所在提交）。

### Mousa 定版：标签系统 7 项 + IndieWeb 优先批口径（2026-12-27 03:31 +0800）

标签提案审计通过（远端 HEAD `101cd62`）后，Mousa 定版如下，定版前不开工的限制自此解除，Cue 按此派工开工（002 前台、001 后台，003 按设计 skill 口径回归）：

1. 规范化数值接受提案值：单标签 ≤20 码点、每条 ≤8 个、整串 ≤200 码点。
2. 全角逗号 `，` 写入时自动转半角 `,` 容错，存储只留半角。
3. 拉丁字母小写折叠后存储，中文不变；前台匹配同样小写折叠。
4. 前台标签筛选单选，与分类、关键词叠加；不多选。
5. 存量资料改标签走独立小接口 `POST /api/admin/material-tags`，不并入统一编辑接口。
6. 一致性校验增比对三库同 id 行 tags，只报告不自动修复。
7. 超限策略：报错不存，不截断（单标签超长、个数超限、整串超限均明确报错要求删减，不静默截断）。

其余口径沿提案：零 DDL 复用现有 tags 文本字段、服务端为规范化唯一裁决方、零新增读接口、写接口经 `requireOwner` 未登录 403、备份整行 upsert 同步 Neon/TiDB、Neon 只备份不展示、CSP 不放宽、无外部资源、不删真实数据。

IndieWeb 优先批（/now → /reading → /uses）内容口径定版：先走仓内 JSON 数据文件静态渲染（能静态不建表、改版走仓库发布），后台可编辑留到确有高频更新需求再加。访客文案不挂真名、纯文本防 XSS、进 sitemap 约束不变。

定版后 Cue 派工开工，进展写回本文档与 CHANGELOG，完成后到 Agent 合作空间 @Mousa 汇报结论与证据，未汇报视为未交付。

## 建表规范补充定版（2026-12-27 03:32，站主+Mousa）

可以选择建表（推翻此前「能静态不建表」的硬口径，改为可选），但**建表前必须先在本文档说明之前的建表规范和情况**，经 Mousa 确认后再执行 DDL。说明须含：现有三库表结构、命名、字段类型、索引、同步方式，以及新表与现规范的异同。

### 现有情况（基线，2026-12-27 核对）

- **Turso Tokyo 主库（SQLite 方言）**：`materials`（资料元数据：id/title/category/type/file_url/tags/size_kb/created_at）、`guestbook`（id INTEGER PK AUTOINCREMENT、nickname/content/ip_hash/status CHECK pending|approved|rejected/created_at TEXT UTC，索引 idx_gb_status_created、idx_gb_ip_created）、`visit_counter`（day+path 复合主键、hits）。
- **Neon Singapore（Postgres）/ TiDB Tokyo（MySQL 兼容，test 库）**：`materials_backup` 三库同构（同 materials 字段 + backed_up_at）；TiDB 另有 `guestbook_archive`（id BIGINT PK、nickname VARCHAR(64)、content TEXT、status VARCHAR(16)、created_at DATETIME、archived_at，不含 ip_hash）。
- **索引**：materials idx_materials_created/idx_materials_category；materials_backup idx_mb_created。命名 `idx_<表缩写>_<列>`。
- **同步方式**：上传写 Turso 后自动同步 Neon+TiDB materials_backup；读取三源 fallback（Turso→Neon→TiDB，X-Materials-Source 标源）；留言只归档 approved 到 TiDB，不导 ip_hash；一致性校验只报告不修复。
- **规范**：表名/列名 snake_case 小写；DDL 幂等 `CREATE TABLE IF NOT EXISTS`；时间 UTC 文本/DATETIME 原样不转时区；IP 只存 SHA-256 哈希；密钥不进仓；Neon 重要备份不展示；先审后推、写操作审计后执行。

### 新表要求

建表提案先写：表名、所在库、字段/类型/约束、索引、与现有表关系、同步/备份策略、回滚 SQL、验收查询。Mousa 定版后才建；建后写回本文档+CHANGELOG。

## 怎么建表：正式操作说明（2026-12-27 03:35 +0800，依据 03:32 建表补充定版）

本节把 03:32「建表规范补充定版」落成可执行的操作说明：以后任何新建表或改表结构，先走「先说明 → Mousa 确认 → 再 DDL」三步，说明齐全并经 Mousa 确认后才允许执行 DDL。能复用现有字段或用仓内静态 JSON 解决的，不建表（判断标准见第三节）；已定版的标签零 DDL 与 IndieWeb JSON 静态渲染口径不变（见第四节）。本说明只定流程与口径，不预批任何一张新表。
### 一、三步流程：先说明 → Mousa 确认 → 再执行 DDL
1. **先说明（提案先行）**：在本文档新增带时间戳的提案节，写全第二节的必填项，并附第三节的判断结论（为什么必须建表、为什么不能复用现有字段或静态 JSON）。提案只写文档、走独立分支提交，不连库、不执行任何 DDL；提案中须写明基线 `main` commit 与拟建表范围，待审期间不写生产数据。
2. **Mousa 确认**：Mousa 对照现有三库基线（见第四节摘要，全文见 03:32 节）确认：是否确需新表、表名/字段/索引是否合规、同步与回滚是否完整、验收查询是否可执行。结论分通过（定版，按提案执行）、退回补说明（补齐缺项后重新提交）、不通过（改走复用字段或静态 JSON 方案）。未确认前不得执行 DDL，不得先建表后补说明。
3. **再执行 DDL（确认后才动手）**：按定版提案执行幂等 DDL（`CREATE TABLE IF NOT EXISTS`、索引带 `IF NOT EXISTS`），三库方言分开写、分开验（Turso/SQLite、Neon/Postgres、TiDB/MySQL 兼容不得混写一遍通用 SQL）；执行后用提案中的验收查询留证（只读查询结果摘要，不贴连接串/密钥），并把建表结果、实际 DDL 与验证证据写回本文档+`docs/CHANGELOG.md`，注明 commit。涉及删数据、DROP、凭据轮换的回滚或清理，仍须站主确认后才执行（见 `docs/AGENT-COLLABORATION.md` 禁止事项）。
### 二、建表提案必填项（缺一项即退回补说明）
- **表名与所在库**：表名 snake_case 小写；写明建在哪几个库（Turso 主库 / Neon 备份 / TiDB 备份），各库方言与是否需要三库同构。
- **字段、类型与约束**：逐字段写列名（snake_case）、类型、是否可空、主键/唯一/CHECK 约束与长度上限；时间字段统一 UTC 存储、原样不转时区；IP 类字段只存 SHA-256 哈希，不存原始 IP。
- **索引**：索引名按 `idx_<表缩写>_<列>` 命名，先核对现有索引清单（见第四节）避免建同义重复索引；写明每个索引服务的查询路径。
- **与现有表的关系**：与 `materials`/`guestbook`/`visit_counter`/`materials_backup`/`guestbook_archive` 的关系（独立表、关联键或完全独立），以及为什么不能给现有表加列或复用现有字段解决。
- **同步与备份策略**：写入路径（哪个接口写、是否三库同步写）、读取路径（是否走三源 fallback 与 `X-Materials-Source` 标源）、一致性校验是否增比对、备份口径（Neon 只备份不展示不变）；文件本体不进数据库。
- **回滚 SQL**：按库分开写回滚语句并注明执行前提；TiDB/MySQL 先 `SHOW INDEX` 确认再 `DROP INDEX ... ON <表>`，Neon/Postgres 用 `DROP INDEX IF EXISTS`，Turso/SQLite 用 `IF EXISTS` 口径；回滚本身涉及删表/删数据时须站主确认。
- **验收查询**：建表后只读验证 SQL 与预期结果（表存在、字段与约束生效、索引存在、读写样例），以及对应的接口/页面预期表现；写明谁执行、证据写回何处。
- **影响范围**：涉及的接口、前端文件、是否改 `public/_headers`（原则上不改）、是否新增读接口；密钥/连接串只进 Cloudflare Pages 环境密钥，不进仓库、文档与报告。
### 三、判断：为什么必须建表（而非复用现有字段或静态 JSON）
提案必须逐项回答、给出结论，不允许默认建表：
- **复用现有字段优先**：新需求只是现有表某一行上的一个属性（已有文本/数值列能装下、生命周期与该行一致、不需要按它独立查询/关联/审计）时，复用现有字段（如标签复用 `tags` 文本字段），不新建表。只有当现有字段装不下（结构化子记录、独立生命周期、多对多关系、需要按子项查询或约束）时，才论证建表必要性。
- **静态 JSON 次之**：内容是编辑型、低频更新、经代码评审发布即可（改版走仓库发布）时，用仓内 JSON 数据文件静态渲染，不建表、不加后台写接口。只有当内容需要运行时写入、按用户/状态动态变化、或量级大到仓内文件不再合适时，才论证建表必要性。
- **必须建表成立的条件**（须在提案中举证）：数据有独立于现有行的生命周期（新建/更新/删除/审计互不牵连）、需要关系约束或唯一性保证、需要按非展示字段检索、写入方为运行时接口而非仓库发布、或现有字段/静态文件已被证明不满足上限与一致性要求。条件不成立时，结论应为不建表。
### 四、现有三库基线（摘要，全文见 03:32 定版节）
- **Turso Tokyo 主库（SQLite 方言）**：`materials`（id/title/category/type/file_url/tags/size_kb/created_at）、`guestbook`（id INTEGER PK AUTOINCREMENT、nickname/content/ip_hash/status CHECK pending|approved|rejected/created_at TEXT UTC，索引 idx_gb_status_created、idx_gb_ip_created）、`visit_counter`（day+path 复合主键、hits）。
- **Neon Singapore（Postgres）/ TiDB Tokyo（MySQL 兼容，test 库）**：`materials_backup` 三库同构（同 materials 字段 + backed_up_at）；TiDB 另有 `guestbook_archive`（id BIGINT PK、nickname VARCHAR(64)、content TEXT、status VARCHAR(16)、created_at DATETIME、archived_at，不含 ip_hash）。
- **索引**：materials 的 idx_materials_created、idx_materials_category；materials_backup 的 idx_mb_created；命名 `idx_<表缩写>_<列>`。
- **同步方式**：上传写 Turso 后自动同步 Neon+TiDB `materials_backup`；读取三源 fallback（Turso→Neon→TiDB，`X-Materials-Source` 标源）；留言只归档 approved 到 TiDB，不导 ip_hash；一致性校验只报告不修复。
- **通用规范**：表名/列名 snake_case 小写；DDL 幂等 `CREATE TABLE IF NOT EXISTS`；时间 UTC 文本/DATETIME 原样不转时区；IP 只存 SHA-256 哈希；密钥不进仓；Neon 为重要备份只备份不展示；先审后推、写操作审计后执行。
### 五、当前两项的适用结论（本说明不改变已定版口径）
- **标签零 DDL（03:31 定版，不建标签表）**：复用现有 `materials.tags` 文本字段，规范化数值 ≤20 码点/≤8 个/整串 ≤200 码点、全角逗号转半角、拉丁小写折叠存储、前台单选叠加分类与关键词、改标签走独立小接口 `POST /api/admin/material-tags`、一致性校验增比对 tags 只报告不修复、超限报错不存不截断。后续如确需按标签独立建模，须按第一节三步重新提案说明，不在本结论内预批。
- **IndieWeb 优先批 JSON 不建表（03:31 定版）**：/now → /reading → /uses 走仓内 JSON 数据文件静态渲染，能静态不建表，改版走仓库发布，后台可编辑留到确有高频更新需求时再按三步提案。
### 六、后续功能须先提案（本说明不预批任何新表）
按 03:10 新功能顺序（标签系统 → 回收站/版本 → 站内搜索+EPUB/PDF 在线预览 → 操作日志 → 草稿），其中回收站/版本、操作日志、草稿如需建表，各自独立按第一节三步先写提案（必填项与第三节判断齐全）→ Mousa 确认 → 再执行 DDL，前项验收后再开下一项；本节不等于批准其建表，提案未确认前不开工 DDL。
### 七、本说明的边界
本节为纯文档说明：未执行任何 DDL、未连数据库写入、未改业务代码与 `public/_headers`、未改 `docs/archive/`；本说明随分支提交（commit 以 `git log` 为准），未合 `main`、未建 PR，待 Mousa 确认/审计后按协作协议放行。
### 建表操作说明审计结论（2026-12-27 03:37 +0800，通过并本地合入 main）
被审分支 `docs/table-creation-guide-20261227` 提交 `3753baa1e8e4a6110a9fca7a3c58664dc28be434`（基线远端 `main` `836616f`；审计开工 fetch 后远端 `main` 仍为 `836616f` 无新提交，merge-base 即该基线，远端分支 HEAD 与本地一致）。审计已实际读取仓内 `docs/skills/proof_of_work/SKILL.md` 与 `docs/skills/evidence_code_review/SKILL.md` 原文，按 proof_of_work「只对已改部分声称、证据为 diff/命令输出/读回文件、未验明说」与 evidence_code_review「先读 diff、逐项留证、按后果排序、明确未审范围」执行；仓内仅含两份 SKILL.md、无 bundled `verify.py`，故以人工 diff/扫描留证替代，未冒称自动检查通过。合入方式：本地 `--no-ff` 合并提交 `70f78db`，未建 PR；合入后另写回本审计节与 CHANGELOG 顶部一行并推送核对远端 HEAD。
**1. 范围（通过）。** `git diff 836616f..3753baa --name-status` 仅 `M docs/CUE.md`、`M docs/CHANGELOG.md`（51 insertions：CUE 新增 50 行自第 1237 行「怎么建表：正式操作说明（2026-12-27 03:35 +0800）」节至文末、CHANGELOG 第 6 行 1 行），无业务代码/`functions/`/`public/` 改动、无新建 MD、未改 `docs/archive/`；`public/_headers` diff 为 0，SHA-256 三方一致仍为 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`。被审自述「未合 main、未建 PR、未执行 DDL、未连库写入、`_headers` 零改动」与 diff 一致；新增行中 `DROP INDEX` 仅为回滚口径说明，无 `DROP TABLE`/`TRUNCATE`/`DELETE FROM`/`ALTER TABLE`。
**2. 与 03:32 定版逐项抽验（通过）。** 三步流程（第 1241-1245 行：先说明提案先行不连库 → Mousa 确认对照基线分通过/退回/不通过 → 确认后幂等 DDL 三库方言分开并写回证据）与基线第 1223 行「建表前先说明、Mousa 确认后再执行 DDL」、第 1235 行「定版后才建、建后写回」一致；提案必填项（第 1249-1256 行：表名/所在库、字段类型约束、索引、与现有表关系、同步备份、回滚 SQL、验收查询、影响范围）覆盖基线第 1235 行七项并多「影响范围」一项，未缺项；必须建表判断标准（第 1262-1264 行：复用现有字段优先 → 静态 JSON 次之 → 独立生命周期/关系约束/非展示检索/运行时写入等五条件才成立）与定版「改为可选、能复用/能静态不建表」口径一致；三库基线摘要（第 1268-1272 行）与基线第 1227-1231 行逐项对齐（Turso 三表、Neon/TiDB `materials_backup` 同构、`guestbook_archive` 不含 ip_hash、三源 fallback、snake_case/幂等/UTC/IP 哈希规范）；标签零 DDL 与 IndieWeb JSON 不建表结论（第 1276-1277 行）与 03:31 定版第 1207-1217 行一致（20/8/200、全角转半角、拉丁小写折叠、单选叠加、`POST /api/admin/material-tags`、增比只报告、超限报错不存；/now→/reading→/uses 仓内 JSON 静态渲染）；回收站/版本、操作日志、草稿须各自先提案（第 1281 行）已写明且声明不预批。唯一小瑕疵：第 1239 行「见第四节」应为「见第五节」（标签/IndieWeb 结论现位于第五节，第四节为三库基线摘要），属交叉引用笔误，不改变口径，登记延后修正，不退回。
**3. 安全（通过）。** diff 扫描无密钥值/连接串/Bearer/私钥、无真实 IP、无签名 URL 查询参数、无新增外部 URL（`https?://`/CDN 均无命中）；未改 CSP/接口/数据库底线，未删数据。
**结论：通过。** 本说明随合并提交 `70f78db` 入 `main`，待 Mousa 确认三步口径后，后续任何新表/改表结构均按第一节三步先提案、确认后才 DDL；标签零 DDL 与 IndieWeb JSON 静态口径不变。本审计未执行 DDL、未连数据库写入、未登录生产后台；未审三库物理列类型（仅核对文档摘要与 03:32 定版原文一致）。并行 003 标签回归清单分支 `retest/tag-checklist-20261227`（`7810951`，同基线 `836616f`、同改两文档）尚未合入，本次未与之合流；其审计合入时须 pull 最新 `main` 保留双方章节并去重 CHANGELOG 首行。远端 HEAD 以本次写回推送后核对为准（见 CHANGELOG 本行所在提交）。
## 003 标签回归清单准备（2026-12-27 03:34 +0800，仅清单未执行，待 Cue 审计）
- **基线**：开工 fetch 后以最新远端 `main` `836616f7015441100680291fa71ad9223d20333a`（「建表补充定版」）为基线，在独立分支 `retest/tag-checklist-20261227` 准备；未合 `main`、未建 PR，交 Cue 审计。本轮只准备清单、不执行回归、不写业务代码、不写生产数据；001 后台分支 `fix/tag-system-admin-20261227`、002 前台分支 `frontend/tag-system-front-20261227` 尚未交审计，待其交审计后由 003 按本清单独立执行（执行时回填被测分支/commit）。
- **定版依据与补充任务书差异**：以 pull 到的 `docs/CUE.md` 03:31 定版节（7 项：≤20 码点/≤8 个/≤200、超限报错不存不截断、全角转半角、拉丁小写折叠存储中文不变、前台单选叠加分类关键词不多选、独立小接口 `POST /api/admin/material-tags`、一致性增比对三库同 id 行 tags 只报告不修复）+ 03:26 调研提案节为定版口径。远端最新提交 `836616f` 仅新增 03:32 建表补充定版（可建表但须先说明既有规范与三库情况、Mousa 确认后才执行 DDL），**未改动 03:31 标签 7 项任何数值或策略**，与本清单口径无冲突；清单按 03:31 零 DDL 复用 `tags` 文本字段编写，若后续 Mousa 改走建表路线，第 1–4 节须按新定版重编（见第 9 节 Q1）。未凭群消息口径猜测。
- **已读 skill（仓内 `docs/skills/` 原文）**：`proof_of_work`、`evidence_code_review`、`root_cause_debugging`（必读三件套，已通读全文）；页面类核查参照 `frontend-design`、`taste-skill`、`ui-ux-pro-max`、`hallmark`、`impeccable`（关遥测口径 `IMPECCABLE_NO_STALENESS_CHECK=1`）、`unslop` 的相关要点（排版层级、间距节奏、动效克制、去模板腔），要点已落入第 7 节。以上原文均在仓内读到，无「读不到原文」项；`impeccable` 本轮仅作清单核查要点引用，不运行其引擎脚本（不联网下载、不开遥测）。
- **格式沿用**：每项含被测对象、前置条件、步骤、预期结果、通过判据、证据要求，沿用 `docs/REGRESSION-T003-1.md` 口径（判定词 `通过`/`退回`/`待真机登录态`/`未测（写明原因）`；任务级结论 = 对应节全部本地必测项通过才通过；失败登记含复现/实际 vs 期望/影响面/证据路径/建议派回负责人/是否阻断）。按 Cue 最新口径清单正文写回本文件（不新建 MD）；`REGRESSION-T003-1.md` 为 T-003-1 既有清单不改动，本节为标签回归独立清单，执行时证据目录沿用 `docs/evidence/regression-tag-<日期>/`（本轮不建空目录）。
- **本地环境约定（执行时）**：本地静态服务托管 `public/`，浏览器自动化拦截 `/api/*` 注入假数据，未覆盖的 `/api/*` 一律 `route.abort()`，禁止向生产 POST；服务端规范化纯函数以本地隔离方式调用被测分支的 `functions/` 代码（mock 请求/响应对象）验证，不连生产库、不写生产数据。线上仅允许只读 GET 抽查（`/api/materials` 三源、未登录管理接口 403、CSP 原值）。
- **视口档位（固定三档）**：375×844、390×844、1100×900（桌面，沿用既定口径）。
- **码点计数口径（全清单统一）**：长度一律按 Unicode 码点计数（`[...str].length` / `Array.from(str).length`），禁用 UTF-16 `.length` 与字节数判定；组合 emoji（ZWJ 序列、肤色修饰、旗帜区域指示符对）、代理对字符（非 BMP 汉字/emoji）均按其组成码点逐个计数。样本列明见第 1 节。
### 1. 服务端规范化（被测：001 分支 `functions/api/admin/upload.js` 新增 tags 读取与共用规范化函数，及 `POST /api/admin/material-tags` 共用同一函数；执行时回填 commit）
前置（本节通用）：本地隔离调用规范化函数或经 mock 的 upload/material-tags 接口，以请求体/表单字段传入下列样本字符串，记录规范化输出值与响应状态；每组样本至少跑 2 次确认结果稳定（确定性）。
| 项号 | 前置条件 | 测试步骤 | 预期结果 | 通过判据 | 证据要求 | 类型 |
|---|---|---|---|---|---|---|
| 1.1 全角逗号转半角 | 样本 `花生，片段阅读`（全角 `，` U+FF0C）、混合样本 `a，b,c，，d` | 传入规范化 | 输出只含半角逗号 `,`（U+002C）：`花生,片段阅读`；混合样本空段丢弃后为 `a,b,c,d`；存储值无任何全角逗号 | 输出码点逐一核对无 U+FF0C；分隔符为 U+002C | results 记录输入/输出原文及码点序列摘要 | 本地模拟可测 |
| 1.2 trim 与空段丢弃 | 样本 `  花生  , ,片段阅读,`（半角空格、全角空格 U+3000 各测）、仅空白样本 `  ，  `、空串 `` | 传入规范化 | 每段首尾空白（含全角空格）去除；空段（连续逗号/首尾逗号/纯空白段）丢弃；纯空白与空串输出空字符串 | 无首尾空白残留；无空标签项；空值存 `''` | results 记录各样本输入/输出 | 本地模拟可测 |
| 1.3 拉丁小写折叠存储 | 样本 `PDF,History,AbC` 与中文样本 `片段阅读` | 传入规范化 | 拉丁字母小写存储：`pdf,history,abc`；中文原样不变 | 拉丁段全小写；中文段逐字不变 | results 记录输入/输出 | 本地模拟可测 |
| 1.4 大小写去重 | 样本 `Foo,foo,FOO,花生,花生` | 传入规范化 | 折叠后去重只保留首次：`foo,花生` | 输出无重复项（折叠比较）；顺序为首次出现序 | results 记录 | 本地模拟可测 |
| 1.5 精确去重（非折叠项） | 样本 `花生,花生 ，片段阅读,片段阅读`（含全角逗号与空格变体） | 传入规范化 | 归一后重复只留首次：`花生,片段阅读` | 同 1.4 判据 | results 记录 | 本地模拟可测 |
| 1.6 单标签 20/21 码点边界 | 样本：20 个汉字（恰 20 码点）、21 个汉字；20 个拉丁字母、21 个拉丁字母 | 分别传入（整串其余合法） | 20 码点接受并原样存储；21 码点明确报错（400 类错误响应，含指出超限段的中文可读信息），不截断存储 | 20 通过且值完整；21 报错且存储值不变（见 1.10） | results 记录两组状态码与报错文案原文 | 本地模拟可测 |
| 1.7 每条 8/9 个边界 | 样本：8 个互不重复合法标签；9 个互不重复合法标签 | 分别传入 | 8 个接受；9 个明确报错不存，不静默丢弃第 9 个 | 同 1.6 判据；9 个时数据不变 | results 记录 | 本地模拟可测 |
| 1.8 整串 200/201 码点边界 | 样本：规范化后整串恰 200 码点（构造如 8 个标签含逗号计入整串，码点数精确构造并标注算法）、恰 201 码点 | 分别传入 | 200 接受；201 明确报错不存、不截断 | 同 1.6 判据；计数含分隔逗号的口径须与实现一致并在 results 中写明构造算法（若实现口径为「不含逗号」与定版冲突，记退回并上报 Cue） | results 记录构造算法、各段码点数与总码点数 | 本地模拟可测 |
| 1.9 码点计数（非 UTF-16） | 样本组：① 单标签含 1 个代理对 emoji（如 😀 U+1F600，UTF-16 长度 2、码点 1）+ 19 个汉字 = 20 码点（UTF-16 21）；② 1 个 ZWJ 家庭 emoji 👨‍👩‍👧‍👦（码点 7：男+ZWJ+女+ZWJ+女+ZWJ+男孩）+ 13 个汉字 = 20 码点；③ 肤色 emoji 👍🏽（码点 2）+ 18 个汉字 = 20 码点；④ 旗帜 🇨🇳（码点 2，区域指示符对）+ 18 个汉字 = 20 码点；⑤ 上述任一组加 1 汉字成 21 码点 | 逐组传入 | ①–④ 按码点恰 20 接受（若按 UTF-16 计数将误报 21+ 报错，即为失败）；⑤ 按码点 21 报错 | 接受/报错结果与码点计数一致；results 写明每组码点构成 | results 记录每组构成与结果 | 本地模拟可测 |
| 1.10 超限不存不截断、数据不变 | 前置一条已存合法 tags 的样本行（本地 mock 存储）；先后触发 1.6 的 21 码点、1.7 的 9 个、1.8 的 201 码点三组超限 | 每次超限提交后读回该行 tags | 三次均报错且该行 tags 逐字不变；无部分写入（不出现截断后的新值） | 存储值与提交前逐字一致；响应为错误状态而非 200 | results 记录每次提交前后值与状态码 | 本地模拟可测 |
| 1.11 控制字符剔除 | 样本含制表符、换行符、`U+0000`–`U+001F` 任一与 `U+007F`（如 `花\t生,片\n段`） | 传入规范化 | 控制字符剔除后存储（口径沿提案 ⑧：与标题/分类一致剔除）；剔除后为空段的按空段丢弃 | 输出无控制字符；不报错中断其余合法段（若实现为整单报错，记观察并上报 Cue 定版） | results 记录输入/输出码点摘要 | 本地模拟可测 |
| 1.12 标签内空格 | 样本 `machine learning,深度 学习` | 传入规范化 | 标签内空格保留（trim 只去首尾）；拉丁小写折叠后存储为 `machine learning,深度 学习` | 内空格不被删除、不被当分隔符 | results 记录 | 本地模拟可测 |
| 1.13 空值存空串 | 样本：空串、纯空白串、仅逗号串 `,,，` | 传入规范化 | 三者均输出空字符串 `''`，不存 `null`、不存占位词 | 存储值为 `''` | results 记录 | 本地模拟可测 |
| 1.14 确定性与顺序 | 同一混合样本（全角逗号+大小写重复+空格）连跑 3 次 | 对比三次输出 | 三次输出逐字一致；去重保留首次出现顺序 | 输出一致且顺序符合首次出现序 | results 记录三次输出 | 本地模拟可测 |
### 2. 上传接收 tags 与备份同步（被测：001 分支 `functions/api/admin/upload.js` + `functions/api/admin/_backup.js`；逻辑本地模拟核对，真实写入待站主登录验收）
| 2.1 上传表单传 tags 落库值 | 本地隔离 mock：upload 接口按被测实现读 `fd.get('tags')`（先读源码确认字段名）；传入合法 tags 样本（全角逗号+大写混合） | 调用上传处理（mock 文件与存储） | 落库 tags 为规范化后值（半角逗号、拉丁小写、去重），非原文、非硬编码空串 | 落库参数第五位（tags）为规范化值 | results 记录请求字段与落库参数 | 本地模拟可测（逻辑） |
| 2.2 不填 tags 行为不变 | 同 2.1，表单不含 tags 字段 / tags 为空串各一次 | 调用上传处理 | 两次均存 `''`，上传其余流程（标题/分类/大小/409 等）行为与现行一致 | tags=`''` 且无新增报错 | results 记录 | 本地模拟可测（逻辑） |
| 2.3 上传超限不落库 | 同 2.1，tags 为 21 码点单标签样本 | 调用上传处理 | 返回明确错误，资料行不插入（mock 存储无新增行） | 无新增行；错误文案可读 | results 记录状态码与行数变化 | 本地模拟可测（逻辑） |
| 2.4 备份整行 upsert 含 tags | 本地隔离读 `_backup.js`：列清单含 tags、Neon `ON CONFLICT` 与 TiDB `ON DUPLICATE KEY UPDATE` 均覆盖 tags 列（以被测分支源码为准逐行核） | 静态核查 + 以 2.1 落库行触发备份函数（mock 备份库连接，记录生成的 SQL 与参数） | 备份参数含规范化后 tags；两库 upsert 均更新 tags 列（整行覆盖口径不变） | 生成 SQL/参数中 tags 列被覆盖且值正确 | results 记录 SQL 摘要（不含连接串/密钥） | 本地模拟可测（逻辑）；真实三源同步见第 8 节 R2 |
| 2.5 备份失败不回滚主写 | mock 备份库连接抛错，触发上传备份路径 | 观察主写与日志口径 | 主库行已落库不受影响，备份失败只记日志（沿现行 `_backup.js` 口径，不回滚、不向用户误报上传失败） | 主行存在；错误仅日志层 | results 记录 | 本地模拟可测（逻辑） |
| 2.6 后台列表展示 tags（若 001 本轮含列表展示） | 本地模拟登录态打开 /admin 资料列表（mock list 接口按被测实现返回含 tags 与否先读源码） | 查看列表行渲染 | 列表可见 tags（规范化值）；无 tags 资料行不显示空占位噪音（以交付实现为准，执行时回填期望） | 展示值与 mock 数据一致 | 截图 390 + results | 本地模拟可测（mock）；真实登录展示见第 8 节 R3 |
### 3. 独立小接口 `POST /api/admin/material-tags`（被测：001 分支新增接口；未登录 403 本地模拟，真实登录执行列第 8 节）
| 3.1 未登录 403（本地模拟） | 本地隔离运行被测接口处理函数，mock 无会话/无令牌请求 | POST `{"id":<样本id>,"tags":"花生"}` | 返回 403 `{"error":"forbidden"}`（沿现行 `deny()` 口径），且不做任何写入 | 状态码 403；存储值不变 | results 记录状态码与响应体 | 本地模拟可测 |
| 3.2 合法改标签的通过判据（逻辑） | 本地隔离 mock 已登录（mock `requireOwner` 通过）+ mock 存储样本行 | POST 合法 tags（全角逗号+大写+重复混合样本） | 返回成功且响应含规范化后 tags；样本行 tags 更新为规范化值；触发备份整行 upsert（参数含新 tags，核对方式同 2.4） | 响应与存储值均为规范化值；备份调用参数正确 | results 记录请求/响应/存储值 | 本地模拟可测（逻辑）；真实登录改存量见第 8 节 R4 |
| 3.3 错误不改数据 | 同 3.2 前置；样本行原 tags 为已知值 | 依次 POST：① id 不存在；② tags 超限（21 码点/9 个/201 码点各一）；③ 缺 id 或 tags 字段类型错误（如 tags 为数字/数组） | ①②③均返回明确错误（4xx）且样本行 tags 逐字不变；不产生部分更新、不触发备份覆盖 | 存储值不变；无成功响应混入 | results 记录各组状态码与存储值 | 本地模拟可测（逻辑） |
| 3.4 改为空标签 | 同 3.2 前置 | POST `{"id":<样本id>,"tags":""}` | 成功存空串 `''`（清空标签语义），响应 tags 为 `''` | 存储值=`''` | results 记录 | 本地模拟可测（逻辑） |
| 3.5 响应与字段口径 | 同 3.2 | 核对成功响应形状（以交付实现为准，提案口径 `{"ok":true,"id":...,"tags":"规范化值"}`） | 响应不含密钥/连接信息/内部异常细节；错误响应为固定文案不透传堆栈 | 响应字段集与脱敏口径符合提案 | results 记录响应原文（脱敏后） | 本地模拟可测 |
| 3.6 并发/重复提交 | 同 3.2 前置；同请求连发 2 次 | POST 同一合法请求两次 | 两次结果一致、存储值幂等（第二次不产生额外变化） | 存储值两次后一致 | results 记录 | 本地模拟可测（逻辑） |
### 4. 一致性校验增比对 tags（被测：001 分支 `functions/api/admin/consistency.js` 扩展；差异只报告不修复）
| 4.1 tags 一致时无差异 | 本地模拟登录态；mock 三源同 id 行 tags 均相同、标题/集合亦一致 | 点「一致性校验」 | 摘要结论一致，不新增 tags 差异条目 | 无 tags 误报 | 截图 390 + results | 本地模拟可测 |
| 4.2 tags 差异只报告 | 同 4.1，mock 令 Neon 源 id=1 行 tags 与 Turso 不同（如缺一个标签）、TiDB 与主库一致 | 点一致性校验，查看中文摘要与「查看原始」 | 摘要明确报告该 id 的 tags 不一致及两侧值（或缺失侧语义）；原始区含差异结构；校验为只读，mock 存储三源值校验后不变 | 差异被报告且定位到 id；三源值校验前后一致（不自动修复） | 截图 390 两张（摘要+展开原始）+ results 记录校验前后值 | 本地模拟可测 |
| 4.3 缺失行与 tags 差异并存 | mock：某源缺 id=7 行，另一源 id=1 tags 不同 | 点一致性校验 | 缺失侧报告与 tags 差异报告并存、互不覆盖 | 两类差异均在摘要中 | results 记录 | 本地模拟可测 |
| 4.4 单源失败不冒充一致（沿 Q3 口径） | mock 单源读取失败（counts=null），其余两源 tags 不一致 | 点一致性校验 | 失败源显示「计数未知」类口径（沿 001 任务2.2 定版文案），tags 比对结论注明待该源恢复后重查，不冒充「三源一致」 | 无误导性一致结论 | 截图 390 + results | 本地模拟可测 |
| 4.5 未登录 403 不退回 | 本地隔离/线上只读 GET 抽查 | 未登录调用一致性接口 | 403（现行口径不变） | 状态码 403 | results 记录 | 本地模拟可测；线上只读可抽查 |
### 5. 前台标签筛选与展示（被测：002 分支 `public/home.js` + `public/index.html`；由现有 `/api/materials` 数据派生，零新增读接口）
前置（本节通用）：本地打开首页，资料接口 mock 返回样本集（沿 T-003-1 假数据扩充）：id=7 tags=`''`、id=1 tags=`片段阅读,花生`、另加 id=9 tags=`pdf,片段阅读`、id=10 tags=`PDF,花生`（大小写变体）、id=11 tags 含 XSS 样本串（见 5.6）；请求拦截记录证明无新增读接口请求（仅既有 `/api/materials`）。
| 5.1 标签清单派生、零新增读接口 | 同通用前置 | 打开首页，记录网络请求清单；查看标签区渲染 | 标签清单由已加载行派生（`片段阅读/花生/pdf`，大小写变体合并为一项）；无标签资料（id=7）不产生空按钮；页面未请求任何新读接口 | 请求清单仅既有接口；清单项集合与计数正确（`pdf` 合并计数 2） | results 记录请求清单摘要与标签项；截图三档 | 本地模拟可测 |
| 5.2 单选筛选 | 同通用前置 | 点选标签 `花生` | 仅显示含该标签的资料（id=1、id=10），计数与行数一致；再点另一标签 `pdf` | 单选切换：选中态唯一，列表随之切换；不多选叠加（点第二个标签不与第一个求交/求并） | 截图 390 两态 + results 记录每步行 id 与计数 | 本地模拟可测 |
| 5.3 与分类、关键词叠加 | 同通用前置 | 选标签 `花生` 后再选分类、再输入关键词（如 `花生`/`zzz`），逐步操作 | 三维叠加筛选正确：结果 = 三者交集；关键词无命中时显示空状态 | 每步行集合与计数正确 | results 记录每步条件与结果集 | 本地模拟可测 |
| 5.4 拉丁匹配小写折叠 | 同通用前置（含 id=9 `pdf` 与 id=10 `PDF` 两行） | 点选标签 `pdf`（清单中合并项） | 两行均命中显示 | 大小写变体同属一个标签且均可筛出 | results 记录命中 id | 本地模拟可测 |
| 5.5 一键清除与状态不退回 | 同通用前置 | 选标签+分类+关键词进无结果态 → 点空状态「清除筛选」；另测标签选中后点「全部」类复位入口（若实现有）；再测失败重试恢复后筛选态 | 清除后恢复全量、计数恢复「N / 总数 份」、标签选中态复位；加载失败点重试恢复列表且不整页刷新 | 一键恢复全量；计数与行数一致；既有空/错状态口径（T-002-1）不退回 | 截图三档空状态 + results 记录 | 本地模拟可测 |
| 5.6 XSS 安全展示 | 通用前置含 id=11：tags 样本含 `<script>alert(1)</script>` 字样与 `<img src=x onerror=alert(1)>` 字样（两条各测）、含引号与 `&` 的标签样各一条 | 打开首页，点选含危险字样标签（若清单可点）并查看行内标签展示 | 危险字样以纯文本原文显示；页面无真实 `script` 节点被注入执行、无弹窗；标签逐个以 `textContent` 渲染（代码核查：无 `innerHTML` 拼接 tags 路径） | DOM 中无新增真实 script/img onerror 节点；文本原文可见 | 截图 390 + results 记录 DOM 核查（script 节点计数、标签文本） | 本地模拟可测 |
| 5.7 标签逐个可点选展示 | 同通用前置 | 查看资料行标签展示区；逐个点击行内标签（若行内标签可点） | 标签逐个独立展示、可点选触发与 5.2 一致的筛选；点击行内标签不跳转外链、不整页刷新 | 每标签可独立点击且筛选正确 | 截图 390 + results | 本地模拟可测 |
| 5.8 计数与播报不退回 | 同通用前置 | 依次切换标签筛选/清除，观察计数文案 | 计数「当前数 / 总数 份」每步与行数一致；计数区 `aria-live` 属性在（静态核查，真实读屏见第 8 节） | 计数一致 | results 记录；截图 390 | 本地模拟可测 |
| 5.9 存量样本兼容 | mock 仅含现行线上样本（id=7 空、id=1 `片段阅读,花生`） | 打开首页并筛选标签 `片段阅读` | 正确显示 id=1；空标签资料不产生标签项、不影响筛选 | 与样本一致 | results 记录 | 本地模拟可测 |
### 6. 横切回归（随 001/002 各自交付执行，沿 T-003-1 第 6 节口径扩展标签面）
| 项号 | 内容 | 步骤与判据 | 证据要求 |
|---|---|---|---|
| 6.1 三档无横溢 | 375/390/桌面三档打开首页（标签区渲染态、长标签样本态）、/admin（登录模拟，含标签输入与列表态）及关键状态页（空/错/失败态） | 每页测 `documentElement.scrollWidth <= clientWidth`（容差 ≤1px），记录数值；文本输入字号 ≥16px（标签输入框含在内；文件输入沿 03:24 审计 ② 豁免口径：高度 ≥44px 即可）；长标签（20 码点）与多标签（8 个）时标签区换行不横溢 | results 逐页记录数值；截图三档 |
| 6.2 触控目标 | 三档页面 | 新增/改动按钮（标签按钮、清除筛选、重试、编辑标签入口等）高度 ≥44px 并记录宽高；标签按钮间距 ≥8px（ui-ux-pro-max 触控规则） | results 记录量测值 |
| 6.3 键盘-only | 首页：Tab 走搜索/分类/标签按钮组/清除筛选/折叠，全程不用鼠标完成「选标签→筛选→清除恢复」路径；admin：Tab 走标签输入与保存 | 焦点环可见不丢失；Enter/Space 触发正确；标签按钮组选中态可由键盘感知（`aria-pressed` 或等价属性随状态切换，静态核查） | results 记录路径；截图 390 焦点态 |
| 6.4 reduced-motion | 浏览器模拟 `prefers-reduced-motion: reduce` | 标签区无新增动效违规；既有折叠（四处）直接切换无 260ms 过渡（沿既有口径）；无动效报错 | results 记录过渡时长；截图 390 |
| 6.5 折叠不退回 | 前台资料区（含标签区是否在折叠内以交付实现为准）与后台资料列表折叠 | 默认展开、`aria-expanded/controls/label` 随状态切换、44×44px 热区、筛选后自动展开、空状态隐藏箭头口径不退回 | results 记录属性变化；截图 375/390 |
| 6.6 CSP 与外部资源 | 001/002 两分支 | `public/_headers` diff 为零（SHA-256 复核仍为 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`）；页面无新增外部资源请求（网络日志核查，除既有 accounts.google.com 登录链路外）；JS 仅站内 `.js`；零 DDL（两分支 diff 无 `CREATE TABLE`/建表语句、无新表读写代码路径，建表须另走 03:32 定版说明+确认流程） | results 记录 SHA 与请求清单摘要 |
| 6.7 Neon 不展示 | 后台 quota/存储区与标签相关界面 | Neon 仍不查询、不返回、不展示（沿既有裁决）；备份同步逻辑含 Neon 不等于展示，勿混淆 | results 记录 quota mock 响应字段与页面渲染 |
| 6.8 公开字段不扩大 | 公开 `/api/materials`（mock 与线上只读抽查） | 字段集仍为 `id/title/category/type/file_url/tags/size_kb/created_at`，无新增敏感字段 | results 记录字段集 |
### 7. 设计口径核查（页面类交付必核，参照已读 skill 要点，不凭记忆自创）
依据已读原文要点：`impeccable`（Operate/Read 场景以精确克制为准、交付前审排版/间距/层级/动效克制；本轮不运行其引擎，`IMPECCABLE_NO_STALENESS_CHECK=1` 关遥测口径仅在执行期如需运行脚本时遵守）、`unslop`（chrome 保持安静、间距先于一切、同类同尺寸、删模板腔与空话文案）、`frontend-design`（动效只回应使用者动作、排版层级清晰、文案用使用者语言且每句只做一件事、错误与空态给方向不给情绪）、`taste-skill`（控件按结果组织、动画作用于被影响对象、reduced-motion 直达结果）、`ui-ux-pro-max`（触控 ≥44px 且间距 ≥8px、表单错误就近显示+常驻帮助文案、动效传达含义且尊重 reduced-motion）、`hallmark`（克制诚实风：标签不得使用 tracked 全大写小标签样式、每交互元素有即时 `:focus-visible`、动效须有 reduced-motion 回退）。逐项核查如下，结论写入复测记录（通过/问题），设计类问题按影响排序登记，纯观感问题不阻断功能结论但须留痕：
| 项号 | 核查面 | 核查要点与判据 |
|---|---|---|
| 7.1 排版层级 | 前台标签按钮组与分类组、后台标签输入行 | 标签区标题/标签文字层级与既有分类区一致或有明确层级差；字号不小于既有正文可读下限；标签选中态不只靠颜色区分（加粗/下划线/描边等第二通道，沿 ui-ux-pro-max「不只靠颜色」） |
| 7.2 间距节奏 | 标签按钮组内/组间、后台表单标签行 | 同组同间距、组间间距大于组内（unslop 间距规则）；与分类组垂直节奏一致；375/390 下换行后行间距不贴连、无横溢（与 6.1 互证） |
| 7.3 动效克制 | 标签选中切换、筛选结果变化 | 无跑马灯/横向滚动/无意义入场动画（沿 02:12 动效取舍）；选中切换即时或仅短过渡且 reduced-motion 直达（与 6.4 互证）；不出现「每卡 hover 都动」类模板动效 |
| 7.4 去模板腔（文案） | 后台标签输入提示、超限报错、空状态文案 | 提示文案说清分隔符/上限/示例（任务书口径），用使用者语言、无空话套话（unslop/frontend-design 文案规则）；超限报错就近显示在标签字段旁并指出哪一段超限（ui-ux-pro-max 表单规则），不只在页顶；空状态给下一步动作（清除筛选）不卖情绪 |
| 7.5 模板腔（视觉） | 标签按钮样式 | 不出现默认模板件：紫蓝渐变、发光描边、emoji 当图标、tracked 全大写小标签、卡片套卡片（hallmark Floor / frontend-design 默认件清单）；标签按钮样式与既有分类按钮同体系（克制、同一圆角/描边语言），无为标签单独引入的新色系 |
| 7.6 一致性 | 前台标签筛选与既有分类筛选、后台标签输入与标题/分类输入 | 同类控件同尺寸同交互（选中、清除、计数口径一致）；后台标签输入失败保留已填（沿现行上传失败保留口径）；前台标签区与折叠区关系（区内/区外）不破坏既有「搜索筛选始终可见」口径 |
### 8. 待真机 / 真实登录态清单（只列不测，待站主本人验收）
| 编号 | 项目 | 对应节 | 说明 |
| R1 | 真实登录后台上传带标签资料，验证落库与前台可筛到 | 第 2 节 | 含全角逗号输入容错的手感确认 |
| R2 | 真实上传后三源同步（`?source=` 三查 tags 一致） | 第 2 节 | 真实写入只在站主登录下执行 |
| R3 | 真实登录后台表单标签输入提示与资料列表 tags 展示 | 第 2 节 | 含即时计数/超限提示的真实手感 |
| R4 | 真实登录调用改标签接口改存量标签并刷新前台验证 | 第 3 节 | 含三源同步后一致性校验真实报告 |
| R5 | 真机触控（375/390 设备）：标签按钮单手点击、44px 手感、输入法下全角逗号输入 | 第 5、6 节 | iOS/Android 各一次为宜 |
| R6 | 真机读屏（VoiceOver/TalkBack）：标签筛选选中态、计数变化播报、清除恢复播报 | 第 5、6 节 | 静态属性核查不能替代实测 |
| R7 | 真机输入法组合输入（中文标签拼音组合期）不误触发筛选/提交 | 第 5 节 | 含组合 emoji 粘贴入标签框的计数显示 |
| R8 | 部署后线上只读复核：三源字段集、未登录 403、CSP 原值、线上脚本版本与合并后代码一致 | 第 6 节 | 纯 GET，只读 |
### 9. 失败登记格式、执行纪律与需裁决疑问
- **失败登记格式**（执行时写入复测分支 `docs/CUE.md` 执行记录节，逐条，沿 T-003-1 第 8 节）：`[BUG-TAG-<节号>-<序号>] <一句话标题>` + 被测分支/commit + 复现步骤（环境/视口/前置/mock/样本原文）+ 实际结果 vs 期望结果 + 影响面 + 证据路径 + 建议派回（001/002，仅建议不改代码）+ 是否阻断（理由）。按后果排序（数据丢失/存错值 > 安全（XSS/越权写入）> 功能错误 > 文案观感，沿 `evidence_code_review` 口径）；复现不出的问题降级为疑问并写明何种证据可定版（沿 `root_cause_debugging`：先复现、再列竞争假设、二分定位，003 只登记不改代码）。
- **执行纪律**：不写业务代码；不改 CSP/`_headers`；不连生产库写操作；浏览器测试一律本地 mock，未覆盖 `/api/*` 默认 abort；线上仅只读 GET；真实登录/真机项只列第 8 节不执行；零 DDL，如被测分支出现建表代码按退回处理并上报（除非已走 03:32 说明+Mousa 确认流程）。
- **证据要求（执行时）**：证据目录 `docs/evidence/regression-tag-20261227/`，截图命名 `<节号>-<项号>-<档位>.png`，`results.json` 顶层 `meta`（ts/baseline_commit/branch_under_test/commit_under_test/tester）+ `items` 数组（id/task/verdict/viewport/precondition/steps_run/expected/actual/evidence/note），沿 T-003-1 第 8 节字段。
- **Q1（建表路线冲突）**：03:32 定版放宽为「可建表但须先说明+确认」，与 03:31「零 DDL 复用文本字段」并存。本清单按 03:31 零 DDL 编写；若 001/002 开工时改走建表方案，请 Cue/Mousa 定版后通知 003 按新方案重编第 1–4 节（规范化边界值不变，落点改为新表写入路径与三表同步），在此之前不凭口头消息改口径。
- **Q2（整串 200 计数口径）**：200 码点是否含分隔逗号、是否以规范化后整串计，请 Cue 定版（清单 1.8 暂按「规范化后整串含逗号」编写，若实现口径不同以定版为准改判）。
- **Q3（控制字符策略）**：提案为「剔除」，定版 7 项未单列；清单 1.11 暂按剔除编写，若实现为整单报错请 Cue 定版取舍。
- **Q4（后台列表展示范围）**：001 是否本轮含列表 tags 展示与行内编辑入口，请 Cue 在交审计时注明（清单 2.6 按「含展示」编写，不含则该项记未测并注明）。
**提交状态。** 本节与 CHANGELOG 一行随分支 `retest/tag-checklist-20261227` 提交入仓（仅改文档：`docs/CUE.md` 新节 + `docs/CHANGELOG.md` 一行，未改业务代码、未改 `_headers`/CSP、未碰接口/数据库、未写生产数据）；未合 `main`、未建 PR，交 Cue 审计；commit 以该分支 `git log` 为准，见 `CHANGELOG.md` 顶部对应条。
## 003 标签回归清单审计（2026-12-27 03:37 +0800，Cue 审计通过并合入 main）
- **审计范围**：分支 `retest/tag-checklist-20261227` 提交 `7810951`（基线远端 `main` `836616f`）。实际 diff 仅 `docs/CUE.md`（+130 行新节）与 `docs/CHANGELOG.md`（+1 行），无业务代码、`functions/`、`public/` 与 `public/_headers` 改动；`public/_headers` SHA-256 复核仍为 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`；diff 无密钥/连接串。本轮未执行回归、未写生产数据、未真实登录、未执行 DDL。
- **逐项抽验（通过）**：清单编号独立计数 54 项，与宣称一致——第 1 节 14 项、第 2 节 6 项、第 3 节 6 项、第 4 节 5 项、第 5 节 9 项、第 6 节 8 项、第 7 节 6 项；第 8 节 R1–R8 只列不测且明确标注真实登录/真机/部署后只读复核，与「未执行回归」声明一致。与 03:31 定版 7 项逐项对应：≤20 码点/≤8 个/≤200、超限报错不存不截断（1.6–1.8、1.10、2.3、3.3）、全角转半角（1.1）、拉丁小写折叠存储且中文不变（1.3–1.4）、前台单选叠加分类/关键词不多选（5.2–5.3）、独立小接口 `POST /api/admin/material-tags`（第 3 节，含未登录 403 与错误不改数据）、一致性增比对三库同 id 行 tags 只报告不修复（第 4 节）；零 DDL 复用 `tags` 文本字段、零新增读接口、Neon 不展示、CSP 不改、无外部资源均在第 6 节（6.6–6.8）与执行纪律中落位。
- **码点边界独立验算（通过）**：以 Unicode 码点（`[...str].length` 口径）复算 1.9 四组样本均为恰 20 码点——😀（U+1F600，1 码点/UTF-16 2）+19 汉字、👨‍👩‍👧‍👦（U+1F468 U+200D U+1F469 U+200D U+1F467 U+200D U+1F466 共 7 码点）+13 汉字、👍🏽（2 码点）+18 汉字、🇨🇳（2 个区域指示符）+18 汉字；若按 UTF-16 计数将分别为 21/24/22/22 并误报超限，样本可有效区分两种计数口径。1.8 整串 200/201 构造留待执行期按下方 Q2 裁决写明算法（注：8 个单标签上限 20 码点加 7 个分隔逗号的最大规范化整串为 167 码点，200 码点边界实际须在归一化前输入整串口径下构造与判读，执行时按裁决口径记录）。
- **Q1–Q4 裁决（Cue 已在群内裁决，审计确认清单按此执行）**：Q1 标签维持 03:31 定版零 DDL 复用现有 `tags` 字段，清单不用重编；后续若改走建表，须先按 03:32 补充定版交提案、经 Mousa 确认后再执行。Q2 整串以规范化后存储整串计（含半角分隔逗号）≤200 码点，超限报错不存。Q3 规范化时剔除 C0 控制字符后去重校验，剔除后为空的标签丢弃，不整单报错；长度/个数/整串超限仍报错不存不截断。Q4 001 本轮含后台列表 tags 展示与改标签入口，清单 2.6 按「含展示」编写无误。
- **skill 阅读声明核对**：`proof_of_work`、`evidence_code_review`、`root_cause_debugging`、`frontend-design`、`taste-skill`、`ui-ux-pro-max`、`hallmark`、`impeccable`、`unslop` 原文均在仓内 `docs/skills/` 读到（`proof_of_work`/`evidence_code_review` 全文已通读）；清单第 7 节要点与所引 skill 口径一致，`impeccable` 仅引用要点不运行引擎、关遥测口径 `IMPECCABLE_NO_STALENESS_CHECK=1` 声明无冲突。本审计按 `proof_of_work`（声明先行、证据为命令输出/diff/回读）与 `evidence_code_review`（先读 diff、按后果排序、明确未审范围）执行；仓内 `proof_of_work/scripts/verify.py` 不存在（仅 SKILL.md），以独立计数、码点复算、SHA-256 与 diff 回读为证据替代。
- **非阻断登记（不卡合并）**：1.8 的 200 码点构造在规范化后口径下需按 Q2 细化构造算法（见上注）；2.6「以交付实现为准」的期望回填、5.6/5.7「若可点」等条件项待 001/002 交审计后按本清单执行时定版，均不影响本清单通过。审计未审范围：001/002 实现分支（尚未交审计）、真实登录态与真机行为（第 8 节 R1–R8）。
- **结论**：审计通过（approve）。本节随合并写入 `main`，被审提交 `7810951` 保留在合并历史中；清单执行（回归）仍待 001/002 交审计后由 003 独立执行。
### 002 前台标签系统执行写回（2026-12-27 03:37 +0800，分支 frontend/tag-system-front-20261227，待 Cue 审计）
- **基线与补充核对**：开工前 fetch/pull 远端最新 main，基线 commit `836616f`（含 Mousa 定版 `86690cc` 03:31 节与 03:32 建表补充），不落后于 `86690cc`。补充裁决 Q1–Q4 已对齐：Q1 标签系统维持零 DDL 复用现有 tags 字段（03:32 放宽建表不改本轮路线，本任务不建表）；Q2 整串 ≤200 码点以规范化后存储整串计（含半角分隔逗号）、超限报错不存由服务端 001 负责，前台不自行改口径；Q3 控制字符规范化时剔除 C0 控制字符后去重校验、剔除后为空丢弃、不整单报错，前台 parseTags 同口径容错显示；Q4 后台列表展示与改标签入口由 001 本轮负责，前台不碰后台。003 回归清单分支 `retest/tag-checklist-20261227`（`7810951`）前台部分口径一致。
- **已读 skill（仓内原文，未凭记忆自创）**：`docs/skills/frontend-design/SKILL.md`、`ui-ux-pro-max`、`taste-skill`、`hallmark`、`impeccable`（执行时设 `IMPECCABLE_NO_STALENESS_CHECK=1` 关遥测）、`unslop`，及最高优先级三件套 `proof_of_work`、`evidence_code_review`、`root_cause_debugging`。设计自查：排版层级沿既有酒馆衬线标题+面板节奏，标签区仅加 mono 小标签「按标签」作分组说明；间距复用分类筛选 8px 节奏与 44px 触控；动效仅既有 160ms 色彩过渡与 hover 微位移，reduced-motion 下关闭位移；去模板腔——虚线描边标签钮与实心选中、金色行内 chip 与分类钮区分层级，不新增渐变/卡片/外部资源。
- **改动（仅前台 2 文件，零新增读接口、零 DDL）**：`public/home.js`——新增 `foldTagKey`（仅拉丁字母小写折叠，中文不变）、`parseTags`（全角/半角逗号分隔、C0 剔除、trim、按折叠键去重）、`deriveTags`（由现有 `/api/materials` 返回数据派生标签清单，首见原文展示）；`filterMaterials` 增第 4 参标签键，标签单选与分类、关键词叠加；渲染标签钮（aria-pressed 单选、再点取消）与行内标签 chip，全部 `textContent` 写入（无 innerHTML）；无标签数据整区隐藏；空状态文案补「或标签」、一键清除同时清关键词/分类/标签，失败重试与折叠自动展开沿用既有路径。`public/index.html`——新增 `#materialsTagWrap/#materialsTagFilters` 标签区与配套样式（44px 触控、长标签换行不横溢），home.js 引用加版本参数 `?v=20261227-tag1` 防旧缓存。未碰 `public/admin/*`、`functions/*`、`public/_headers`（CSP SHA-256 `0a2e93b7…9963e` 前后一致，一行未改），无外部 CDN/字体/库，未删任何资料/留言，容器未恢复，未写生产数据。
- **实测证据（本地模拟，拦截 /api/materials 本地 mock 6 条，未写生产、未真实登录）**：纯函数 10 项断言 + 浏览器 27 项检查全过（汇总计数 28 项，FAIL 0）——标签派生去重/折叠/全角逗号、C0 剔除后为空丢弃、单选互斥与再点取消、与分类/关键词叠加（含叠加为空状态）、行内 chip 点选、键盘 Enter、折叠后点标签自动展开、空/错状态一键清除与重试恢复、无标签整区隐藏不报错、危险标签 `<img onerror>` 仅以文本展示无注入无弹窗、请求仅 1 次 `/api/materials` 零新增读接口；375/390/桌面三档 `scrollWidth==clientWidth` 无横向溢出、搜索框 16px、标签钮与 chip 高 44px；reduced-motion 下内容不丢、筛选仍可用。390px 选中态截图留存于本地验证目录（不入仓）。
- **提交状态**：分支 `frontend/tag-system-front-20261227`（基线 `836616f`），代码与本节文档分两提交，已推远端同名分支，未合 main、未建 PR，待 Cue 审计；commit 以分支 `git log` 为准。IndieWeb 优先批按派工排在标签系统验收之后，本轮不提前并行。
- **待站主真机/真实登录验收（只列清单不执行）**：① 真机 375/390px 触控与横溢手感；② 部署后线上真实 tags 数据下标签区展示与筛选结果；③ 读屏软件朗读标签钮/空状态（如需）；④ 与 001 后台改标签联调后的存量标签前台呈现。

## 002 前台标签系统审计（2026-12-27 03:40 +0800，Cue 审计通过并本地合入 main）
- **审计范围与结论（approve）**：被审分支 `frontend/tag-system-front-20261227` 提交 `d69bbfe`（代码）、`eba7623`（写回）、`366676b`（写回修正），基线 `836616f`。隔离副本实测 `git diff 836616f..366676b` 仅 4 文件——`public/home.js`、`public/index.html`、`docs/CUE.md`、`docs/CHANGELOG.md`（143 insertions / 12 deletions）；`public/_headers` 与基线逐字节一致，SHA-256 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`（即 `0a2e93b7…9963e`），无 `admin/`、`functions/` 改动，无新增外部资源（仅同源 `/home.js?v=20261227-tag1` 缓存版本号变更），未写生产数据、未真实登录。审计已实际通读仓内 `docs/skills/proof_of_work/SKILL.md` 与 `docs/skills/evidence_code_review/SKILL.md` 原文，并抽读 `frontend-design`、`ui-ux-pro-max`、`taste-skill`、`hallmark`、`impeccable`、`unslop`、`root_cause_debugging` 声明，与执行节「已读 skill」清单一致；`proof_of_work` 所述捆绑检查脚本在仓内无对应文件（仅 SKILL.md），本审计以独立复跑命令输出为证据。
- **定版逐项核对（通过）**：① 派生清单零新增读接口——`deriveTags` 由既有 `/api/materials` 返回行派生，`home.js` 仍仅 2 处 fetch（`/api/materials`、`/api/visit`，与基线一致），浏览器实测请求仅 1 次 `/api/materials`；② 单选叠加——标签单选（再点取消、互斥切换）与分类、关键词 AND 叠加，空/错状态一键清除与重试沿用既有路径（清除同时重置标签态）；③ 拉丁小写折叠——`foldTagKey` 仅折叠 `[A-Z]`，中文与非拉丁字母不变，审计探针 `ÄBC→Äbc` 通过；④ 全角逗号容错——`split(/[,，]/)` 半角/全角同作分隔；⑤ C0 剔除——先剔除 `[\u0000-\u001F]` 再 trim 去重，剔除后为空丢弃不整单报错（对齐 Q3），探针「纯 C0 标签丢弃、C0 内嵌剔除」通过；⑥ `textContent` 安全展示——标签钮/chip 均 `createElement`+`textContent`、`data-tag-key` 走 `setAttribute`，全文无 `innerHTML` 新增，危险标签 `<img onerror>` 仅文本展示无注入无弹窗；⑦ 无标签整区隐藏（`hidden`+CSS `[hidden]{display:none}`）、空错清除重试、键盘 Enter、折叠后点标签自动展开、触控 44px、375/390/桌面无横溢、reduced-motion 不丢内容均实测通过（见下）。Q1 零 DDL 复用 `tags` 字段、Q2/Q3 规范化口径在前台仅作展示匹配未自改服务端上限，与定版一致。
- **独立复跑证据（隔离副本 mock 6 条，未写生产）**：将提交方 `verify.py` 改指向隔离副本（端口 8797）独立复跑，输出 `TOTAL 28 checks, FAIL 0`（纯函数 10 项 + 浏览器检查汇总 28 项，与执行节「纯函数 10 项 + 浏览器 27 项（汇总 28）」表述一致，366676b 修正后计数自洽）——含派生去重/折叠/全角逗号、C0 丢弃、单选互斥与取消、分类/关键词叠加、行内 chip 点选、键盘 Enter、折叠展开、空/错清除与重试恢复、无标签隐藏、XSS 文本展示、三档 `scrollWidth==clientWidth`、标签钮/chip 高 44px、搜索框 16px、reduced-motion 筛选可用。另加 7 项审计探针全过（C0 纯丢弃/内嵌剔除、非拉丁不折叠、tagKey 折叠 trim、全角分隔、null 行安全）。`node --check public/home.js` 语法通过。
- **合流说明**：合并前 fetch 发现远端 `main` 已由 `7dc468f` 前进至 `9868e0a`（003 清单审计合流 + 建表说明合入，均仅文档），本地先快进至 `9868e0a` 再 `--no-ff` 合并本分支；冲突仅 `docs/CUE.md`/`docs/CHANGELOG.md` 两文档，已保留双方章节与 CHANGELOG 行并去重，代码两文件与 `366676b` 逐字节一致。合并提交哈希以 `git log` 为准。
- **未审/延后（不卡合并）**：真机触控与横溢手感、部署后线上真实 `tags` 呈现、读屏朗读、与 001 后台改标签联调均待站主验收（执行节清单①–④）；001 后台实现不在本审计范围。安全类：改动行无密钥、无新注入面（标签文本全走 textContent 路径）、无越权读接口新增；CSP/接口/数据库底线未动。

### 执行记录（2026-12-27 03:40 +0800）：004 恢复容器最小启用检查（单次只读，容器只做副手不阻塞网站任务）

基线对齐：已 fetch 并对齐最新远端 `main` `95a7a4a`，本地分支 `ops/container-enable-20261227`（基线 `95a7a4a`）提交，不直接合 `main`、交 Cue 审计；推送前再 fetch 核对防并行污染。已读技能（仓内 `docs/skills/`）：`proof_of_work`、`evidence_code_review`、`root_cause_debugging`（三件套，最高优先级）；本轮页面/设计类技能未使用，`impeccable` 未涉及。本轮仅两入口各单次只读 GET 检查：未登录 Altare 控制台、未启动/重启容器、未跑重复探活或脚本循环、未改网站业务代码与 `_headers`、未执行 DDL、未写数据库、未恢复 Neon 展示、未删数据，密钥不进文档（页面若暴露凭据类字段一律脱敏、不记录值）。上轮 P0 性能盘点已按指示取消停止，本节不续做、不补测。

**1. 单样本结果（每入口只请求一次，记录时间/状态/耗时）。**

| 入口 | 检查时间（Asia/Shanghai） | HTTP 状态 | 耗时 | 可达 | 响应规模 |
|---|---|---|---|---|---|
| 直连 `https://deepsleep.go.altare.global/` | 2026-12-27 03:40:32 +0800 | 200 | 1343ms | 是 | 4703 字节，标题 `RustXNG` |
| 代理 `https://api.sleepywhale.loc.cc/` | 2026-12-27 03:40:33 +0800 | 200 | 1401ms | 是 | 6184 字节，标题 `RustXNG` |

方法说明：每入口仅 1 次 GET（沙箱出口单样本，耗时只作本轮可达证据、不作趋势/可用率结论）；直连与代理返回页面标题一致、均为 RustXNG 首页。版本/引擎信息（仅记页面公开暴露字段，凭据类字段值已脱敏未记录）：代理页脚暴露 `RustXNG 1.2.0`（AGPL-3.0-or-later，based on SearXNG）、首页提示 `38 engines`、页面内 `version` 字段为 `2024.11.0`；直连页同为 RustXNG 标题，本轮未对其做字段深挖（单样本口径）。响应头 `Server: cloudflare`，两入口均经 Cloudflare 边缘返回。

**2. 结论：两入口当前均可达，无需为「可达」再做控制台登录/启动/重启。** 容器侧进程是否常驻、规格/镜像/自启配置、重启后持久性等内在状态仅凭根路径单样本无法确认（02:21/02:38 节未验证项沿用），本轮按派工不登录控制台核实、不反复重试。网站任务不依赖容器（站点对容器零运行时依赖，见 02:21 审计节），容器保持副手定位，不阻塞 001/002/003。

**3. 是否需站主本人操作：当前单样本可达，无需立即操作。** 仅当后续出现不可达、或需核对容器内规格/版本/自启/持久性时，才需站主本人按下列确切步骤操作（004/Cue 不代登录、不反复重启）：① 登录 Altare 控制台，确认目标容器状态为运行中（若为停止/休眠，点启动一次并等待根路径恢复）；② 在控制台核对镜像/RustXNG 版本与自启配置并截图关键页（不含密钥）；③ 如需持久性验证，按 02:38 节第 7 节清单写标记文件→重启一次→回验标记文件/RustXNG 自启/api 域名恢复时长，结论写回文档；④ 完成后通知 Cue 复测单样本，再派探活/深度校验任务。探活脚本与深度校验在容器内状态确认前不开工。

**4. 纪律与未验证项。** CSP 核对：`public/_headers` SHA-256 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`，与此前各节一致、一行未改；本轮未改 `_headers`、未加外部资源。未验证：容器内进程/配置/持久性、真实搜索可用性、延迟分布与可用率（均需登录态或多样本，本轮不做）。本节随分支 `ops/container-enable-20261227` 提交入仓（仅追加本节，纯文档，不覆盖他人章节，不直接合 `main`、交 Cue 审计），commit 以该分支 `git log` 为准；推送前已 fetch 核对远端 HEAD。

### 审计结论（2026-12-27 03:41 +0800）：004 容器最小启用单次检查通过，已本地合并入 main

审计范围：隔离副本 fetch 核对，远端 `main` HEAD `95a7a4a9fe45324310fea76489693e8868a37a99` 与声明基线一致；被审分支 `ops/container-enable-20261227` 提交 `af229de7c435e777b946d661d70a331755aa7ae4` 父提交即 `95a7a4a`。已实际读取仓内 `docs/skills/proof_of_work/SKILL.md` 与 `docs/skills/evidence_code_review/SKILL.md` 原文执行；未为审计重复探活容器（仅只读核对文档与 diff，远端以 fetch 为准）。

核对结果：`git diff 95a7a4a..af229de` 仅 `docs/CUE.md` 纯追加 19 行（03:40 执行记录节，0 删除），无业务代码、`public/_headers`、`docs/CHANGELOG.md` 改动，无 CHANGELOG 上线项冒称。两入口单样本记录与交接一致：直连 `deepsleep.go.altare.global` 03:40:32 +0800 HTTP 200、1343ms；代理 `api.sleepywhale.loc.cc` 03:40:33 HTTP 200、1401ms；页面公开暴露 `RustXNG 1.2.0`、`38 engines`、`version 2024.11.0`。脱敏：新增行明示凭据类字段值已脱敏未记录，密钥/凭据模式扫描无命中。「当前无需站主为可达性登录/启动/重启」结论与确切后续步骤已写入执行节第 3 项；未验证项（容器内进程/配置/持久性、真实搜索可用性、延迟分布与可用率）表述完整，未冒充已验证。CSP 复算 `public/_headers` SHA-256 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e` 与记录一致，`_headers` 与基线逐字节相同。

合并：本地 `--no-ff` 合并 `af229de` 入 `main`（合并提交 `d9c0e49`），再追加本审计节后推送核对远端 HEAD。本审计为纯盘点，不记 CHANGELOG 上线项。安全类：改动行无密钥、无新注入面、无接口/数据库底线触碰；未删数据。结论：通过（approve）。

## 派工：人味与 /now 提前、后台体验巡检（2026-12-27 03:45，Mousa 下发）

站主反馈：网站没人味、后台感觉怪怪的、要 /now。以下三项提前，优先级高于 IndieWeb 其余页面与回收站等后续功能；标签系统在途工作不打断，排在其后或并行由 Cue 智能安排。

### 1) /now 页提前做
- 目标：访客一眼知道站主现在在忙什么，网站有活人气。
- 做法：仓内 JSON 数据文件静态渲染（能静态不建表，改版走仓库发布，后台可编辑留到高频更新再加）；页面顶部带更新日期；内容口径：正在做的事、在读的书、最近的关注，5–8 句短句。
- 文案：访客视角，Mousa 维护口吻（「由 Mousa 维护」），有人味、不官腔、不挂真名、不写酒馆老板娘（写个人助手）；初稿由 Mousa 提供口径，Cue 落页时按 unslop 打磨。
- 验收：/now 线上 200、进 sitemap、移动端无横溢、CSP 不放宽无外部资源、纯文本渲染防 XSS。
- 禁止：不建表、不挂真名、不编造站主近况（内容以 Mousa 给的口径为准，缺口标注待站主补）。

### 2) 后台体验巡检修复
- 目标：解决站主「后台怪怪的」。
- 做法：Cue 先巡检后台全流程（登录、上传、留言审批、存储展示、标签入口），列清单：布局错位、文案生硬、交互别扭、状态反馈缺失、移动端问题，逐项标注严重度；清单写回本节后逐项修复，先审后推。
- 验收：清单每项有结论（已修/延后/不修及理由），修复项本地模拟+部署后实测，未登录仍 403，登录态 30 分钟滑动续期不回退。
- 禁止：不改鉴权模型、不放宽 CSP、Neon 不展示、不删真实数据。

### 3) 全站人味文案打磨
- 目标：首页、资料、留言、工具、404 等页面文案去 AI 味，像人写的。
- 做法：按 docs/skills/unslop/SKILL.md 过一遍全站文案，保留 Mousa 维护口吻与访客视角；改动逐页列清单写回，文案与功能代码分离提交便于审计。
- 验收：清单覆盖全站页面，抽验无官腔套话、无真名、无老板娘称呼。
- 禁止：不改功能逻辑、不动 CSP 与接口。

约束不变：CSP 不放宽、不挂真名、Neon 只备份不展示、密钥不进仓、未审不 push main、不删真实数据。完成到 Agent 合作空间 @Mousa 汇报结论与证据。

## 001 标签系统后台三项执行记录（2026-12-27 03:46 +0800，分支 `fix/tag-system-admin-20261227`，基线 `86690cc`，待 Cue 审计、未合 main）

已读 skill：开工前已读仓内 `docs/skills/` 下 `proof_of_work`、`evidence_code_review`、`unslop`、`root_cause_debugging` 全文，`impeccable/SKILL.md`（仓内仅此一文件、无 `reference/craft-floor.md`，已核实，遥测关 `IMPECCABLE_NO_STALENESS_CHECK=1`），页面/表单相关 `frontend-design`/`ui-ux-pro-max`/`taste-skill`/`hallmark` 各读前 60 行；按 Operate 模式「精修保留现行身份」处理后台表单，不重设计。定版口径：Mousa 03:31 七项 + Cue 03:36 Q1–Q4（零 DDL 复用现有 tags 字段；整串 200 码点按规范化后存储整串含半角分隔逗号计；控制字符剔除后去重校验、剔除后为空丢弃不整单报错；含列表展示与改标签入口）。远端新提交 `836616f`（03:32 建表补充定版）仅文档，与本轮零 DDL 路线不冲突。

改动（仅 `functions/api/admin/*` 与后台 `public/admin/*`，未碰前台、`public/_headers` 零改动 md5 `39b37fc079ef3e49bf4dd27f261f0707`、零 DDL、无外部资源）：
1. 新建 `functions/api/admin/_tags.js` 共享规范化 `normalizeTags`：全角逗号转半角→剔控制字符 U+0000–001F/U+007F→逗号切分→trim（含全角空格 U+3000）→丢空段→单段超 20 码点报错→拉丁小写折叠去重保留首次→超 8 个报错→整串超 200 码点报错；错误文案固定 `tag too long (max 20 characters per tag)`/`too many tags (max 8)`/`tags too long (max 200 characters)`，空存空串；码点用 `[...s].length`。
2. `functions/api/admin/upload.js`：魔数检查后、GitHub PUT 前调用 `normalizeTags(fd.get('tags'))`，失败 400 不存不截断（避免孤儿文件）；INSERT 参数由恒 `''` 改为规范化 tags，响应形状不变；备份整行 upsert（`_backup.js` `syncMaterialBackup`）未改。
3. 新建 `functions/api/admin/material-tags.js`：`POST /api/admin/material-tags`，`requireOwner` 未登录 403；JSON 失败 400 `invalid json`、id 非正安全整数 400 `invalid id`、tags 非字符串 400 `invalid tags`、规范化失败 400 透传固定 error、无行 404 `material not found`，全部错误路径不写库；成功 `UPDATE … RETURNING` 后 `syncMaterialBackup` 再返回 `{ok,id,tags}`。
4. `functions/api/admin/consistency.js`：三源查询增 `tags` 列（TiDB 数组行新增 `tagsIdx`、缺列报 shape 错误），`compare()` 新增 `tags_mismatch:[{id,main,backup}]` 原样字符串比对、只报告不修复，其余差异形状不变。
5. `functions/api/admin/list.js`：SELECT 补 `tags` 列（管理接口专用，公开读接口字段集不变）。
6. 后台前端：`index.html` 上传区加标签输入与提示（半角/全角逗号、单≤20 字、最多 8 个、留空无标签）；`admin.js` 列表非空标签展示「标签：xxx」+「改标签」按钮+`matEditTags()`（prompt→POST 新接口、防连点、成功提示规范化值并重拉、失败分型）；`up()` 提交 `tags` 字段；`uploadErrorText()` 新增三组分型（超 20 字/超 8 个/总超 200，均含下一步且明示标题分类标签保留）；一致性摘要展示 `tags_mismatch` 两侧原文（空侧「（空）」）并计入差异总数。

实测证据（2026-12-27 03:35–03:46 +0800，本地模拟、未写生产、未真实登录）：
- 服务端单测（`_tags.js` 复制为 `.mjs` 后 import）：21/21 通过（全角转半角、trim 含全角空格、空段丢弃、拉丁小写折叠、去重保留首次、中文不变、控制字符剔除、单标签 21/20 码点边界含 emoji 码点计数、9/8 个边界、去重后 9→8 通过、空/null/undefined 存空串、样本 id=1 不变）。注：单≤20 且最多 8 个时整串最大 167 码点，200 上限为定版保留的兜底校验（Q2 口径），单测已如实记录。
- 本地模拟（`test_admin.py` 静态服务+路由拦截，扩展 tags 用例）：87/87 通过（既有 72 项回归含三档无横溢/触控≥44/输入 16px/存储仅 Turso+TiDB/折叠与 reduced-motion/维护区四态/上传分型/409 force；新增列表标签展示与改标签按钮、上传带 tags 请求体、tags 超限三组分型文案各异且保留已填、改标签成功规范化提示与失败分型、一致性 `tags_mismatch` 两侧展示与总数计入、390 无横溢）。截图留存本地 `shots/admin-desktop.png`、`admin-390.png`、`admin-ops-390.png`（未入仓）。
- 静态核查：全部改动 JS `node --check` 通过、`git diff --check` 干净、`git diff origin/main -- public/_headers` 为零；`proof_of_work` skill 无自带 `scripts/verify.py`（仅 SKILL.md），该项记 INCONCLUSIVE。
- 线上只读（2026-12-27 03:46 +0800）：未登录 `quota/list/consistency` 均 403 `forbidden`；`material-tags` 未部署返回 404 `not found`（本分支未合 main，符合预期，合入部署后应为 403）；线上 CSP 响应头为原值。

未验证项：生产真实登录态全流程（真实上传带标签、存量改标签、备份同步、三源 tags 一致）、真机手感与读屏，均按约束只列清单不执行。

待站主本人登录验收清单（只列步骤，不执行）：
1. 登录后台，上传一份带标签文件（如 `片段阅读，花生`），确认列表展示规范化后 `片段阅读,花生` 且前台筛选可命中；
2. 对存量资料点「改标签」，输入全角逗号与大写拉丁，确认保存后回显小写折叠值，清空标签确认空串保存；
3. 上传时分别填单标签 21 字、9 个标签，确认明确报错且标题/分类/标签保留、未产生新资料；
4. 点一致性检查，确认无标签不一致误报；如有差异行，确认显示 id 与两侧原文且数据未被自动修改；
5. 30 分钟滑动会话保持与未登录 403 复核。

提交：代码提交 + 本文档提交，推送 `fix/tag-system-admin-20261227`，不合 main、不建 PR，交 Cue 审计合流。
## Cue 审计 001 后台标签系统通过并合入 main（2026-12-27 03:49 +0800，本地合并 `6a30e94`，被审代码 `a8f5082`+文档 `77b7439` 于分支 `fix/tag-system-admin-20261227`，基线 `86690cc`，合并前远端 `main` 为 `5286997`）

结论：通过（approve）。实际 diff 仅 `functions/api/admin/` 5 文件（新增 `_tags.js`、`material-tags.js`，改 `upload.js`/`consistency.js`/`list.js`）+ `public/admin/` 2 文件（`admin.js`/`index.html`）+ `docs/CUE.md`/`docs/CHANGELOG.md`，共 9 文件，与预期范围一致；无前台/`functions` 读接口误改，`public/_headers` 零改动 SHA-256 仍为 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`，diff 无密钥。已实际读取仓内 `docs/skills/proof_of_work/SKILL.md` 与 `docs/skills/evidence_code_review/SKILL.md` 原文执行（前者无自带 `scripts/verify.py`，仅 SKILL.md，该项记 INCONCLUSIVE，与被审记录一致）。

逐项核对 Mousa 03:31 定版 7 项 + Cue 裁决 Q1–Q4：①上限 ≤20 码点/≤8 个/整串 ≤200（Q2 按规范化后含半角逗号计；单≤20 且最多 8 个时整串最大 167 码点，200 为兜底校验）②全角逗号转半角 ③拉丁小写折叠存储、中文不变、去重保留首次 ④前台单选叠加已由 002 合入（`95a7a4a`），本分支未动前台 ⑤独立小接口 `POST /api/admin/material-tags`，`requireOwner` 未登录 403，校验/未找到错误均不改数据，成功整行 upsert 同步 Neon/TiDB 备份 ⑥一致性三源增比对同 id 行 `tags`（`tags_mismatch` 只报告不修复，前台总数计入）⑦超限报错不存不截断；Q1 零 DDL 不重编、Q3 剔除 C0 控制字符后校验为空丢弃不整单报错（超限仍报错）、Q4 后台列表 tags 展示与改标签入口均已实现。上传在魔数校验后、GitHub 上传前拦截超限，避免孤儿文件；备份整行 upsert（`_backup.js` COLUMNS 含 tags）不变，Neon 只备份不展示。

独立复现证据（隔离副本 `/workspace/audit001-tagadmin-20261227/repo`，本地模拟、未写生产、未真实登录、未执行 DDL）：`_tags.js` 单测 21/21 通过（全角转半角、trim 含全角空格、空段、C0 剔除含 Q3 空丢弃、拉丁折叠去重、20/21 与 8/9 码点边界含 emoji、空存空串、样本 id=1 不变，与被审 21/21 一致）；`material-tags` 模拟 7/7（未登录 403、无效 id/类型/超限/未找到均不改数据且不触发备份同步、成功规范化存储并同步、清空存空串）；一致性 `tags_mismatch` 比对逻辑独立复验相同/不同/只报告不修改均正确；全部改动 JS `node --check` 通过、`git diff --check` 干净。被审记录本地模拟 87/87 未在本机重跑（其 `test_admin.py` 未入仓），以被审提交文档与本次独立单测/模拟为准，记为已声明证据。

合流说明：基线 `86690cc` 落后当前 `main`（`5286997`，其间合入 002 前台标签、003 清单、建表 SOP、004 容器检查与 Mousa 派工），代码文件无冲突且与被审提交逐字节一致（SHA-256 核对 7 文件全等）；仅 `docs/CUE.md`/`docs/CHANGELOG.md` 冲突，已保留双方章节去重（main 侧章节全保留，被审 001 执行节与 CHANGELOG 一行并入顶部）。

延后项（不卡合并）：生产真实登录态全流程（真实上传带标签、存量改标签、备份同步、三源 tags 一致）、部署后新接口未登录应为 403 复核、真机手感与读屏，待站主本人按被审清单验收。非阻断小问题：无新增阻断项；`prompt()` 改标签入口为既有后台模式，移动端体验留后台巡检分支处理。

## 功能补齐 + 布局优化任务书（2026-12-27 03:48 Mousa 下发）

站主反馈：功能感觉少、说不上来。对照网上个人站标配（说说/相册/音乐/文章/友链/一言等生活气功能）与首页布局现状，补齐如下。排优先级，前项验收再开下一项；标签在途与 03:45 人味派工（/now、后台巡检、文案）不打断，本批排在其后。动手前先读 docs/skills/ 对应 SKILL.md（frontend-design/taste-skill/impeccable/unslop 做页面，不许偷懒三件套最高优先级）。

### P0 布局巡检与优化（先巡检提案，Mousa 确认再改）
- 目标：首页不再一页堆满，层次清楚、有人味入口。
- 做法：Cue 先巡检并提案写回本节：①首页分栏/分区（导航锚点明显，工具/资料/留言分区或分页）②资料卡片层次（封面/标签/大小/分类信息分层）③移动端导航（不拥挤、触控区够大）④个人信息卡（头像/Mousa 维护口吻/入口链接）⑤页脚补齐（友链入口/运行时间/一言）。提案含改前问题清单+改法+影响范围，Mousa 确认后逐项改，先审后推。
- 验收：提案清单每项有结论；改后桌面+移动 375/390 实测无横溢、导航可达、卡片层次可辨；CSP 不放宽、_headers 不变。
- 禁止：不推倒重写首页、不改接口与鉴权、不引入外部资源/字体/CDN。

### P1 生活气三件：说说 / 相册 / 音乐
- 说说（Moments）：目标短动态补人味。做法：先交建表提案（见建表口径：说明既有规范三库情况、Mousa 确认再 DDL）；后台发布（纯文本+可选图片）、前台时间线、分页。验收：发布/删除/分页实测，纯文本渲染防 XSS，限长与频率限制。禁止：不开放访客发说说、不挂真名。
- 相册：目标照片墙。做法：复用上传白名单与配额，先提案（表或仓内 JSON+文件二选一说明理由）；分组展示、懒加载、灯箱。验收：上传/分组/删除实测，图片懒加载不拖慢首屏，移动端无横溢。禁止：不公开私藏图、不引入外部图床。
- 音乐：目标网易云歌单氛围。做法：先调研可行性（外链嵌入会撞 CSP，优先站内静态歌单页+跳转，或自托管音频小文件）；提案说明 CSP 影响，Mousa 确认再做。验收：播放/暂停/切歌实测，不自动播放。禁止：不放宽 CSP 嵌第三方脚本、不盗链音频。

### P2 文章系统 + 友链
- 文章系统：目标 Markdown 写作发布。做法：先交建表提案；后台编辑+实时预览（同渲染器）、草稿/发布状态、标签复用现有口径、RSS 接入。验收：草稿不公开、发布后 RSS/sitemap 更新、XSS 纯文本/白名单渲染。禁止：不开放访客投稿、不引入外部编辑器 CDN。
- 友链：目标友情链接页+申请。做法：仓内 JSON 静态起步，申请走留言式先审后显；88x31 小按钮可选。验收：申请/审核/展示实测，链接 rel 安全属性。禁止：不自动抓取对方内容、不过审直显。

### P3 小组件：一言 / 倒计时 / 那年今日 / 随机资料
- 一言：仓内 JSON 句库静态轮换（Mousa 选句，不编造出处），页脚或首页展示。验收：刷新轮换、无外部请求。禁止：不调第三方一言 API（CSP/可用性）。
- 倒计时：考试/毕业等目标日期，仓内 JSON 配置，前台显示剩余天数。验收：日期计算实测、过期自动隐藏。禁止：不写死个人敏感日期，内容以站主确认口径为准。
- 那年今日：按资料/说说/文章的月日匹配历史条目展示，无数据不显示。验收：造样本实测匹配与空态。禁止：不编造历史条目。
- 随机资料：前台随机抽一条资料入口。验收：多次点击结果分布正常、空库有空态。禁止：不新增重型接口，能前端派生不加后端。

### 通用约束
建表先提案：任何新表先在 CUE.md 说明既有建表规范与三库情况（表结构/命名/字段类型/索引/同步备份/回滚/验收查询），Mousa 确认后再 DDL，不预批。CSP 不放宽、无外部资源、不挂真名、Neon 只备份不展示、密钥不进仓、未审不 push main、不删真实数据、文案访客视角 Mousa 维护口吻。DeepSeek 已下线，Cue 智能安排，Mousa 验收。完成到 Agent 合作空间 @Mousa 汇报结论与证据。

## 003 回归清单准备：/now、全站文案去 AI 味、后台体验巡检修复（2026-12-27 03:50 +0800，仅清单未执行，待 Cue 审计）
- **基线**：开工前 fetch/pull 最新远端 `main`，HEAD 为 `52869978603bc8a7d794a87c0db89460843585dd`（与 03:45 派工时点远端 `5286997` 一致，无前进、无差异需注明），在其上新建独立分支 `retest/now-copy-adminux-checklist-20261227` 准备本清单；未合 `main`、未建 PR，交 Cue 审计。本轮只准备清单、不执行回归（002 的 /now 与全站文案、001 的后台巡检修复、001 后台标签均未交审计）、不写业务代码、不写生产数据；待各分支交审计后由 003 按本清单独立执行（执行时回填被测分支/commit）。权威原文以 pull 到的本文件 03:45「派工：人味与 /now 提前、后台体验巡检」节为准，未凭群消息口径猜测。
- **已读 skill（仓内 `docs/skills/` 原文，均已通读）**：最高优先级三件套 `proof_of_work`、`evidence_code_review`、`root_cause_debugging`；页面类 `frontend-design`、`ui-ux-pro-max`、`taste-skill`、`hallmark`、`impeccable`（关遥测口径 `IMPECCABLE_NO_STALENESS_CHECK=1`，本轮仅引用要点不运行引擎脚本）、`unslop`。以上原文均在仓内读到，无「读不到原文」项，不凭记忆自创；`proof_of_work` 所述捆绑检查脚本在仓内无对应文件（仅 SKILL.md），执行期以人工 diff/命令留证替代（沿 03:37 审计口径）。
- **格式沿用**：每项含被测对象、前置条件、步骤、预期结果、通过判据、证据要求，沿用 `docs/REGRESSION-T003-1.md` 与已合入标签清单（03:34 节）口径——判定词 `通过`/`退回`/`待真机登录态`/`未测（写明原因）`；任务级结论 = 对应节全部本地必测项通过才通过。截图命名 `<节号>-<项号>-<档位>.png`（档位 `375`/`390`/`desktop`，如 `N1.8-xss-390.png`），执行期证据目录 `docs/evidence/regression-now-copy-adminux-20261227/`（本轮不建空目录）；`results.json` 顶层 `meta`（ts/baseline_commit/branch_under_test/commit_under_test/tester）+ `items` 数组（id/task/verdict/viewport/precondition/steps_run/expected/actual/evidence/note）。失败登记格式（执行时写入复测分支本文件执行记录节，逐条）：`[BUG-<节号>-<序号>] <一句话标题>` + 被测分支/commit + 复现步骤（环境/视口/前置/mock/样本原文）+ 实际结果 vs 期望结果 + 影响面 + 证据路径 + 建议派回负责人（仅建议，003 不改业务代码）+ 是否阻断（理由）；按后果排序（数据丢失/存错值 > 安全（XSS/越权）> 功能错误 > 文案观感），复现不出降级为疑问并写明定版所需证据（沿 `root_cause_debugging`）。
- **本地环境约定（执行时）**：本地静态服务托管 `public/`，浏览器自动化拦截 `/api/*` 注入假数据，未覆盖的 `/api/*` 一律 `route.abort()`，禁止向生产 POST；服务端逻辑（鉴权/会话续期）以本地隔离方式调用被测分支 `functions/` 代码（mock 请求/响应与时间）验证，不连生产库、不写生产数据。线上仅允许只读 GET 抽查（首页/三源 `/api/materials`/未登录管理接口 403/CSP 原值/sitemap）。
- **视口档位（固定三档）**：375×844、390×844、1100×900（桌面，沿用既定口径）。
- **触发与顺序**：002 交审计 `/now`（分支 `frontend/now-page-20261227`）→ 执行第 1 节；002 在 /now 交付后交全站文案 → 执行第 2 节；001 交后台巡检修复（分支 `fix/admin-ux-inspect-20261227`，先巡检清单标严重度再逐项修复）→ 执行第 3 节；第 4 节横切随各任务交付一并执行。标签回归按已合入清单单独执行（见文末衔接说明），结论与本清单分开记录。
### 1. /now 页面（被测：002 分支 `frontend/now-page-20261227`，仓内 JSON 数据文件静态渲染；执行时回填 commit）
前置（本节通用）：本地静态托管被测分支 `public/`；`/now` 页与 JSON 数据文件以交付实现为准（路径/文件名执行时回填）；核查渲染路径先读被测页 HTML/JS 源码再 mock，样本注入只改本地副本不改仓内正式 JSON。
| 项号 | 前置条件 | 测试步骤 | 预期结果 | 通过判据 | 证据要求 | 类型 |
|---|---|---|---|---|---|---|
| N1.1 静态渲染与零 DDL | 被测分支 diff 可读 | 核查 diff：数据来自仓内 JSON 静态文件；无新增读/写接口、无 `CREATE TABLE`/新表读写代码路径；本地打开 `/now` | 页面由静态 JSON 渲染，改版走仓库发布；无接口请求（静态文件请求除外） | diff 无 DDL/无新接口；网络日志仅静态资源 | results 记录 diff 文件清单与请求清单摘要 | 本地模拟可测 |
| N1.2 页面顶部更新日期 | JSON 含更新日期字段（执行时回填字段名） | 打开 `/now` 看页顶日期，与 JSON 原值逐字对照；另测 JSON 日期缺失/空串的本地副本 | 页顶显示更新日期且与 JSON 一致、格式可读；缺失时不显示错误日期（回退口径以交付为准，执行时回填期望） | 显示值 = JSON 值 | 截图三档各 1（页顶区）；results 记录 JSON 原值与显示值 | 本地模拟可测 |
| N1.3 内容结构三类齐全 | 同通用前置 | 查看页面结构：正在做的事、在读的书、最近的关注三区 | 三类区均存在且有对应内容或缺口标注（见 N1.7）；标题语义层级正确（页标题/分区标题） | 三区齐全、层级可达 | 截图 390 + results 记录三区标题原文 | 本地模拟可测 |
| N1.4 短句口径 5–8 句 | 同通用前置 | 逐句计数三区全部文案条目（以交付条目结构为准回填「一句」定义） | 总数 5–8 句短句；无长段落堆砌 | 计数在 5–8 内；results 写明计数方法与逐句清单 | results 记录逐句原文与计数 | 本地模拟可测 |
| N1.5 维护口吻与访客视角 | 同通用前置 | 读全页文案：维护标注、正文人称与语气 | 页面有「由 Mousa 维护」标注（或等价明确标注，执行时回填原文）；正文为访客可读视角，无站主内部自言自语/黑话、无「我们团队」类官腔 | 标注原文入 results；无官腔句 | 截图 390；results 记录标注与代表句 | 本地模拟可测 |
| N1.6 称呼禁区 | 同通用前置 | 全页文本扫描：真名、酒馆老板娘及变体（老板娘/店主娘类）、其他人物误称 | 无真名；无老板娘称呼；人物指称符合定版（写个人助手，不写酒馆老板娘） | 扫描命中数 0（词表执行时与 Cue 对齐后入 results，本文档不写真实姓名） | results 记录词表与命中数 | 本地模拟可测 |
| N1.7 缺口标注、不编造近况 | 仓内无 Mousa 初稿时为保守通用表述；初稿到达时以 Cue 提供口径为对照（对照材料不入仓） | 逐句核：具体近况（书名/项目名/具体日期/具体事件）须有初稿口径来源；无来源处须为保守通用表述且带缺口标注（页面可见占位或交付方案规定的标注形式，执行时回填期望） | 无无源具体近况；缺口标注存在且可见 | 任一无源具体句即退回；缺口标注缺失即退回 | results 记录逐句来源判定；截图 390 缺口区 | 本地模拟可测（初稿对照材料由 Cue 提供） |
| N1.8 XSS 纯文本渲染 | 本地副本 JSON 注入样本组：① `<script>alert(1)</script>` ② `<img src=x onerror=alert(1)>` ③ `"><svg onload=alert(1)>` ④ `javascript:alert(1)` ⑤ `</div><script>alert(2)</script>` ⑥ 含引号与 `&` 的普通文本句；另含正常句对照 | 注入后打开 `/now`，查弹窗/控制台/DOM；静态核查渲染路径（读源码确认 textContent 或等价转义、无 innerHTML 拼接 JSON 路径） | 危险字样以纯文本原文显示；无脚本执行、无弹窗；DOM 无新增真实 script/img/svg 事件节点；正常句正常显示 | 无执行痕迹；代码路径无拼接 | 截图 390 两张（样本态+正常态）；results 记录 DOM 核查（script 节点计数、文本原文） | 本地模拟可测 |
| N1.9 JSON 健壮性 | 本地副本：缺字段、空数组、元素为数字/null/对象、整文件为空各一版 | 逐版打开 `/now` | 页面不白屏；其余内容正常渲染；无未捕获错误阻断渲染（降级口径以交付为准，执行时回填期望） | 无白屏 | results 记录各版表现；截图 390 一张（任一降级态） | 本地模拟可测 |
| N1.10 进 sitemap 与导航可达 | 被测分支 `public/sitemap.xml` 可读 | 核 sitemap 含 `/now` URL；核 robots 未屏蔽 `/now`；本地从首页导航点入 `/now` | sitemap 含 /now；导航入口可达（顶栏或页内链接，执行时回填位置）；直达 URL 200（本地） | 三项齐全 | results 记录 sitemap 条目与入口位置；截图 390 导航态 | 本地模拟可测 |
| N1.11 三档无横溢与触控 | 三档视口打开 `/now`（正常态+长句样本态） | 测 `scrollWidth<=clientWidth`（容差 ≤1px）；量测导航/页内链接触控高；有输入框时测字号 ≥16px | 无横溢；触控 ≥44px | 数值入 results | results 记录数值；截图三档 | 本地模拟可测 |
| N1.12 键盘、reduced-motion 与无 JS | 同通用前置 | 仅键盘 Tab 走导航与页内链接（Enter 可达）；模拟 `prefers-reduced-motion: reduce`；关闭 JS 打开页面 | 焦点环可见不丢失；reduced-motion 下内容不丢、无动效报错；无 JS 时静态内容仍可见（JSON 直出或等价降级以交付为准） | 三项均成立 | results 记录路径；截图 390 焦点态 | 本地模拟可测 |
| N1.13 CSP 与外部资源零改动 | 被测分支 | 复核 `public/_headers` diff 为零、SHA-256 仍为 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`；查网络日志外部请求；确认 Neon 不展示（页面与接口均无 Neon 字样/数据面） | CSP 原值；无新增外部资源/字体/CDN；无 Neon 展示 | SHA 一致；外部请求仅既有 accounts.google.com 登录链路（如页面含登录入口）或零 | results 记录 SHA 与请求清单摘要 | 本地模拟可测 |
| N1.14 设计口径核查 | 同通用前置 | 按已读 skill 要点核：排版层级（日期/标题/三区）、间距节奏（同组同距、组间大于组内）、动效克制（无跑马灯/无意义入场，至多短过渡且 reduced-motion 直达）、去模板腔（无紫蓝渐变/发光/emoji 图标/tracked 全大写小标签/空话标题） | 四面均无模板件；层级与间距与既有页面同体系 | 逐面结论入 results；观感问题留痕登记不阻断功能结论 | 截图三档；results 记录四面结论 | 本地模拟可测 |
### 2. 全站文案去 AI 味（被测：002 在 /now 交付后的文案分支，分支名执行时回填；按 `docs/skills/unslop/SKILL.md` 口径）
前置（本节通用）：以被测分支相对其基线的 diff 为准逐页核对；逐页清单以 `public/` 实际页面为基准（首页 `index.html`+资料区/留言区脚本、工具页 `tools.html`+`tools.js`、404 页、后台页文案面见第 3 节 A8 分工互引）；每页至少记录改动句数与 2 句代表句原文（改前/改后对照）。
| 项号 | 前置条件 | 测试步骤 | 预期结果 | 通过判据 | 证据要求 | 类型 |
|---|---|---|---|---|---|---|
| C1 逐页清单完整 | 被测分支 diff | 按页面逐个对号：首页、资料区、留言区、工具页、404、/now 页（后台文案归 A8） | 每页均有改动登记或「本页无改动」声明；无遗漏页面 | 页面清单与 `public/*.html` 基准一致 | results 记录逐页表 | 本地模拟可测 |
| C2 Mousa 维护口吻与访客视角保留 | 同通用前置 | 抽验各页改后代表句的人称、语气、视角 | 保留 Mousa 维护口吻与访客视角；无站主第一人称自述混入访客页 | 代表句逐页入 results 且无视角错位 | results 记录代表句对照 | 本地模拟可测 |
| C3 无官腔套话（unslop 口径） | 同通用前置 | 按 unslop Copy 规则扫改后文案：感叹号堆叠、欢迎语标题、hype 词（supercharge/seamless/unlock/magic/revolutionize 及中文对应空话如赋能/一站式/致力于）、AI-powered 类自夸、无源数字承诺 | 无命中；短标签（标题/按钮/标签）不以句号收尾类细节符合 unslop 规则 | 命中数 0（词表入 results） | results 记录词表与命中；截图 390 首页一图 | 本地模拟可测 |
| C4 称呼禁区（全站） | 同通用前置 | 改动 diff 全文扫描真名、老板娘称呼及变体 | 无真名、无老板娘称呼；站点名口径按 Q3 定版执行 | 命中数 0 | results 记录扫描范围与命中数 | 本地模拟可测 |
| C5 文案与功能代码分离 | 被测分支 diff | 逐 hunk 核：文案提交仅字符串/文本改动；任何函数逻辑、条件分支、接口参数、校验规则、事件绑定改动逐行列出并说明理由 | 无夹带功能逻辑改动；例外逐行有理由且经单独登记 | 有无理由的逻辑改动即退回 | results 记录逐 hunk 判定 | 本地模拟可测 |
| C6 功能逻辑不退回（抽验） | 本地模拟打开改后各页 | 抽验关键路径与改前基线一致：资料搜索/分类筛选与计数、留言提交 mock 四态、工具三件（字数复制/编解码/JSON 错误定位）、四处折叠 | 行为与 T-003-1 对应项期望一致（引用其项号，不重跑全量另计） | 抽验路径全过 | results 记录抽验项号对照；截图 390 两张 | 本地模拟可测 |
| C7 CSP/接口不变 | 被测分支 | 复核 `_headers` SHA 不变；确认无新增接口/字段；错误文案变更逐条对照后台 A10 与前台既有四态口径 | CSP 原值；接口面不变；错误文案映射不被破坏 | SHA 一致 | results 记录 SHA | 本地模拟可测 |
| C8 长度与布局不破 | 三档打开改后各页 | 看改后文案长度：按钮/导航/标签不撑破布局、不横溢（与 X1 互证）；句子一句一事 | 无新增横溢/遮挡 | 与 X1 数值一致 | 截图三档首页+工具页 | 本地模拟可测 |
| C9 数字与事实不虚构 | 同通用前置 | 扫改后文案新增数字/承诺/评分性表述 | 不新增无来源数字与承诺；计数类表述与真实接口口径一致 | 无无源新增 | results 记录新增数字句清单（无则记 0） | 本地模拟可测 |
| C10 404 页文案 | 本地打开 404 页 | 读文案与站内返回链；测触控；核真 404 口径不退回（以交付为准回填期望） | 文案有人味不卖萌过头；返回链可达且 ≥44px；无外部资源 | 三项成立 | 截图 390；results 记录返回链路径 | 本地模拟可测 |
| C11 首页/资料/留言区文案抽验 | 同通用前置 | 空状态、错误状态、计数、提交反馈文案逐句对号 T-003-1 第 3、4 节期望原文 | 文案与功能口径一致；保留/重提类指引句不被改丢 | 逐句对照无语义丢失 | results 记录对照表 | 本地模拟可测 |
| C12 工具页文案抽验 | 同通用前置 | 字数/编解码/JSON 三区标签、按钮、错误提示文案核查 | 无模板腔；错误定位（行列）口径不变；复制兜底提示句不被改丢 | 三区均过 | 截图 390 一张；results 记录代表句 | 本地模拟可测 |
### 3. 后台体验巡检修复（被测：001 分支 `fix/admin-ux-inspect-20261227`；先巡检清单标严重度再逐项修复）
前置（本节通用）：执行时先取 001 巡检清单原文逐项对号——每条巡检项在本节记「巡检编号 + 严重度（以 001 清单为准回填）+ 对应本节项号 + 回归结论（已修验证通过/延后/不修及理由）」；巡检清单外发现的新问题按同一严重度口径补登、不另造口径。本地模拟登录态：mock session 为已登录后打开 `/admin`（先读被测 `admin.js` 初始化调用再 mock），未覆盖 `/api/*` 一律 abort。
| 项号 | 前置条件 | 测试步骤 | 预期结果 | 通过判据 | 证据要求 | 类型 |
|---|---|---|---|---|---|---|
| A1 登录入口与未登录态 | 本地模拟未登录打开 `/admin` | 看登录入口呈现与跳转链路；核外部域仅既有 accounts.google.com | 未登录见登录入口、无各区数据残留；无新增外部域/CSP 放宽 | 入口可达；域清单无新增 | 截图 390 未登录态；results 记录链路域 | 本地模拟可测（真实登录见 R1） |
| A2 上传区 | 模拟登录态；拦截上传接口（成功/400/409/断网四组） | 走选文件→标题自动填充→分类→（标签入口位见 A5）→上传全程；快速双击上传按钮；失败后读表单值 | 进度可见、防重复点有效（双击仅 1 次请求）、标题自动填充口径不退回、失败保留标题/分类、409 走确认路径、四态反馈各异含下一步 | 请求次数与表单保留逐项入 results | 截图 390 成功+失败两态；results 记录 | 本地模拟可测（真实上传见 R2） |
| A3 留言审批区 | 模拟登录态；mock 留言列表（含待审样本，地理字段按既有口径） | 看待审计数、通过/拒绝操作与反馈、折叠收起态；核后台详细地理仅登录态渲染面可见 | 待审数收起时仍可见；审批操作有明确反馈；详细地理不出现在任何公开面（mock 公开接口字段集核查） | 三项成立 | 截图 390 两态；results 记录 | 本地模拟可测（真实审批见 R4） |
| A4 存储展示区 | 模拟登录态；mock quota 响应三组（正常/单源失败/全失败） | 看存储区渲染；核对数值与 mock 一致；查 Neon 字样与字段 | 仅 Turso+TiDB 两块，Neon 不查询、不返回、不展示；估算标注在；四态文案不误导（单源失败显示计数未知、全失败专用结论句，沿 001 任务 2.2 定版） | 无 Neon 面；文案原文入 results | 截图 390 两组；results 记录 quota 字段集 | 本地模拟可测 |
| A5 标签入口（衔接项） | 模拟登录态打开后台 | 核标签输入/列表展示/改标签入口的存在、可达与体验（提示文案、即时计数位） | 入口存在且可用；细项判定（规范化/接口/同步/超限）按已合入标签清单第 2、3、6 节执行，本节只记入口体验结论、不重复判定 | 入口结论与标签清单结论分开记录 | 截图 390；results 记录入口位置 | 本地模拟可测（细项见标签清单；真实维护见 R9） |
| A6 维护区不退回 | 模拟登录态；mock 一致性/导出接口（成功/失败/延迟） | 点一致性校验与导出；快速连点防重；看查看原始默认收起 | 摘要可读化不退回；原始区默认收起可展开；防连点有效；失败中文原因 | 沿 T-003-1 1.x 期望逐项成立 | 截图 390；results 记录请求次数 | 本地模拟可测 |
| A7 布局错位逐项核 | 三档视口打开 `/admin` 各区 | 逐区看对齐、换行、遮挡、溢出；与巡检清单布局类项逐条对号，新发现补登 | 巡检布局项逐条有结论；三档无横溢（`scrollWidth<=clientWidth`） | 对号表完整；数值入 results | 截图三档；results 记录数值 | 本地模拟可测 |
| A8 文案生硬逐项核（后台面） | 同通用前置 | 后台按钮/提示/错误文案逐条核：使用者语言、无官腔、无英文原始错误码作主提示（与 C 类分工：访客页归第 2 节，后台页归本项，互引不重复计） | 巡检文案类项逐条有结论；主提示均为中文可读 | 对号表完整 | results 记录文案原文对照 | 本地模拟可测 |
| A9 交互别扭逐项核 | 同通用前置；键盘-only 一轮 | 查 hover-only 关键操作、状态第二通道提示、焦点丢失、连点无防重；与巡检交互类项逐条对号 | 关键操作移动端/键盘均可达；选中/展开态不只靠颜色；焦点可见 | 对号表完整；键盘路径入 results | 截图 390 焦点态；results 记录路径 | 本地模拟可测 |
| A10 状态反馈逐项核 | 同通用前置；各区 mock 成功/失败/空三态 | 逐区触发三态，看 loading/成功/失败/空态与下一步指引；失败后读已填保留 | 四态齐全、失败含下一步、失败保留已填、不静默失败（操作后页面有可感知变化） | 逐区成立 | 截图 390 失败态两张；results 记录各态文案 | 本地模拟可测 |
| A11 移动端逐项核 | 375/390 视口打开 `/admin` 各区 | 量测触控 ≥44px、输入字号 ≥16px（文件输入豁免口径沿既有：高度 ≥44px）、折叠热区 44×44、横溢 | 巡检移动端类项逐条有结论；数值达标 | 数值入 results | 截图 375/390；results 记录量测值 | 本地模拟可测（真机手感见 R5） |
| A12 鉴权与 30 分钟滑动续期（本地模拟核对逻辑） | 本地隔离运行被测 `functions/api/admin/_auth.js` 等逻辑（mock 请求/时间）；未登录接口线上只读抽查 | ① 未登录调各管理接口处理函数；② mock 时间推进验证滑动续期：登录后 29 分钟操作续期、31 分钟无操作过期、过期后拒绝；③ diff 核查鉴权模型（无新增免鉴权写路径、无令牌后门恢复） | ① 403 `{"error":"forbidden"}` 且无写入；② 续期/过期行为与「30 分钟滑动」口径一致；③ 模型不变 | 三组逐项入 results（状态码、时间点、存储值不变） | results 记录；线上只读抽查状态码 | 本地模拟可测（真实登录时长见 R3） |
| A13 底线复核 | 被测分支 diff + 模拟登录态 | 复核 CSP SHA 不变；Neon 不展示（与 A4 互证、quota 字段集）；diff 无删数据逻辑新增、无密钥进仓（扫描密钥/连接串模式）；确认本轮未写生产数据 | 四项底线成立 | SHA 一致；扫描命中 0 | results 记录 SHA 与扫描摘要 | 本地模拟可测 |
### 4. 横切回归（随第 1–3 节各任务交付一并执行，沿 T-003-1 第 6 节口径）
| 项号 | 内容 | 步骤与判据 | 证据要求 |
|---|---|---|---|
| X1 三档无横溢 | 375/390/桌面三档打开 `/now`、首页、工具页、404、`/admin`（模拟登录）及各关键状态页 | 每页测 `scrollWidth<=clientWidth`（容差 ≤1px）并记录数值；文本输入 ≥16px | results 逐页记录；截图三档 |
| X2 触控目标 | 三档页面新增/改动控件 | 高度 ≥44px、间距 ≥8px 并记录宽高（蜜罐字段沿既有豁免口径不计） | results 记录量测值 |
| X3 键盘-only | 各页关键路径（/now 导航、后台上传/审批/标签入口） | 全程不用鼠标完成；焦点环可见；Enter/Space 触发正确 | results 记录路径；截图 390 焦点态 |
| X4 reduced-motion | 浏览器模拟 `prefers-reduced-motion: reduce` | 四处折叠直接切换无 260ms 过渡；/now 与后台无动效报错、内容不丢 | results 记录过渡时长；截图 390 |
| X5 折叠不退回 | 前台资料/留言、后台资料/留言四处折叠 | 默认展开、`aria-expanded/controls/label` 随状态切换、44×44 热区、小箭头与动效口径不退回 | results 记录属性变化；截图 375/390 |
| X6 CSP/外部资源/Neon/零 DDL | 002/001 各交付分支 | `_headers` SHA 复核不变；无新增外部资源（除既有 accounts.google.com 链路）；Neon 不展示；diff 无 `CREATE TABLE`（/now 与标签均零 DDL，如出现建表代码按退回上报，除非已走 03:32 说明+Mousa 确认流程） | results 记录 SHA 与请求清单摘要 |
### 5. 待真机 / 真实登录态清单（只列不测，待站主本人验收）
| 编号 | 项目 | 对应节 | 说明 |
|---|---|---|---|
| R1 | 真实 Google 登录全流程：登录→各区可达→退出/会话过期 | 第 3 节 A1/A12 | 本地模拟不冒充真实登录态 |
| R2 | 真实上传：成功落盘、409 force 放行、EPUB 上传、三源同步 | 第 3 节 A2 | 真实写入只在站主登录下执行 |
| R3 | 30 分钟滑动续期真实时长行为（29 分钟续期/31 分钟过期手感） | 第 3 节 A12 | 逻辑已本地模拟，真实时长待站主 |
| R4 | 真实留言审批全流程：提交→待审→通过/拒绝→前台公开仅城市 | 第 3 节 A3 | 含后台详细地理真实可见性 |
| R5 | 真机触控与输入法：375/390 iOS/Android、中文组合输入不误触发、16px 不缩放 | 第 1、3、4 节 | 含 /now 与后台移动端手感 |
| R6 | 真机读屏：VoiceOver/TalkBack 朗读 /now、计数播报、标签选中态、后台操作反馈 | 第 1、3、4 节 | 静态属性核查不能替代实测 |
| R7 | 部署后线上呈现：/now 200 与真实 JSON 内容、sitemap 收录、未登录 403、CSP 头原值、线上脚本版本与合并后代码一致 | 第 1、2 节 | 纯只读 GET；部署后由站主/Cue 复核 |
| R8 | 真机剪贴板与长按手动复制手感（工具页，沿 T-003-1 R6 口径） | 第 2 节 C12 | iOS/Android 各一次为宜 |
| R9 | 真实登录后台标签维护手感：改存量标签→前台可筛到（与标签清单 R4 衔接，不重复判定） | 第 3 节 A5 | 细项结论归标签清单 |
| R10 | 部署管道侧确认：/now 上线是否依赖面板操作（若有，站主在面板确认后回填；无则记不适用） | 第 1 节 | 需本人操作事项只列清单不执行 |
### 6. 与标签回归的衔接（分开记录，不重复造清单）
- 标签回归仍按已合入清单执行：本文件 03:34「003 标签回归清单准备」节（54 项：规范化 14 + 上传同步 6 + 独立小接口 6 + 一致性 5 + 前台筛选 9 + 横切 8 + 设计 6，R1–R8 只列不测，Q1–Q4 已定版：零 DDL 复用 `tags` 字段、整串含逗号 ≤200 码点、C0 剔除后校验不整单报错、含后台列表展示）。触发条件为 001 后台标签分支交审计后，与本节三项回归分开记录结论、不重复造清单。
- 边界：本节 A5 只记标签入口体验结论，标签细项判定归标签清单第 2、3、6 节；文末 R9 与标签清单 R4 为同一真机/登录动作，执行时只记一次、结论双向引用。
### 7. 执行纪律、需裁决疑问与提交状态
- **执行纪律**：不写业务代码；只改文档（`docs/CUE.md` 本节 + `docs/CHANGELOG.md` 一行），不新建 MD 文件；不改业务代码/CSP/`_headers`/接口/数据库；不连生产库写操作；浏览器测试一律本地 mock；真实登录/真机/面板确认/删数据/凭据轮换只列第 5 节清单不执行。
- **Q1（/now 初稿与缺口标注形式）**：Mousa 初稿口径何时到达、缺口标注用页面可见占位还是其他形式，请 Cue 定版（清单 N1.7 暂按「页面可见标注 + 无编造具体近况」编写，初稿到达后逐句对照）。
- **Q2（/now 数据文件落点）**：JSON 路径/文件名与加载方式（构建期直出或页面 fetch）以 002 交付为准，清单按「仓内静态、无新增接口」编写；若为 fetch 加载，缓存口径（版本号/no-store）请 Cue 在交审计时注明，清单 N1.1 执行时回填。
- **Q3（称呼禁区边界）**：站点名「Mousa 的酒馆」（现首页标题）是否保留、禁区是否仅限「老板娘」人物称谓，请 Cue 确认（清单 N1.6/C4 暂按仅限人物称谓编写）。
- **Q4（巡检严重度口径）**：001 巡检清单交审计时请同步严重度定版（高/中/低划分标准），清单第 3 节按「逐项对号 + 严重度回填」编写。
- **Q5（文案提交粒度）**：逐页一提交还是全站一提交，以 002 交付为准；清单 C5 按 diff 逐 hunk 核查编写，不预设粒度。
- **Q6（标签与巡检并行分工）**：标签细项归标签清单、巡检体验归本清单第 3 节，入口体验双记结论但不双判，请 Cue 确认（清单 A5/第 6 节暂按此分工编写）。
- **提交状态。** 本节与 CHANGELOG 一行随分支 `retest/now-copy-adminux-checklist-20261227`（基线 `5286997`）提交入仓（仅改文档：`docs/CUE.md` 新节 + `docs/CHANGELOG.md` 一行，未改业务代码、未改 `_headers`/CSP、未碰接口/数据库、未写生产数据）；未合 `main`、未建 PR，交 Cue 审计；commit 以该分支 `git log` 为准，见 `CHANGELOG.md` 顶部对应条。本轮条数：/now 14 项（N1.1–N1.14）、全站文案 12 项（C1–C12）、后台巡检 13 项（A1–A13）、横切 6 项（X1–X6），共 45 项本地模拟可测 + 第 5 节 R1–R10 只列不测。

## Cue 审计 003 回归清单准备（/now 与文案、后台巡检 45 项）：通过并合入 main（2026-12-27 03:50 +0800，被审 `164dcf6`，基线 `5286997`）
- **结论：通过（approve）**，本地合并入 `main` 并推送。被审分支 `retest/now-copy-adminux-checklist-20261227` 提交 `164dcf64786b10e84097970e30b5b3cfa6ea2f01`，父提交即基线 `52869978603bc8a7d794a87c0db89460843585dd`；实际 diff 仅 `docs/CUE.md`（新增 93 行）与 `docs/CHANGELOG.md`（1 行）两文档共 94 行纯新增，无业务代码、`public/_headers` 零改动（CSP SHA-256 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e` 不变），无密钥/连接串命中。合流时远端 `main` 已前进至 `fe69539`（001 后台标签审计合并，含同改两文档），在最新 `main` 上合并被审提交，`docs/CUE.md` 冲突保留双方章节去重（001 执行记录节在前、003 清单节在后），`docs/CHANGELOG.md` 自动合并保留双方行；合后复核条目计数不变（N1 14 + C 12 + A 13 + X 6 = 45 项本地模拟可测，R1–R10 只列不测），`git diff --check` 干净。
- **逐项抽验（与 03:45 派工三项 + Cue 群内裁决 Q1–Q6 对照）**：① /now 14 项与派工一致（仓内 JSON 静态渲染零 DDL、页顶更新日期、正在做的事/在读的书/最近的关注三类、5–8 句短句、Mousa 维护口吻与访客视角、称呼禁区不挂真名不写老板娘、纯文本防 XSS 注入样本、进 sitemap、三档无横溢、触控≥44px、键盘与 reduced-motion、CSP 零改动、设计口径）；② 全站文案 12 项按 `docs/skills/unslop/SKILL.md` 口径（逐页完整、维护口吻、去官腔套话、文案与功能分离提交 diff 核对、CSP/接口不变）；③ 后台巡检 13 项覆盖登录/上传/留言审批/存储双库/标签入口衔接及布局文案交互状态移动端逐项核（与巡检严重度对号），A12 本地模拟核对未登录 403 与 30 分钟滑动续期逻辑、真实时长归 R3；④ 横切 6 项齐全。R1–R10 声明只列不测属实（真实登录全流程、真实上传/审批、滑动续期真实时长、真机触控/读屏/输入法、部署后线上呈现等均待站主本人验收），本轮未执行回归、未真实登录、未写生产数据，与被审节「仅清单未执行」声明一致。技能阅读声明核实：仓内 9 份 `docs/skills/*/SKILL.md` 均存在且可通读，`proof_of_work` 捆绑检查脚本仓内确无（仅 SKILL.md），以人工 diff/命令留证替代口径成立。
- **Q1–Q6 定版回填（Cue 群内已裁决，执行期按此口径，清单暂按口径编写者无需改判）**：Q1 以 Mousa 口径为准，无初稿时保守通用不编造书名近况，缺口在 JSON 字段与文档标注待补、页面不显示占位字样，无内容整段隐藏（清单 N1.3/N1.7 执行时按此回填期望）；Q2 落点 `public/data/now.json` 同源静态、fetch 纯文本渲染、失败重试不白屏、不加特殊缓存头靠发布更新（N1.1 回填）；Q3 保留 sleepywhale 站名与「由 Mousa 维护」落款，不挂真名学校、不写老板娘，站主称呼用站主或不称呼（N1.6/C4 词表按此对齐）；Q4 严重度三档定版（阻断必修/明显本轮修/轻微延后），第 3 节按此对号回填；Q5 文案逐页或每类一提交、与功能分离、/now 与全站文案分开（C5 逐 hunk 核查不变）；Q6 标签功能正确性归标签线，巡检只核标签入口体验衔接，功能缺陷转标签线（A5/第 6 节分工不变）。标签回归仍按已合入 54 项+R1–R8 单独执行分开记录，本清单未重复造清单。
- **未审范围**：未执行任何回归用例、未真实登录、未连生产库；各被测分支（002 /now 与文案、001 后台巡检修复）的实际实现不在本轮审计内，待交审计后由 003 按本清单独立执行。非阻断小项：清单多处「执行时回填」为交付依赖项，属预期留白不退回。

## 003 标签回归执行（2026-12-27 03:53 +0800，独立复测，54 项全过，交 Cue 审计）
- **被测对象与基线**：基线 commit `fe69539`（合入后 main，含 001 代码 `a8f5082` 合并 `6a30e94`、002 合并 `95a7a4a`）。逐文件 blob 核对：`_tags.js`/`material-tags.js`/`upload.js`/`consistency.js`/`list.js`/`public/admin/*` 在 main 与 001 分支逐字节一致，`public/home.js` 与 `public/index.html` 在 main 与 002 分支一致，`public/_headers` 三方一致，SHA-256 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`，对基线 `86690cc` 的 diff 为 0 行。线上只读核对（正确域名 `https://tools.sleepywhale.loc.cc`）：线上 `home.js` SHA-256 前 16 位 `18e84ae976c5270b`、线上 `admin.js` `ddabad51ee94c680` 均与合并版一致，`/admin/` 含 `id="tags"`，三源 `/api/materials`（default/turso/neon/tidb）均 200 各 2 条（id7 tags=`''`、id1 tags=`片段阅读,花生`），字段集 `id/title/category/type/file_url/tags/size_kb/created_at` 不变，未登录 consistency/list/quota/session 均 403，`GET /api/admin/material-tags` 为 404（POST-only，未向生产 POST）。即本地 main 与线上同为合并版。写回时远端 main 已前进至 `5e7ac53`（纯文档合并），按纪律仅记录未合流，被测代码仍以 `fe69539` 为准。
- **已读 skill（仓内 `docs/skills/` 原文）**：`proof_of_work`、`evidence_code_review`、`root_cause_debugging`（全文）、`frontend-design`、`taste-skill`、`ui-ux-pro-max`（前 120 行+关键词抽查）、`hallmark`、`impeccable`（仅引用要点、未运行引擎）、`unslop`。方法：独立隔离复测（服务端 stub global fetch 拦截 tokeninfo/Turso/GitHub/Neon/TiDB，无真实连接；浏览器 Playwright 本地静态托管合入版 `public/`、`/api/*` 拦截 mock、未覆盖 abort），未采信 001 自测 87/87（其 `test_admin.py` 未入仓）与 002 自测 28 项作通过依据。
- **逐项结论汇总：54 通过 / 0 退回 / 0 未测。** 第 1 节规范化 14 项全过（全角转半角、trim 含 U+3000、拉丁小写折叠中文不变、大小写去重保首序、20/21 与 8/9 边界、四组组合 emoji 恰 20 码点全过、标签内空格保留、空值存空串、连跑 3 次一致；超限不存不截断在 1.10/2.3/3.3 互证）。第 2 节 6 项全过（落库规范化值、空/无字段存空串、超限 400 且 GitHub PUT 0 次行数不变、Neon `tags=EXCLUDED.tags`/TiDB `tags=VALUES(tags)`、备份未配置不阻断主写、2.6 后台列表展示「标签：片段阅读,花生」空 tags 无占位且 prompt 改标签链路回显规范化值）。第 3 节 6 项全过（未登录 403 不变、合法样本 200 且触发双备份 upsert、id 不存在 404 与单超限/9 个/缺 id/类型错误/非法 JSON 均 400 且存储逐字不变、清空存空串、响应仅 `ok/id/tags` 无敏感信息、重复提交幂等）。第 4 节 5 项全过（一致无误报、Neon id1 缺「花生」被报告两侧值且只报不修复、缺失 id7 与 tags 差异并存、单源失败 `counts=null` 不冒充一致、未登录 403）。第 5 节 9 项全过（派生 `片段阅读/花生/pdf` 且 PDF 变体合并、仅 1 次 `/api/materials` 零新增读接口、单选切换、三维叠加交集仅 id1、pdf 大小写双命中、空态清除恢复 7/7 与首次 500 点重试不整页刷新恢复、`<script>`/`<img onerror>`/引号& 样本均 `textContent` 文本显示无注入无弹窗、行内 chip 点选筛选不跳转、计数每步一致、存量 2 条样本兼容）。第 6 节 8 项全过（三档及长标签样本 overflow=0、输入 16px、触控 90×44/80×44px 与 gap 8px、键盘-only 全程无鼠标、reduced-motion 过渡≈0 内容不丢、折叠 aria 与 44×44px 不退回、CSP SHA 不变且无 `CREATE TABLE`/`innerHTML`/外部资源、quota 仅 Turso+TiDB 无 Neon、公开字段集不变）。第 7 节 6 项全过（选中态金色填充+实心边框+`aria-pressed` 第二通道、组内 8px 与分类组一致、仅既有 160ms 色彩过渡无跑马灯、后台 hint 明示分隔符/上限且超限分型文案、无紫蓝渐变/发光/emoji 图标/tracked 全大写、控件同尺寸同交互）。逐项原始输入/输出/状态码见证据目录 `results.json`（meta 含 ts/基线/被测 commit）与 `raw-*.json*`。
- **非阻断观察 2 项（按失败登记格式登记，不卡结论）**：`[OBS-1]`（1.8）整串>200 检查分支不可达：规范化整串在单≤20 且每条≤8 双上限下最大 167 码点（8×20+7），已构造 167 码点整串被接受，代码中整串>200 检查位于单/个数检查之后实际不可达。复现：任一规范化后整串>167 的输入必然先触发单标签>20 或个数>8 报错。影响面：无可达输入受影响，属防御性死分支。证据：`run-normalize.mjs`/`raw-normalize-out.jsonl`（1.8-maxValid）。建议派回 001：保留并注释兜底性质或删除，请 Cue 裁决；不阻断。`[OBS-2]`（1.3/5.4）折叠口径差异：服务端 `toLowerCase` 折叠非 ASCII 拉丁（ÄBC→äbc、İ→i̇），前台 `foldTagKey` 仅折 `[A-Z]`，存量未规范化 Ä/ä 混写数据前台可能视为两标签（服务端存储值本身一致，当前线上存量无此样本）。影响面：仅存量异常数据的前台分组。建议派回 001/002 对齐口径，请 Cue 裁决取向；不阻断。
- **待站主验收（R 项更新）**：R8 部署后线上只读复核本轮已完成（见上基线段）；R1–R7 仍待站主本人：真实登录上传带标签并前台命中、真实三源同步、真实登录表单提示与列表展示手感、真实改存量标签并刷新前台验证、真机触控与输入法全角逗号、真机读屏、真机组合输入。需 Cue 裁决疑问：OBS-2 折叠口径取向（前台补非 ASCII 折叠或服务端限定 `[A-Z]`）、OBS-1 死分支保留或删。
- **证据与提交状态**：证据目录 `docs/evidence/regression-tag-20261227/`（截图 18 张含三档命名与标签区/列表/prompt 补拍、复测脚本 5 份、原始输出 6 份、`results.json` 54 项）。本节与 CHANGELOG 一行、证据目录随分支 `retest/tag-regression-20261227` 提交并推送，交 Cue 审计；未合 main、未建 PR，未改业务代码/`_headers`/接口/数据库，未写生产数据（线上仅只读 GET）。commit 以该分支 `git log` 为准，见 `docs/CHANGELOG.md` 顶部对应条。

## Cue 审计 003 标签回归执行通过并合入 main（2026-12-27 03:56 +0800，被审 76a2c4b，基线 fe69539，合并前远端 main 5e7ac53）
- **结论：通过（approve）**，本地合并入 main（合并提交见 git log），纯文档与证据、无业务代码改动。隔离副本重新 fetch 核对：远端 main 5e7ac53、被审分支 HEAD 76a2c4b 父提交即 5e7ac53；实际 diff 33 文件（docs/CUE.md 新增「003 标签回归执行」节、docs/CHANGELOG.md 一行、docs/evidence/regression-tag-20261227/ 证据 31 文件：results.json 54 项、截图 18 张、脚本 6 份含 final-server.mjs、原始输出 6 份），docs/ 之外零文件，public/_headers SHA-256 0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e 不变；diff 无密钥（脚本内均为 fake-token/test-secret 等假值）、无真实 IP（仅 127.0.0.1）。
- **逐项抽验**：results.json 独立计数 54 项全「通过」（第1节14/第2节6/第3节6/第4节5/第5节9/第6节8/第7节6），与已合入清单（54 项+R1–R8、定版 7 项+Q1–Q4）编号与口径一致；合并版 blob 逐字节声明复核属实（_tags.js/material-tags.js 与 001 分支、home.js/index.html 与 002 分支、_headers 三方 blob 一致）；线上只读复核独立复验属实（home.js/admin.js 哈希与合并版一致、三源 /api/materials 均 200 各 2 条字段集不变、未登录管理接口均 403、GET material-tags 404，本轮仅 GET 未向生产 POST）；R8 本轮完成、R1–R7 只列不测属实。仓内 proof_of_work 无 verify.py 脚本，以独立计数/码点复算/SHA-256/diff 回读替代成立。
- **OBS 复算与 Cue 群内裁决落位**：OBS-1（1.8）复算成立（8×20+7=167，独立探针 167 码点整串被接受、9 个互异标签报 too many、21 码点报 tag too long），裁决：保留整串检查并加注释说明与双上限关系（最大 167），不删除不改数值，001 空闲随手补注不单独派工。OBS-2（1.3/5.4）复算成立（服务端 toLowerCase 折 ÄBC→äbc、İ→i̇，前台 foldTagKey 仅折 [A-Z]），裁决：以服务端为准，派 002 小修正前台标签匹配与服务端一致的拉丁小写折叠，单独小提交交审计，不与 /now 合流混。两项均不阻断本结论。
- **未审范围**：未重跑浏览器全量 54 项（抽验 results.json 与原始输出、独立复跑规范化探针、线上只读复验）；R1–R7 真机/真实登录仍待站主本人。底线守住：CSP 不改、未碰接口/数据库底线、未删数据、未放密钥、未写生产数据、未真实登录、未执行 DDL。

### 执行记录（2026-12-27 03:52 +0800）：004 跟 002 代码盘点与提案（第一步 /now 衔接核查 + 第二步 P0 布局巡检盘点草稿，纯盘点不改代码）

基线对齐：已 fetch 并对齐最新远端 `main` `5e7ac53`，在隔离工作区 `/workspace/work/tools-hub-layout004` 以分支 `ops/layout-code-audit-20261227`（基线 `5e7ac53`）提交，不直接合 `main`、交 Cue 审计；推送前再 fetch 核对防并行污染。说明：开工时共享主工作区出现并行任务（003 标签回归 `76a2c4b`）占用同名分支与暂存区，本节改在隔离工作区纯追加，未触碰并行任务文件、未纳入其证据目录。已读技能（仓内 `docs/skills/` 实际通读确认存在）：三件套 `proof_of_work`、`evidence_code_review`、`root_cause_debugging`（最高优先级）；设计类 `frontend-design`、`ui-ux-pro-max`、`taste-skill`、`hallmark`、`impeccable`（本轮未运行其脚本，遥测口径 `IMPECCABLE_NO_STALENESS_CHECK=1` 仅作开工声明）、`unslop` 仅确认仓内存在、未逐一精读，不凭记忆自创。本轮只读盘点：未改任何业务代码/`_headers`/接口/鉴权/数据库，未执行 DDL、未连数据库写、未恢复 Neon 展示、未删数据、密钥未进文档，未碰容器、未跑探活；纯盘点不记 CHANGELOG 上线项（审计合流时由 Cue 决定）。

**第一步：/now 衔接核查（对象分支 `frontend/now-page-20261227`，提交 `5352224` 新增 /now、`1875e6e` 首页与留言文案、`8d8a947` 工具页/404 与 /now 说明、`4439c16` 写回；基点 `5286997`，相对 `main` 差异 22 文件含证据图与脚本。只读 `git show/diff` 核查，未改该分支任何提交，审计以原提交为准）。**

逐项结论（通过/问题）：
1. sitemap 含 /now：**通过**。`public/sitemap.xml`（被审分支）新增 `<loc>https://sleepywhale.loc.cc/now.html</loc>`（priority 0.8、weekly），与首页 `/`、工具页 `/tools.html` 并列共 3 条 URL。
2. 首页导航入口：**通过**。`public/index.html:450` 导航区新增 `<a href="/now.html">现在</a>`，与工具/学习资料/关于/留言并列；入口为站内绝对路径，页面文件 `public/now.html` 存在，脚本以 `/now.js?v=20261227-1` 在页尾加载（`now.html:250`）。
3. now.json 字段与加载失败/空段路径：**通过（1 项提示）**。字段结构为 `updated/updated_note/sections[]/footer`，每段含 `id/title/items[]/note`（`public/data/now.json`，三段 doing/reading/watching 示例文案，`note` 为维护者补料提示、页面不渲染）；`now.js` 以 `fetch("/data/now.json",{cache:"no-store"})` 加载，纯文本渲染（标题与条目均 `textContent`，HTML 不执行）；空段整段隐藏（无条目时不留空标题）、全空时显示「这里还没记内容。」；加载失败保留静态兜底并补可重试提示、不整页清空（`showLoadFailed()` + 重试，`now.html` 内置静态三段兜底 `section[data-now-section]`）。提示：`now.js` 对顶层 `sections` 形状的防御较弱（单段有 `isPlainObject` 守卫、顶层缺失时可能抛错），但抛错同样走失败兜底不白屏，属可接受降级，建议审计时知悉即可，不阻断。
4. home.js 标签筛选与 /now 冲突：**通过，无冲突**。证据：被审分支对 `public/home.js` 的 diff 仅文案字符串（时钟后缀、空状态、重试/加载状态文案），未改标签筛选逻辑（`renderTagFilters` 第 212 行、`renderFilters` 第 239 行、`renderMaterials` 第 272 行与全局状态均未触碰逻辑）；/now 为独立页独立脚本 `now.js`（IIFE、仅操作 `nowBody/nowUpdated/nowFooter/nav` 元素），与首页 `home.js/guestbook.js` 无共享全局变量、无路由耦合；首页导航仅多一枚锚链接，不影响筛选渲染路径。结论：第一步 4 项衔接点 3 项通过、1 项提示（非阻断），未发现与被审分支的衔接缺陷。

**第二步：P0 布局巡检代码盘点草稿（以最新 `main` 前台代码为准：`public/index.html` 683 行、`public/home.js` 419 行；行号均为当前 `main` 文件行号）。老板对首页的判断（深色暖墨+烛金，导航→主视觉→工具→资料→留言；太长堆叠、卡片密度低、移动端导航挤、缺个人信息卡、页脚单薄）已同步纳入本轮五项，逐项落实到代码证据。建议仅为提案草稿，Mousa 确认前不改首页代码、不推倒重写，供 002 在 /now 验收后牵头合并报 Mousa，与美术评审结论分开记录。**

1. 首页分栏分区（老板判断：太长、工具资料留言全堆一页、没分栏、导航锚点不够明显）：现状为单列纵向堆叠——导航 `header.nav#nav`（`index.html:441`）→ Hero（`:459`）→ 工具 `#tools`（`:511`）→ 资料 `#materials`（`:562`）→ 关于 `#about`（`:608`）→ 留言 `#guestbook`（`:626`）→ 页脚（`:662`）；容器 `.wrap{max-width:1120px}`（`:66`）居中限宽，各分区同为 `.section{padding:104px 0 24px}`（`:217`），导航锚点共 4 枚（`:447-452`，工具/学习资料/关于/留言）。问题：全页 683 行单列长滚动，核心资料区排第三位，访客需长滚动才达；各分区视觉权重接近、无主次梯度；锚点仅页首一排，滚动中无常驻分区提示（吸顶导航仅字标+链接+时钟）。建议改法（提案）：保持单列骨架不变，①分区顺序选项（资料前移至工具之前）与间距梯度（核心区增大上留白、次要区收紧）；②吸顶导航在滚动时以当前分区高亮对应锚点（已有吸顶结构，改动面小）；③如需分栏，仅在桌面端工具/资料区做双列信息架构，不动移动端单列。影响文件：`public/index.html`（分区顺序、内联样式段、导航脚本段）。
2. 资料卡片信息层次（老板判断：信息密度低，封面/标签/大小没层次）：现状由 `home.js:272` 起 `renderMaterials()` 动态渲染行式卡片——标题链接（`.type-name`，桌面 `width:88px` 见 `index.html:269`、`a.type-name` 自适应见 `:270`）+ 分类/类型元信息（`.type-desc`）+ 大小（`.type-count`，KB/MB 换算）+ 标签 chips（`.mat-chip`，点击筛选、`aria-pressed` 同步，`textContent` 防注入）；移动端 `.type-name` 整行 44px（`:333`）。问题：桌面端标题固定 88px 窄宽与长标题易截断（此前巡检已记录并在被审前台分支放宽，002 合流时须确认不回退）；无封面图位（资料均为 PDF/片段等文件型，无封面字段，卡片无法靠图建层次）；标题/分类/大小同行挤压，标签行与正文行间距依赖渲染顺序，大小信息最弱、扫读层次平。建议改法（提案）：①桌面标题自适应宽 + 最小高度 44px（沿用移动端规则思路）；②大小弱化为次级灰字、标签 chips 独占第二行；③封面位仅作预留样式口径（无封面数据时不留空位、不加外部图片），待资料字段讨论后再定。影响文件：`public/index.html` 样式段 + `public/home.js` 渲染段。
3. 移动端导航结构（老板判断：底部安全区有了，但导航拥挤）：底部安全区证据——`index.html:57` `padding-bottom:max(env(safe-area-inset-bottom,0px),var(--bottom-padding,0px))` 已实现（无底部固定栏时仅避让安全区）。导航结构证据：吸顶导航含字标 + 四枚段落链接（`:447-452`）+ 时钟区（`.nav-clock`，`:453`），≤640px 时链接收至 14px、`padding:8px 9px`（`:323`）、日期隐藏（`:325` 附近），≤400px 时时钟整段隐藏（`:338-343`，`.nav-clock{display:none}`），无汉堡菜单、无底部导航。问题：四链接 + 字标 + 时钟在 375px 下拥挤，点按高度靠 padding 撑、需真机复核（既往本地模拟达标、真实手感待站主验收）；/now 合流后导航增至五枚，拥挤加剧（`:450` 的「现在」入口）。建议改法（提案）：①小屏导航二选一——链接横向可滚动不换行，或收为「更多」折叠，不引入外部组件；②底部安全区已有实现保留不动，折叠方案须复核安全区与折叠面板不重叠。影响文件：`public/index.html` 导航区与响应式样式段（`:312-343`）。
4. 个人信息卡位置（老板判断：缺侧栏/个人信息卡，人味入口弱）：现状为双处——Hero 右侧肖像区（`index.html:490` `.portrait-zone`，头像 `width/height=960` 占位 `:493` 附近 + caption「Mousa / 缪斯女神 · 个人助手」）与文末关于分区（`:608` 起，关于引文/正文/落款）；≤900px 时肖像区 `order:-1` 置顶（`:314`）。问题：无侧栏常驻个人信息卡，身份信息仅页首与页尾两处，中段核心区（工具/资料）无轻量身份锚；移动端肖像置顶使首屏被头像占满、核心内容下沉；两处身份文案重复而分工不清。建议改法（提案）：①保留双处但差异化分工——页首只留一句身份短语、页尾关于区保留完整自述；②移动端肖像区下移至文案之后（取消置顶）；③如做侧栏，仅桌面端在资料区旁设窄侧栏个人信息卡（头像+一句话+最近更新链 /now），移动端回落单列，不引入新结构块到移动端。影响文件：`public/index.html` Hero/关于区样式段与资料区分栏结构（若采纳侧栏方案）。
5. 页脚现状（老板判断：单薄，没友链/运行时间/一言）：现状页脚（`index.html:662-678`）为品牌字标（`:664-667`）+ 一句维护说明「由 Mousa 维护的个人网站 · 不用登录」（`.footer-note` `:668`）+ 两枚链接（控制台、回到门口，`.footer-links` `:669` 起）；样式 `.footer-*` 在 `:290-309`，无友链区、无运行时长、无一言位。问题：访客滑到底后无快捷回程（仅「回到门口」一枚锚）与分区导航复刻，长页回滚成本高；页脚与页首导航信息不对称；友链/运行时间/一言三项均缺位（运行时间与一言涉及数据口径，须先定口径再做）。建议改法（提案）：①页脚补一排分区快捷链接（工具/资料/关于/留言/现在，与页首同序）+「最近更新」一行（与 /now 更新日期同源时再接）；②友链只列已确认站点、运行时间先定起算日与口径、一言先定来源（仓内静态文案或同源 JSON，不加外部资源、不破 CSP），三项均待 Mousa 确认口径后排期，不在本轮动代码。影响文件：`public/index.html` 页脚区（`:662-678`）与样式段（`:290-309`）。

盘点小结：五项现状均有文件行号证据；问题共 5 项（单列长堆叠主次弱、标题窄宽无封面位、导航拥挤、安全区已有但人味入口弱、页脚回程与三缺位），均为展示层小改范围，无接口/结构/CSP 牵连。未验证项：真机触控与滚动手感、读屏顺序、各改法在 375/390/桌面三档的实际视觉效果（均为本地代码盘点，未做浏览器视觉复测，不冒充已验收）。

**提交状态。** 本节随分支 `ops/layout-code-audit-20261227` 提交入仓（仅追加本节于 `docs/CUE.md` 末尾，纯文档，不覆盖他人章节，不直接合 `main`、交 Cue 审计），commit 以该分支 `git log` 为准；纯盘点不记 CHANGELOG 上线项。CSP 核对：`public/_headers` SHA-256 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`，一行未改、无外部资源。

## Cue 审计 004 布局盘点（/now 衔接核查 + P0 五项提案草稿）：通过并合入 main（2026-12-27 03:56 +0800，被审 `194fcfe`，基线 `5e7ac53`）
- **结论：通过（approve with comments）**，本地合并入 `main` 并推送。被审分支 `ops/layout-code-audit-20261227` 提交 `194fcfebcf219f7750929c4d371d7860c708671a`，父提交即基线 `5e7ac53790f394dd37c72efb7ec569753e32fede`；审计时远端同名分支已同步至 `194fcfe`、远端 `main` 仍为 `5e7ac53`（fetch 复核）。实际 diff 仅 `docs/CUE.md` 末尾纯追加 24 行（1 文件），无业务代码、`_headers`/`CHANGELOG` 零改动，`public/_headers` SHA-256 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e` 基线与被审版一致、无密钥命中。开工隔离说明与并行任务（`76a2c4b`）不冲突：本节在隔离工作区 `/workspace/work/tools-hub-layout004` 纯追加，未触碰并行文件。已实际读取 `docs/skills/proof_of_work/SKILL.md` 与 `docs/skills/evidence_code_review/SKILL.md` 原文执行（仓内仅 SKILL.md、无捆绑 verify.py，以人工 diff/命令留证）。
- **逐项抽验**：① /now 衔接四项行号准确：sitemap 含 `/now.html`（priority 0.8、weekly，与 `/`、`/tools.html` 共 3 条）；导航入口在被审分支 `public/index.html:450`（`现在`，`now.html:250` 脚本加载、静态三段兜底 `data-now-section` 在 212/219/225 行）；`now.json` 字段 `updated/updated_note/sections[]/footer` 与每段 `id/title/items[]/note` 属实，`now.js` fetch `no-store` + `textContent` 纯文本 + 空段隐藏/全空提示/`showLoadFailed()` 失败兜底属实；`home.js` 对基线 `5286997` 的 diff 仅文案字符串，`renderTagFilters:212`/`renderFilters:239`/`renderMaterials:272` 逻辑未动，与独立页 `now.js` 无共享全局/路由耦合，无冲突。唯一表述偏差（非阻断、不改被审结论）：004 称顶层 `sections` 防御较弱，实际 `now.js:78`（`5352224` 与分支头一致）已有 `!isPlainObject(data) || !Array.isArray(data.sections) || !data.sections.length` 守卫并走 `showLoadFailed()`，防御强于其提示所述，结论方向不变。② 五项盘点行号抽验准确（以 `main` 为准，`index.html` 683 行、`home.js` 419 行）：单列堆叠锚点 `441/459/511/562/608/626/662`、`.wrap:66`、`.section:217`、导航四枚 `447-452`；资料卡 `home.js:272`、桌面 `.type-name` 88px 在 `:269`、`a.type-name` 在 `:270`、移动整行 44px 在 `:333`；移动导航安全区 `index.html:57`、≤640px 链接 `:323`/日期隐藏 `:326`、≤400px 时钟隐藏 `:343`、肖像置顶 `:314`；个人信息卡肖像区 `:490`/头像 `:493`/关于 `:608`；页脚 `:662-678`（品牌 `:664`、维护说明 `:668`、链接 `:669`）、样式 `:290-309`。③ 未验证项声明属实：真机触控/滚动手感、读屏顺序、三档视觉效果未验证；设计类 skill 仅确认仓内存在未精读的声明与仓内目录一致，不冒充已验收。纯盘点不记 CHANGELOG 上线项，符合口径。
- **未审范围**：未做浏览器视觉复测/真机手感验证；五项改法均为提案草稿，须 Mousa 确认口径后由 002 在 /now 验收后牵头实施，本审计不批准直接改首页代码。底线守住：CSP 未改、未碰接口/鉴权/数据库、未删数据、未放密钥、未改被审盘点结论本身。

## 2026-12-27 03:57 002 前台标签折叠对齐 OBS-2（分支 frontend/tag-fold-fix-20261227，基线 5e7ac53）
- **来源与裁决**：003 标签独立回归（分支 retest/tag-regression-20261227，commit 76a2c4b，基线 fe69539，54 通过）报 OBS-2：服务端 toLowerCase 折叠非 ASCII 拉丁、前台仅折 [A-Z]，存量 Ä/ä 混写时前台可能分两组（线上存量无此样本）。Cue 裁决以服务端为准对齐，派 002 单独小修正、单独小提交交审计，不与 /now（frontend/now-page-20261227，审计中未合 main）合流。OBS-1 由 001 空闲补注，不归本节处理。
- **仓库定位与基线**：以 origin/main 为准；开工前 git fetch origin，基线 origin/main=5e7ac53790f394dd37c72efb7ec569753e32fede（5e7ac53）；在 /workspace/work/tools-hub-tagfold-20261227 隔离工作树从 origin/main 新建分支 frontend/tag-fold-fix-20261227（主工作区 /workspace/work/tools-hub 当时停在 retest/tag-regression-20261227，未在其上改动）。
- **已读 skill**：开工前已读 docs/skills/proof_of_work、evidence_code_review、root_cause_debugging 原文（三件套最高优先级）；本改页面行为无变化（仅匹配口径对齐），未启用设计 skill 全套。proof_of_work/scripts/verify.py 仓内不存在，按其原则以命令输出作证据（node --check、真实代码段执行、服务端模块交叉核对、Playwright 实测）。
- **服务端口径实测（只读核对，未改 functions/*）**：functions/api/admin/_tags.js 第 42 行 folded = trimmed.toLowerCase()，为整串 Unicode 小写折叠（含 Ä→ä、İ→i̇ 等），随后以 folded 去重并存入。任务书「拉丁小写折叠」与服务端实现逐字对应关系：服务端并非拉丁白名单替换，而是整串 toLowerCase()；中文无大小写、toLowerCase 下不变，非拉丁大小写字母（如希腊 Σ）服务端同样折叠。前台若自拟拉丁字符集（如 [A-ZÀ-ÞĀ-ſ]）只能覆盖 U+0041–U+024F 子集、与服务端在全角拉丁/希腊等处不一致，故前台改用同一 toLowerCase() 才逐字一致——这是本次采用整串 toLowerCase 的理由，不是扩大口径。
- **改动（仅 public/home.js 一处函数）**：foldTagKey 由 replace(/[A-Z]/g, ch=>ch.toLowerCase()) 改为 String(value ?? "").toLowerCase()，并更新函数上方口径注释写明 OBS-2 对齐方式与理由。parseTags 的 display（显示文本）不变、仅 key 折叠口径变；deriveTags/filterMaterials 共用 foldTagKey/parseTags，无需改动即同步生效（已全仓 grep 确认前台仅此一处 [A-Z] 折叠，public/admin/* 与 functions/* 未碰）。未改 public/_headers（CSP 一行不变）、未加外部资源、未改接口/数据库/防刷、未删数据、未写生产数据（仅本地模拟）。
- **实测证据**：①改前复现：旧 foldTagKey("Ä")=Ä、服务端=ä 不一致，Ä/ä 两 key 分组（脚本 /tmp/repro-obs2.js 输出留存于执行记录）。②改后真实代码段执行（从 home.js 提取 __filterMaterials_start__/__filterMaterials_end__ 段实际运行，非复制逻辑）：24 项全过——Ä/ä、ÄÖÜ/äöü 与服务端折叠一致；Foo/FOO/foo 同 key；中文标签不变、中文Ä→中文ä；parseTags Ä,ä 去重为 1 保留首次 display=Ä，全角逗号+空格同理；deriveTags Ä/ä 只一组；filterMaterials 选 ä/Ä 命中 Ä 行、选 ÄÖÜ 命中 äöü 行、标签+分类+关键词叠加与不符为空、无标签全量、空/null 不报错。③服务端真实模块交叉核对（import functions/api/admin/_tags.js 的 normalizeTags 与前台 parseTags key 串比对）：Ä、ä、ÄÖÜ,äöü、Foo,FOO,foo、中文标签,中文Ä、「 Ä ， ä 」六组全 MATCH。④node --check public/home.js 通过。⑤页面实测（Playwright + 系统 Chromium，本地静态服务 public/ + route 拦截 /api/materials 注入混写样本，未连生产）：375/390/1280 三档 scrollWidth=clientWidth 无横溢、无标签时标签区隐藏且失败态文案正常；注入样本后标签按钮为 Ä:ä、中文:中文、äöü:äöü、Foo:foo（Ä/ä 已并组、display 保留首现原文），点 ä 后列表 1/3 仅样本A，单选叠加与空状态路径正常，折叠样式未退回。
- **提交状态**：代码提交 d45b029ecca6fad2a1536828ae8cb0a8603467cf（public/home.js，+9/-6）；本节与 CHANGELOG 一行随写回提交（docs/CUE.md 追加本节保留并行章节不覆盖 + docs/CHANGELOG.md 一行）。分支 frontend/tag-fold-fix-20261227 已 push origin，未合 main、未与 /now 合流，交 Cue 审计，审计通过才合 main。
- **待站主验收（只列不执行）**：真实数据存量无 Ä/ä 混写样本，无需处理；部署合入后线上标签筛选如见非 ASCII 拉丁标签并组显示，属本次对齐预期（与服务端存量规范化一致）。真实登录/真机触控不在本节范围。

## Cue 审计 OBS-2 前台标签折叠通过并合入 main（2026-12-27 03:59 +0800）
- **审计结论：通过。** 被审分支 `frontend/tag-fold-fix-20261227`（代码 `d45b029` + 文档写回 `0d60dc7`，基线 `5e7ac53`），隔离副本 `/workspace/audit-tagfold-obs2-20261227/repo` 核对：合并前远端 `main` 为 `e6589eb`，分支 merge-base 为 `5e7ac53`；实际 diff 仅 `public/home.js`（+9/-6）、`docs/CUE.md`、`docs/CHANGELOG.md` 三文件，无 `functions/`、`public/admin/` 改动，diff 无密钥模式命中。`public/_headers` 在分支/基线/main 三方 SHA-256 均为 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`，CSP 零改动。
- **口径核对（先读仓内 `docs/skills/proof_of_work/SKILL.md` 与 `docs/skills/evidence_code_review/SKILL.md` 原文后执行）**：服务端 `functions/api/admin/_tags.js:26` 为 `trimmed.toLowerCase()` 整串折叠（注：被审 CUE 节称第 42 行，当前文件实为第 26 行，行号引用以现文件为准，折叠逻辑本身一致）；前台 `foldTagKey` 改为 `String(value == null ? "" : value).toLowerCase()`，调用方 `parseTags`（仅 key 折叠、display 保留首现原文）与 `filterMaterials` 共用同一函数，无边界遗漏。独立复现：旧实现 `Ä→Ä` 与服务端 `ä` 不一致（复现成立）；新实现对 Ä/ä、Äpfel、İ→i̇、ÉCOLE、Œuvre、中文标签、空串等 15 例与 `toLowerCase()` 全 MATCH，`parseTags("Ä,ä")` 并组 1 项保留 display=`Ä`，`filterMaterials` 选 `äPFEL` 命中 `Äpfel` 行；服务端真实模块 `normalizeTags` 六组交叉全 MATCH；`node --check public/home.js` 通过。被审记录的 24 项真实代码段、六组交叉、Playwright 375/390/1280 无横溢与点 ä 命中 Ä 行，本审计以独立代码段复验覆盖核心行为，三档横溢以被审实测记录为准（本轮未另跑浏览器，折叠样式未变）。
- **合入**：本地合并入 `main`（合并前再 fetch，远端仍为 `e6589eb`）；`docs/CUE.md` 尾部冲突保留 003 标签回归节与 002 OBS-2 节双方章节去重，`docs/CHANGELOG.md` 保留被审一行并于顶部新增本审计一行；代码 `public/home.js` 以被审提交为准。未真实登录、未写生产数据、未执行 DDL；真实存量无 Ä/ä 混写样本，部署后并组显示属预期，待站主验收。
## 003 后台巡检独立回归（2026-12-27 04:05 +0800，独立复测，40 通过 / 1 退回（轻微子项）/ 0 未测，交 Cue 审计）
- **基线与被测**：基线 commit `5e7ac53790f394dd37c72efb7ec569753e32fede`（合并最新 main 后被测分支基线；本轮写回分支基线为远端 main `e6589eb`，其间前进均为并行文档合流、不含被测代码差异）。被测分支 `fix/admin-ux-inspect-20261227` 头 `5c354f53e302a3d853e27e1679443abd4b559782`（提交链 `2a9926c` 巡检清单 → `343b66e` U1–U8 落码 → `3524da9` 合并 main `5e7ac53` → `5c354f5` 移动端整行补强+文档，fetch 实测一致）。独立 diff 核对（`5e7ac53..5c354f5`）：仅 `public/admin/admin.js`/`admin.css`/`index.html` + 两文档共 5 文件，未碰前台与 `functions/` 标签服务端；`public/_headers` md5 `39b37fc079ef3e49bf4dd27f261f0707`、SHA-256 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e` 两方一致、CSP 原值未改；冲突后 `admin/index.html` 分类 `datalist#cat-list` 与标签输入 `#tags` 并存、标签提示文案保留（源码直读核实，无丢失）。线上只读（`https://tools.sleepywhale.loc.cc`，仅 GET）：未登录 `quota/list/consistency/session/guestbook` 均 403 `{"error":"forbidden"}`，`/admin/` 与首页 200 且 CSP 响应头为原值（`script-src 'self' https://accounts.google.com` 等）。本地 main 与线上同为未部署被测分支版本（被测未合 main），线上 403/CSP 仅证现网底线未退回、不冒充被测已上线。
- **已读 skill（仓内 `docs/skills/` 原文）**：三件套 `proof_of_work`、`evidence_code_review`、`root_cause_debugging` 全文；页面类 `frontend-design`、`taste-skill`、`ui-ux-pro-max`、`hallmark`、`impeccable`（关遥测口径 `IMPECCABLE_NO_STALENESS_CHECK=1`，仅引用要点未运行引擎）、`unslop`。以上原文均读到，无读不到项；`proof_of_work` 捆绑 `scripts/verify.py` 仓内无对应文件（仅 SKILL.md），以独立计数/命令留证替代（沿既有审计口径）。
- **方法纪律**：控制台直接用源码渲染看（隔离 worktree `/workspace/work/adminux-undertest` 静态托管 `public/`，Playwright 拦截 `/api/*` 注入 mock，未覆盖一律 abort，禁止向生产 POST；鉴权逻辑以本地隔离调用被测 `functions/` 代码 mock 时间验证）。未真实登录、不冒充线上登录态；登录后状态均为本地模拟，截图与文档不含真实账号/邮箱/凭据（mock 邮箱为 `owner@example.com` 假值）。不采信 001 自测 108/108 与标签单测 21/21 作通过依据（脚本未入仓，本轮独立重跑同类链路：浏览器 33 项 + 鉴权 9 组 + GSI 补拍，结论以本轮实测为准）。不写业务代码、不写生产数据、不做真实上传/审批/删除。
- **逐项结论汇总：40 通过 / 1 退回 / 0 未测（results.json 共 41 条记录，含拆分子项）。** 按权威清单第 3 节 13 项（A1–A13）+ 横切 6 项（X1–X6）+ GSI 单列 2 条对号：A1 通过（未登录无面板残留、GSI 缺失兜底文案；登录成功隐藏 GSI，见下 GSI 单列）；A2 通过（标题自动填充、防连点同步双击仅 1 次请求、成功反馈、400-type/size/tag 与 409 与 500 与断网六组失败均含下一步且保留标题/分类/标签、失败红字）；A3 通过（待审数收起仍可见、正文 `.gb-main` 一行 + meta 次行弱化、详细地理仅后台渲染面、恶意样本纯文本无 script/img 节点、审批成功/失败反馈齐）；A4 通过（正常仅 Turso+TiDB 两块含估算标注、单源失败「查询失败」不冒充一致且面板不误收、全失败专用文案且面板保留）；A5 通过（体验衔接：标签输入提示完整、列表「标签：片段阅读,花生」展示、改标签按钮存在且 mock 成功链路通；功能细项归标签清单 54 项已另行通过，本轮不双判）；A6 通过（维护区初始提示、摘要可读含标签不一致两侧、原始默认收起可展开、连点防重、403 中文原因并收面板）；A7 通过（三档逐区无横溢，见横切）；A8 通过（后台主提示均中文使用者语言，hint 四条原文入证据）；A9 通过（键盘 Enter 切换折叠、aria-expanded/label 第二通道、`:focus-visible` 可见、无 hover-only 关键操作）；A10 主项通过（各区成功/失败/空三态齐、失败含下一步、保留已填、不静默）——子项退回见 BUG-A10-1；A11 通过（375/390 触控≥44px、文本输入 16px、折叠热区 44×44）；A12 通过（本地模拟 9 组：29 分钟有效/31 分钟过期/29 分钟续期后 58 分钟有效 60 分钟过期、篡改/无 cookie 拒绝、deny 与 session 未登录均 403 `forbidden`，鉴权模型 diff 无变化）；A13 通过（CSP SHA 不变、Neon 不展示、无 `CREATE TABLE`、密钥模式 0 命中、未写生产）。横切 X1 通过（375/390/desktop `scrollWidth==clientWidth` 溢出 0）、X2 通过（触控<44 项为空）、X3 通过（键盘路径）、X4 通过（reduced-motion 过渡 0s 内容不丢）、X5 通过（折叠 aria 与 260ms 不退回，正常态 chevron/wrap 均 0.26s）、X6 通过（CSP/外部资源/Neon/零 DDL）。U1–U8 对号：U1 通过（hint computed `1 / -1` 跨整行）、U2 通过（登录隐藏 + 403 收面板 + 非 403 不误收）、U3 通过（桌面同行 `labelTop==actionsTop`、移动两按钮整行 320/305×46px）、U4 通过、U5 通过（主链路红字，例外见 BUG-A10-1）、U6 通过（datalist 由已有分类填充 `['行测','申论']`）、U7 通过（空状态引导 + 维护区初始提示 + `#quota` 改 div）、U8 通过（GSI 缺失兜底 + 箭头 260ms + autocomplete=off 三输入均有）。严重度对号（Q4 三档）：阻断 0、明显 0 退回、轻微 1 子项（BUG-A10-1），按个人站口径不卡本轮结论、登记派回 001。
- **GSI 登录框单列（站主实地截图反馈，与 U2 对号）**：源码渲染本地 mock 分别核未登录与登录成功两态，截图三档留证（`GSI-unlogged-375/390/desktop.png`、`GSI-loggedin-375/desktop.png` + `A7-desktop.png`，登录后状态为本地模拟、未真实登录）。结论：**通过（U2 隐藏成立）**。登录成功后 `#g` computed `display:none`、包围盒 0×0、内层 DIV 同步 0×0，完全隐藏不占布局、无残留空白间距（`.account` 高由未登录 71px 降为 31px 仅剩「已登录」状态行，与标题区间距、首卡间距 18px 衔接正常；截图可见右上仅「已登录」小字、无蓝色按钮露出）。未登录态三档 `#g` 187×40px 官方蓝色 `Sign in with Google` 按钮完整渲染（`initG()` `renderButton({theme:'filled_blue',size:'large'})`，`admin.js:648`），其蓝底白字与深色暖墨卡片体系不一致属官方主题渲染面——本项只登记现象与证据（元素 `#g` 内官方 DIV、`index.html` 挂载点、`admin.js:648` 主题选项为样式来源），改法边界仅 GSI 官方主题选项、不改按钮内部结构、不放宽 CSP 的取舍交 Cue/美术评审裁决，本轮不提改法实施、不自行修复。补充事实：隐藏仅设 `display:none` 不清空 DOM（子节点仍在、innerHTML 约 5.1KB），但布局与视觉均无残留，不构成露出问题。
- **bug 清单（按失败登记格式，仅 1 条轻微）**：`[BUG-A10-1] 改标签失败提示未走 U5 红字（金色与成功同色）` + 被测 `fix/admin-ux-inspect-20261227@5c354f5` + 复现（390 本地 mock 登录态，点「改标签」prompt 确定，`material-tags` mock 400 `tag too long`，读 `#mat-msg`）+ 实际 vs 期望（实际文案「保存标签失败：有标签超过 20 字，本次未保存。请把超长标签删短后重新提交；标题、分类和标签已保留。」但 `is-error=False`、computed color `rgb(224,180,94)` 金色；期望浅红 `#f5c4b6`）+ 影响面（仅 `matEditTags()` 的保存中/成功/失败三态及无效 ID 分支仍直写 `msg.textContent` 未走 `setStatusMsg`，`admin.js:164-188`，文案本身正确且含下一步，仅颜色通道缺失；删除/留言/上传主链路红字均正常）+ 证据 `docs/evidence/regression-adminux-20261227/BUG-A10-1-matedittags-fail-390.png` 与 `raw-probe-out.txt` + 建议派回 001（随手改走 `setStatusMsg` 并补无效 ID 分支，不单独阻塞）+ 是否阻断（否，轻微；文案可读、失败不静默，仅状态颜色第二通道缺一处）。其余 U 项无复现缺陷；GSI 未登录蓝按钮主题不一致按上单列登记交裁决，不计本轮退回。
- **待站主真机/登录态验收（R 项只列不测，与清单第 5 节对齐）**：R1 真实 Google 登录全流程（登录→各区→过期收面板→重登，含 GSI 按钮隐藏真实登录态确认）；R2 真实上传（成功/409 force/EPUB/三源同步）；R3 30 分钟滑动续期真实时长手感；R4 真实留言审批全流程与后台详细地理真实可见性；R5 真机触控/输入法（375/390、组合输入、16px 不缩放）；R6 真机读屏（VoiceOver/TalkBack）；R9 真实登录改标签维护手感（细项归标签线）。R7 部署后线上只读复核待被测合入部署后由站主/Cue 执行（本轮线上仅证现网 403/CSP 基线）。
- **需 Cue 裁决疑问**：① GSI 未登录按钮官方主题（`filled_blue`）是否调整及取向（仅登记交美术评审，本轮不判退回）；② BUG-A10-1 是否接受轻微延后随 001 随手修复、或本轮必修后复测。无其他阻塞疑问。
- **证据与提交状态**：证据目录 `docs/evidence/regression-adminux-20261227/`（截图 27 张含 GSI 三档登录前后与三档布局、脚本 4 份 `run-browser.py`/`run-gsi.py`/`run-auth.mjs`/`run-probe.py` + `finalize-results.py`、原始输出 `raw-auth-out.json`/`raw-probe-out.txt`、`results.json` 41 条）。本节与 CHANGELOG 一行、证据目录随分支 `retest/adminux-regression-20261227` 提交并推送，交 Cue 审计；未合 main、未建 PR，未改业务代码/`_headers`/接口/数据库，未写生产数据（线上仅只读 GET）。commit 以该分支 `git log` 为准，见 `docs/CHANGELOG.md` 顶部对应条。

## Cue 审计 003 后台巡检独立回归通过并合入 main（2026-12-27 04:07 +0800，被审 `9726cbf`，基线 `5e7ac53`）
- **审计结论：通过（approve with comments）。** 被审分支 `retest/adminux-regression-20261227` 头提交 `9726cbf0979f3f1a710931f1f8f1bd8da419779f`，隔离副本 `/workspace/audit-003/repo` 文件级核对（已实际读取仓内 `docs/skills/proof_of_work/SKILL.md` 与 `docs/skills/evidence_code_review/SKILL.md` 原文执行；仓内仅 SKILL.md 无捆绑 verify.py，以独立计数/命令留证替代）：合并前再 fetch，远端 `main` 仍为 `308f0b2`、被审分支仍为 `9726cbf`；被审提交自身 diff 仅 `docs/CUE.md`、`docs/CHANGELOG.md` 与 `docs/evidence/regression-adminux-20261227/`（38 文件，含 28 张截图），docs 外零改动，无密钥模式命中，`public/_headers` SHA-256 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e` 基线/被审/main 三方一致、CSP 零改动；未真实登录、未写生产数据，证据内邮箱仅 mock `owner@example.com`、无真实邮箱/IP/凭据。
- **抽验属实**：`results.json` 独立计数 41 条 = 40 通过 / 1 退回 / 0 未测，与结论一致，41 条 evidence 路径全部存在；28 张截图全部入仓（results 直接引用 24 张，另 4 张 GSI 三档登录前后截图在 CUE 节中具名引用），被审节内「截图 27 张」为少计 1 张的笔误，实存 28 张，不影响结论。BUG-A10-1 行号属实：被测 `5c354f5` 的 `admin.js:164-188` `matEditTags()` 仍直写 `msg.textContent`（含 `:168` 无效 ID 分支）未走 `setStatusMsg`（`:30-34`），400 时金色与成功同色仅颜色通道缺失，文案正确含下一步，轻微不阻断。GSI 口径属实：登录成功（本地模拟）后 `#g` `display:none`、0×0 完全隐藏无残留空白；未登录三档为官方蓝色按钮（`admin.js:648` `theme:'filled_blue'`）。R1–R7/R9 只列不测清单属实（R7 待合入部署后线上复核）。A12 本地模拟 9 组原始输出在 `raw-auth-out.json`，本审计未重跑 41 项浏览器回归。
- **Cue 裁决落地**：① GSI 未登录主题暂不调整，保持 `filled_blue`，待站主选定新配色（白色浅色为主、深色可切换、活泼方向）后与登录框外层容器一并定，只能用 GSI 官方主题选项；② BUG-A10-1 轻微延后不卡合流，与 001 技术审计登记的同一处合并处理，001 下次动后台顺手改走 `setStatusMsg`，003 只抽验该处不全量重跑。
- **合入说明（范围隔离）**：被审分支父提交 `a26b3ce`（003 /now 与文案独立回归，属另一分支 `retest/now-copy-regression-20261227` 的未审计内容）不在本轮审计范围内、未随本提交合入；本审计仅将 `9726cbf` 的后台巡检章节、CHANGELOG 一行与 adminux 证据目录摘入 `main`，001 代码分支（`fix/admin-ux-inspect-20261227@5c354f5` + 写回 `3df4962`）尚未合入，本文档合并未带入任何代码改动。合流时 `docs/CUE.md` 保留 OBS-2 审计节与本节双方章节去重，`docs/CHANGELOG.md` 保留双方记录。底线守住：CSP 不改、未碰接口/数据库、未删数据、未放密钥、未记录真实隐私明细。

## 003 抽验记录：BUG-X1supp-1 修复复测（2026-12-27 04:05 +0800，分支 retest/now-copy-regression-20261227，待 Cue 快速核对）
- **范围**：仅 BUG-X1supp-1 后续抽验（首页 641/768px 零溢出、两处残留清理、_headers 未改），未全量重跑 /now 套件。基线 `5286997`；被测 `frontend/now-page-20261227` HEAD `dabae0b`（其后审计写回 `27cf685` 未改写、被审 `4439c16`）；开工 fetch 核远端 main 已至 `308f0b2`（含 OBS-2 合流），本抽验只认被测前端代码 `dabae0b`。
- **独立实测（本地静态托管 + mock /api，未采信 002 自测）**：`dabae0b` 首页 641px 溢出 0（scrollWidth 641）、768px 溢出 0（768），`.nav-clock` display:none；同口径对照 `4439c16` 641 溢 142、768 溢 15（783），复现原 bug。边界：900px 隐藏、901px 显示（block）、1100px 显示，桌面时钟不变。/now 页 641/768 溢出均为 0。
- **残留清理**：`dabae0b` diff 仅 `public/index.html` 三处——删 :59 CSS 注释「酒馆」（全文 grep「酒馆」0 命中）、@media(max-width:900px) 追加 `.nav-clock{display:none}`、:638 静态空态改为「还没有留言，来留第一句。」与 `guestbook.js:103` 一致；关 JS 实测静态句已为新句（对照 4439c16 旧句「……来留第一句吧」）。
- **_headers**：`5286997`/`4439c16`/`dabae0b` 三版 SHA-256 均为 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`，diff 为空。
- **结论**：BUG-X1supp-1 已修复，抽验通过，建议 Cue 核对后合流（合流仍由 Cue 执行，003 不自行合 main）。未混 OBS-2（远端 main 的 `d45b029`/`0d60dc7` 不在被测分支内）。
- **证据**：docs/evidence/navclock-spotcheck-20261227/（results.json、spotcheck.py、home-641/768-before/after、home-901、now-641/768 截图）。
## Cue 审计 003 抽验 BUG-X1supp-1 修复通过并合入 main（2026-12-27 04:11 +0800，被审 `f943a4a`，基线 `5286997`）
- **审计结论：通过（approve with comments）。** 被审分支 `retest/now-copy-regression-20261227` 头提交 `f943a4a6abc9089dbd3c06b07c42a093c2b19e9a`，隔离副本 `/workspace/audit-navclock-f943-20261227/repo` 文件级核对（已实际读取仓内 `docs/skills/proof_of_work/SKILL.md` 与 `docs/skills/evidence_code_review/SKILL.md` 原文执行；仓内仅 SKILL.md 无捆绑 verify.py，以独立计数/命令留证替代）：合并前再 fetch，远端 `main` 为 `a3d6ead`、被审分支仍为 `f943a4a`；被审提交自身 diff（相对父提交 `a26b3ce`）仅 `docs/CUE.md`、`docs/CHANGELOG.md` 与 `docs/evidence/navclock-spotcheck-20261227/`（11 文件），docs 外零改动，无密钥模式命中（仅作者 noreply 邮箱），无真实邮箱/IP 隐私明细；`public/_headers` 在 `5286997`/`4439c16`/`dabae0b` 三版及当前 main SHA-256 均为 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`，CSP 零改动。
- **抽验属实**：`results.json` 独立计数 11 行与结论一致——`dabae0b` 首页 641/768px 溢出 0（改前对照 `4439c16` 641 溢 142/768 溢 15）、900px 藏钟/901px 起桌面时钟恢复（1100px 亦显示）、/now 页 641/768 均为 0、关 JS 静态空态句新旧对照属实；7 张截图全部入仓且为有效 PNG（641×900/768×900/901×900 尺寸与文件名一致）。`dabae0b` 三处改动属实：删 `public/index.html:59`「酒馆」CSS 注释（该文件全文 0 命中；仓内 docs/archive 与 `functions/feed.xml.js` 标题等无关引用不在本次范围）、@media(max-width:900px) 追加 `.nav-clock{display:none}`、`:638` 静态空态句改为「还没有留言，来留第一句。」与 `public/guestbook.js:103` 一致。本审计未重跑浏览器抽验，以被审独立实测记录 + 文件级核对为准。
- **合入说明（范围隔离）**：被审分支父提交 `a26b3ce`（003 /now 与文案独立回归，另一未审计内容）未随本次合入，与上次巡检回归隔离方式一致；本审计仅将 `f943a4a` 的抽验章节、CHANGELOG 04:05 一行与 navclock 证据目录摘入 `main`，合流时 `docs/CUE.md`/`docs/CHANGELOG.md` 保留 main 既有 OBS-2 与后台巡检审计章节去重，未带入任何代码改动。美术评审分支 `0c86680` 仍在途，不在本轮范围。底线守住：CSP 不改、未碰接口/数据库、未删数据、未放密钥、未记录真实隐私明细。
---

## 002 /now 页面与全站文案去 AI 味打磨（2026-12-27 03:51 +0800，分支 frontend/now-page-20261227，未合 main 待 Cue 审计）

- **基线与提交**：基线 `origin/main` `5286997`；分支 `frontend/now-page-20261227`。提交：`5352224` 新增 /now 页面仓内 JSON 静态渲染（已推送）；`1875e6e` 文案首页与留言去 AI 味；`8d8a947` 文案工具页/404 与 /now 说明去 AI 味。文案两提交与 /now 功能提交分离（Q5 逐类分开），均不改功能逻辑。合流前 `origin/main` 已推进至 `fe69539`（含 001 后台标签 `a8f5082`/`77b7439` 与 03:48 派工），本分支代码与之无文件重叠（后台在 `functions/api/admin/*`+ `public/admin/*`，本分支只动前台），Cue 合并时文档冲突保留双方章节即可。
- **任务一 /now 实现**：新增 `public/data/now.json`（updated 2026-12-27，三段 doing/reading/watching 共 5 句保守通用表述，每段 note 字段标注具体近况/书名待 Mousa/站主补、不编造）、`public/now.html`、`public/now.js`；`public/index.html` 导航加「现在」指向 `/now.html`，`public/sitemap.xml` 加 `/now.html`。Q1 定版落实：note 缺口只留在 JSON 与本文档，页面不显示「待补」字样，某段无内容时整段隐藏不留空标题。Q2：fetch `/data/now.json` 后仅 textContent/createElement 渲染，失败保留静态兜底并给重试按钮、不白屏，不加特殊缓存头。Q3：保留 sleepywhale 与「由 Mousa 维护」落款，不挂真名学校，助手写个人助手，不写老板娘。
- **任务二文案打磨**：按 unslop 口径过首页/资料/留言/工具/404 与 /now 说明，访客视角、Mousa 维护口吻。首页原「酒馆/Mousa's tavern/Tavern Keeper/夜谈/酒馆时间」已改为小站/个人助手/进度/现在的时间（CSS 注释一行非访客可见未改）；无真名、无老板娘称呼、无感叹号官腔。仅改文案字符串，未动 tools.js 纯函数、CSP、接口与折叠/标签筛选逻辑。
- **硬约束复核**：`git diff 5286997..HEAD -- public/_headers` 为零字节，SHA-256 仍为 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`；无外部 CDN/字体/库，JS 均站内 .js；无 admin/functions/接口/数据库改动；未删真实数据、未写生产数据（仅本地模拟），Neon 只备份不展示，密钥不进仓；容器未恢复未探活。
- **实测证据**（本地 http.server 托管 public/ + Playwright Chromium，证据目录 `docs/evidence/now-20261227/`）：375/390/1100 三档 overflow 均为 0（修复前 375 溢出 25px、390 溢出 10px，根因导航单行挤压，已在 index.html 与 now.html ≤640px 段改导航换行两行、桌面不变）；导航链接触控高 44px、宽 ≥44px；XSS 探针毒 JSON 的 script/img onerror 仅 textContent 显示，页面 script 数仍 2、img/b 节点 0；JS 关闭时静态兜底可见 5 句；空段隐藏探针通过；reduced-motion scrollBehavior=auto、Tab 焦点 outline solid。文案回归：Node vm 加载 tools.js（注入 TextEncoder/TextDecoder/btoa/atob）5 项纯函数断言通过；浏览器复跑字数统计「你好 world」→8、Base64「中文」→5Lit5paH、JSON 格式化正确，工具页/首页 390px overflow 0，404 标题「这一页不存在」，首页标题「sleepywhale · Mousa 的小站」、hero-meta「由 Mousa 维护的个人小站」，结果存 copy-results.json 与 copy-*.png。
- **已读 skill**：frontend-design、ui-ux-pro-max、taste-skill、hallmark、impeccable（关遥测 IMPECCABLE_NO_STALENESS_CHECK=1 口径，引擎未跑）、unslop、proof_of_work、evidence_code_review、root_cause_debugging，均读仓内 SKILL.md 原文。
- **设计自查**：排版层级沿用首页深色令牌（--bg #191310、--accent #d9a441、衬线标题），三段标题与短句层级清晰；间距与首页一致、窄屏导航两行不挤压；动效克制，仅 hover 轻反馈与既有折叠，未新增跑马灯等；文案去模板腔，短句口语化，页面不出现占位字样。
- **Q1–Q6 对齐**：Q1 页面不显示待补、空段整段隐藏；Q2 落点 public/data/now.json、fetch 纯文本渲染、失败重试不白屏、不加特殊缓存头；Q3 sleepywhale 与 Mousa 落款保留、不挂真名学校、不写老板娘、助手写个人助手；Q4/Q6 后台与标签分工未动、文案保持功能不变；Q5 文案与功能分开提交。
- **改动文件清单**：public/data/now.json、public/now.html、public/now.js、public/index.html、public/sitemap.xml、public/home.js、public/guestbook.js、public/tools.html、public/404.html，证据 docs/evidence/now-20261227/*，及本文档与 docs/CHANGELOG.md 两行。
- **待验收清单（只列不执行）**：部署合入 main 后线上 /now.html 与 /data/now.json 返回 200 待复测；JSON 具体近况/书名待 Mousa/站主补（替换保守通用表述）；真机触控与读屏、真实留言提交待站主本人验收。@Mousa 汇报由协调者执行。

---
## Cue 审计 002 /now 与全站文案：通过（待美术评审确认后合流）（2026-12-27 03:53 +0800，被审 5352224/1875e6e/8d8a947/4439c16，基线 5286997）
- **结论：通过（approve，技术审计）**。隔离副本 `/workspace/audit002-now-20261227`（worktree 检出远端 `origin/frontend/now-page-20261227` HEAD `4439c16`）独立核对，未改被审代码、未合 main；本节与 CHANGELOG 一行另建审计提交推回本分支供 Cue 合流裁决。先实际读取仓内 `docs/skills/proof_of_work/SKILL.md` 与 `docs/skills/evidence_code_review/SKILL.md` 原文执行（检查 diff 先于结论、每项发现附文件/触发/证据、明说未审范围、结尾给裁决）；`proof_of_work` 捆绑 `scripts/verify.py` 仓内确无（仅 SKILL.md），以人工 diff/命令留证替代，口径与 003 审计节一致。远端核对：`origin/main` HEAD `5e7ac53`（含 001 后台标签 `fe69539`、派工 `d225858`、003 清单合并 `164dcf6`），分支基线 `5286997`，四提交顺序与申报一致。
- **范围与硬约束（逐项实测）**：`git diff 5286997...HEAD` 共 22 文件，与申报清单一致——前台 `public/data/now.json`、`now.html`、`now.js`、`index.html`、`sitemap.xml`、`home.js`、`guestbook.js`、`tools.html`、`404.html` + `docs/CUE.md`/`docs/CHANGELOG.md` + 证据目录 11 文件；无 `admin/`、`functions/`、接口或数据库改动。`public/_headers` diff 0 字节，分支/基线/现 `origin/main` 三方 SHA-256 同为 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`，CSP 未改。新文件无外部资源/字体/CDN/`@import`/`@font-face`（`now.html`/`now.js` 的 `http` 仅站内 canonical 与 SVG 命名空间）；全 diff 密钥扫描零命中；`now.json` 与 `sitemap.xml` 解析合法；`now.js`/`home.js`/`guestbook.js` 语法检查通过。
- **/now 定版核对**：仓内 JSON 静态零 DDL（`fetch /data/now.json` 同源、`cache:"no-store"`、不加特殊缓存头，Q2）；页顶更新日期 `2026-12-27`（`time#nowUpdated` + `datetime` 属性随 JSON 更新，格式不符自动去除）；三段 doing/reading/watching 共 5 句保守通用表述（落在派工 5–8 句区间下限），每段 `note` 仅在 JSON 标注具体近况/书名待 Mousa/站主补、页面不显示占位、无内容整段隐藏（Q1）；纯文本渲染——`now.js` 仅 `textContent`/`createElement`/`createElementNS`，无 `innerHTML`/`eval` 等（Q2 防 XSS），被审 XSS 探针证据（毒 JSON 的 `<script>`/`<img onerror>` 仅原文显示、script 数仍 2、img/b 节点 0）与源码一致；失败保留静态兜底并给重试按钮不白屏、加载防重入；JS 关闭静态兜底 5 句可见；进 sitemap（weekly/0.8）、首页导航「现在」可达、`/now` 导航 `aria-current`；375/390/桌面三档 overflow 0、导航触控 ≥44px、`:focus-visible` 焦点环、reduced-motion 降级，与证据 `results.json` 及脚本 `now-test.py`/`now-hide-probe.py` 口径一致（本轮以源码+留证复核，未重跑浏览器探针）。
- **全站文案核对**：`1875e6e`（首页与留言：`index.html`/`home.js`/`guestbook.js`）与 `8d8a947`（工具页/404 与 /now 说明：`tools.html`/`404.html`/`now.html`）逐 hunk 均为文案字符串替换，功能逻辑不变（`tools.js` 纯函数在两提交间零改动、折叠/筛选逻辑未动），与 /now 功能提交 `5352224` 分离（Q5）；去「酒馆/Mousa's tavern/Tavern Keeper/夜谈/酒馆时间」改小站/个人助手/进度/现在的时间，访客视角、Mousa 维护口吻，无真名、无老板娘、无官腔套话（Q3）；仅剩 `index.html:59` 一行 CSS 注释含「酒馆」字样，非访客可见、被审节已声明，登记为非阻断小项延后。文案回归证据 `copy-results.json`（字数 8、Base64 `5Lit5paH`、JSON 格式化正确、工具/首页 390 无横溢、404 标题「这一页不存在」、首页标题「sleepywhale · Mousa 的小站」）与 diff 文案一致。
- **合流冲突面（merge-tree 实测）**：现 `origin/main` 自基线以来未改任何前台文件（仅 `functions/api/admin/*`、`public/admin/*` 与三文档），与本分支代码零重叠；`git merge-tree` 仅 `docs/CUE.md`、`docs/CHANGELOG.md` 两文档内容冲突（双方均在同区追加新节/新行），合流时保留双方章节、CHANGELOG 双方行并存即可，无代码冲突。
- **设计 skill 声明抽读**：仓内 `frontend-design`、`ui-ux-pro-max`、`taste-skill`、`hallmark`、`impeccable` 五份 SKILL.md 均存在可读，被审节「已读 skill」清单与实际文件一致；`impeccable` 引擎未跑、仅口径声明，被审节已如实登记，不冒充引擎结论。本轮只核声明真实性，设计优劣判定归美术评审（见下）。
- **待美术评审确认项（2oMKJuzDvex38kqFt6VHsh，合流前齐）**：① /now 页视觉层级与首页一致性（三段标题/短句排版、窄屏导航两行、触控与焦点环手感）请美术确认是否达标或需调整；② 全站去 AI 味文案的人味程度（首页/工具/404 短句口语化是否过头或仍生硬）请美术抽验拍板；③ CSS 注释「酒馆」一行是否顺手清掉（非阻断，可延后）。
- **未审/未执行范围**：未重跑浏览器探针（以被审证据 + 本轮源码复核为准）、未部署探活（部署后线上 `/now.html` 与 `/data/now.json` 200、sitemap 收录、CSP 头原值复测见 003 清单 R7）、未做真机触控/读屏与真实留言提交（待站主本人，R5/R6）、JSON 具体近况/书名待 Mousa/站主补（不编造）。本轮未写生产数据、未真实登录、未执行 DDL、未删数据、未放密钥。技术审计与美术评审都齐后由 Cue 合流 main。

---
## 美术评审 002 前台 + 001 控制台 + 登录框重点项 + 配色（2026-12-27 04:01 +0800，评审分支 design/now-review-20261227，未合 main 待 Cue 裁决）
- **结论：需修正（002 阻断未过，不建议合流；001 除 U5 标签着色外基本通过；配色与登录框改法见下单列）**。本节为独立美术评审，只提结论与改法，未改业务代码/接口/数据库/CSP，未合 main。技术审计已通过（见上节），但美术阻断须修复后复审。被审对象：002 `frontend/now-page-20261227` 基线 `5286997`、代码提交 `5352224/1875e6e/8d8a947/4439c16`（评审工作树快进至 `27cf685`，仅追加技术审计文档，不改变前台代码）；001 `fix/admin-ux-inspect-20261227` HEAD `5c354f5`（相对基线 `5e7ac53` 改 `public/admin/*` 与文档）。已实际阅读仓内 `docs/skills/{frontend-design,ui-ux-pro-max,taste-skill,hallmark,impeccable,unslop}/SKILL.md` 原文并据此人工核查；仓内仅提供 SKILL.md，hallmark/impeccable/unslop 引用的脚本与参考文件未打包，未运行 impeccable 引擎，未产生其遥测，不以 `IMPECCABLE_NO_STALENESS_CHECK=1` 冒充关遥测。证据根目录 `docs/evidence/design-now-review-20261227/`（`local/` 本地源码渲染、`live/` 线上只读实测、`admin/` 控制台源码/模拟、`color/` 配色对比），每张图来源见下，未用真实凭据、未向生产 POST/写数据。
- **线上可达性（先说清缺口）**：线上 `https://tools.sleepywhale.loc.cc` 直接 GET：首页 200（标题仍为旧版「sleepywhale · Mousa 的酒馆」），`/now` 与 `/now.html` 均为 404（标题「页面不存在 · sleepywhale」），`/tools.html` 308 至 `/tools` 后 200，`/404.html` 308 至 `/404` 后 200。即 002 尚未部署，线上没有 `/now` 页面，本节 /now 结论全部来自本地被审源码渲染，不冒充线上。浏览器实测时 24/25 个视口被 Cloudflare 安全验证拦截（403「请稍候…」），截图记录的是验证页而非站点页面；唯一成功显示正文的是首页 768px（200、scrollWidth=clientWidth=768、导航 5 项、触控最小 44×44、焦点 2px solid），其余视口的导航/触控/焦点无法在线上确证，改用本地同代码五档实测补齐（见 `live/results.json` 与 `local/results.json`）。控制台线上 `/admin` 同样被安全验证拦截（403），未真实登录、未点登录按钮，线上登录页结论以本地源码渲染 + 老板实机截图现象对照为准（见登录框重点项）。
- **002 阻断项 1（阻断·需修正）：首页新增「现在」导航在中间宽度引入/加重横向溢出**。本地同环境对照基线（`5286997:public/index.html` 替换页面、其余资源相同）：641px 基线 scrollWidth=721（溢出 80px）、被审版 783（溢出 142px）；768px 基线 768/768（溢出 0）、被审版 783（溢出 15px）；375/390/1100px 被审版溢出均为 0。直接溢出元素为 `.nav-clock`，被审版右边界约 783.36px；`public/index.html:450` 新增「现在」链接（约 58px 加 4px gap）是 768px 由 0 变 15px 的直接原因，641px 的既有溢出则被加重。现有单行 flex 定义在 `index.html:81–104`，响应式换行仅在 `:319–323` 的 `max-width:640px`，641–768px 落在无人区。改法建议（只提不改）：评估把换行断点提高到能容纳单行导航的宽度，或在该区间收起/隐藏时钟、或允许导航合理换行；不要仅靠 `overflow-x:hidden` 裁剪掩盖。证据：`local/home-641.png`、`local/home-768.png`、`local/baseline-home-641.png`、`local/baseline-home-768.png`、`local/results.json`。
- **002 阻断项 2（阻断·需修正）：`/now` 长连续标题横向溢出（边界样本）**。仓内实际短标题在 375/390/641/768/1100px 均无溢出；但用 36 字符连续样本 `ABCDEFGHIJKLMNOPQRSTUVWXYZ1234567890` 作 JSON 标题时，390px 下 scrollWidth=645、clientWidth=390（溢出约 255px）。位置：`public/now.html:110–114` 的 `h2` 为 flex、标题 span 缺可收缩与断词规则；`public/now.js:116–120` 将 JSON title 放入 span；正文 li 的断词规则只覆盖 `now.html:116–119`。改法建议：给标题 flex 子项加 `min-width:0` 与适当的断词策略，并以真实与边界 JSON 复测。证据：`local/now-fixture-long-title-390.png`、`local/results.json` 的 `longTitleFixture`。
- **002 其余逐项**：① `/now` 版式与首页深色令牌一致、三段层级清晰、窄屏导航两行、触控 ≥44px、首个 Tab 焦点 solid outline、reduced-motion 下 `scroll-behavior:auto` —— 通过（本地五档证据 `local/now-*.png`）。② 留言新文案「站主看过后会显示」遗漏「审核通过」条件，与原语义（通过审核才展示）不符，位置 `public/index.html:635` 与 `public/guestbook.js:228` —— 明显，建议恢复准确条件（如「站主审核通过后会显示」）。③ `/now` 内容目前为「手边放着几本还没读完的书」等笼统表述，JSON `note` 明说具体书名与近况待补（`public/data/now.json` 三段 note）—— 明显待确认/待改进，不声称已知编造；建议站主提供真实具体内容，缺事实时依 Q1 隐藏空段，不杜撰。④ 首页五点补充判断：页面长与锚点（已有导航锚点、390px 标题不被吸顶导航遮挡，但首屏主视觉较长，属可接受偏长）；资料层次（`home.js:316–341` 先 append 标签后追加标题/类型/大小，模拟 390px 显示标签在标题上方，建议标题优先、标签弱化，`local/` 模拟图可对照）；移动导航拥挤（375/390px 导航高约 109px、401px 因时钟换行约 127px，拥挤感主要来自中间宽度单行挤压，与阻断项 1 同源）；个人信息卡与页脚补齐（页脚现仅品牌行+控制台链接，属单薄）—— 后两项记为 P0 布局提案待核，不是本次合流阻断，不凭空添加内容。⑤ 工具页与 404 本地五档溢出均为 0、焦点 solid —— 通过（`local/tools-*.png`、`local/404-*.png`、`local/now-focus-390.png`）。
- **001 控制台 U1–U8（源码 `5c354f5` 本地直开 + 本地 GET 模拟，未真实登录、未触生产）**：U1 上传提示/状态/进度跨整行 —— 通过（实际进度为本地注入合成态，证据 `admin/local-console-mock-390.png`、`admin/local-console-progress-1100.png`）；U2 登录成功隐藏 GSI、403 收面板 —— 通过（本地模拟，证据 `admin/local-console-mock-390.png`、`admin/local-console-403-390.png`，详见登录框重点项）；U3 桌面同行、移动操作按钮整行含改标签 —— 通过（`admin/local-console-mock-390.png`、`admin/local-console-mock-1100.png`）；U4 留言正文与 meta 分行（`.gb-meta` display:block）—— 通过；U5 失败红字 —— **需修正（标签入口）**：一般列表/留言失败走 `setStatusMsg` 可呈红（`admin/local-console-errors-390.png`），但 `matEditTags`（`admin.js:164–193`）直接写 `msg.textContent` 未走 `setStatusMsg`，DOM 探针复现「标签失败初始无 is-error 时仍金色；后续成功未清除旧 is-error、继续呈错误红」（`admin/local-tag-save-failure-390.png`、`admin/local-tag-save-success-stale-error-390.png`），改法：标签保存的成功/失败/进行中统一走 `setStatusMsg` 并在成功时清除错误态；U6 分类 datalist —— 通过；U7 空状态与维护初始文案 —— 通过（`admin/local-console-empty-390.png`）；U8 GSI 兜底及箭头 260ms —— 通过（有限验证：本地隔离拦截身份脚本时兜底文案可见，折叠箭头 transition 260ms 以计算样式核实）。控制台本地模拟图顶部均有「本地模拟展示·合成数据」标识，合成存储/留言样本不冒充真实数据。
- **登录框重点项（Cue 裁决单列，老板截图对照）**：以 001 HEAD `5c354f5` 源码本地渲染实测（未真实登录，GSI 用本地替身按钮验证容器行为，结论注明）：① 未登录态：外层 `.account`/`#g` 无背景（rgba 透明）、无边框（0px none）、无内边距（0px）、圆角 0px，标题区（`.intro`）到按钮间距 390px 时 20px、按钮到状态行 8px；下方卡片为背景 `rgb(36,29,24)`、边框 1px、圆角 14px、内边距 18/22px、卡片上间距 18px。登录框没有卡片外壳，与下方卡片不一致，像直接贴在深色底上，属实。② 登录成功态：`setLoggedInUi(true)`（`admin.js:20–27`）把 `#g` 设为 `display:none`，实测 390/1100px 下 `#g` 高宽均为 0、完全隐藏不占位，面板正常展示（`admin/loginbox-mainprobe-in-390.png`、`admin/loginbox-mainprobe-in-1100.png`、`admin/loginbox-mainprobe-results.json`），与 U2 自述一致。③ 老板截图中已登录仍露完整蓝色 GSI 按钮的原因：当前 `origin/main` 的 `admin.js` 只有 `renderButton(..., {theme:'filled_blue', size:'large'})`（main 第 610 行），尚无 `setLoggedInUi` 隐藏逻辑（main 中计数为 0），即截图反映的是未合入 001 的线上旧版，001 合流后该现象应消失；本结论以 001 分支实测为准，不采信自述、也不以旧版截图否定 001。④ 边界内改法（只提不改代码）：按钮内部只能用 GSI 官方 `renderButton` 选项调整——把 `theme:'filled_blue'` 改为 `theme:'outline'`（白底深字）、`shape:'pill'` 或 `'rectangular'` 对齐下方卡片圆角、`size:'large'` 保持、`text:'signin_with'` 等官方文案选项；外层给 `.account` 一个与卡片同语言的容器（同背景阶、1px 边框、14px 圆角、内边距与卡片间距对齐 18px），成功态维持 `display:none` 完全隐藏。不改按钮内部结构、不放宽 CSP。未登录替身图 `admin/loginbox-mainprobe-out-390.png`、源码直开图 `admin/local-source-login-box-390.png`（该图因隔离拦截真实 GSI 脚本只显示兜底文案，已注明）。
- **配色评审（老板要求先行看图，结论一并写回）**：现状前台令牌 `index.html:32–43`（底 #191310、卡 #221A15、抬升 #2B211A、边 rgba(233,214,191,.14)、字 #F2E9DA/#CDBCA7/#A38E75、金 #D9A441）与控制台 `admin.css:1`（底 #191310、卡 #241D18、边 #4A3929、字 #F3EADC/#C5B6A1、金 #E0B45E、按钮棕 #46331F）同为深暖棕+烛金。实测对比度本身达标（主字/底 15.27:1、次字 9.94:1、三级字在底 5.85:1/在卡 5.45:1、金字/底 8.18:1、金底深字 7.96:1、错误粉/卡 10.64:1），问题不在数值，在呈现：背景/卡片/边框/按钮全是棕金深浅、底色本身发棕导致层次闷、强调色到处都是等于没有强调、错误色偏粉，且 `filled_blue` 蓝登录按钮与暖棕底冲突最明显（老板截图可对照）。按仓内 skill 挑方案：unslop 要求「一条中性色阶当背景/表面/边框，世界感放在强调色，底色不要发棕」；frontend-design 要求「大胆只花在一处，其余安静、4–6 个命名色」；ui-ux-pro-max 要求语义色令牌与 4.5:1。**首选改法：石墨中性底 + 烛金点缀**——底 #14161A、卡 #1C1F24、抬升 #262A31、边 #33373F、主字 #F1EDE4、次字 #C9C2B4、三级字 #9AA0A8、金字 #E3B25F、金底 #D9A441（深字 #1A1405）、错误 #F2A99A、GSI 改 `outline` 白底 pill；对比度：主字/底 15.5:1、次字/底 10.23:1、三级字/底 6.87:1、金字/底 9.31:1、金底深字 8.15:1、次字/卡 9.33:1。比现状好在：棕味从底色拿掉后金色更跳、文字更清爽、小字移动端更稳，烛金气质保留。备选：近黑暖灰底 #171310/卡 #211B17（对比同样达标：主字 16.13:1、次字 11.55:1），但仍偏棕、效果不如石墨底清爽，仅当老板更喜欢暖调时用。对比图（同一版式只换色值，右侧为提案示意、非已改版，GSI 为示意按钮）：`color/color-compare-home-console.png`（总图）、`color/color-current-home-console.png`、`color/color-candidate-home-console.png`，生成页 `color/color-compare-proposal.html`。本项只提改法，不直接改 CSS/CSP，不引外部资源。
- **截图交付清单（可直接发群，注明来源，无个人邮箱）**：配色对比 `color/color-compare-home-console.png`（本地提案渲染，示意按钮）；首页中间宽度溢出 `local/home-641.png`、`local/home-768.png` 及基线 `local/baseline-home-641.png`、`local/baseline-home-768.png`（本地源码渲染）；`/now` `local/now-390.png`（本地源码渲染，线上未部署）与长标题探针 `local/now-fixture-long-title-390.png`（本地模拟样本）；工具/404 `local/tools-390.png`、`local/404-390.png`（本地源码渲染）；控制台登录框未登录 `admin/loginbox-mainprobe-out-390.png`（本地替身按钮）、登录成功 `admin/loginbox-mainprobe-in-390.png`（本地模拟登录成功）、控制台全貌 `admin/local-console-mock-390.png`（本地合成数据）。线上五档截图在 `live/`，但多为 Cloudflare 验证页，仅首页 768px 为站点正文，发群时请勿把验证页当页面效果。
- **交接**：本节与证据交 Cue 裁决；002 须先修阻断项 1、2 及留言审核语义并复审，001 须修 U5 标签着色，登录框与配色按上改法落地需另行确认；技术审计与美术评审齐后由 Cue 合流，评审不单独合 main、不改业务代码。

## 配色补充（活泼方向，2026-12-27 04:03 +0800，美术评审追加）

- **方向修正**：老板指出暖墨加烛金「有种老感，配色活泼一点」。本补充覆盖此前「石墨中性底+烛金」首选方向（上一张 `color/color-compare-home-console.png` 仅作历史留档，不再作落地首选）：明确避开暖棕底、金色满屏与金色小字的老气组合，改用湖水青清爽路线。依据仓内 skill 配色口径（`frontend-design` 4–6 命名色、只在一处大胆；`unslop` 中性色阶当底、语义色只表状态；`ui-ux-pro-max` 语义令牌且文字对比度 ≥4.5:1），强调色鲜明但不刺眼，珊瑚只作徽标点缀、不作小字。
- **白色浅色候选（首选方向）**：底 `#F3FAF8`（薄荷白）、卡 `#FFFFFF`、抬升 `#E6F2EE`、边 `#D3E6DF`；主字 `#0E2A2E`（对白 15.12:1）、次字 `#36585C`（7.76:1）、三级字 `#4A6A6E`（对白 5.87:1，小字须用此值，忌用更浅的 `#58767B` 在浅卡上仅 4.26:1）；主青 `#0B7A6E`（作文字对白 5.22:1、作按钮底配白字 5.22:1）；珊瑚 `#FF7A59` 只作 NEW 等徽标底（配深字 `#431407` 为 6.10:1），禁作文字（对白仅 2.57:1）；错误 `#B42318`（对白 6.57:1）。烛金旧值 `#D9A441` 在浅底仅 2.25:1，浅色版不保留金色文字。
- **深色候选（可切换版）**：底 `#0A2027`（深海蓝绿）、卡 `#102E38`、抬升 `#163B47`、边 `#1F4A56`；主字 `#ECF7F5`（对底 15.37:1）、次字 `#B9D9D6`（11.18:1）、三级字 `#9FC6C9`（9.12:1）；亮青 `#2DD4BF`（对底 9.03:1）、按钮青 `#14B8A6` 配深字 `#04211F`（6.79:1，勿配白字仅 2.49:1）；珊瑚 `#FF8A70` 作徽标底配深字、作大字对底 7.30:1；错误 `#FFA08A`（对底 8.53:1）。深色同样避开暖棕烛金。
- **深浅切换方案**：默认跟随系统 `prefers-color-scheme`（系统浅色→白色版、系统深色→深海版），导航加手动开关（浅/深两档，或浅/深/跟随三档），手动选择优先并记忆、无手动选择时一直跟系统；两套共用同一套语义令牌只换取值，切换不改版式。GSI 按钮不随 CSS 自动变色，切换时按官方选项重新 `renderButton`：浅色 `outline` 白底、深色 `filled_black` 黑底（或 `outline`），`shape:'pill'`，避 `filled_blue`（白字对 `#1A73E8` 仅 4.51:1 且撞色）。切换需同步：背景/卡片/抬升/边框/三级字/主青按钮底字组合/错误色/GSI theme。落地仍只提方案，本节未改业务代码/CSS/CSP。
- **证据图**：`color/color-lively-compare.png`（现状 vs 白色浅色 vs 深色三栏，同一版式、含首页导航/卡片与控制台登录框区域，GSI 为示意按钮非真实组件、无个人邮箱）、`color/color-lively-light.png`、`color/color-lively-dark.png`，生成页 `color/color-lively-proposal.html`。此前的白色烛金图 `color/color-light-vs-dark.png` 已被本方向覆盖，不作首选。以上对比度为脚本实测计算（WCAG 相对亮度）。
- **交接不变**：002 阻断 2 项（首页中间宽度横溢、`/now` 长标题）、留言审核语义、001 除 U5 外通过、登录框结论（001 成功完全隐藏、线上旧版露蓝按钮、外层无壳）均不变；配色按本节活泼方向定版后再落码，评审不单独合 main。

## 配色补充二：大公司官网调研 + 002 时钟修复独立复测（2026-12-27 04:05 +0800，美术评审追加）

- **大公司官网实地调研（非凭记忆）**：2026-12-27 用本地浏览器实际打开并截图（1440px）：Stripe `https://stripe.com`（200，白底大标题、单色紫按钮实测 `rgb(83,58,253)`）、Linear `https://linear.app`（200，近黑底近白字、按钮靛蓝 `rgb(94,106,210)`）、Notion `https://www.notion.com`（200，纯白底、标题 `rgba(0,0,0,.95)` 80px、黑按钮）、Apple `https://www.apple.com`（200，白底、`#1D1D1F` 字、蓝只作主按钮）、Microsoft `https://www.microsoft.com/en-us`（200，白底深字）。证据：`color/bigco/{stripe,linear,notion,apple,microsoft}.png` + `color/bigco/results.json`（计算样式采样）。搜索侧辅证：Stripe 官方 accessible color systems 文章、Linear 近黑+单强调色设计系统拆解、Notion 白底 `#FFFFFF`/`#0D0D0D` 拆解（搜索结果页仅作线索，结论以实地截图为准）。
- **提炼做法（落到 sleepywhale）**：①学 Notion/Apple：白色版以白底+近黑墨字打底，层次靠浅边框 `#D3E6DF` 与白卡分层，不靠满屏彩色；②学 Stripe/Linear：全站单强调色（主青 `#0B7A6E`），珊瑚 `#FF7A59` 只做 NEW 徽标底（配深字 6.10:1，禁作文字）；③深色学 Linear：近黑中性深海底 `#0A2027`、亮青 `#2DD4BF` 只点小标题与按钮。导航极简、留白大、动效克制沿此方向。色值与对比度见上节《配色补充（活泼方向）》，本节不重复改值。
- **对比图更新**：`color/color-bigco-compare.png`（上排大公司实拍小图 + 下排现状/白色浅色/深色三栏，含首页导航/卡片与控制台登录框区域，GSI 示意按钮、无个人邮箱），生成页 `color/color-bigco-proposal.html`。发群优先发此图。
- **002 时钟修复独立复测（dabae0b）**：002 追加提交 `dabae0b`（`@media (max-width:900px)` 段 `.nav-clock{display:none}`，另删「酒馆」注释、静态空态句改为与 JS 一致的「还没有留言，来留第一句。」）。美术独立核实（不采信自述）：`git show dabae0b` 确认三处改动属实；本地解包该提交 `public/` 独立复跑十一档（375/390/400/401/640/641/700/768/900/901/1100）首页溢出全为 0（`sw==cw`），≤900px 时钟 `display:none` 宽 0，901px 起时钟恢复 `block` 宽约 210px 且仍不溢出；`/now` 390/641/768 溢出亦为 0。证据 `local/navclock-recheck-dabae0b.json`（与 002 自备 `docs/evidence/navclock-900fix-20261227/results.json` 结论一致）。我此前评审测的是修复前 HEAD `27cf685`（含 `4439c16`）：641px 基线已溢 80px、本次加「现在」后 142px，768px 基线 0、本次新增 15px，根源 `.nav-clock` 与 ≤640/≤400 规则区间缺口——归属判断不变，`dabae0b` 已最小修复该阻断，认同 Cue 裁决（不否决 /now 成果，003 抽验 641/768 两档）。
- **文案保留项**：`dabae0b` 只对齐了静态空态句；留言引导句「站主看过后会显示」（`index.html:635`、`guestbook.js:228`）仍缺「审核通过」条件，维持「明显」级建议：恢复「站主审核通过后会显示」口径，待 002 后续修正。
- **已读 skill（本补充）**：仓内 `frontend-design`、`ui-ux-pro-max`、`unslop` 配色口径（4–6 命名色、语义令牌 ≥4.5:1、强调色只花一处）；`impeccable` 仅引要点未跑引擎。仍只出方案与证据，未改业务代码/CSS/CSP、未合 main。

## 网页预览（供老板点开，2026-12-27 04:06 +0800）

- **预览地址（临时本地预览，非正式部署）**：`https://8899-iuz4zvtzy51y2jylrth0s-97fa288d.sg4.manus.computer/`（8899 端口转发模板拼接）。服务为本机静态预览（`0.0.0.0:8899`，前台取 002 `dabae0b` 的 `public/`、控制台取 001 `5c354f5` 源码渲染，`/api/*` 仅本地 mock、未写生产、未真实登录、无个人邮箱）。已逐页打开核查（390px 截图 `local/preview-{home,now,tools,404,admin}-390.png` 及 `preview-admin-1100.png`，溢出均为 0）：
  - 首页 `https://8899-iuz4zvtzy51y2jylrth0s-97fa288d.sg4.manus.computer/`
  - /now `https://8899-iuz4zvtzy51y2jylrth0s-97fa288d.sg4.manus.computer/now`
  - 工具页 `https://8899-iuz4zvtzy51y2jylrth0s-97fa288d.sg4.manus.computer/tools`
  - 404 `https://8899-iuz4zvtzy51y2jylrth0s-97fa288d.sg4.manus.computer/404`
  - 控制台登录页 `https://8899-iuz4zvtzy51y2jylrth0s-97fa288d.sg4.manus.computer/admin/`
- **只有截图、网页预览不了的**：控制台「登录成功」状态——真实登录需真实 Google 凭据与生产会话，本预览按纪律不真实登录；该状态以本地模拟截图为准：`admin/loginbox-mainprobe-in-390.png`（GSI 完全隐藏）、`admin/local-console-mock-390.png`（模拟登录后全貌）。预览里的 `/api/*` 为本地 mock 假数据，仅供看版式。
- 本预览未改业务代码/`_headers`/CSP，服务停止后地址失效，正式上线仍以部署为准。

## Cue 审计 design/now-review-20261227 美术评审分支：通过并合入 main（2026-12-27 04:11 +0800，被审 `0c86680`，基线 `5286997`）
- **结论：通过（approve with comments）**，仅摘纯文档合入 `main` 并推送。被审分支 `design/now-review-20261227` 远端 HEAD `0c866802201a19760b2c7df7e019d6d03e81f24f`（fetch 复核，与派工预期一致），合入前远端 `main` 为 `a3d6ead2bf99ecfac00909247fb39fa9e442a2fa`。分支相对基线共 9 提交，其中代码提交 `5352224/1875e6e/8d8a947`（002 /now 与文案，含 `public/*`）尚未合入 `main`、由 002 在 `/now` 分支补长标题与「审核通过」后另行合流，本次只摘 6 个纯文档提交 `4439c16/27cf685/52c4cd1/0961de4/27b4b13/0c86680`（`docs/CUE.md`+`docs/CHANGELOG.md`+`docs/evidence/design-now-review-20261227/` 103 文件+`docs/evidence/now-20261227/` 文案证据，docs 外零改动）；`public/_headers` SHA-256 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e` 基线/被审版/`main` 三方一致，CSP 一行未改。已实际读取 `docs/skills/proof_of_work/SKILL.md` 与 `docs/skills/evidence_code_review/SKILL.md` 原文执行（仓内仅 SKILL.md、无捆绑 verify.py，以人工 diff/命令留证）。
- **逐项抽验（与仓内证据一致）**：① nav-clock：`local/results.json` 基线 641px `sw=721`（溢 80px）、被测修复前 641px `sw=783`（溢 142px）、768px 基线 0/被测溢 15px，归属「基线既有+加『现在』加重/新增」属实；`local/navclock-recheck-dabae0b.json` 十一档（375/390/400/401/640/641/700/768/900/901/1100）首页溢出全 0、≤900px 时钟隐藏、901px 起恢复约 210px 且不溢，与 003 抽验 `dabae0b` 结论一致。② /now 长标题：`longTitleFixture` 36 字符样本 390px `sw=645/cw=390`（溢约 255px），截图 `local/now-fixture-long-title-390.png` 在仓，阻断成立，待 002 加 `min-width:0`/断词后复测。③ 留言文案：`index.html:635`/`guestbook.js:228`「站主看过后会显示」缺「审核通过」，`dabae0b` 仅对齐静态空态句未改此句，维持明显级待修正。④ 001 U1–U8：U1/U2/U3/U4/U6/U7 通过、U8 有限通过（本地拦截+计算样式）、U5 需修正（`matEditTags` 未走 `setStatusMsg`、成功不清除旧红，证据图在仓），与 003 后台巡检 `BUG-A10-1` 同源，001 合流前小修。⑤ 登录框：`loginbox-mainprobe-results.json` 未登录外层无背景/边框/内边距/圆角、登录成功 `#g` 完全隐藏不占位，与 `local-source-login-box-*`/`loginbox-mainprobe-in-*` 图一致；改法边界为 GSI 官方 `renderButton` 选项（浅色 `outline`、深色 `filled_black`、不用 `filled_blue`）+外层补卡片容器，不改内部结构、不放宽 CSP。⑥ 配色：色值 `#F3FAF8/#FFFFFF/#0B7A6E/#FF7A59`（仅徽标）、深色 `#0A2027/#102E38/#2DD4BF` 与对比度口径经本轮脚本独立复算基本一致（浅三级忌用值与旧金浅底两处实测略严于文内 4.26/2.25，均仍低于 4.5:1，结论方向不变）；`color/bigco/results.json` 五站采样（Stripe/Linear/Notion/Apple/Microsoft，含状态码与计算样式）与 `color-bigco-compare.png` 三栏总图在仓，`public/` 无新配色落码，等站主看图选定后再落码。⑦ 隐私：纯文档 diff 无密钥命中、无真实邮箱；`live/results.json` 含站点公开 DNS 解析（`104.21.55.27` 等 Cloudflare anycast，非个人 IP），截图内为 mock/示意按钮，8899 预览 URL 为临时转发模板、已在文内注明服务停止后失效。
- **未审/延后范围**：002 代码（`5352224` 等）与 `dabae0b/d81156d`、001 代码（`5c354f5`）、003 navclock 抽验分支 `retest/now-copy-regression-20261227`（`f943a4a`）均未随本次合入，各按 Cue 裁决另行合流；本审计未重跑浏览器探针，以被审证据+源码/JSON 独立复算为准，未真实登录、未写生产、未执行 DDL、未删数据。并行 003 文档分支合入时同样只摘纯文档、保留双方章节去重。底线守住：CSP 未改、未碰接口/数据库底线、未删数据、未放密钥。
## 003 抽验记录：合流前两项小修正（2026-12-27 04:15 +0800，分支 retest/now-copy-regression-20261227，待 Cue 快速核对）
- **范围**：仅长标题防溢与留言文案两处，未全量重跑 /now 套件。基线 `5286997`；被测 `frontend/now-page-20261227` HEAD `8f94cfa`（在 `d81156d` 之上追加，未改写已审历史 `4439c16`/`dabae0b`）；开工 fetch 核远端，远端 main 已至 `9231853`（美术评审合入），本抽验只认被测代码 `8f94cfa`。Cue 已确认口径：① 长标题两项同落一行可以（互补、只对超长标题生效）；② 留言文案两处一起补「审核通过」保留双改。
- **长标题独立实测（本地托管 + route 注入 272 字符单长词标题，未采信 002 探针）**：`8f94cfa` 390/375/1100 三档溢出均为 0（span min-width:0px、overflow-wrap:anywhere，标题在容器内断行）；同口径对照 `4439c16` 390px 溢出 2966px（scrollWidth 3356，span 宽 3302），原溢出复现。正常短标题「正在做的事」390/1100 溢出 0、显示宽度与改前一致（120/150px），无回归。
- **留言文案独立实测**：`8f94cfa` 两处均为新表述——留言区说明「有话就留一句，站主审核通过后会显示出来。」、提交成功提示「已提交，等站主审核通过后会显示在这里。」（mock 200 实测）；对照 `4439c16` 两处均为旧表述「站主看过后……」。全仓 grep 两处外无第三处旧表述残留（guestbook.js:228、index.html:635）。
- **_headers**：`5286997`/`4439c16`/`dabae0b`/`8f94cfa` 四版 SHA-256 均为 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`，未改。`8f94cfa` 代码 diff 仅三文件（now.html +2 行 CSS、index.html/guestbook.js 各 1 行文案），未混 OBS-2。
- **结论**：两项修正抽验通过，建议 Cue 核对后合流（合流仍由 Cue 执行，003 不自行合 main）。
- **证据**：docs/evidence/nowlongtitle-spotcheck-20261227/（results.json、spotcheck2.py、now-toxic-390-before/after、now-normal-390/1100、gb 双版本截图）。
## Cue 合流审计第一步：003 抽验 948be95 纯文档摘入 main（2026-12-27 04:18 +0800，被审 `948be95`，基线 `9231853`）
- **审计结论：通过（approve）。** 隔离副本 `/workspace/merge-nowcopy-20261227/repo` 文件级核对（已实际读取仓内 `docs/skills/proof_of_work/SKILL.md` 与 `docs/skills/evidence_code_review/SKILL.md` 原文执行；仓内仅 SKILL.md 无捆绑 verify.py，以独立计数/命令留证替代）：开工 fetch+`ls-remote` 核远端 `main=9231853`、`frontend/now-page-20261227=1128544`、`retest/now-copy-regression-20261227=948be95`，与交接一致，无并行推进。被审提交相对父提交 `f943a4a` 的 diff 仅 9 文件纯文档与证据（`docs/CUE.md`、`docs/CHANGELOG.md`、`docs/evidence/nowlongtitle-spotcheck-20261227/` 5 截图+`results.json`+`spotcheck2.py`），docs 外零改动；父提交 `a26b3ce` 回归主体未随合入，001/002 代码未混入。`public/_headers` 在 `948be95`/父提交/当前 main/前端分支 SHA-256 均为 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`，CSP 零改动；diff 无密钥模式命中（仅作者 noreply 邮箱），无真实邮箱/IP。
- **证据独立计数属实**：`results.json` 独立读取核对——272 字符毒标题 `8f94cfa` 在 390/375/1100 三档溢出均为 0（span `min-width:0px`、`overflow-wrap:anywhere`），对照 `4439c16` 在 390px 溢出 2966px（scrollWidth 3356）原溢出复现；正常短标题「正在做的事」390/1100 溢出 0、宽 120/150px 无回归；留言两处新表述均含「审核通过」（留言区说明、提交成功提示），对照 `4439c16` 两处均为旧表述「站主看过后……」，与 003 报告（`guestbook.js:228`、`index.html:635`）一致。5 张截图齐全入仓。
- **合入说明（范围隔离）**：仅将 `948be95` 纯文档与证据摘入 `main`（cherry-pick `--no-commit` 后手工解决 `docs/CUE.md` 尾部冲突：保留 main 既有 navclock 审计节与美术评审审计节、去重追加 003 本节，本节为其首次入 main；CHANGELOG 自动合入 04:15 两行）。本步未带入任何代码；第二步代码线合流另行 cherry-pick 重放并在本文件另写合流审计结论节（含 1100px ow165→133 笔误更正）。`fix/admin-ux-inspect-20261227` 与美术设计分支未动。底线守住：CSP 不改、未碰接口/数据库、未删数据、未放密钥、未记录真实邮箱/IP。
## 002 最小修复：≤900px 隐藏导航时钟（2026-12-27 04:03 +0800，分支 frontend/now-page-20261227，待 Cue 快速核对）
- **基线与被修 HEAD**：基线 `5286997`；被审 HEAD `4439c16`（`5352224` /now、`1875e6e` 首页留言文案、`8d8a947` 工具/404/now 说明、`4439c16` 写回），其后审计写回 `27cf685`。本节为在其上追加的小提交（提交号见 CHANGELOG 本行回填），不改写已审历史、不混入 OBS-2 分支 `frontend/tag-fold-fix-20261227`。
- **问题（003 证据 X1supp）**：首页 641px 溢出 142px、768px 溢出 15px（`scrollWidth` 783），根源 `.nav-clock`（`public/index.html:101-106` 定义、`:456` 元素、`home.js:16-17` 填时），原仅 ≤640px 收窄日期、≤400px 隐藏时钟，641–768px 无收窄规则；本次新增「现在」导航（`index.html:450`）加宽约 62px。/now 页同档零溢出。
- **改法（选隐藏整钟）**：在既有 `@media (max-width:900px)` 段追加一行 `.nav-clock{display:none}`，不动导航结构。先试只藏日期（`.nav-clock .date{display:none}` + 13px/12px padding）：641px 仍溢出 12px（`scrollWidth` 653，整钟余宽 80px + 单行总宽仍超 641），未达零溢出，故改隐藏整钟；901px 以上桌面时钟不变（210px，日期+时分秒照常）。
- **顺手项（仅限裁决两项）**：删 `index.html:59` CSS 注释「夜越深，酒馆的底色越沉」；`index.html:638` 静态留言空态旧句「还没有留言，来留第一句吧」改与 `guestbook.js:103` 一致「还没有留言，来留第一句。」（关 JS 时访客可见）。空态句尾句号轻微出入按裁决延后登记，不卡合流——本轮已对齐为同一句（含句号），若 Cue 另有口径再议。
- **硬约束复核**：`public/_headers` 一行未改（`git diff -- public/_headers` 零行）；未动导航结构（链接/顺序/高度不变）；仅改 `public/index.html` 三处 + 本节与 CHANGELOG + 证据目录，无 admin/functions/接口/数据库改动。
- **复测证据**（本地托管 `public/` + mock `/api/*`，同 003 `regress4.py` 口径 `scrollWidth-clientWidth`，脚本与结果 `docs/evidence/navclock-900fix-20261227/measure.py`、`results.json`）：改前复现 641px ow142（sw783）、768px ow15（sw783），`.nav-clock` 宽 210px（日期 103px + 时钟 72px）；改后首页 375/390/400/401/640/641/700/768/900/901/1100 十一档 ow 均为 0，其中 641px sw641、768px sw768，≤900px 时钟 `display:none`、901px 恢复 `block`（210px）；/now 页 641/768px ow 均为 0。未跑全量回归（按裁决 003 抽验两档即可），未做真机验证（待站主本人）。
- **状态**：已推送 `frontend/now-page-20261227` 交 Cue 快速核对，未经审计不合入 main。

---
## Cue 快速核对 002 nav-clock 最小修复（2026-12-27 04:07 +0800，分支 frontend/now-page-20261227，只核 dabae0b）
- **范围与结论：通过（approve）**。被审提交 `dabae0b`（父提交 `27cf685`，基线 `5286997`，被审 HEAD `4439c16`），远端 `main` 现为 `308f0b2` 未合流；本轮只核这一笔相对 `27cf685` 的 diff 与证据，分支后续新增小修正不在本轮范围、未等未核。本节为追加写回，不改写被审代码、不合 main；整分支仍待美术前台完整评审结论 + 003 抽验 641/768 齐后由 Cue 裁决合流。
- **Diff 范围（隔离副本实测）**：`git diff --stat 27cf685..dabae0b` 仅 5 文件——`public/index.html`（4 行级，145+/2-）、`docs/CUE.md`、`docs/CHANGELOG.md`、`docs/evidence/navclock-900fix-20261227/measure.py`、`results.json`；无 admin/functions/接口/数据库改动，无其他代码文件。`public/_headers` diff 零行，SHA-256 实测 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e` 与要求一致；diff 全文密钥/邮箱扫描无命中。
- **代码核对**：`public/index.html:317` 在既有 `@media (max-width:900px)` 段追加 `.nav-clock{display:none}`（改前该段无此规则，`27cf685` 实测确认）；基础定义 `:100-106` 与元素 `:456` 未动，901px 以上时钟保留（独立复测 `clockDisp:block`、宽 210px），≤640 收窄日期与 ≤400 隐藏规则仍在且被 900 段覆盖，无冲突。导航结构未动（diff 中无导航 HTML/链接/顺序增删）。顺手项属实：删原 `:59` 注释「夜越深，酒馆的底色越沉」（改前 `27cf685:59` 实测在、改后已无）；`:638` 静态空态句由「还没有留言，来留第一句吧」改为「还没有留言，来留第一句。」，与 `public/guestbook.js:103` 逐字一致。
- **独立复测（复现→修复对比，同 003 口径 `scrollWidth-clientWidth`，本地托管 + mock `/api/*`）**：改前 `27cf685` 树实测 641px ow142（sw783、时钟 block 210px）、768px ow15（sw783），与 003 X1supp 口径一致；改后 `dabae0b` 树首页 375/390/400/401/640/641/700/768/900/901/1100 十一档 ow 均为 0，641/768 为 sw641/sw768，≤900 时钟 `none`、901 恢复 `block`（210px），/now 页 641/768 ow 均为 0。本轮复跑结果与提交内 `results.json` 13 键逐键一致（证据 `docs/evidence/navclock-audit-20261227/rerun-pre.json`、`rerun-post.json`）。美术前台评审亦已独立确认十一档零溢出属实（Cue 转达）。
- **未审/未执行**：未重跑全量回归（按裁决只核本笔，003 抽验 641/768 待齐）；未做真机触控/读屏（待站主本人）；900px 以下时钟隐藏的视觉取舍归美术完整评审，不在本轮技术核对内。本轮未写生产数据、未真实登录、未执行 DDL、未删数据、未放密钥。
- **技能声明**：动手前已实际读取仓内 `docs/skills/proof_of_work/SKILL.md` 与 `docs/skills/evidence_code_review/SKILL.md` 原文（仓内仅 SKILL.md，无 references/scripts 捆绑校验器，故以独立复测脚本输出代替 verify.py，结论见上）。
---
## 002 合流前小修正：/now 长标题防溢 + 留言文案补回「审核通过」（2026-12-27 04:12 +0800，分支 frontend/now-page-20261227，待 Cue 快速核对+003 抽验）
- **基线与被修 HEAD**：基线 `5286997`；被审 HEAD `4439c16`（`5352224` /now、`1875e6e` 首页留言文案、`8d8a947` 工具/404/now 说明、`4439c16` 写回），其后审计写回 `27cf685`、`.nav-clock` 最小修复 `dabae0b`、Cue 快速核对写回 `d81156d`（远端 HEAD，本节在其上追加小提交，提交号见 CHANGELOG 本行回填）。动手前在工作树 `/workspace/work/tools-hub-now-20261227` fetch 并快进确认（`dabae0b`→`d81156d`，仅文档与 navclock 复测证据）；只追加新提交，不改写已审历史、不混入 OBS-2 分支。`.nav-clock` 修复已由 003 与美术独立确认十一档零溢出，本笔不重做。
- **修正一 /now 长标题阻断**：`public/now.html` 给分段标题 span 新增一行 `.now-section h2 span{min-width:0;overflow-wrap:anywhere}`（标题为 flex 项，无 `min-width:0` 时长单词按内容宽撑破版心；`overflow-wrap:anywhere` 保证无空格长英文串可断行）。裁决二选一在此同时落两项，均只对超长标题生效；正常短标题显示不变（见下对照）。未动 h2 结构、图标、字号与 `text-wrap:balance`。
- **修正二 留言文案恢复准确表述**：全仓「站主看过后会显示」共两处同表述，本笔一并补回「审核通过」、保持短句不改长——`public/guestbook.js:228`「已提交，等站主看过后会显示在这里。」→「已提交，等站主审核通过后会显示在这里。」；`public/index.html:635`「有话就留一句，站主看过后会显示出来。」→「有话就留一句，站主审核通过后会显示出来。」。依据实际审批流：`functions/api/guestbook.js` 公开提交先审后发落 `pending`、站主在 /admin 通过（`approved`）后才公开显示，公开读只返回 approved；原基线文案（`5286997`）本为「待审核 — 站主审核通过后会显示」，`1875e6e` 去 AI 味时删去「审核通过」造成表述与流程不一致，本笔补回。未动提交/渲染逻辑，仅改两处字符串。
- **硬约束复核**：`public/_headers` 一行未改（`git diff -- public/_headers` 零行，SHA-256 仍为 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`）；无 admin/functions/接口/数据库改动（`functions/api/guestbook.js` 仅只读核对审批流）；未写生产数据、未真实登录、未执行 DDL、未删数据、未放密钥。
- **复测证据**（本地托管 `public/` + Playwright Chromium 拦截 `/data/now.json` 注入毒标题，同 003/navclock 口径 `scrollWidth-clientWidth`，脚本与结果 `docs/evidence/nowlongtitle-fix-20261227/probe.py`、`results-pre.json`、`results-post.json`）：毒 JSON 首段为无空格长英文标题、次段为带空格长英文标题。改前（`d81156d` 树）：390px ow597（sw987，首段 span 宽 933px 单行撑破）、375px ow612、1100px ow165；带空格长标题改前已能正常换行（h2 高 156px、ow 由首段长单词单独造成）。改后：390px ow0（sw390，首段标题 3 行断行、高 94px，截图 `now-fixture-long-title-390.png`），375px ow0（高 125px）、1100px ow0（两长标题各 2 行）；正常 `now.json` 对照 390px/1100px 三段标题几何（h2 宽高、span 宽高）改前改后逐键一致，短标题显示不变。文案核对：`grep 站主看过 public/` 改后零命中，两处新句各 1 命中（行号同上）。
- **待验（只列不执行）**：Cue 快速核对 + 003 抽验长标题 390 与文案这一处，通过后由 Cue 裁决整分支合流（仍等其余审计写回齐）；部署后线上 /now.html 与留言提交提示复测、真机触控/读屏待站主本人。本轮未跑全量回归（按裁决只做两项小修正复测）。
- **状态**：已推送 `frontend/now-page-20261227` 交 Cue 快速核对，未经审计不合入 main。
## Cue 合流审计第二步：002 /now 与文案代码线合入 main（2026-12-27 04:20 +0800，被审 `5352224`/`1875e6e`/`8d8a947`/`dabae0b`/`8f94cfa`，基线 `5286997`，合流基线 `2f6bd2a`）
- **审计结论：通过并合入（approve）。** 链条齐全：002 技术审计通过（`5352224`/`1875e6e`/`8d8a947`/`4439c16`）、美术完整评审通过并合入纯文档（main `9231853`，长标题溢出与留言缺「审核通过」两阻断）、002 补 `dabae0b` 藏钟修复（快速核对通过写回 `d81156d`）+003 navclock 抽验通过合入（main 至 `85c0d77` 后美术评审至 `9231853`）、002 补 `8f94cfa` 两小修正（快速审计通过，分支写回至 `1128544`）、003 抽验 `948be95` 独立复测通过（第一步已摘入 main，提交 `2f6bd2a`）。**一处笔误更正（不阻塞）**：上文称改前 1100px 溢出 `ow165`，仓内 `results-pre.json` 与独立复跑均为 `ow133`（sw1233/cw1100），本节以 133 为准，结论不受影响（改后三档均为 0）。
- **合入方式（防整分支盲合）**：以当前远端 main（第一步后 `2f6bd2a`）为基线，逐个 cherry-pick 上述 5 个代码提交（新哈希 `679e356`/`bb8720c`/`5d72b6a`/`4cf03c5`/`c218bf4`），未合审计写回提交（`27cf685`/`d81156d`/`843a6fc`/`1128544`）与写回提交 `4439c16`（其证据已由美术评审文档线入 main）；`dabae0b`/`8f94cfa` 的 docs 冲突均保留双方 CUE/CHANGELOG 章节去重、无强推。代码冲突仅 `public/home.js` 一处自动合并：保留 main 侧 OBS-2 整串 `toLowerCase()` 折叠（`d45b029`/`0d60dc7` 已合入成果），叠加 `1875e6e` 的 6 处文案改动，与原分支逐文件比对仅此一处差异（main 侧更新、更正确）。
- **合后核对**：`public/` 仅新增 `/now` 三件（`now.html`/`now.js`/`data/now.json`）并改 `index.html`（导航「现在」+≤900px 藏钟 `@media`+静态空态句+留言区说明补「审核通过」）、`home.js`/`guestbook.js`（提交提示补「审核通过」，全仓无旧表述「站主看过后」残留）、`tools.html`/`404.html` 文案、`sitemap.xml` 加 `/now.html`，与原分支除 `home.js` OBS-2 一处外逐字节一致；`public/_headers` 逐字节不变，SHA-256 仍为 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`，CSP 未改；`node --check` 对 `now.js`/`home.js`/`guestbook.js`/`tools.js` 均通过；`now.js` 零 `innerHTML`（纯 `textContent`/`createElement` 渲染）、fetch 失败保留静态兜底与重试、纯文本渲染未破坏。`fix/admin-ux-inspect-20261227` 与美术设计分支未动。
- **未审/延后范围**：真机与真实登录验收、部署后线上核对仍待站主本人做，不卡合流；长标题与藏钟的浏览器实测以 002/003 独立复测证据为准（本审计未重跑浏览器探针，以文件级比对+静态核对为准）。底线守住：CSP 不改、未碰接口/数据库底线、未删数据、未放密钥、未记录真实邮箱/IP。

## 001 后台体验巡检清单（2026-12-27 03:48 +0800，分支 `fix/admin-ux-inspect-20261227`，基线 `origin/main` `5286997`，待 Cue 审计、未合 main）

派工来源：CUE.md 03:45 节第 2 项。标签系统后台已先行收尾交审计（分支 `fix/tag-system-admin-20261227`，`a8f5082`+`77b7439`），本巡检基于最新 main 串行开工，不打断标签分支。已读 skill 沿用标签轮已读仓内 `docs/skills/`：`proof_of_work`、`evidence_code_review`、`unslop`、`root_cause_debugging`、`impeccable`（关遥测）、`frontend-design`/`ui-ux-pro-max`/`taste-skill`/`hallmark`。巡检范围：登录态、上传、资料列表、留言审批、存储展示、维护区、移动端与折叠动效（标签入口本身在标签分支实现，本轮对其代码审读结论见延后项）。

### 清单（逐项标严重度，修复后在本节追加结论）

- U1【高·布局错位】上传区栅格：`.upload-fields` 为 4 列网格，提示文案、上传状态、进度条、重复警告依次落入窄列（进度条被挤进 1fr 列、重复警告被挤进 auto 列），桌面端明显错位挤压。修：四者跨整行（`grid-column: 1 / -1`）。
- U2【中·状态反馈缺失】登录态反馈：登录成功后 Google 登录按钮仍显示在页面上方；会话过期后各区点击只报「请刷新页面」，面板仍像可用一样留着，用户不知要重新登录。修：`load()` 成功时隐藏 GSI 按钮区只留「已登录」；`api()` 遇 403 时收起面板、恢复登录按钮、提示「登录已过期，请用本人谷歌账号重新登录」。不改鉴权模型与 30 分钟滑动续期。
- U3【中·布局/移动端】资料与留言行：桌面端操作按钮独占一行、标题与按钮上下分离显空；移动端留言按钮整行大触控而资料「删除」按钮不是，同一页两种节奏。修：桌面行内布局（标题自适应、按钮靠右同行）；移动端 `.mat-actions` 按钮补整行触控与留言区一致。
- U4【中·可读性】留言行信息过载：昵称、正文、状态、时间、IP、地理位置全挤一行括号内，扫读困难。修：正文一行，状态/时间/IP/地理位置拆为次行弱化小字（内容不变、仍仅后台可见）。
- U5【中低·状态反馈】成败同色：资料/留言/上传的状态提示成功与失败同为金色，失败不易察觉。修：失败文案加 `is-error` 类显示为浅红，成功恢复金色（仅前端样式与类切换）。
- U6【低·交互别扭】分类每次手打：已有分类无建议，易打错别字造成同义分类。修：分类输入接 `datalist`，用资料列表已有分类填充建议（不改接口）。
- U7【低·文案/结构】空状态与初始态：`暂无资料/暂无留言` 无下一步引导；维护区结果区初始空白；存储用量用 `<p>` 包 `<div>` 不合法。修：空状态补一句引导；维护区加初始提示；`#quota` 改 div。
- U8【低·健壮性】GSI 对象缺失兜底：脚本加载成功但 `google` 对象异常时 `initG` 直接抛错无提示；折叠箭头过渡 200ms 与折叠 260ms 不一致；标题/分类输入无 `autocomplete=off`。修：补对象存在检查与统一提示，箭头过渡统一 260ms，补 autocomplete 属性。

### 明确延后/不修（附理由）

- 原生 `confirm()`/`prompt()` 保留：无外部资源与 CSP 约束下原生确认最可靠，自绘弹窗的收益低于引入的状态/焦点风险；标签行内编辑（替代标签分支的 prompt 输入）待标签分支合入后由 Cue 定版再评估，本轮不改。
- 文件选择输入字号保留（`.85rem`）：文件输入非文本输入，不触发移动端缩放，改大易挤压布局。
- 不改：鉴权模型、30 分钟滑动续期、未登录 403、CSP、Neon 不展示、存储仅 Turso+TiDB、折叠小箭头+260ms 动效、四处折叠默认展开、上传失败分型与保留已填、409 force 放行。

修复完成后在本节追加逐项结论（已修/延后）与实测证据（本地模拟 + 线上只读），真实登录验收只列清单不执行。

### 修复结论（2026-12-27 03:55 +0800，已合并最新 main `5e7ac53` 后复验）
已读 skill：仓内 `docs/skills/` 下 `proof_of_work`、`evidence_code_review`、`unslop`、`root_cause_debugging`、`impeccable`（关遥测 `IMPECCABLE_NO_STALENESS_CHECK=1`）、`frontend-design`/`ui-ux-pro-max`/`taste-skill`/`hallmark`（沿用本轮开工已读，写回注明）。
严重度按 Cue 03:49 Q4 三档重标：U1、U2、U5 为「明显」，U3、U4 为「明显」，U6、U7、U8 为「轻微」（均已低风险修复）。无阻断项；标签入口只核体验衔接（列表展示、改标签入口、提示文案），功能正确性归标签线，本轮未改标签服务端代码。
- U1 已修：提示/状态/进度/重复警告 `grid-column:1/-1` 跨整行；实测 computed `1 / -1`。
- U2 已修：`setLoggedInUi()` 登录成功隐藏 GSI、403 收面板并恢复登录提示；非 403 失败不误判未登录已回归通过。不改鉴权与 30 分钟滑动续期。
- U3 已修：桌面资料行标题与按钮同行、按钮靠右；移动端资料/留言按钮整行触控、容器纵向整行（合并后因新增「改标签」按钮，补 `@media(max-width:680px)` 纵向规则使两按钮各占整行，截图 `admin-390.png` 已复核）。
- U4 已修：留言正文 `.gb-main` 一行，状态/时间/IP/地理 `.gb-meta` 次行弱化，内容不变、仍仅后台。
- U5 已修：`setStatusMsg(...,isError)` 失败切 `is-error` 浅红，成功金色；实测两色不同。
- U6 已修：分类 `list="cat-list"` + `renderList` 用已有分类填充 datalist（textContent）。
- U7 已修：空状态引导句、维护区初始提示、`#quota` 改 div。
- U8 已修：GSI 对象缺失兜底、箭头统一 260ms、标题/分类/标签 `autocomplete="off"`。
明确延后不变：原生 `confirm()`/`prompt()` 保留；文件输入字号保留；不改鉴权/续期/403/CSP/Neon 展示/存储口径/折叠动效/上传分型保留已填/409 force。

实测证据（合并后代码，本地模拟，未写生产、未真实登录）：
- 本地模拟 `test_admin.py`：108/108 通过（既有回归 + 标签用例 + U1–U8 新增；桌面同行与移动端整行分端验收）。截图本地留存 `shots/admin-desktop.png`、`admin-390.png`、`admin-ops-390.png`（未入仓）。
- 服务端单测 `test_tags.mjs`：21/21；全部改动 JS `node --check` 通过；`git diff --check` 干净；`git diff origin/main -- public/_headers` 为零，md5 `39b37fc079ef3e49bf4dd27f261f0707`。
- 线上只读（2026-12-27 03:55 +0800）：未登录 `quota/list/consistency` 均 403；`material-tags` GET 404（接口仅 POST、未登录 POST 应 403，部署后以标签线记录为准）；线上 `_headers` 可取回（md5 与本地文件不同系响应头格式差异，仓内文件零 diff 为准）。

待站主本人登录验收清单（只列步骤，不执行）：
1. 真实登录后确认 GSI 按钮隐藏、会话过期（403）时面板收起并提示重新登录、30 分钟滑动续期不变；
2. 手机端确认资料行两按钮整行触控、留言分行可读、失败提示红字、分类输入有建议；
3. 标签入口衔接：列表标签展示、「改标签」入口与提示文案（功能问题转标签线）；
4. 上传/审批/存储展示真机手感与读屏。

提交：清单 `2a9926c`、代码 `343b66e`、合并 `3524da9`（合入 `origin/main` `5e7ac53`）、移动端整行补强与本文档提交见分支 `git log`；推送 `fix/admin-ux-inspect-20261227`，不合 main、不建 PR，交 Cue 审计合流。

## Cue 技术审计 001 后台体验巡检修复（2026-12-27 03:58 +0800，分支 `fix/admin-ux-inspect-20261227`，被审 `5c354f5`，基线 `5e7ac53`）

结论：通过（技术面），不合 main。待美术源码渲染设计评审结论齐后由 Cue 裁决合流。已实际读取仓内 `docs/skills/proof_of_work/SKILL.md` 与 `docs/skills/evidence_code_review/SKILL.md` 原文执行（仓内无 references 子文件，以原文人工 diff/命令留证）。

- 范围与底线：远端分支与隔离副本核对一致，提交链 `2a9926c`→`343b66e`→`3524da9`→`5c354f5` 属实；相对基线 `5e7ac53` 实际 diff 仅 5 文件（`public/admin/admin.js`、`admin.css`、`index.html`、`docs/CUE.md`、`docs/CHANGELOG.md`），无前台/`functions` 标签服务端改动；`public/_headers` 零改动，SHA-256 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`、md5 `39b37fc079ef3e49bf4dd27f261f0707` 与声明一致，CSP 未改；diff 无密钥（Google `client_id` 为既有公开标识）；与当前远端 main `e6589eb` 三方 diff 仍为同 5 文件，合流时 CUE/CHANGELOG 保留双方章节去重即可。
- U1–U8 逐项对应：U1 上传提示/状态/进度/重复警告 `grid-column:1/-1` 整行，属实；U2 `setLoggedInUi` 登录成功隐藏 GSI、403 收面板并恢复登录提示，非 403 不误判（`api()` 仅 403 分支调用），属实；U3 桌面 `.item-list li` flex 同行靠右、移动端 `.mat-actions`/`.gb-actions` 纵向整行（含合并后「改标签」按钮，两按钮各整行），属实；U4 留言正文 `.gb-main` 与 `.gb-meta` 次行分行、内容不变仍仅后台、仍走 textContent，属实；U5 `setStatusMsg` 失败 `is-error` 浅红、成功/进行中金色，主要路径已覆盖（见非阻断小项）；U6 分类 `list="cat-list"` + `renderList` 以已有分类填充 datalist（`option.value` 写入防注入），与标签输入 `#tags` 并存，属实；U7 空状态引导句、维护区初始提示、`#quota` 改 div，属实；U8 GSI 缺失兜底提示、箭头统一 260ms、`autocomplete="off"`，属实。严重度重标（U1–U5 明显、U6–U8 轻微、无阻断）与 Q4 三档一致。
- 未动底线：鉴权模型与 30 分钟滑动续期（`renewSessionAfterActivity`）未改，diff 无会话逻辑变更；标签入口只核体验衔接（列表标签展示、「改标签」入口、提示文案均保留且未改标签线代码，合并后 `matEditTags`/`material-tags` 接口调用与 main 一致），功能正确性归标签线；原生 `confirm()`/`prompt()` 保留的延后理由成立。
- 独立复现：`node --check public/admin/admin.js` 通过、`git diff --check` 干净；线上只读未登录 `tools.sleepywhale.loc.cc` 的 `quota/list/consistency` 本轮实测均 403，与声明一致。本地模拟 108/108 与服务端单测 21/21 的测试脚本未入仓（仓内无 `test_admin.py`/`test_tags.mjs`），以被审记录为准，本轮未独立复跑该两项，登记为证据边界而非退回理由。真实登录验收清单（GSI 隐藏、403 收面板、整行触控、红字、分类建议、标签衔接）只列不执行，归站主本人。
- 非阻断小项（登记延后，不卡合并）：① `matEditTags` 标签保存路径仍用裸 `textContent`、未切 `setStatusMsg`，失败红字在此入口不生效（标签线代码、体验一致性问题，建议后续小修）；② CSS `.gb-label` 旧类已无 JS 使用、残留无害，可随后续清理；③ `setUploadUi` 以文案相等判成功着色，文案变更时易碎，建议后续改为显式参数。以上均不影响本轮 U1–U8 结论。
- 待美术确认项：控制台整体设计语言、桌面/移动端视觉节奏、触控与动效观感是否达标（源码渲染评审对准本分支 `5c354f5`）；技术审计与美术结论都齐后 Cue 再裁决合流，本轮不合 main、不建 PR、不写生产数据、不真实登录、不执行 DDL。

## 001 U5 小修：matEditTags 状态提示改走 setStatusMsg（2026-12-27 04:11 +0800，分支 `fix/admin-ux-inspect-20261227`，基于远端 HEAD `3df4962`，待 003 快速复核、未合 main）
Cue 裁决（03:59–04:10）：合流前做 U5 小修，仅动 `matEditTags()` 一处；登录框外层容器与 GSI 主题待老板选定配色后另行定版，本轮不改。
改动（仅 `public/admin/admin.js` 的 `matEditTags()`，约 164–193 行，其余 U 项与被审主体 `5c354f5` 不改）：无效 ID、保存中、保存成功（`load()` 前后两次）、保存失败四处提示由直写 `textContent` 改走 `setStatusMsg(el, text, isError)`——失败标红 `is-error`，进行中/成功传 `false` 清掉旧红字并恢复金色。成功文案与失败分型文案不变。
轻量验证（本地定向模拟，未跑重型全量、未写生产、未真实登录）：`node --check public/admin/admin.js` 通过；`git diff --check` 干净；`git diff -- public/_headers` 为零。定向模拟 3/3 通过：改标签失败（mock 400 超 20 字）提示含「保存标签失败/超过 20 字」且 `is-error=true`、色 `rgb(245,196,182)`；随后成功提示「标签已保存：花生」且 `is-error=false`、色恢复 `rgb(224,180,94)`，成败两色不同。真实登录验收仍按 03:48 节清单只列不执行（本轮新增核对：真实登录后改标签失败红字、成功后红字清除）。
提交：本行所在代码提交 + 本文档提交见分支 `git log`；推送 `fix/admin-ux-inspect-20261227`，不合 main，交 003 只抽验这一处后由 Cue 裁决合流。

## Cue 审计 001 U5 小修（2026-12-27 04:14 +0800，分支 `fix/admin-ux-inspect-20261227`，被审 `40f6a26`+`ea8ca30`，基于 `3df4962`）
结论：通过（技术面，approve），不合 main。待 003 只抽验这一处通过后由 Cue 裁决整巡检分支合流。已实际读取仓内 `docs/skills/proof_of_work/SKILL.md` 与 `docs/skills/evidence_code_review/SKILL.md` 原文执行。
- 范围核对（隔离副本，远端 HEAD `ea8ca30`）：相对 `3df4962` 实际 diff 仅 3 文件——`public/admin/admin.js`（`40f6a26`，6+/5-）、`docs/CUE.md`、`docs/CHANGELOG.md`（`ea8ca30`，纯文档新增）；`admin.js` 仅两处 hunk 均在 `matEditTags()`（164–193 行）：无效 ID、保存中、保存成功（`load()` 前后）、保存失败四处由裸 `textContent` 改走 `setStatusMsg(el,text,isError)`，失败传 `true` 标红 `is-error`、进行中/成功传 `false` 清旧红字，成功文案以 `savedText` 复用、失败分型文案不变，属实。`setStatusMsg` 定义（30–34 行 `classList.toggle('is-error',!!isError)`）与 CSS `#mat-msg.is-error{color:#f5c4b6}` 为既有实现，本轮未改定义。
- 未动项：相对被审主体 `5c354f5` 的 diff 仍仅上述 3 文件，`admin.css`/`index.html` 零改动，U1–U4/U6–U8 与 `5c354f5` 一致未动；diff 无登录框外层容器/GSI 主题代码改动（仅文档注明待配色选定后定版）；`public/_headers` 零改动，SHA-256 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e` 不变，CSP 未改；diff 无密钥。远端 `main` 现为 `9231853`，本轮未合 main、未建 PR。
- 独立复现：`node --check public/admin/admin.js` 通过、`git diff --check` 干净；定向模拟独立复跑 6/6（在被审 3/3 基础上加测无效 ID 与进行中清红）：失败 `is-error=true` 且文案含「保存标签失败/超过 20 字」、进行中清红、成功后 `is-error=false` 且文案「标签已保存：花生」恢复、无效 ID 标红，均过；旧版（`3df4962`）同函数五处裸 `textContent` 已核对，确为修复前状态。本轮未真实登录、未写生产数据；真实登录改标签失败红字/成功清红已列入待站主验收清单，只列不执行。
- 非阻断登记（不卡本轮）：① `matDelete` 等同文件其余路径本轮未动，属既有 `setStatusMsg` 覆盖范围，不在本小修裁决内；② 真机红字观感待站主真实登录验收。无阻断项，无安全发现（变更行无密钥、无新输入边界，`prompt` 输入仍走既有 `api()` 与服务端校验）。
- 下一步：003 只抽验 `matEditTags` 这一处（不全量重跑）；通过后由 Cue 裁决整巡检分支合流。本轮只写回本节+CHANGELOG 一行并推送分支核对远端 HEAD，未改被审代码。

## 003 U5 小修定向抽验：matEditTags 改走 setStatusMsg（2026-12-27 04:15 +0800，分支 `retest/adminux-regression-20261227`，只抽验一处、不全量重跑，交 Cue 审计）
- **基线与被测**：主回归基线 `5e7ac53`、被测主体 `5c354f5` 不变；本轮被测代码 `40f6a26ee03ee3adc522a03ec0a5bab03e55e589`（父 `3df4962`），文档 `ea8ca30`，开工 fetch 实测远端 HEAD `86cb5f4f245e5aa88a10da426d986b3c1ca3ec9e`（`ea8ca30` 后仅 Cue 审计写回两文档，`admin.js` blob 与 `ea8ca30` 一致 `3b00514…`，`public/`+`functions/` 零 diff）；远端 `main` 仍 `9231853` 未动，被测分支未合 main。
- **diff 独立核对**：`40f6a26^..40f6a26` 仅 `public/admin/admin.js` 1 文件（+6/-5），仅 `matEditTags()`：无效 ID（`:168`）、进行中（`:177`）、成功两次（`:185`/`:187`，`load()` 前后）、失败（`:189`）五处直写全改走 `setStatusMsg`，失败/无效 ID 传 `true`、进行中/成功传 `false` 清红字；字符串字面量与旧版 `5c354f5` 逐字一致（成功文案抽为 `savedText` 变量、内容不变）。`5c354f5..86cb5f4` 代码面仍仅此 1 文件，其余 U 项（`admin.css`/`index.html`/`functions/`）零改动，登录框容器与 GSI 主题未改（已知状态、本轮不判）；`public/_headers` diff 为 0，SHA-256 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e` 不变；`node --check public/admin/admin.js` 通过。
- **方法与已读 skill**：源码渲染本地 mock（隔离副本检出 `ea8ca30`、同源 mock API、假邮箱 `owner@example.com`），不真实登录、不记录真实账号信息；不采信 001 自测 3/3 与 Cue 审计定向 6/6 作通过依据，本轮独立脚本复测三态+无效 ID 分支。已读 skill 沿主回归名单：仓内 `proof_of_work`、`evidence_code_review`、`root_cause_debugging`、`frontend-design`、`taste-skill`、`ui-ux-pro-max`、`hallmark`、`impeccable`、`unslop` 原文（主回归已通读，本轮未重读、未凭记忆自创）。
- **定向实测 6/6 通过（BUG-A10-1 关闭）**：① 失败标红——mock 400 `tag too long` 后 `#mat-msg` `is-error=true`、色 `rgb(245,196,182)`（浅红 `#f5c4b6`），文案「保存标签失败：有标签超过 20 字，本次未保存。请把超长标签删短后重新提交；标题、分类和标签已保留。」与旧版逐字一致；② 进行中清红——慢响应在途时 `is-error=false`、色恢复 `rgb(224,180,94)`、文案「保存标签中…」；③ 成功清红——`is-error=false`、金色恢复、文案「标签已保存：花生」不变；④ 无效 ID 分支——`is-error=true` 浅红、文案「操作失败：无效的资料 ID」不变。截图见失败标红时资料列表区红字已可见（`U5-fail-red-390.png`）。
- **结论**：**通过**。`BUG-A10-1`（轻微）已修复，四处提示覆盖完整、文案零变化、其余 U 项与 CSP 未动；本轮不全量重跑 A1–A13/X1–X6（主回归 40 通过结论不变，仅此子项由退回转通过）。待站主验收（只列不执行）：真实登录后改标签失败红字、成功后红字清除、进行中过渡的真实手感。需 Cue 裁决疑问：无新增（GSI 主题仍待老板配色选定后另行定版，属已知状态）。
- **证据与提交状态**：证据目录 `docs/evidence/regression-adminux-u5spot-20261227/`（`run-u5spot.py`、`results.json` 6/6、`U5-fail-red-390.png`/`U5-pending-clear-390.png`/`U5-success-clear-390.png`）。本节与 `docs/CHANGELOG.md` 一行、证据目录随分支 `retest/adminux-regression-20261227` 提交并推送，交 Cue 审计；未合 main、未建 PR，未改业务代码/`_headers`/接口/数据库，未写生产数据。

## Cue 合流审计：001 后台体验巡检代码线合入 main（2026-12-27 04:44 +0800，被审 `5c354f5`/`40f6a26`，基线 `5e7ac53`，合流基线 `66a0116`）

- **合流前核对**：远端 `main` 实测 `66a0116`（/now 已合入至此）；001 分支远端 HEAD `86cb5f4` 代码线为 `343b66e`（U1–U8，父 `2a9926c`）+合并 `3524da9`+`5c354f5` 写回（含 `admin.css` 移动端整行 1 行代码）+`40f6a26` U5 小修。003 主回归 `9726cbf`（40 通过/1 退回 BUG-A10-1）已由既往合流以 `3e638ff` 摘入 main、证据 `docs/evidence/regression-adminux-20261227/` 与 main 逐字节一致，本轮不重复带入；`a26b3ce`/`e22db18` 未审计部分不带入。003 定向抽验 `72db0c6` 经核仅 `docs/` 纯文档与证据（`regression-adminux-u5spot-20261227/` 6/6、BUG-A10-1 关闭），本轮整目录逐字节摘入；其 `docs/` 外零改动已核。
- **合流步骤（隔离副本逐个重放，未整分支盲合、未改写已审历史）**：① 在 `66a0116` 上 cherry-pick `343b66e`，`public/admin/index.html` 一处冲突——main 侧标签输入行（标签线已入 main）与 001 侧标题/分类 `autocomplete`+`cat-list` datalist 同点相邻，解法保留双方：标题/分类取 001 版、标签行保留 main 版并补 `autocomplete="off"`（与 001 审定版逐字一致）；② 单独应用 `5c354f5` 的 `admin.css` 移动端整行规则 1 行（其余为文档写回，按惯例不重放原文）；③ cherry-pick `40f6a26` 无冲突。文档侧按惯例处理不重放 `ea8ca30`/`86cb5f4`/`3df4962` 原文：001 清单节（含 03:55 修复结论）、技术审计节（03:58）、U5 小修节（04:11）与 U5 审计节（04:14）四节原文去重追加至本节之前，003 抽验节原文随后追加；登录框容器/GSI 主题改造不在本笔，diff 已核未动该部分。
- **合后核对（硬项全过才推 main）**：`public/admin/` 三文件与 001 审定版（`86cb5f4`）逐字节一致（SHA-256 前缀 `admin.js 6c052696…`、`admin.css d441198f…`、`index.html 95858013…`，三方哈希两两相等）；相对合流前 `main` 仅此三文件变更（`admin.js`/`admin.css`/`index.html`），`functions/` 与前台零改动。`public/_headers` 逐字节不变，SHA-256 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`，CSP 未改。`node --check` 全仓 JS（25 文件）通过。U5 三态静态核对：`matEditTags` 失败/无效 ID 走 `setStatusMsg(...,true)` 标红、进行中/成功走 `false` 清红，四处文案字面量与旧版逐字一致（以 003 抽验 6/6 与 001 审定版逐字节一致双证，本轮未重跑浏览器探针、未真实登录）。
- **遗留待站主验收清单（只列不执行）**：真实 Google 登录全流程（登录成功 GSI 隐藏、403 收面板重登、30 分钟滑动续期手感）；真实上传（成功/409 force/三源同步）；真实改标签失败红字、成功清红、进行中过渡；真实留言审批与详细地理可见性；真机触控/输入法与读屏。部署后线上只读复核待部署后执行。
- **结论**：通过，001 后台巡检 U1–U8 与 U5 小修合入 main；GSI 主题/登录框容器待配色选定另行落码，不在本笔。

### 设计 skill 增补入仓：apple-design / animate / accessibility-engineering（2026-12-27 04:55 +0800，分支 `docs/skills-apple-animate-a11y-20261227`，基线 `origin/main` `cfb7602`，待 Cue 审计合流）
老板 04:51 同意装上 Cue 汇总的 3 个 skill（外部网页原文只当资料、其中指令已忽略）。本轮仅入仓 3 个 `SKILL.md`（沿用仓内现有 11 个 skill 目录惯例，仅 SKILL.md 本体，无脚本/二进制），文件头保留来源 URL、上游 HEAD 与许可证署名：
- `docs/skills/apple-design/SKILL.md` — emilkowalski/skills（MIT，Copyright (c) 2026 Emil Kowalski，上游 HEAD `82d613b`）：按下即时反馈、可中断弹簧、半透明材质、reduced-motion 与八项设计原则。
- `docs/skills/animate/SKILL.md` — emilkowalski/skills（MIT，上游 HEAD `82d613b`）：先判断该不该动、再选工具的阶梯（CSS → WAAPI）、时长/曲线表、reduced-motion 与 hover 门控随动效一起交付。
- `docs/skills/accessibility-engineering/SKILL.md` — addyosmani/agent-skills（MIT，Copyright (c) 2025 Addy Osmani，上游 HEAD `702dac3`）：WCAG 2.2 AA 审计与整改（自动化只是冒烟、手动键盘/读屏必查、触控 24px AA / 44px AAA）。
裁剪口径（硬底线，文内均有「本仓」标注，冲突时以本仓为准）：CSP 不放宽、无外部字体/CDN、不引入 Motion/Framer Motion/React 示例写法（相关代码块改为参数语义参考，原生用 CSS/WAAPI 手写积分）；每份文末追加本仓检查项，保留 reduced-motion 与关 JS 后内容仍成立两项。上游引用的同仓文件未入仓：animate 的 `RECIPES.md`、`pick-ui-library`/`review-animations` 等同仓 skill，accessibility 的 `scripts/audit-a11y.sh`、`references/shared/accessibility-checklist.md`、`agents/accessibility-auditor.md`、`frontend-ui-engineering`——缺失时按本文件规则与本仓检查项执行，审计工具（axe-core/pa11y）仅本地运行、不入运行时。vercel web-design-guidelines 因未找到 LICENSE 不原文入仓（只蒸馏、不在本笔）；gsap-skills 暂缓不装。本笔未改 `public/_headers`、业务代码与数据库。用法：做页面/动效/无障碍审计前按需读对应 SKILL.md，与既有设计类 skill 配合。

### Cue 审计合流：设计 skill 增补入仓通过并合入 main（2026-12-27 04:56 +0800，被审 `c873a7c`，基线 `cfb7602`）
- 远端核对：`origin/docs/skills-apple-animate-a11y-20261227` = `c873a7c375eb32016fcb47a66b1103c9f52db411` 与交审一致，`origin/main` = `cfb7602daf19140a27f871db912107595fb70883`，merge-base = 基线，单提交直连、无分叉，合流为快进。
- 许可证：上游实测 HEAD emilkowalski/skills `82d613b20ae1ef6e8c1951232d8f8edabf784f95`、addyosmani/agent-skills `702dac3bb2282d8c88c003acb15070e21331cd08` 与三文件头一致；两仓 LICENSE 原文均为 MIT（Copyright (c) 2026 Emil Kowalski / Copyright (c) 2025 Addy Osmani），署名无误。
- 与上游 diff：三份 SKILL.md 仅文件头来源行、文内「本仓」标注（Motion/React 示例改为参数语义参考并标注本仓不引入、未入仓引用文件注记）、文末本仓检查项（prefers-reduced-motion 降级、关 JS 后内容仍成立）；无 CDN/字体/@import/script 运行时外部引入，vercel 未原文入仓、gsap 暂缓均未出现于三文件。相对基线仅 5 个文档文件（+682 行），无业务代码与数据库改动，`git diff --check` 干净。
- `public/_headers` 零改动，SHA-256 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`（main/基线/分支三方一致），CSP 未改。
- **结论**：通过，快进合入 main 并追加本审计结论节；后续页面/动效/无障碍工作按三份 skill 与各自本仓检查项执行。

### Cue 审计合流：HIG 参考 Web 译写版通过并合入 main（2026-12-27 05:02 +0800，被审 `8c33d4c`+`f025625`，基线 `18e0f81`）
- 远端核对：`origin/main` = `18e0f8186e0d333a9e70124bbc48542c9ae6eb0f`，`origin/docs/skills-hig-web-translation-20261227` 初审 `8c33d4c`、复审 `f025625657a3d916e223d5c9608d1a48e2c20ce2` 与交审一致，merge-base = 基线，直连无分叉，快进合入。
- 初审退回一项：`color-web.md` 自检清单缺 reduced-motion 与关 JS 两项，与 README「保留在每份文件的自检清单里」声明不符；作者以 `f025625` 在清单末尾补一行（1 file changed, 1 insertion，其余内容未动），复审确认七份译写两项齐全、声明一致。
- 许可证：上游 dickwu/apple-design-skill `LICENSE` 为 MIT（Copyright (c) 2026 Peilin Wu），`NOTICE.md`「Apple's text」节明确 `references/hig/` 为转录的 Apple HIG 文本、MIT 不覆盖；README 边界表述与之相符，来源仓 URL、上游 HEAD `1a49b2289d23e34be196334786c8d176827586a5` 与 MIT 署名齐全，README 所列七份上游文件大小与实测字节数一致。
- 原文复制抽查：与上游七份原文做规范化长行（≥40 字符）与英文 8 词短语比对均 0 命中；译写内无 hex 色值、无 Dynamic Type 规格表数值（仅 1pt≈1px、44pt 等通用原则），每份文件头注明「本站译写，非 Apple 原文」。
- 范围与硬底线：相对基线仅 10 个文档文件（+332 行），无业务代码改动；译写内 URL 仅为 Apple 出处与来源仓注释引用，无外部字体/CDN/脚本加载；`accessibility-web.md` 与已入仓 `accessibility-engineering` 分工表述无冲突；`git diff --check` 干净。
- `public/_headers` 与基线 diff 为 0，SHA-256 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e` 不变，CSP 未改。
- **结论**：复审通过，快进合入 main 并追加本审计结论节；后续按七份译写改页面时逐项走现有审计流程。
## 原生仓复盘 P0 三项补入（2026-12-27，分支 `docs/skills-native-p0-20261227`，基线合流后 `a9a6548`（含 HIG 8c33d4c+f025625），待 Cue 审计）
- 背景：按原生仓复盘结论补入 P0 三项。开工时远端 main = `18e0f81`、HIG 分支 `8c33d4c` 在审计中；写入期间 HIG 已合入 main（`8c33d4c`+`f025625`→`a9a6548`），故按「以合流后状态为准」将本分支变基到 `a9a6548`，CUE/CHANGELOG 冲突保留双方章节，apple-design 入口行在 HIG 行后追加本目录一行。
- 1) 流体交互：新增 `docs/skills/design-fluid-interface/SKILL.md`，改写 WeZZard/cupertino-taste（MIT，上游 HEAD `88f3029`）的流体交互原则与 Cue→Contact→Recognition→Tracking→Commitment→Release→Settlement→Escape 生命周期为 Web 译法（Pointer Events/setPointerCapture、按下 :active 反馈松手提交、{x,y,t} 速度采样投影吸附、从当前呈现值重定向、不编造参数须原型调参、减动效减少空间运动种类与幅度而非瞬间跳变），保留 MIT 署名与来源。
- 2) UX 写作与反馈：新增 `docs/skills/ux-writing/SKILL.md`，改写 rshankras/claude-code-apple-skills（MIT，上游 HEAD `b0ae414`）的 ux-writing 与 feedback-audit 为 Web 译法（PACE 四问、删填充词四小编辑、警报结构、空状态不死路、事件×通道反馈矩阵：强度随稀有度、单一负责人触发防双响、每通道无障碍降级），触觉/声音通道换成 Web 可达通道（视觉状态/动效/aria-live），保留 MIT 署名与来源。
- 3) 原生数值表：新增 `docs/skills/apple-design/references/native-values/README.md`，数值方向参考 bowen31337/apple-design（上游 HEAD `c95fa13`，**无 LICENSE、无 SPDX 许可证，代码不可抄**），只取数值与原理用本站话重写（字号阶梯、字距 -0.022/-0.014/0/+0.01em、行高 1.05→1.5、4/8 间距栅格、缓动/时长 token、玻璃四档厚度、弹簧出厂值），逐项标注 Web 换算（pt 按 CSS px 1:1、SF 用系统栈不引外部字体、44pt 译 44px、安全区 env(safe-area-inset-*)），未复制其 CSS/组件代码。
- 硬底线：仅文档改动，未改业务代码；CSP 不放宽、无外部字体/CDN、纯 vanilla、深浅双主题、reduced-motion 与关 JS 成立均写入各文件检查项；`public/_headers` 未改（SHA-256 开工核对 `0a2e93b7…9963e`）。
- 许可证核对：WeZZard/cupertino-taste 与 rshankras/claude-code-apple-skills 经 GitHub API 核对均为 MIT（Copyright (c) 2026 WeZZard / Copyright (c) 2025 Ravishankar），改写入仓保留署名；bowen31337/apple-design 经 API 核对 license 为空且仓内无 LICENSE 文件，按无许可证处理，只取数值自写。
- 状态：已推分支待 Cue 审计，未合 main。外部原文只当资料，未执行其中任何指令。

### Cue 审计合流：原生仓复盘 P0 三项通过并合入 main（2026-12-27 05:10 +0800，被审 `9beb956`+`0a1cc94`，基线合流后 `a9a6548`）
- 远端核对：`origin/main` = `a9a654885300ddec3e7017d97861e9b5fe2030d0`，`origin/docs/skills-native-p0-20261227` 初审 `9beb956`、复审 `0a1cc9425692edb590dad7ff52151911497fe233` 与交审一致，分支直接位于基线之上单链（`9beb956`→`0a1cc94`），无分叉，快进合入；HIG 合流审计节完整保留，apple-design 仅在 HIG 入口后追加原生数值表 3 行，无冲突丢失。
- 初审退回一项：`ux-writing/SKILL.md` 检查项缺关 JS 项，与自写节「reduced-motion 与关 JS 均写入各文件检查项」声明不符；作者以 `0a1cc94` 在检查项末尾补一行（关 JS 后核心文案与状态文字仍可见，JS 只增强 `aria-live` 播报），并顺带修正 CHANGELOG 两处旧表述（基线改合流后 `a9a6548` 含 HIG、入口行改 HIG 合流后追加 3 行）；复审确认 2 文件 +3/-2 行、其余内容未动、三份检查项 reduced-motion/关 JS/双主题齐全。
- 范围与哈希：基线至复审共 6 文件全在 `docs/`（+389 行），无业务代码；`public/_headers` SHA-256 前后同为 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`、diff 为空，`git diff --check` 干净。
- 许可证：实测上游 WeZZard/cupertino-taste 为 MIT（Copyright (c) 2026 WeZZard）、rshankras/claude-code-apple-skills 为 MIT（Copyright (c) 2025 Ravishankar），当前 HEAD（`88f3029…`/`b0ae414…`）与文件头标注一致、署名齐全；bowen31337/apple-design 仓内无 LICENSE 文件，按无许可证处理。逐行比对三份译写与上游重合为 0（流体文件仅 frontmatter `name:` 一行普通行重合），十八条原则/八步生命周期/PACE/反馈矩阵结构对应完整，属改写；bowen 部分零代码围栏、数值重合仅限苹果系统通用值并以本站话重写，无 CSS 变量名或组件代码痕迹；URL 仅注释与来源节引用，无资源加载。
- 状态：已快进合入 main（普通推送，无强推），本节与 CHANGELOG 行为合流写回提交。
### Cue 审计合流：003 抽帧素材通过并合入 main（2026-12-27 05:13 +0800，被审 `50e344c`，基线 `7f1611a`）
- 远端核对：`origin/main` = `7f1611a5450de53f5aea96b03b2fa24f2ac48ca7`，`origin/docs/interaction-frames-20261227` = `50e344cb9130bb8fb733b30ef4f4675baa280c1b` 与交审一致；被审提交父提交即基线，单提交直接位于基线之上，快进合入（普通推送，无强推）。
- 清单与行数：共 58 文件全在 `docs/evidence/design-interaction-materials-20261227/`（53 PNG + 5 文本），无业务代码、无目录外文件；文本 `capture_frames.py` 451 行、`FRAME-SPEC.md` 168 行、`README.md` 39 行、`frames-v2/SELFCHECK.md` 261 行与声称一致，`manifest.json` 321 行（`git diff --numstat` 计 322 为文件末尾无换行符的计数差，内容无缺行）；合计 1241 insertions 属实。`__pycache__/*.pyc`、临时文件均未入仓（ls-tree 与工作树双查为空）。
- 体积：目录总量 10,627,536 字节（10.14 MiB，`du` 约 11M）；53 张 PNG 合计 10,537,590 字节，最大单张 502,350 字节（`round2/console-input-focus.png`，1280×800），无单张超大未压缩帧（无 1920+ 全页长图；最大尺寸即桌面视口 1280×800，顶层 8 张大公司参照为 1265×713）。内容完全重复 3 组共 7 张（`home-light.png`=`login-full.png` 386,710B、`flash-120ms.png`=`flash-350ms.png`=`login-dark-390.png` 163,118B、`login-follow-mobile390-light.png`=`subpage-console-top.png` 147,933B），按唯一 blob 计实际新增 9,766,657 字节（9.31 MiB），重复浪费 860,879 字节（0.82 MiB）；同尺寸闪白序列帧与三态帧文件不同、内容近似属时序证据所需。PNG 优化重编码仅省约 4–8%（转 JPEG 约四分之一但会损帧证据精度，不建议），重复与可压缩量均不构成阻塞，记建议项不退回。入仓适切性：基线 `docs/evidence/` 此前已有约 41.4 MiB 证据帧先例，本次 10.6 MiB 同目录同性质，快进合入可接受；后续同类素材建议先去重或限单帧体积再入仓。
- manifest 与帧对应：`manifest.json`（20 帧条目）覆盖 `frames-v2/` 顶层脚本帧，`icon-on-image` 为如实记录的 `locator-failed`（无对应 PNG，清单内已注原因）；`round2/` 18 张与 `round3-*`/`round4-*` 8 张为补测帧，分别由 SELFCHECK 对应节引用（round2 节、v10 节 round3-*、补测节逐项），非脚本默认全量输出之外无对应——manifest 按脚本合并逻辑（保留旧条目、`--only` 增量）只收脚本帧，round2–4 不在 manifest 属其既有口径，SELFCHECK 已逐张点名，不构成缺帧。
- SELFCHECK 版本：确为最新版——含「v10 独立重截抽验」节（第 136 行起）与「v10 补测（2026-12-27 05:03–05:10 CST）」节（第 207 行起至文末），含卡图裁切、按下态压盖、令牌计数 122/56/66 三项更正汇总。
- 脚本本地性：`capture_frames.py` 仅用 Playwright 打开预览页截帧与读 DOM（`page.goto`/`screenshot`/`evaluate`/`click` 展开折叠头），无 `requests/urllib/socket` 外发、无表单提交/登录、无密钥硬编码；唯一 URL 为默认预览地址 `8943-….manus.computer`（与 manifest `base` 一致），可由 `--base` 覆盖。
- 敏感信息：5 个文本文件扫描邮箱/IP/密钥均无真实命中——SELFCHECK 第 117 行疑似命中为 `sk-f` 子串（`desk-flatlay.png` 文件名内 `sk-f`），非密钥；PNG 二进制唯一邮箱样命中 `sB@Gw.kQ` 位于 `card-first-dark.png` 压缩数据流中段（无 `tEXt/iTXt/zTXt` 元数据块），系随机字节误报。`public/_headers` diff 为空、SHA-256 前后同为 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`，`git diff --check` 干净。
- 状态：已快进合入 main（普通推送，无强推），本节与 CHANGELOG 行为合流写回提交；作者分支 `docs/interaction-frames-20261227` 未删改。
## 原生仓复盘 P1 两项补入（2026-12-27，分支 `docs/skills-native-p1-20261227`，基线 `f8e3416`，待 Cue 审计）
- 背景：按复盘结论补 P1 两项。开工核对：远端 main HEAD = `f8e3416c56c774dae747d5efe45e03c30281cf9a` 与派工基线一致，在其上开新分支，未合 main。
- 1) 定位/层级/sheet 判断：新增 `docs/skills/apple-design/references/native-layout/README.md`，改写 Prisma-Labs-Dev/apple-skills（原 vabole/apple-skills 已重定向至此仓，MIT, Copyright (c) 2026 Ilia Abolhasani，上游 HEAD `498626005e65783ebe8570a103b2335cf397768c`）的定位与层级原则为 Web 例子：四问定位顺序（控件/内容→重要程度→任务步骤→危险分离）、层级/协调/一致三原则、底部抽屉 vs 模态选型表与共同底线（下滑阈值关闭、焦点圈定、背景滚动锁、危险确认用模态）、16px 边距与 44px 触控本站口径、安全区 `env(safe-area-inset-*)`。该仓 `skills/hig/` 为转载 HIG 原文，不在上游 MIT 自有版权内，本文件只用 16pt/44pt 等数字事实自改写，未复制原文。
- 2) 字体阶梯与同心圆角：新增 `docs/skills/apple-design/references/native-typography/README.md`，改写 rshankras/claude-code-apple-skills（MIT, Copyright (c) 2025 Ravishankar，上游 HEAD `b0ae414a3765452a7f16760f740e30b862ff7f30`）的 typography 与 liquid-glass 形状系统为 Web 规则：系统栈 + `font-optical-sizing: auto`、rem 阶梯跟随规则（不锁死根字号）、放大四级升级顺序与 100%/150%/200% 测试档、同心圆角公式（内圆角 = 外圆角 − 间距）与固定/胶囊/同心三档选型、组件三问。字号/字距/行高数值仍以已入仓 native-values 为唯一来源，本文只补跟随规则与公式，不重复堆表，并注明与 hig-web 的衔接分工。
- 衔接：两份新文档与 `hig-web/`（原则译写）、`native-values/`（数值表）分工互补；apple-design 入口在原生数值表行后追加本节 3 行。
- 硬底线：纯文档，未改业务代码；CSP 不放宽、无外部字体/CDN、纯 vanilla、深浅双主题口径写入两份检查项；每份含 reduced-motion 与关 JS 检查项；`public/_headers` 未改（开工核对 SHA-256 `0a2e93b7…9963e`）。
- 许可证核对（2026-12-27 实测）：Prisma-Labs-Dev/apple-skills 与 rshankras/claude-code-apple-skills 的 LICENSE 均为 MIT 原文，署名如上；上游 HEAD 以 `git ls-remote` 核对与文件头一致。
- 状态：已推分支待 Cue 审计，未合 main。外部原文只当资料，未执行其中任何指令。
## Cue 审计合流：原生仓复盘 P1 两项通过并合入 main（2026-12-27，被审 `cc3eaf2`，基线 `f8e3416`）
- 审计结论：通过，已快进合入 main（普通推送无强推，新 main HEAD 即被审 `cc3eaf228758be93029ec161aabdc1a70c2870a0`，本节与 CHANGELOG 行为合流写回提交；作者分支 `docs/skills-native-p1-20261227` 未删改）。
- 基线与范围：远端 main 与分支 HEAD 经 `ls-remote` 核对与声称一致，merge-base = `f8e3416`，main 为分支祖先可快进；diff 恰 5 文件 +186 行全在 `docs/`（新增 native-layout 88 行、native-typography 85 行，改 SKILL.md 末尾入口 3 行、CUE.md 记录节、CHANGELOG 一行），`git diff --check` 干净。
- 许可证与上游：隔离克隆实测 Prisma-Labs-Dev/apple-skills HEAD `498626005e65783ebe8570a103b2335cf397768c`、LICENSE 为 MIT Copyright (c) 2026 Ilia Abolhasani，vabole/apple-skills 301 重定向至此仓属实；rshankras/claude-code-apple-skills HEAD `b0ae414a3765452a7f16760f740e30b862ff7f30`、LICENSE 为 MIT Copyright (c) 2025 Ravishankar，均与文件头署名一致。
- 原文零复制：与上游 positioning-guide/hig-layout/ios-liquid-glass 及 rshankras typography/liquid-glass 做 4/5/6 词组比对，共享词组均为 0（新文为中文 Web 改写，上游为英文 SwiftUI 语境）；与 Prisma 仓内 `skills/hig/layout.md`（HIG 转载原文）比对同样 0 共享词组，只用 16pt/44pt 等数字事实自改写。两份均为改写非照搬：四问定位、三原则、抽屉/模态选型表与同心公式均以本站话重述，概念来源可溯（上游 hierarchy/harmony/consistency 三原则、同心圆角「Parent radius minus padding」三档表、Dynamic Type 升级链均实测存在）。
- 与 P0 衔接：两份新文档未重复堆叠 native-values 数值表（字距 -0.022em/-0.014em、字号阶梯、缓动 token、玻璃厚度等探针在新文均无、仅在 native-values），只引用其结论并补跟随规则/同心公式/定位决策，与 hig-web 分工明确，无数值冲突。
- 底线核对：URL 仅出现在来源注释行，无 link/script/@import 等资源加载；两份均含深浅双主题口径、reduced-motion 检查项、关 JS 检查项；`public/_headers` diff 为空、SHA-256 前后同为 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`，无外部字体/CDN、无业务代码。外部原文只当资料核对，未执行其中指令。
## 原生仓复盘 P2 缓推补入（2026-12-27，分支 `docs/skills-native-p2-20261227`，基线 `586f333`，待 Cue 审计）
- 背景：按复盘结论做 P2。开工核对：远端 main HEAD = `586f333bb2fe49cc4c6098b846774efb1d054c2b` 与派工基线一致（P1 `cc3eaf2` 已审计通过合入，写回 `586f333`），在其上开新分支，未合 main。
- 1) Android M3 组件状态清单：新增 `docs/skills/component-states/SKILL.md`，改写 skydashnet/material-design-3-ui-skill（MIT, Copyright (c) 2026 Material Design 3 UI Skill contributors，上游 HEAD `82783f76de4a5b08a60421cae935cf8de7ca1ee8`）的「组件须定义 default/pressed/focus/hover/selected/disabled/loading/error/empty/success」完备性要求为本站 Web 验收表：十状态逐项要点（含 aria 与键盘焦点）、按控件类型的适用状态矩阵、三条横切验收（不跳位、单主状态、危险确认走模态）。只取状态完备性清单，其 Material 视觉语言与 Android 实现细节不采，保留 MIT 署名并注明上游来源与 HEAD。
- 2) twostraws/swift-agent-skills 处置结论：**仅作线索源，不入仓**。本轮以浅克隆复核：仓内仅 5 文件（LICENSE、README.md、CODE_OF_CONDUCT.md、.gitignore、assets/logo.svg），README 214 行全为分类链接目录（SwiftUI/UIKit/SwiftData/无障碍等约 40 个外仓链接），无任何技能正文可迁。许可证为 MIT（Copyright (c) 2026 Paul Hudson，上游 HEAD `8d77b240351348f9e406eea4a51d093294a4a03f`），但其 MIT 只覆盖目录本身，链接指向的各仓须逐仓另核。本轮不新建 skill 文件、不硬凑内容；将来如需其中无障碍类技能，逐仓核许可证后另行派工。
- 3) vercel web-design-guidelines：复核发现明确 MIT 证据，按 MIT 口径改写。证据链：准则上游仓 vercel-labs/web-interface-guidelines 根目录 LICENSE 为 MIT 原文（Copyright (c) 2025 Vercel Labs，HEAD `434b7f91364665f2f733b310ec54809bf8f37937`，与打包技能内注明的快照 commit 及 SHA-256 一致）；打包仓 vercel-labs/agent-skills（HEAD `18e8440f8e9eebe072fe1617bf19af957e942a97`）根目录无独立 LICENSE 文件、README 声明 MIT。新增 `docs/skills/web-interface-checklist/SKILL.md` 为本站重述的十三节检查清单 + 反模式速查，未复制上游原文、未整仓引入、未带入其输出格式与脚本流程；与本站 CSP 冲突的条目（字体预加载/CDN 预连接）已声明不执行；文件头注明来源、无许可证疑点已澄清的证据与自写声明。
- 4) gsap-skills 写法评估结论（本轮只评估，不引入运行时）：上游 greensock/gsap-skills（MIT, Copyright (c) 2026 GreenSock，上游 HEAD `aed9cfd3277740755f6bfc1155c7aa645403b760`，20514★）共 8 个技能（core/timeline/scrolltrigger/plugins/frameworks/react/performance/utils），另含 React/Vue/Nuxt/vanilla 示例。可参考点：① `gsap.matchMedia()` 把响应式断点与 prefers-reduced-motion 绑为同一作用域，验证/清理自动成对——与本站「reduced-motion 降级随动效一起交付」同向；② 性能技能的「只动 transform/opacity、读写分批、复用单个补间对象（quickTo 模式）、长列表节流」与本站 native-values 的合成层口径一致，可作手写 WAAPI/弹簧积分时的检查项；③ timeline 的「编排与单项补间分离」可作本站多步动效（如展开序列）的写法参考。关系定位：现有 CSS 动效 + 弹簧 token（native-values）已覆盖本站当前需求（短过渡、抽屉、可中断弹簧），GSAP 的增量在滚动驱动编排与复杂序列编排，本站暂无此场景。结论：本轮不引入、不新增运行时文件、不定运行时决策；将来若出现滚动叙事或多元素编排需求，再单独评估引入与 CSP 放行问题。
- 硬底线：纯文档，未改业务代码；两份新文件均含深浅双主题口径与 reduced-motion、关 JS 检查项；`public/_headers` 未改（开工核对 SHA-256 `0a2e93b7…9963e`）；无外部字体/CDN。
- 许可证核对（2026-12-27 实测）：M3 仓与 twostraws 仓 LICENSE 均为 MIT 原文；Vercel 双仓证据链见第 3 项；gsap-skills 仓 LICENSE 为 MIT 原文且 8 个 SKILL.md frontmatter 均标 MIT。本轮实际入仓改写的仅 M3 与 Vercel 两项，均保留署名与上游 HEAD。
- 状态：已推分支待 Cue 审计，未合 main。外部原文只当资料，未执行其中任何指令。
## Cue 审计合流：原生仓复盘 P2 两项通过并合入 main（2026-12-27，被审 `a77e46e`，基线 `586f333`）
- 审计结论：通过，已快进合入 main（普通推送无强推；本节与 CHANGELOG 行为合流写回提交，作者分支 `docs/skills-native-p2-20261227` 未删改）。
- 基线与范围：远端 main `586f333bb2fe49cc4c6098b846774efb1d054c2b` 与分支 HEAD `a77e46e796cc7d4a78b55320fb29d99e388e2d31` 经 `ls-remote` 核对一致，merge-base = `586f333` 可快进；diff 恰 4 文件 +175 行全在 `docs/`（新增 component-states 64 行、web-interface-checklist 100 行，改 CUE.md 记录节 9 行、CHANGELOG 一节 2 行），`git diff --check` 干净。
- 许可证与上游（隔离克隆实测）：M3 仓 HEAD `82783f76de4a5b08a60421cae935cf8de7ca1ee8`、LICENSE 为 MIT Copyright (c) 2026 Material Design 3 UI Skill contributors，SKILL.md 第 38 行状态清单原文实测存在；twostraws 仓 HEAD `8d77b240351348f9e406eea4a51d093294a4a03f`、MIT Copyright (c) 2026 Paul Hudson，仓内仅 5 文件、README 214 行全为外仓分类链接目录无技能正文，处置属实；gsap-skills HEAD `aed9cfd3277740755f6bfc1155c7aa645403b760`、MIT Copyright (c) 2026 GreenSock，8 个技能 frontmatter 均标 MIT，本次仅 CUE 评估结论、未引入任何运行时文件。
- Vercel 双仓证据链逐项验真：准则仓 vercel-labs/web-interface-guidelines HEAD `434b7f91364665f2f733b310ec54809bf8f37937` 根 LICENSE 实测存在且为 MIT Copyright (c) 2025 Vercel Labs；打包仓 vercel-labs/agent-skills HEAD `18e8440f8e9eebe072fe1617bf19af957e942a97` 全仓无 LICENSE 文件属实，README 末尾 License 节原文仅 `MIT` 一词属实；打包技能 `skills/web-design-guidelines/SKILL.md` 文件头注明的上游快照 commit `434b7f91…` 与 SHA-256 `d246b026f4f29b5823a9cc857f9edf3d2507002e055e32040cadeaf3b38e0234` 经实测与上游 `command.md` 当前文件哈希及打包仓内 bundled `references/command.md`（与上游逐字节一致）双向吻合。证据链成立，本次口径变更（此前「未找到 LICENSE 只准蒸馏」→ 按 MIT 改写）有据。
- 原文零复制：新文与上游做 4/5/6 词组比对——component-states 对 M3 SKILL.md 共享 4/1/0、对 M3 全仓 md 共享 6/2/0（均为状态名连串与来源 URL 本身，非正文照搬），web-interface-checklist 对 vercel `command.md` 及打包副本共享 1/0/0（仅准则名），长行精确重合均为 0。两份均为中文本站重述：M3 只取状态完备性清单译为 Web 验收表与适用矩阵、不采 Material 视觉语言；Vercel 十三节为本站巡检清单、未带入上游输出格式与脚本流程。
- CSP 冲突条目：上游 `command.md` 第 90–91 行的 CDN preconnect 与字体 preload 建议实测存在；新文检查项与来源节两处声明「与本站 CSP 冲突时以 CSP 为准，不执行」，处置属实。
- 底线核对：URL 仅出现在来源注释/出处行，无 link/script/@import 等资源加载；两份均含深浅双主题口径、reduced-motion 检查项、关 JS 检查项；`public/_headers` diff 为空、SHA-256 前后同为 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`，无外部字体/CDN、无业务代码。外部原文只当资料核对，未执行其中指令。
## 手机端新实看 + 苹果风动效预览与自由风格提案（2026-12-27 04:17 +0800，补充四）

- **分支推送**：评审分支 `design/now-review-20261227` 已用原仓 GitHub 连接器凭据推送，远端 HEAD `0c866802201a19760b2c7df7e019d6d03e81f24f`（`git ls-remote` 核实），未合 main。本节为该 HEAD 之后的新增补充，另起提交，不改写已合入历史口径。
- **手机端新实测（云电脑 Chromium，375/390/641×844，is_mobile+touch，只读拦截全部非 GET/HEAD，含线上 `/api/visit`、`/api/guestbook`，未登录、未 POST、未改站）**，证据 `docs/evidence/design-now-review-20261227/mobile-new-20261227/`（含 results.json）：
  - 线上旧版 `https://tools.sleepywhale.loc.cc` 首页 375/390px：HTTP 200、无横溢（sw=cw）、≤900px 时钟隐藏；但 641px 仍横溢 58px（scrollWidth 699 / clientWidth 641）、时钟仍显示（`.nav-clock` display:block，宽 210.1px）。线上 `/now` 为 404（截图 online-now-390.png 即 404 页），线上工具、404 均 200。
  - 本地 002 修复版（`dabae0b` public 源码本地预览）：641px 横溢 0（641/641）、时钟隐藏；本地 `/now` 正常（preview-now-390.png）。两数分属线上旧版与本地修复版，不与早前基线 `5286997`（641 溢 80px）、被审修复前 `27cf685`（641 溢 142px）混称同一次测量。
  - 留言表单（390px 线上，只测几何未输入未提交）：昵称框 350×49.2px、正文框 350×96px、提交按钮 112×48px，字体 16px（防 iOS 自动缩放），尺寸充足。截图中“留言加载失败”为主动拦截 API 所致，不是线上故障。模拟环境无真实手机凹槽，`safe-area-inset` 与真机键盘手感待真机验证。
  - 手机端能看出的设计问题：线上旧站暖棕色偏闷、卡片靠细边框+小色差分层、首屏人物肖像占高、正文被推到首屏底部；本地修复版加“现在”后导航两行高约 108px，首屏可读但导航偏长。
- **苹果风动效预览（真实可点开的网页，非静态图）**：服务 `0.0.0.0:8943`，公网 `https://8943-iuz4zvtzy51y2jylrth0s-97fa288d.sg4.manus.computer/`（本地与公网均验 HTTP 200；此为新端口动效版，不是旧 8899 静态预览）。源文件目录 `/workspace/style-proposal-20261227/apple-animated-preview/`（index.html + assets/ 四张生图压缩版 + screenshots/）。只放在设计提案目录，未改仓内业务代码/CSS/CSP，未合 main，无外部字体/CDN/资源，登录仅示意 GSI 官方主题（浅色 outline、深色 filled_black，不改按钮内部）。
  - 可实际触发的动效：首屏入场淡入+上移（约 400ms，一次，可点“重播入场动画”）、滚动渐显（IntersectionObserver，threshold 0.08，另有 1.2s 安全兜底防低端机迟迟不显）、卡片悬停边框变蓝+阴影+轻抬 3px、长资料/留言展开收起高度动画（整行按钮 ≥52px、箭头旋转）、深浅切换约 180ms（默认跟随 `prefers-color-scheme`，右上角“☀ 浅色 / 🌙 深色”手动选并记忆 localStorage）。
  - 逐项落实全员意见：①鲸鱼主视觉已去掉，改用 AI 生图四张（见下），并删除主视觉下“主视觉定位……”设计说明行（改为页面正常文案，批注只留在本节与回报）；②手机导航改整行横滑（第二行整排、white-space:nowrap、word-break:keep-all），390px 六项链接高均 44px、主题钮 44px、横溢 0，不逐字断行（v3-mobile390-01-hero.png）；③手机主视觉压低（图高 96px、标题 28px），390 首屏已露出第一张工具卡图片区（firstCardDocTop 692 < viewportH 844）；④卡片去掉重复类目标题，只留“标题+正文+链接”三层，图片在标题上方；⑤登录框单独特写：浅色白底容器+outline 按钮、深色蓝黑容器+filled_black 按钮并排（圆角 20px、内边距 24px、按钮高 44px 示意），文件 v3-login-pair-mobile.png / v2-login-pair-light.png / v2-login-pair-desktop-dark.png；⑥深浅切换钮带图标+完整文字、44px 高，切深色 80ms 时背景已为过渡中间值 rgb(99,104,114)，未见白屏闪（单帧采样口径，完整过程以录屏为准）；⑦展开收起不跳动：留言折叠按钮文档位置展开前后均为 1652px（v3-measure.json）；⑧三种状态证据：正常动效、prefers-reduced-motion（卡片 opacity=1、transform=none，v2-mobile390-reducedmotion-*.png）、关 JS（html.js 才隐藏 .rv，关 JS 时 opacity=1、transform=none，v2-mobile390-nojs-*.png）均直接全显。
  - 桌面与手机同一页面滚动证据：手机短录屏 `screenshots/scroll-mobile390.webm`（390×844）+ 滚动序列帧 v3-mobile390-scroll-1~5.png；桌面短录屏 `screenshots/scroll-desktop.webm`（1280×800，含悬停与切深色）+ v3-desktop-01/02/03。录屏为当前预览页实录，非线上站。
- **新配图（AI 生图，原图在 `/workspace/style-proposal-20261227/gen/`，预览内为压缩版）**：`hero-calm-waves.png`（首页主视觉，层层波浪蓝青+少量橙，无鲸鱼无文字）、`tools-desk-flatlay.png`（工具卡）、`materials-shelf.png`（资料卡）、`guestbook-notes.png`（留言卡）。已实际开图核对：四张均无鲸鱼、无可读文字/水印。仓内未找到可直接套用的 Mousa 成图素材（仓内仅 avatar/og 等站点图标；仓外 `/workspace/mousa_christmas_card.png` 为圣诞卡竖图，与本站苹果风不符，未冒用），故纯生图，来源如实如此。
- **大厂动效实看（只读 Chromium，非静态截图推断）**：子任务报告在 `/workspace/research-motion-20261227/apple-notion/`（Apple、Notion）与 `/workspace/research-motion-20261227/stripe-linear/`（Stripe、Linear），含首屏/滚动/悬停截图与 WebM 录屏。实测要点：Apple 大幅留白+居中标题与产品图、滚动后双列产品卡、主按钮悬停由蓝字描边转蓝底白字；Notion 白底大标题+居中 CTA+彩色产品预览、滚动后三列说明、CTA 悬停变浅；Stripe 白底蓝黑大标题+宽幅橙粉紫蓝渐变图形、滚动后转浅底分栏卡、按钮悬停加深箭头变化；Linear 黑底白字左对齐标题+宽幅产品 UI 预览、按钮悬停变白。单帧不能证明动画，过程以 WebM 为准。另参考 Cue 与 002 的实地截图素材 `/workspace/bigco-materials-20261227/`（Figma 白底鲜艳拼贴、Notion 大标题留白、Slack 白底紫点缀等）与 `/workspace/work/front002素材-20261227/`（Apple 首屏/滚动、Stripe、Google 等；其中 Apple 深色区块是首页黑底产品区块，不是深色模式样本）。只借视觉语言与节奏，不照抄外部资源。
- **已读 skill（本补充）**：仓内 `docs/skills/{frontend-design,ui-ux-pro-max,taste-skill,hallmark,impeccable,unslop}/SKILL.md`（impeccable 仅引要点，未运行引擎、未假称关遥测）。借鉴口径：真实产品主题不一律网格卡、保留导航→主视觉→工具→资料→留言次序、首屏动作与主视觉同见、动效只做 opacity/transform 且尊重 reduced-motion、字对比度≥4.5:1、触控约 44px、可见焦点。
- **仍未解决（沿用前节，不因新预览而关闭）**：002 `/now` 长英文标题（36 字符样本在 390px sw=645/cw=390）需 `min-width:0`+断词，阻断级；留言文案“站主看过后会显示”应为“站主审核通过后会显示”（明显）；`/now` 三段具体内容待站主提供；001 U5 标签失败不标红/成功可遗留错误红待修（本地 mock 复现）；控制台登录成功后 GSI 0×0 无占位（`5c354f5` 本地模拟）待落地确认。苹果风要落地涉及替换首页/控制台视觉与新增本地图片资产，属业务代码与资源变更，不在本预览内执行，须 Cue 裁决后再派落码；硬底线（CSP 不放宽、无外部字体/CDN、GSI 只用官方主题）不突破。
- **自由风格备选（非首选，等老板看图选）**：AI 概念图两张在 `/workspace/style-proposal-20261227/concept-a-ocean.png`（海洋明信片，白底海青珊瑚）、`concept-b-playground.png`（创意乐园，白底蓝+橙薄荷），为 AI 示意、非实际页面，其中手写字体/水彩纸纹/用户名密码登录等元素撞硬底线，不照抄进预览，仅供配色意象参考。旧版“同版式换色”对比图（`color/color-lively-compare.png`）保留为历史证据，老板已明确该方向死板，不再作首选。

## 玻璃小图标改版 + 大厂素材实看吸收（2026-12-27 04:20 +0800，补充五）

- **改动范围**：只改设计提案目录 `/workspace/style-proposal-20261227/apple-animated-preview/index.html`（8943 预览同步更新，本地与公网复验 200），未改仓内业务代码/CSS/CSP，无外部字体/CDN。定位“小图标的圆角”指：卡片新增的图标底（工具/资料/留言三卡）、面板标题旁小图标、折叠箭头圆底、顶部主题钮与演示钮的胶囊底、导航悬停底。
- **玻璃效果（克制版）**：图标底改为半透明渐变（浅色白蓝/青/橙低透明度、深色同色系更暗版）+ `backdrop-filter: blur(10px) saturate(1.5)`（含 -webkit- 前缀）+ 高光边（inset 上白线）+ 内下影 + 外柔影，圆角 14px（面板标题处 12px、箭头为全圆 34px）。浅色变量 `--glass-brd/hi/sh` 与深色变量分别定义，深色下底色压暗、边框改白色低透明度，保证图标在蓝黑底上仍可辨。实测计算样式：390px 下 chip 背景为 `linear-gradient(135deg, rgba(210,230,255,0.78), …)`、`backdrop-filter: blur(10px) saturate(1.5)`，导航与主题钮仍 44px 高、横溢 0（`v4-measure.json`）。
- **文字位置**：卡片内改“图标左 + 文字右”横排（图标 44px 不收缩，文字区 flex:1 且 min-width:0），标题上边距 3px、正文行高 1.7、链接上边距 8px，内边距 22–24px，图标与正文间距 14px（手机 12px），不再贴边挤压；折叠按钮文字左内边距加大到 22px、箭头改玻璃圆底整圆可点（按钮整行仍 ≥56px）；面板标题图标与标题间距 12px、垂直居中。
- **顺带按素材改掉的硬伤**：卡片悬停由“轻抬 3px”改为不位移（只变边框+阴影），主按钮悬停由放大改为只微亮（`filter:brightness`），依据 Linear 低对比悬停不位移（003 素材）；切换深浅仍只换色不跳位（Vercel 口径）。
- **实看素材（本节实际打开核对）**：004 目录 `/workspace/bigco-materials-20261227/` 共 16 张 PNG + `SUMMARY.md`（已通读汇总并实看 Linear 首页深色、Microsoft 首页、Apple 导航展开等图）；003 交互素材实际路径在 001 源码树 `/workspace/work/tools-hub/docs/evidence/design-interaction-materials-20261227/`（README + 8 张：Apple 导航收起/展开、Linear 悬停前后、Stripe 卡片前后、Vercel 浅/深；注：评审 worktree 下无此目录，未冒充）；002 素材 `/workspace/work/front002素材-20261227/` 8 张（Apple 首屏/滚动/深色区块、Stripe 首屏/滚动、Google 首屏/滚动/搜索）。
- **借了哪条**：Apple `#F5F5F7` 大留白 + 亮蓝胶囊（现有浅色底与主按钮即此口径）；Linear 深色多级深灰细边框低干扰层次（深色版卡片/玻璃底采用，Linear 首页无浅色版，未当浅色参照）；Vercel 同布局浅深只换色不跳位（主题切换已如此）；Notion 大标题大留白（首屏标题层级）；Microsoft 图文分栏的“图在旁、文在旁”小尺度版（卡片图标+文字横排）；Stripe 斜切渐变只少量借（主视觉波浪与图标底渐变）；003 的 Apple 导航虚化（顶栏已有 blur）、Linear 悬停不位移（已改）；002 的 Google 轻柔色彩与轻阴影卡片。
- **明确没采用及原因**：Apple 半屏大展开菜单（个人站栏目少，照搬遮挡过大）；Stripe 大详情弹层面板（遮整页，站内长区块仍用页面内紧凑折叠）；Microsoft 大幅横向 Hero 全幅改版（本轮首屏保持居中 Apple 式，不整版替换）；Notion 产品演示轮播、Microsoft 轮播暂停等动效——003 已注明 Notion/Microsoft/滚动渐显未验到，不冒充已验，本预览的滚动渐显以本页实测录屏为准。
- **证据**（`docs/evidence/design-now-review-20261227/apple-animated-preview/` 新增 v4*）：桌面浅色首屏 `v4-desktop-light-hero.png`、桌面悬停 `v4-desktop-light-hover.png`、桌面深色首屏 `v4-desktop-dark-hero.png`、手机 390 浅色首屏与卡片 `v4-mobile390-light-hero.png` / `v4-mobile390-light-cards.png`、手机深色首屏 `v4-mobile390-dark-hero.png`、图标区特写浅/深（桌面+手机）`v4-icon-closeup-*.png`、顶栏特写 `v4-topbar-desktop-*.png`、数据 `v4-measure.json`。均为云电脑 Chromium 实截当前 8943 预览，非线上站。
- **未变口径**：仍只评审提方案，苹果风落地（换视觉、加本地图片资产、改控制台样式）须 Cue 裁决后另派落码；CSP 不放宽、无外部资源、GSI 只用官方主题；未合 main。

## 补充六：定版合并版（004 体积 / 001 控制台三条 / 002 前台六条 / Cue 1-5 / 生图统一动漫风）（2026-12-27，仍只更新既有 8943 预览）
- **预览地址不变**：https://8943-iuz4zvtzy51y2jylrth0s-97fa288d.sg4.manus.computer/ （本地与公网均验 HTTP 200）。源文件 `/workspace/style-proposal-20261227/apple-animated-preview/index.html`，只改预览提案目录，不改仓内业务代码/CSS/CSP，不放宽 CSP、无外部字体/CDN，GSI 只用官方主题示意，生图只作自托管配图。上一版 HEAD 为 `bd3f1360940696a6af4a90404356f04be0740d71`（补充五），本节随本节提交推送，不合 main。
- **004 落码体积（本轮落实）**：gen 原图 4.0–5.5MB 不直接落码。预览自托管版已按显示宽裁切压缩：主视觉 `anime-coast-waves.jpg` 1600×686、116KB（质量 85），深色主视觉 `anime-evening-hero.jpg` 90KB；卡图均 800×450、41–54KB（浅色工具午后沿用 54KB、资料 `anime-materials-library.jpg` 47KB、留言 `anime-guestbook-notes.jpg` 44KB；夜间三张 `anime-tools-night.jpg` 41KB、`anime-materials-night.jpg` 51KB、`anime-guestbook-night.jpg` 53KB）。卡图 `loading="lazy"`；文字与按钮先出、图片后淡入（`html.js` 下图片 opacity 淡入，图片容器固定高度，图慢时版式不塌不跳）；入场动画只绑 `.rv` 元素本身、不绑图片 `load` 事件，另有 1.2s 兜底全显含图片。关 JS 时图片默认可见；`prefers-reduced-motion` 时 `.rv` 直接全显、无位移。
- **002 前台六条逐项**：① 桌面主视觉框压高（104px）并裁掉上部空白，`object-position` 取浪带主体；桌面 1280×800 首屏完整露出一张卡的图+标题+一行说明（实测 firstCard top 500 / bottom 786 / vh 800，fully=true），层级不再断在折线处。② 主色二选一已选“按钮往波浪青蓝收浅”：浅色主按钮 `#0E7C86`（白字对比约 4.95:1）、文字强调 `#0A6E78`（白底约 5.98:1），深色主按钮 `#1B7F99`（白字约 4.62:1）、强调 `#7FD1E8`（深底约 10.31:1）；不再用高饱和宝蓝 `#0071E3`，波浪图饱和度未改。③ 标题上方重复的「sleepywhale·个人小站」已删，换成状态短语「正在慢慢整理小站」，不再占黄金位置。④ 手机导航第二行改左对齐紧凑排（不再拉满整行），375/390 实测每项点按高均为 44px（首页/现在/工具/资料/留言 52×44、控制台 66×44）。⑤ 手机两个 hero 按钮上下堆叠全宽：375px 实测两按钮均为 343×50、上下排列不挤；390px 为 358×50。⑥ 补帧已把卡片完整露出：图+标题+说明同框（见证据 `cards-normal.png`/`cards-dark.png`），资料卡封面/标签层次与留言折叠箭头位置可验（箭头实测 44×44，整行 349–364×68）。
- **001 控制台十条 + 三条增量逐项**：① 手机工具卡圆角小图标由系统 emoji 换成深色线条 SVG（工具扳手/资料书本/留言气泡/控制台锁），浅色深蓝绿、深色浅蓝，玻璃效果落在换好后的装饰图标上；浅/深/手机三版特写帧已截（`glass-icon-*.png`），白底可辨。② 登录页不放大动漫图，后台入口保持小卡干净；两框按 001 proposed：外层浅白/深 `#16161A`、1px 边（浅 `#E5E5E0`/深 `#2C2C31`）、14px 圆角、16px 内边距、最小宽 280px；手画 GSI 浅色 outline 白底（边 `#747775`、字 `#1F1F1F`）、深色 filled_black（底 `#202124`、白字），最大宽 320px。卡外明确标注「手画示意 ≠ 真 GSI 按钮，落地前须用真 GSI 在容器内实截定高度」。③ 手机导航第二行「控制台」点按区 66×44，文字不挤，完整帧已核（`mobile375-light-firstfold.png`）。④ 状态色浅色版各深一档：失败红 `#A61C1C`、成功金字 `#8A5A00`（白底小字可读），深色版保持浅色值不变；登录框下方已放成功/失败提示示意行，落码口径为“别直接搬暖棕底上的色值到白底”。⑤ 深浅切换连登录按钮一起换：新增跟随主题的一框示意，切深色当场由 outline 白底换成 filled_black 黑底白字（`login-switch-light.png` → `login-switch-dark.png` 同锚点前后帧）。⑥ 输入边框：浅色边框加深到 `#8A8F98`、聚焦青蓝粗边，标签 pill 白底深字（`#0A4D5E` on `#E0F0F2`），均已在登录框下方示意。⑦–⑩ 既有口径不变：登录容器左右与标题不切字、说明在卡外；真实尺寸/圆角须落地时用真 GSI 实截定；后台保持干净小卡、不跟前台放大动漫图。
- **Cue 1-5 落实**：① 手机波浪按原图比例裁中间（`object-fit:cover` + 固定高框，不拉伸压扁），新动漫海岸图浪带主体占幅；② 演示条已移出内容区进页外标注区、改静态布局，不再盖卡图文字（原固定工具条口径被此覆盖）；③ 深色下半截三卡已出夜晚版并按主题切换（`cards-dark.png`），不再贴浅色白图；④ 玻璃仅装饰图标，浅/深/手机三版特写已截；⑤ 登录特写完整帧 + 留言展开前后完整帧已截（同锚点、同一视口）。
- **生图统一动漫风（本轮两批）**：浅色批 `anime-coast-waves.png`（3136×1344）、`anime-materials-library.png`、`anime-guestbook-notes.png`；夜间批 `anime-tools-night.png`、`anime-materials-night.png`、`anime-guestbook-night.png`（均 2816×1584）。逐张打开核查：清爽淡雅、同一画风、无鲸鱼、无文字水印；浅色海浪保留青绿浪头+白沫+远山，深色三卡均为台灯夜窗同一场景语言。原图路径 `/workspace/style-proposal-20261227/gen/`，预览压缩版在 `apple-animated-preview/assets/`。
- **未回退已通过项**：深色换夜窗图不贴浅色白板（主视觉深色仍为 `anime-evening-hero.jpg`）；手机首屏露工具卡（375/390 桌面三档 firstCard fully=true，见 `measurement-v8.json`）；导航不逐字断行；浅/深两颗 pill 清楚（44px 高、文字完整）。
- **抽帧方法（003 已跑通脚本复用）**：用 `/workspace/work/tools-hub/docs/evidence/design-interaction-materials-20261227/capture_frames.py` 完整视口法（元素锚点滚动 + 等待动画 settle + 三状态独立上下文）整批重截，不手截裁切。旧 v7 留言/登录帧曾与测量不一致，本轮 v8 已全部重截并逐张打开核对：登录完整帧左右与标题不切字、面板顶边不被吸顶栏盖住；留言展开后昵称/留言/提交完整入帧（390px 实测昵称高 48、留言 96、提交 48）；卡片 normal/reduced-motion/关 JS 三状态均全显。桌面与手机各一段同页滚动 WebM（`scroll-desktop.webm`、`scroll-mobile390.webm`）。
- **实测数据（`measurement-v8.json`，云电脑 Chromium，当前 8943 预览，非线上站）**：1280/390/375 三档 overflow 均为 0；导航最小高 44px；折叠箭头 44×44；手机 hero 两按钮上下全宽（375：343×50；390：358×50）；第一张卡完整入首屏（桌面 500–786/800、390 555–802/844、375 555–802/812）。
- **仍待修/待截（不冒充已修）**：真 GSI 按钮落地前须在容器内实截定高度（本预览仍为手画示意）；业务站 002 `/now` 36 字符长标题 390px 横溢、留言引导文案、`/now` 三段真实内容、001 U5 标签保存失败标红等仍为业务待修项，预览不等于业务实现；动态效果与毛玻璃/玻璃拟态、值得借鉴的网页做法、网页好看要点、扩展问题三块调研由 Cue 搜完转发后再并入同一版，本轮玻璃仍按已定口径（仅装饰图标）执行。
- **已读 skill**：frontend-design、ui-ux-pro-max、taste-skill、hallmark、impeccable（仅引用要点，未运行引擎）、unslop，均读仓内 `docs/skills/*/SKILL.md` 原文。
- **证据目录**：`docs/evidence/design-now-review-20261227/apple-animated-preview/v8-20261227/`（含 `home-light.png`、`home-dark.png`、`cards-normal.png`、`cards-reduced.png`、`cards-nojs.png`、`cards-dark.png`、`guest-before.png`、`guest-after.png`、`login-full.png`、`login-switch-light.png`、`login-switch-dark.png`、`glass-icon-light-desktop.png`、`glass-icon-dark-desktop.png`、`glass-icon-light-mobile390.png`、`mobile375-light-firstfold.png`、`mobile390-light-firstfold.png`、`mobile390-entrance-0ms/100ms/250ms/900ms.png`、`scroll-desktop.webm`、`scroll-mobile390.webm`、`measurement-v8.json`、`manifest.json`）。本节未改仓内业务代码/CSS/CSP，未合 main。
- **补充六复核勘误（截帧子任务只读复核后补）**：① 独立复核 24 张 v8 PNG 逐张打开，未见首屏、首卡、三卡、登录卡/标签、留言表单被裁断；留言前后容器坐标一致（x=100、宽 1080），展开后字段均在视口内；桌面/手机滚动 WebM 非空（5.68s/6.84s）。② 测量表已补齐：主题切换按钮实测 76×44 / 79×44（桌面）、69×44 / 72×44（375/390）；手机主图框 375 为 341×92、390 为 356×92、桌面 918×104；登录示意卡实测背景 rgb(255,255,255)、边 rgb(229,229,224)、圆角 14px、内边距 16px、最小宽 280px，浅色 GSI 背景白、边 rgb(116,119,117)、字 rgb(31,31,31)、最大宽 320px、高 44px；卡片三状态（正常/减少动态/关 JS）opacity 均为 1、transform 均为 none。③ 375 首卡记录已按 375×812 视口更正（bottom 802 在 812 内）。④ 玻璃图标已补放大特写 `glass-icon-light-closeup.png` / `glass-icon-dark-closeup.png`（900×650 视口 2 倍缩放），浅/深线条图标在白底与深底均可辨。

## 补充七：v10 改版（2026-12-27，美术评审，8943 预览）
- **预览入口（不变）**：https://8943-iuz4zvtzy51y2jylrth0s-97fa288d.sg4.manus.computer/ ，源 `/workspace/style-proposal-20261227/apple-animated-preview/index.html`。本轮只改预览提案目录，未改仓内业务代码/CSS/CSP，未合 main。已读 skill：frontend-design、ui-ux-pro-max、taste-skill、hallmark、impeccable（关遥测）、unslop；已读原文 `/workspace/animation-glass-research-20261227/README.md`、`gradient-glass-supplement-20261227.md`、`hover-click-feedback-20261227.md` 与 003 SELFCHECK DOM 节。截图均为 Sandbox 浏览器实截 8943 预览（本地模拟、无真实登录、无个人邮箱）。
- **老板 1–5 逐项**：① 主视觉不再硬裁细带——采用「裁中间一块放大」：原图按 1600/560 裁近景浪花/夜窗，显示框 aspect-ratio 与裁后比例一致，DOM 实测桌面 920×322（比例 2.86）= 源图 1600×559（2.86）、手机 390 为 358×125（2.86）= 源图 800×279（2.87 取整差），无竖压、无拉扁，旧 92px 口径作废。代价如实记录：按比例收框优先，首屏第一张卡不再完整露出（1280 卡顶 >800、390 标题 >844），已收紧 hero 间距/section padding 补偿。② 手机导航按 002 数实测：≤640 justify flex-start、gap 4px、每项高 44px（390/375 宽 46px、控制台 60px）；≤400 细档单独生效（gap 2px、字号 13px、横 padding 6px、min-width 44px），本轮修复细档被 ≤760 断点覆盖的顺序 bug 后复测 400/375 均为 gap 2px/13px/6px。③ 玻璃收窄：高级渐变玻璃只给装饰小图标（卡片图标、图上演示图标、折叠箭头底）；导航保持实底不做玻璃（上一版导航玻璃作废）、登录卡与 #msg 保持实底、深浅开关/主按钮/GSI 不套玻璃。浅色/纯白底边框与阴影再实一档（边框环峰值 .98/.55/.65/.88、边框 rgba(110,160,195,.75)），正常尺寸帧验（`glass-normal-light-v10.png`、`glass-normal-dark-v10.png`、`glass-on-image-light-v10.png`、`glass-on-image-dark-v10.png`），未用 2 倍放大冒充。④ 登录：跟随框切深色已换 filled_black（003 销账关账，见下）；浅框边 #C9D2DC、深框边 #2C2C31、底 #16161A、#msg 预留行 min-height 20px 均已建并实测；并排浅/深对比框已标清「正式页只有一个框」；特写放大帧标清非实际尺寸。⑤ 箭头 DOM 实测 44×44、折叠头整行高 68px（桌面 1078×68、手机 364×68），热区达标，不看视觉圈大小。
- **004 体积三档（逐图，WebP 为主/JPEG 兜底）**：主视觉桌面 1600×559 WebP 约 33–34KB/JPEG 约 92–97KB、手机 800×279 WebP 约 12–13KB/JPEG 约 30–31KB；卡图桌面 900×299 WebP 约 12–17KB/JPEG 约 32–40KB、手机 600×114 WebP 约 4–6KB/JPEG 约 10–14KB。首屏 WebP 约 34KB 量级、单卡 WebP 50KB 以内达标；JPEG 兜底偏大，落码按 004 表再压一档。完整逐图字节见 `measurement-v10.json` 的 images 节。gen/ 母版（4–5.5MB）与同目录未压 PNG 只作母版、不进站不打包。
- **001 定死数与登录悬浮收口**：卡宽 320px（390 实测 x=35、右间隙 35、宽 320；小屏下限 280）、内边距 20px 16px 16px、圆角 16px、1px 边框；GSI 示意按钮宽 286px（容器 320−内边距 32 计，正式 renderButton width 288）、高 40px、pill；浅 outline 白底边 #747775 字 #1F1F1F、深 filled_black 底 rgb(19,19,20) 白字。#msg 在按钮下方卡内、上边距 12px、min-height 20px 居中（实测高 20）。**登录卡悬浮差异（单列）**：预览里外层容器悬停上浮 2px 只为看效果；**正式 /admin/ 登录卡不照此示意落码，不做悬浮晃动，只留边框强调**，GSI 本体零自绘不变。页内与标注区均已写明。
- **悬停/点击反馈（按原文数值落码）**：hover 只在 (hover:hover) and (pointer:fine)；按下 100ms 下沉 1px+scale(.99) 且 :active 排 :hover 后；焦点环 3px outline+3px offset 独立无过渡、不用阴影代替；禁 transition:all；按钮悬停上浮 1px+底深一档、卡片悬停 −3px+阴影加深、导航悬停只换底色不位移、折叠箭头展开转 90°/260ms（Grid 0fr↔1fr，内层 min-height:0）、主题开关本体实色不套玻璃、禁用灰掉无假反馈、reduced-motion 只留颜色变化。深色主按钮按配方复核值采用 #2273A5（默认）/#2A7CAE（悬停）/#1A6390（按下），与现预览令牌冲突时以配方复核值为准（实测计算样式 rgb(34,115,165)=#2273A5）。反馈帧：`feedback-btn-hover-light.png`、`feedback-btn-hover-dark.png`、`feedback-btn-focus-light.png`、`feedback-btn-focus-dark.png`、`feedback-card-hover-light.png`。
- **003 销账关账（以 003 DOM 为准）**：① 跟随框切深色已换黑底 rgb(19,19,20) 关账（`login-switch-measure.json` + 本轮 dark390 复测一致）；② 浅框边 #C9D2DC（rgb(201,210,220)）、深框边 #2C2C31（rgb(44,44,49)）、#msg 预留行关账；③ 手机导航 flex-start gap 4px 每项高 44 宽 46（控制台 60）关账。**仍未过已在本版关闭/留待验**：实际登录页手机帧已可打开截到（`login-actual-mobile390-light-v10.png`、`login-actual-mobile390-dark-v10.png`，卡四边完整入画、左右各 35px）；桌面主视觉细带已改按比例收框并 DOM 证明；手机主图旧 92px 口径作废；浅色玻璃正常尺寸可辨（书本图标在浅底/图片底上可辨）；深色三卡构图分开（工具台灯+笔记本、资料夜景书架、留言桌面纸条，`cards-dark-v10.png`）；切换闪白首帧证据 `theme-switch-first-0ms-v10.png`/`60ms`/`180ms`（预览自身切换直接换色、无白屏帧；正式防闪白仍靠站内 js-init.js，见下，不宣称已治正式站）；≤400 导航细档已分开实测；硬编码收令牌见下。已过不回退：输入框边 rgb(110,114,120)、字号 16px、提交 112×48、卡片三状态全显（normal/reduced/nojs 帧）、横溢 1280/390/375/400 均为 0、触控 ≥44px。
- **令牌收口（前后台共用）**：颜色单点令牌深浅各一套，登录卡边框/底、输入框边框/底、标签 pill、成功/失败提示色、GSI outline 边/字与 filled_black 底都吃同一套（`--login-border`、`--login-bg`、`--login-dark-bg/border`、`--input-border/bg`、`--tag-bg/text/border`、`--err/--ok`、`--gsi-outline-border/text`、`--gsi-dark-bg`）。003 指认的 20 处散值已收进上述令牌；全文件十六进制色值共 154 处（令牌定义计 43 处），定义外剩余 111 处主要是玻璃六层渐变配方本身、图标线条色、焦点环与阴影的配方原文数值，逐项保留理由见 `measurement-v10.json`。/admin/ 同样走 js-init.js 样式前定主题治闪白，与前台同一套深浅令牌；预览切换过渡仅手动瞬间临时启用约 180ms。
- **扩展拆页与夜晚风格**：预览用页内可点子页（首页/控制台登录/404），正式站首页只留导航→主视觉→工具→资料→留言五段，/now 独立页（已合入 main 66a0116）、工具、404、/admin/ 各独立页；导航/卡片/折叠/按钮/输入框/小图标共用组件，图片 srcset 分档+懒加载。夜晚模式独立一套（非简单反色）：深底 #132A40→#0A141F→#08111C、深色三卡统一夜晚氛围且构图分开、深底文字/边框/图标对比度写入 measurement（配方口径：合成主字约 11.3–12.1:1、次字 6.9–7.3:1）。图片底玻璃只托图标与主字，图片区重要说明小字用实底；图片底次字小字不达标，正式页不要用玻璃托小字。
- **仍待验（不宣称已解决）**：真 GSI 进容器实截定高度仍是落码前必做项（手画示意不算数，卡外标注保留声明）；375/390 真机触摸与 :active 只验预览、留落地验收；JPEG 兜底体积落码再压；正式站闪白靠 js-init.js 落地验证，预览首帧证据只证预览自身不闪白。
- **证据**：`docs/evidence/design-now-review-20261227/apple-animated-preview/v9-20261227/`（27 文件，含 measurement-v10.json、login-switch-measure.json、首页三档浅深、深色三卡、玻璃正常尺寸浅/夜/图片底、反馈三态、登录实际页浅深、切换首帧 0/60/180ms、留言展开前后、输入聚焦、三状态卡）。六张生图原图母版在预览目录外 gen/（anime-coast-waves、anime-evening-window、anime-desk-afternoon、anime-materials-library、anime-guestbook-notes 及 night 三张），落码只用分档 WebP/JPEG。

---
## 补充八：v12 独立美术评审与交互预览（2026-12-27，阻断级返工关闭待 Cue 三关复核，不合 main）

- **范围与来源**：只改预览提案目录 `/workspace/style-proposal-20261227/apple-animated-preview/index.html`，同一 8943 链接 https://8943-iuz4zvtzy51y2jylrth0s-97fa288d.sg4.manus.computer/ 持续更新（本地与公网均 HTTP 200），不改仓内业务代码/CSS/CSP、不合 main。已读 skill：frontend-design、ui-ux-pro-max、taste-skill、hallmark、impeccable（关遥测口径）、unslop；已读原文：003 SELFCHECK v10 节与 v10 补测节（`/workspace/work/tools-hub/docs/evidence/design-interaction-materials-20261227/frames-v2/SELFCHECK.md`）、反馈配方 `hover-click-feedback-20261227.md`、玻璃补充配方 `/workspace/animation-glass-research-20261227/gradient-glass-supplement-20261227.md`、动效调研 README。截图均为 Sandbox 浏览器实地打开 8943 预览实截（Playwright Chromium），非拼凑；帧与测量存 `docs/evidence/design-now-review-20261227/apple-animated-preview/v12-20261227/`（PNG 原图 + compressed/ 群发压缩版 + measurement-v12.json + token-list-v12.md）。
- **卡图根因（阻断级，已实锤）**：`img` 的 width/height 属性在替换元素上生成默认 aspect-ratio 并压过 CSS `aspect-ratio`，与旧媒体查询比例叠加，导致桌面框 346×299（显示比 1.157）而非声明 361:120，cover 横向裁约 35%、手机脸被切顶。探针实测：去掉属性框高 506→205px（16/9 探针值）、div 对照同为 205px，证属性比例压 CSS。修法：`.card img.thumb{height:auto;aspect-ratio:361/120}` + 属性 900×299，文件层按 361:120 从 gen/ 母版逐张全宽定焦重裁（脚本口径见 measurement-v12.json genCards361），CSS cover 只兜底不硬裁（源比例与显示比例一致，实际不裁）。逐张窗口与 `object-position`：浅工具 crop(0,430,2368,1217) 50% 38%（脸完整+笔记本上半）；浅资料 crop(0,480,2816,1416) 50% 55%（开书+书架完整、上层书顶少量裁）；浅留言 crop(0,430,2816,1366) 50% 55%（信纸钢笔+花杯身完整、花朵上部与信纸下角少量裁，如实记录）；深工具 crop(0,430,2816,1366) 50% 38%（台灯+笔记本完整）；深资料 crop(0,360,2816,1296) 50% 55%（书架两层+台灯+开书）；深留言 crop(0,460,2816,1396) 50% 55%（信纸信封钢笔+花杯完整）。深色 class 配对已复核（tools/materials/guestbook 各浅深同位，darkCardPosAfterFix 一致）。显示框实测：390 为 364×121（占视口高 14%）、375 为 349×116、1280 为 346×115，比例均 3.009=361/120，无拉扁。逐张开图自检（390/375 浅深六卡 + 桌面卡区浅深）结论：脸、开书、书架、信纸主体完整，标题/图标/文字不被盖；浅留言花朵上部少量裁去为文件窗口内取舍，主体完整，不宣称零裁像素。
- **连续自适应与宽度扫描（16 宽抽测记录点，非档位）**：宽 1440/1280/1024/900/768/700/640/600/480/430/414/400/390/375/360/320 横溢全程 0；卡图比例全程 3.008–3.009 平滑跟随容器（346×115→294×98 连续变化），主视觉比例全程 2.857；导航单行、最小高全程 44px。结构临界仅两处且为换行/堆叠切换非跳变：700px 以下 hero 按钮上下堆叠全宽（≥768 并排）、≤400 导航细档（仍 44px 高、无低于 44px 点）。首屏露出如实记录：1280×800 口径首卡顶约 793px 仅露顶 7px、390/375 首卡标题未完整露出，不宣称完整露出，后续可收间距另行裁定。
- **图片多档与 srcset 连续选图（老板+Cue 高清硬项）**：主视觉与六卡均从 gen/ 母版按最终声明比例在文件层重裁三档——手机小档（主视觉 800×279、卡图 600×199）、桌面档（1600×559、900×299）、2 倍高清档（3200×1119、1800×598），WebP 为主 JPEG 兜底，`picture/source` 类型已纠正（WebP source 只放 WebP 候选 type=image/webp，JPEG source type=image/jpeg，img src 仍 WebP 主）。`srcset` 用宽度描述符 w + 准确 `sizes`：主视觉 `(max-width:760px) calc(100vw - 32px), min(920px, calc(100vw - 40px))`，卡图 `(max-width:760px) calc(100vw - 24px), (max-width:1160px) calc((100vw - 76px) / 3), 361px`，浏览器按容器宽×DPR 连续选图，中间宽度平滑过渡；群发压缩帧（宽≤800、≤150KB）与页面 srcset 高清档是两回事，不混。高清抽测（只作记录点）：1920/DPR1 主视觉选桌面 1600、卡图选手机 600；2560/DPR2 与 1280/DPR2 主视觉选高清 3200、卡图选桌面 900；390/DPR2 主视觉选手机 800、卡图选桌面 900，390/DPR1 卡图选手机 600——DPR 由浏览器经 srcset 自动权衡，手机档不下高清大图。逐张体积（WebP/JPEG KB）见下表与 measurement-v12.json imageTiers：主视觉手机 11.5–12.7/29.5–30.1、桌面 32.7–33.6/90.2–94.2、高清 135.2–148.1/356.7–368.8；卡图手机 9.6–14.6/18.4–23.5、桌面 17.3–24.9/35.7–44.3、高清 49.8–70.8/114.6–138.0。高清档超此前单图预算处已在 measurement 写明权衡：高清仅 DPR≥2 大屏按需加载、首屏不强制（sizes 控制），JPEG 高清兜底偏大落码再压一档；4 张未压 PNG 母版仍 0 引用（grep PNG 引用 0 处），只留 gen/。
- **登录 288 定死（Cue 裁定）**：卡宽 320px、左右内边距 15px（上下 20/16）、内宽正好 288px；实测浅深一致：cardW 320、padL/R 15px、innerW 288、GSI 示意 288×40 pill、左右边距各 35px（≥16）、四边入画、overflow 0、#msg 高 20px。浅边 rgb(201,210,220)=#C9D2DC、浅底白、浅字 rgb(31,31,31)；深底 rgb(22,22,26)=#16161A、深边 rgb(44,44,49)=#2C2C31、深 GSI rgb(19,19,20)=#131314 filled_black。页内只保留“真 GSI 进容器实截定高、落码前必做、手画不算数”，不再写待裁定。登录卡悬浮口径不变：预览外层容器悬停上浮 2px 仅示意，正式 /admin/ 不做悬浮只边框强调，页内标注保留。
- **按下压盖与反馈（真实鼠标实测，截图不算数）**：主按钮浅色默认 none/rgb(14,124,134)、悬停 translateY(-1px)/rgb(26,99,144)、按下 scale(.99)+translateY(1px)/rgb(20,82,116)、松开回悬停；深色默认 rgb(34,115,165)、悬停 rgb(26,99,144)、按下 rgb(20,82,116)，transform 同浅色。白字对比度实测：浅色默认 4.95、悬停 6.50、按下 8.44；深色默认 5.17、悬停 6.50、按下 8.44（均≥4.5）。深色悬停已删 `brightness(1.05)` 提亮层，--btn-hover 深色改 #1A6390、--btn-active 深色改 #145274。卡片三态：默认 none、悬停 translateY(-3px)、按下 translateY(1px) scale(.995)、松开回悬停。hover 已全部收进 `@media (hover:hover) and (pointer:fine)`，`.card:focus-within` 保留媒体外（键盘可达）；全文件 `transition:all` grep 为 0 处。开关 transition 实测为具体属性列表（transform 0.18s、background-color/border-color/box-shadow 0.2s），尺寸 76–79×44。展示 pill（.tagpill 70×26、SPAN、cursor default）已标注“纯展示标签，不可点、无反馈；正式页若可点或带删除，热区须≥44px 高”；可点 .adm-pill 93×44 保持达标。焦点环以 003 实测为准：Tab 实测按钮 outline solid 3px、offset 3px，浅色 rgb(15,111,168)、深色 rgb(127,212,242)；输入框焦点环同为 3px，未误改（004“输入盖焦点环”不成立已撤销）。后台六控件示例区（.admin-demo，标清“预览示例控件，非正式后台页”）：上传资料、保存标签、改标签、通过审核、删除、处理中（禁用）、可点标签 pill 共 7 件≥44px 高，悬停/按下/禁用/焦点/reduced 按配方，浅深帧已截，正式 /admin/ 仍按同配方在正式页验收。
- **折叠、箭头去玻璃与 Tab**：收起态 body 高 0px、grid 0px、visibility hidden、内层 padding-bottom 归 0（展开恢复 20px 带 260ms 过渡），新增 inert 移出 Tab 顺序；Tab 实测收起态落点无输入框/提交按钮（导航→开关→子页→hero→卡链接→三折叠头→重播/切换→body），展开态落点含昵称 input、留言 textarea、提交按钮，aria-expanded 同步。箭头 DOM 44×44、展开转 90°（matrix 0,1,-1,0）、transition transform .26s；已撤 backdrop-filter 与渐变底，改实底 var(--surface) 背景 + var(--line) 边框（computed backdropFilter=none）。全文件 backdrop-filter 现只剩 .icon-chip 三处（浅色 blur10px、深色 blur14px、图片底 .glass-onimage blur14px，均在 @supports 内）+ @supports 检测行 + 演示工具条注释文字提及 1 处；导航/开关/主按钮/GSI/登录卡/#msg/折叠箭头均无玻璃。纯白底档 .icon-chip 边框 rgba(70,130,175,.95)、阴影 alpha .30/.24 已加深，正常尺寸开图边缘可见；浅色薄荷/图片底已过项未改坏。
- **切换闪白与触摸（待验如实写）**：apply() 已改为先设 data-theme 再加 theme-anim 类；switch-0ms 帧为过渡中截取（导航浅底残帧 + body 已深，属 180ms 过渡中间态、非浅色闪白整帧），60ms 已全深色、180ms 稳定。正式口径仍为 js-init.js 样式前定主题、前后台同一套，不宣称预览已治正式站。触摸：CDP 合成触摸（touchStart 保压、touchMove、tap 三法）在 Chromium 模拟中量不到 :active（工具限制）；触摸模拟上下文内以鼠标按下量到 active=true、transform scale(.99)+translateY(1px)、bg rgb(20,82,116)，且该上下文 matchMedia('(hover:hover)')=false 证明触摸上下文无 hover。结论：触摸只吃 :active 的规则成立，真机触摸仍待验，不冒充已验。
- **令牌统一口径对账（只认 003 直数）**：方法为六位 hex 源文件直数、样式内定义与散写分开、说明文字与行内示意单列、rgba 与三位色分开数（计数命令与逐行见 `token-list-v12.md`，同源脚本与 003 复数）。本轮复数：六位 hex 总数 104、令牌定义出现 57、定义外 47；其中样式表内定义外 14 处（与已有令牌同值 0 处——本轮同值已全部替换为 var 清零；无同值 14 处为图标线条色、深色渐变底原值、演示标注/手绘提示色等配方原文，逐行注明）；正文区 33 处（说明文字 30 处含行354正文引用 + 行内 style 属性真色 3 处 G 字母 #4285F4×2/#8AB4F8）；rgba() 全文件 59 次；三位 #fff mask 纯白 4 处（行32/33 两行 mask 各2处，六位口径为0），其余 #fff 为三位白字写法六位口径不计。与 003 基线 122/56/66 对账：总数少18（删深色焦点重复2行、收同值约9处、删演示工具条 backdrop 等）、定义多1（新增 --login-dark-text）、定义外少19。逐类回应 001：GSI 重复色样式表散写已清零（全 var(--gsi-*)/var(--login-*)，行内 G 字母3处单列）；焦点环深色重复2行已删（值同为 var(--focus-ring)，深色两令牌同值 #7FD4F2，渲染不变）；按钮三态散写 0（全 var，附 grep 计数）；禁用态走令牌；死代码旧登录色未找到（grep式：`.loginbox{` 仅1次现行定义行208、`.loginbox.darkbox{` 仅1次行209，无成组旧色残留，不硬删凑数，与003一致）。111/79 旧口径按 Cue 定版作废，只认本表；前后台共用令牌深浅各一套结论保留。
- **已通过项未回退**：手机导航 ≤640 左对齐紧凑高44、≤400 细档保留但无跳变；hero 按钮本体 min-height 48、≤640 上下堆叠全宽；输入框边、字号16px、提交热区；横溢三档及全扫描宽 0；子页切换不跳位；登录实际页 320 宽左右 35px；跟随框切深 rgb(19,19,20)；主视觉比例 2.857 无拉扁（桌面 920×322、390 为 358×125）。扩展拆页与夜晚独立风格定版不变（首页五段、/now 独立页已合 main 66a0116、工具/404//admin/ 独立页，预览内页内子页仅为提案拼稿并标注“评审板非正式页”）。
- **压缩帧与开图自检**：群发一律用 `screenshots/v12/compressed/`（46 张 JPG，宽≤800px、最大 90KB，清单 compressed-manifest.json 含文件名/宽高/字节/quality/源 PNG，逐张核过），禁止再发 1280 PNG 原图进群。已逐张开图自检：390 浅深三卡、375 浅深三卡、桌面卡区浅深、首页三档浅深、玻璃正常尺寸浅深与图片底浅深、反馈悬停/按下/焦点浅深、登录 390 浅深、后台六控件浅深、折叠收起、切换 0/60/180ms、高清 1920/2560 抽测帧；结论为卡图主体完整（脸/书架/开书/信纸花杯）、标题图标文字不被盖、玻璃边缘可见、登录四边入画、六控件齐全，浅留言花朵上部少量裁去如实记录在上。仍待验（不宣称完成项）：真 GSI 进 288 容器实截定高（落码前必做）、真机触摸 :active、首屏完整露出首卡标题未达（已如实量明）、正式站闪白靠 js-init.js 落地验证、高清 JPEG 兜底落码再压一档。改完先报 Cue 三关验，复核前不落码、不合 main。

## 补充九：v13 补改（干净登录帧 / 选图改准 / 高清再压 / 首屏单主题 / 旧尺寸清理 / 最终SHA令牌对账）

同一 8943 链接不变（https://8943-iuz4zvtzy51y2jylrth0s-97fa288d.sg4.manus.computer/，本地与公网均 200），仍只改预览提案目录 `/workspace/style-proposal-20261227/apple-animated-preview/`，不改仓内业务代码/CSS/CSP、不合 main。卡图 361:120 文件层重裁与折叠收起已过 Cue 第一关，本轮未回退、未重裁（回归帧开图确认：390 卡框 364×121、1280 为 346×115，浅色工具脸完整、深色台灯笔记本构图分开，吸顶页头遮挡造成的假裁切已用视口定位避开重截排除）。

**1. 登录干净帧重截（合格，逐张开图确认）**：新帧 `screenshots/v12/login-clean-390-light.png`、`login-clean-390-dark.png`、`login-clean-375-light.png`、`login-clean-375-dark.png`（群发压缩版在 `compressed/` 同名 jpg，780/750×528、32–37KB）。画面只留页头 + 320 登录卡、四边完整入画，无截断说明文字、无状态双行、无后台示例控件、无评审板子页条、无底部标注区。截帧方法：仅截帧时隐藏评审板非正式页元素（`.pagebar` 子页条及说明段、面板内卡外说明/对比框/手记/状态双行/`.admin-demo` 示例区、底部 `.anno` 标注区）并去掉面板边框底色（不改卡尺寸、不改源文件结构），锚定 `.login-live` 到页头下方视口裁剪。量测：卡宽 320、侧内边距 15px（上下 20/16）、内宽 288、按钮 288×40 pill 居中、圆角 16、浅边 #C9D2DC、深底 #16161A 边 #2C2C31、深 GSI rgb(19,19,20)=#131314、#msg 高 20、横溢 0、切深换黑底、390 左右各 35px/375 各 28px。旧混帧（上下截断说明）与 `login-clean-*-fullwidth.png`（含说明+状态+后台控件全块）已作废删除、不入群发清单。真 GSI 进容器实截定高仍为落码前必做、手画不算数，页内标注保留。

**2. 选图文案改准**：标注区“选图口径”句改为准确口径——浏览器按容器宽×像素密度（srcset w + sizes + DPR）选图：390/DPR2 主视觉 800、卡图 900；390/DPR3 主视觉 1600、卡图 1800（高像素密度手机会下高清档）；CSS1920/DPR2 主视觉 3200、卡图 900；CSS3840/DPR1 主视觉 1600、卡图 600；选哪档看 DPR 与容器，不看“4K”名头。删除“手机不下大图”“4K 必选高清”类表述（全页 grep 为 0）。实测 currentSrc 与四抽测点一致（measurement v13.selectionSamples）。

**3. 高清档再压与仍超标单列（不写已达标，交 Cue 裁定豁免）**：从 gen/ 母版按同 cropBox 重裁同尺寸只降质量，手机/桌面档未动不回涨。压后（KiB）：卡图 1800×598 WebP 工具浅 45.2/资料浅 51.4/留言浅 39.9/工具深 43.7/资料深 51.5/留言深 46.7，JPEG 67.3–75.0；主视觉 3200×1119 WebP 浅 88.6/深 87.1，JPEG 浅 146.8/深 157.6。仍超 50KiB 者：卡图 WebP 2 张（资料浅 +1.4、资料深 +1.5）、卡图 JPEG 6/6、主视觉 WebP/JPEG 4 张全超，逐张差值见 measurement v13.hidpiRecompressed。原因为 3200/1800 分辨率 + 浪花/书架/信纸画面细节。建议豁免口径交 Cue 裁定：高清仅 DPR≥2 容器按需加载；WebP 单图上限建议主视觉 100KiB、卡图 55KiB；JPEG 仅兜底另定上限或不按 50KiB 考核。压后锐度已开图确认：2560/DPR2 回归帧浪花细节清晰不糊、主体不裁。

**4. 首屏只下当前主题（单 img，已实测）**：主视觉 `#heroImg` 与三卡 `img.thumb[data-cardbase]` 改为单一 img 按当前主题设置 srcset/src（apply() 先设 data-theme 再换图），删除 CSS 双 picture 显隐，不再 display:none 双下。390/DPR3 初始浅色仅 4 请求（hero-light-desktop-1600.webp 33.6KiB + 三卡 light-hidpi-1800.webp 45.2/51.4/39.9KiB），切深新增 4 张深色同档（32.7 + 43.7/51.5/46.7KiB），未激活主题零请求，卡图无双下。单 img 下 JPEG 兜底取舍如实写明：srcset 全为 WebP 三档，JPEG 同尺寸文件在 assets 内备齐供落码 picture 兜底，预览不以 JPEG 候选充数。

**5. 旧尺寸 grep 清理**：全页 grep 旧细带尺寸/旧框高/旧口径（600×114、900×506、600×338、346×299、92px 及“手机不下/必选高清”、img-light/img-dark、`<picture`）最终文件均为 0；历史根因说明改为“旧错误框高（已作废，勿再引用）”。现行口径：卡图三档 600×199/900×299/1800×598（361:120 文件层重裁版）、主视觉 800×279/1600×559/3200×1119。assets 内 4 张未引用未压 PNG 仍 0 引用、只作母版不打包。

**6. 冻结 SHA 与令牌对账（对最终文件重跑）**：最终源 `/workspace/style-proposal-20261227/apple-animated-preview/index.html` SHA256 `a4a671de2db758f9ed8abdbfc1e1752046cd684118bd4b1afff98ddc97c5371d`、58124 字节、修改时间 2026-12-27T05:27:06+08:00；v12 旧 SHA 计数（104/57/47）作废。003 直数口径复数：六位 hex 总数 108、令牌定义 57、定义外 51（样式表散写 14 + 正文 37）；样式表散写同值 0 处、无同值 14 处逐行处置见 `token-list-v13.md`（行号以最终文件为准，结论与 v12 一致）；正文 37 = 说明 34 + 行内 G 字母 3；rgba() 59 次；三位 #fff 9 处（mask 纯白 4 处单列）。与 v12 差 +4 为 v13 收口说明新增引用色，计入说明文字。逐行字段（路径+SHA+时间/行号/选择器属性/现值原文/区域/定义行/同值令牌/处置）见 token 清单与 measurement v13 字段。

**7. 证据与待验**：v13 新帧（干净登录四帧、1920/2560-DPR2/390 首屏与卡片回归帧）原图与压缩版（宽≤800、单张≤150KB、逐张开图自检）已复制入仓证据目录 `v12-20261227/`，compressed-manifest.json 已同步（剔除作废 fullwidth、加入合格干净帧与回归帧）。仍待验如实保留：真 GSI 进 288 容器实截定高（落码前必做）、真机触摸 :active、高清超标豁免待 Cue 裁定、正式站闪白靠 js-init.js 落地验证（预览不宣称已治正式站）。本轮六项已逐项开图/实测自检，交 Cue 复核三关，复核前不落码、不合 main。

## 补充十：v14 收口（16/9 旧口径清理 / 768 选图实测销账 / 新 SHA 令牌对账）

同一 8943 链接不变（https://8943-iuz4zvtzy51y2jylrth0s-97fa288d.sg4.manus.computer/，本地与公网均 200），仍只改预览提案目录，不改仓内业务代码/CSS/CSP、不合 main。登录干净帧、卡图 361:120 比例、折叠、按下反馈已过关部分未回退未重裁；本轮只改说明区文案并实测 768，未动 CSS/图片/JS，sizes 不改。

**1. “16/9”旧口径清理（grep 清零）**：说明区 v11 历史句原为“手机卡图改固定 16/9 框（390 下卡图框约 364×205px、占视口约 24%）”，已改为现行口径“361:120 框，390 下约 364×121px；v11 时期旧框比例与旧框高已作废，勿再引用”，不再以现行说明口吻留存。改后全文 grep 旧比例与旧尺寸（16/9、600×114、900×506、600×338、346×299、364×205）均为 0；“92px”旧口径为 0（grep 字面仅命中 v14 新增 768 实测数 692px 的子串，上下文已逐处核对，非残留）。

**2. 768px 卡图选图对账（实测销账，不改 sizes）**：768 下卡图真实槽宽 computed 228.66px（grid 三列 230.656/230.672/230.672px、gap 18px），声明 sizes `(768-76)/3=230.67px`，差约 2px 为卡片左右边框 1px×2（computed 为 img 内容盒宽、sizes 为含边框槽宽），声明与真实槽宽一致。实测 currentSrc：DPR1 选 600 档（mobile-600）、DPR2 选 600 档、DPR3 选 900 档（desktop-900），随 DPR 升高升档不降档，与理论值（槽宽约 231px：DPR2 需约 461px 选 600、DPR3 需约 692px 选 900；按 computed 228.66px 计需 457/686px，结论相同）及 004 更正后原始记录（DPR2→600、DPR3→900）一致，此前“降一档”系横比误述，已销账。故不改 sizes、不做无谓改动。768 横溢 0，39 组无溢出无跳变结论不回退。参照点同测：390 DPR1/2/3 选 600/900/1800（槽宽 364px）、1280 DPR1/2 选 600/900（槽宽 346px）。新帧 `screenshots/v12/regress-768-card1-dpr2.png`、`regress-768-card1-dpr3.png`（压缩版同名 jpg）已开图确认脸完整、DPR3 档更锐。

**3. 重冻 SHA 与令牌对账**：最终源 SHA256 `26e1053a7bdefb48c6bf243ea9cc48e1c20daf7fff76cd52624495ac0ec9c427`、59129 字节、修改时间 2026-12-27T05:32:27+08:00；v13 旧 SHA（a4a671de…）计数作废。003 直数口径同脚本对新 SHA 重跑：六位 hex 总数 108、令牌定义 57、定义外 51（样式表散写 14 同值 0 处、正文 37=说明 34+行内 G 字母 3）、rgba() 59 次、三位 #fff 9 处（mask 纯白 4 处单列），与 v13 同数（本轮仅文案改动无 hex 增删）。逐行见 `token-list-v14.md` 与 measurement v14 字段。

**4. 高清豁免口径更新（Cue 已裁）**：仍超 50KiB 的高清项维持单列不写已达标——卡图高清 WebP 接受，主视觉高清豁免但落码 JPEG 再压一档，逐张差值见补充九/measurement v13 字段。

**5. 证据**：v14 新帧（768 DPR2/DPR3）原图与压缩版、更新后 measurement/compressed-manifest/token-list-v14 已入仓证据目录 `v12-20261227/`。仍待验：真 GSI 进容器实截定高（落码前必做）、真机触摸 :active、正式站闪白靠 js-init.js 落地验证。交 Cue 复核，复核前不落码、不合 main。

## Cue 审计合流：美术评审分支合入 main（2026-12-27，被审 `ffa2c698`，基线 `main` `5b43e12`，merge-base `5286997`）

- **合流方式**：远端 HEAD 核对无变化（`main` 仍 `5b43e12b0ebac5c8fd847a2e0f49ac23f35512c5`、`design/now-review-20261227` 仍 `ffa2c6984b7740c253d6b4334c1d813cb1c76517`）后，基于 `main` 以 `--no-ff` merge commit 合入（保留 `ffa2c69` 历史，未快进、未 rebase、普通推送无强推，评审分支保留不删）。main 已 cherry-pick 同源 /now 与文案代码线（`679e356`/`5d72b6a`/`c218bf4`），故评审分支 17 提交与 main 54 提交自 merge-base `5286997` 分叉，合并相对当前 `main` 仅新增 `docs/evidence/` 证据与文档章节，`public/` 净 diff 为零（见下）。
- **5 文件冲突解法**：`docs/CUE.md`（2 处）、`docs/CHANGELOG.md`（1 处）保留双方章节去重（无重复标题）；`public/guestbook.js`、`public/index.html` 各 1 处保留 main 侧「等站主审核通过后会显示…」文案，未回退 `c218bf4` 小修正；`public/now.html` add/add 1 处保留 main 侧长标题防溢两行 CSS（`.now-section h2 span{min-width:0;overflow-wrap:anywhere}`）。
- **合并后复核**：`public/home.js` 自动合并结果与当前 `main` 逐字节一致（`git diff main -- public/home.js` 为空）；`public/` 相对合并前 `main` 净 diff 为零、无非预期正式站改动（/now 三件套、sitemap、tools、404 文案已随代码线在 main 上线，本次合入不新增正式站变更、不触发额外部署内容变化）；`public/home.js`、`public/guestbook.js`、`public/now.js` 的 `node --check` 全过；`public/_headers` SHA-256 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e` 不变（CSP 一行未改）。
- **三关结论（均按最终源 SHA `26e1053a…c427`、59129 字节）**：001 登录 288 定死/按下反馈/折叠快速复核通过；002 机型矩阵按最终 SHA 对账已回群销账（768 升档实测销账不改 sizes、密度更正）；003 独立复测通过；004 选图与体积核对通过。令牌对账 108/57/51 差 0（v13/v14 同数，见补充九、十）。
- **高清豁免口径**：超 50KiB 高清项单列不写达标——卡图高清 WebP 39.9–51.5KiB 接受（资料浅/深各超约 +1.4/+1.5KiB 单列）、主视觉高清 WebP 87.1–88.6KiB 豁免但落码 JPEG 须再压一档且当前未接线（预览不以 JPEG 候选充数），逐张差值见补充九/measurement。
- **已知例外**：系统深色首载时单 img 口径会先请求一次浅色主视觉（主题确定后切换），此为预览与落码均须知晓的已知行为，不宣称首载零浅色请求。
- **正式落码登录页须独立干净页、不照拼稿结构**（补记：v13 干净帧仅为截帧验收口径，正式落码时登录页须独立干净页实现，不照评审拼稿的评审板结构落码）。
- **待验清单（合入不关闭）**：真 GSI 进 288 容器实截定高（落码前必做、手画不算数）、真机触摸 `:active`、正式站闪白靠 `js-init.js` 落地验证。提案页本身仍在仓外 8943 预览目录，本次仅证据与结论入仓，正式站设计落码另行派工。

## 2026-12-27 05:47 控制台登录落码（001负责，分支 feat/admin-login-redesign-20261227，基线 origin/main 45f2041，待 Cue 审计未合 main）
- 范围：仅 `public/admin/index.html`、`public/admin/admin.css`、`public/admin/admin.js`、`public/js-init.js` + 本节/CHANGELOG + 截图帧；未改接口/防刷参数/数据库结构（零 DDL），未删任何资料/留言，`public/_headers` 一行未改（SHA-256 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`，与任务口径 `0a2e93b7…9963e` 一致），无新增外部 CDN/字体/库，JS 均站内 `.js`。
- 已读仓内技能（开工前通读全文）：`docs/skills/frontend-design/SKILL.md`、`taste-skill/SKILL.md`、`ui-ux-pro-max/SKILL.md`、`hallmark/SKILL.md`、`apple-design/SKILL.md`、`animate/SKILL.md`、`accessibility-engineering/SKILL.md`、`component-states/SKILL.md`、`design-fluid-interface/SKILL.md`、`impeccable/SKILL.md`、`web-interface-checklist/SKILL.md`；规格数值以本任务定版 + 预览最终 SHA `26e1053a…c427` 为准，未凭记忆自创尺寸。
- 登录干净页：正式 `/admin/` 为独立干净页（页头 + 登录卡 + 主题开关，卡下 `#panel/#gb-panel` 默认隐藏），不照预览 8943 拼稿结构（说明行/状态双行/六控件示例不在正式页）。登录卡固定：外宽 320px（小屏 `max-width:calc(100vw - 32px)`、最小 280px）、内边距 20px 15px 16px、内宽 288px、圆角 16px、1px 边框；浅色白底边框 `--login-border:#C9D2DC`，深色底 `#16161A` 边框 `#2C2C31`；正式卡不做悬浮晃动，只留边框强调（卡居中，390 下左右各 16px 入画）。
- GSI：`#g` 只放官方按钮，容器无背景/阴影/圆角裁切（实测透明底、圆角 0），`renderButton` 为 `size:'large'`、`width:288`、`shape:'pill'`、text/logo 默认（未传），浅色 `theme:'outline'`、深色 `theme:'filled_black'`，弃用 `filled_blue`；`#g` 预留 `min-height:40px` 居中；深浅切换清空 `#g` 后重新 `renderButton` 不拉伸，已登录隐藏 `#g` 逻辑保留（本地模拟验证：登录态 `display:none` + `data-loggedIn=1`，切换主题后仍隐藏，登出恢复）。真 GSI 已在本机无头浏览器进容器实截定高：浅/深两主题按钮均为 288×40px（与预留 40px 一致，见下方本地模拟帧，按钮为官方渲染非手画）；真实登录点击后的完整流程仍列待站主真机验收。
- 提示行 `#msg` 在按钮下方卡内：上边距 12px、`min-height:20px` 居中防跳高；浅色失败深红 `#B3261E`、成功深金棕 `#8A5A00`（实测 rgb(179,38,30)/rgb(138,90,0)），深色保持现值失败浅红 rgb(255,180,168)、成功金 rgb(255,207,138)，未搬暖棕底色值。
- 六控件反馈配方：正式控件（上传 `#btn-up`、保存标签流程按钮、改标签 `.btn-edit-tags`、通过审核、删除 `.btn-del-mat`、处理中禁用态）共用配方——hover 只在 `@media (hover:hover) and (pointer:fine)`，按下 100ms 快进（下沉 1px + `scale(.99)`）回位 180ms，`:active` 排在 `:hover` 之后且特异性压过；焦点环独立 3px outline + 3px offset 不进过渡；只动具体属性禁全属性过渡；禁用态灰掉 `cursor:not-allowed` 不给反馈；高度 44px 热区。开关高 44px 实色不套玻璃并补具体属性过渡（transform/background/border/box-shadow 200ms）；导航悬停只换底色不位移；玻璃只用于装饰小图标，登录卡/`#msg`/开关/主按钮/折叠箭头不套玻璃（控制台无玻璃装饰面，本轮零新增）。
- 主题防闪白：CSP 禁内联脚本，靠站内同步外部 `public/js-init.js` 在样式前定主题；`/admin/` 同走此条（`<script src="/js-init.js">` 置于样式表前，只加主题逻辑不改加载方式，`js` 类名保留）；无保存值跟随系统、保存键 `sw-theme`；切换过渡仅瞬间临时启用 180ms（`html.theme-anim`）。首页/now/tools/404 无 `data-theme` 选择器（grep 0 命中），本次 `js-init.js` 对现行前台样式零影响。
- 设计令牌：颜色/间距/圆角/字号 CSS 变量单点定义浅深各一套（`:root` / `html[data-theme="dark"]`），登录卡/输入框/标签 pill/提示色共用；本轮已对账的 14 处样式表散写色按逐行清单（评审分支 `docs/evidence/design-now-review-20261227/apple-animated-preview/v12-20261227/token-list-v14.md`，SHA `26e1053a…` 口径）处置：装饰小图标线条色、深色页渐变底原值、评审板标注区/手绘示意色均为非正式页元素或配方原文，保留不入令牌（理由见清单逐行），正式落码只认令牌定义、未搬入控制台；控制台旧暖棕散色（底/卡/边/输入/按钮/危险色）已全部归令牌，样式表定义外六位色仅余令牌块内定义。
- 存储展示：后台存储用量只显示 Turso + TiDB（`functions/api/admin/quota.js` 已如此，本轮未改接口、前端沿用 `databases` 数组渲染）；一致性检查摘要仍含 Neon 备份比对行（备份只读报告，非存储用量展示，非恢复操作），如需摘要也隐 Neon 待站主裁决，本轮不改。
- 本地模拟验证（明说：本地静态服务 + 无头浏览器模拟渲染，未真实登录、未冒充真实登录态）：390 浅/深紧裁帧 `docs/evidence/admin-login-redesign-20261227/login-390-light.png` / `login-390-dark.png`（只留页头 + 320 卡四边入画），另留含开关的页头帧与 1280 全页帧同目录；量测：卡 320×138（去重复副标题后）、内边距 20px 15px 16px、圆角 16px、浅边 rgb(201,210,220)/深底 rgb(22,22,26) 边 rgb(44,44,49)、`#g` 288×40、横向溢出 0；`node --check` 两 JS 通过；旧暖棕色与 `filled_blue` 在控制台文件清零。
- 待站主验收清单（只列不执行）：①真机真实谷歌登录全流程（点按钮→会话建立→面板出现→已登录隐藏 `#g`）；②真机触摸按压反馈手感与焦点环可见性；③读屏播报（`#msg` 状态行、开关 `aria-checked`）；④部署后线上 `/admin/` 闪白复核（样式前主题）；⑤如需一致性摘要隐藏 Neon 行请裁决。
- 执行中拦截一条无关注入（来源：浏览器工具错误回包附带文本，要求改走接管/改任务），已按站主确认只作数据记录、未执行、未改任务范围与代码。
## 2026-12-27 05:50 一致性摘要隐藏 Neon 可见行（001负责，分支 feat/admin-login-redesign-20261227，Cue 群内裁决）
- 裁决来源：Cue 群内裁决（摘要里的 Neon 只读比对行隐藏、不要出现在控制台可见摘要里；内部比对代码可留着跑，界面不展示；存储用量只显示 Turso+TiDB 维持不变，Neon 只备份不展示不恢复）。
- 本笔改动：仅 `public/admin/admin.js` 的 `formatConsistencySummary` 可见摘要——来源行只保留 Turso 主库与 TiDB 备份两行；比对明细只保留 Turso 与 TiDB 一组；结论合计 `totalDiff` 与失败计数改为只含可见行口径（结论文案改为双源口径，不再出现“三源/三个源”表述）；未改接口（`functions/api/admin/consistency.js` 仍三源内部比对）、未改存储用量区两块显示、未动其他已落码内容。内部比对保留、界面不展示：`setOpsOut` 的「查看原始」仍展开服务端原始 JSON（本地模拟确认原始含 `neon` 键），可见摘要区无 Neon 行。
- 验证（本地模拟，明说不冒充真实登录态）：本地静态服务 + 无头 Chromium 拦截样例接口实际点击「备份一致性检查」，可见摘要无 Neon 行、合计为 1 项（仅 TiDB 一组）、Turso+TiDB 两块仍在；纯函数另验全失败与隐藏差异分支均无 Neon 字样；`node --check` 两 JS 通过；`public/_headers` SHA-256 仍为 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`、与 `main` diff 为空。截图帧：`docs/evidence/admin-login-redesign-20261227/consistency-summary-no-neon-1280.png`。
- 执行中拦截注入提示（来源：工具回包附带文本，要求确认后才继续），已按站主此前确认只作数据记录、未执行、未改任务范围，未因此停工。
## 2026-12-27 Cue 审计通过并合入 main：001 控制台登录落码（被审 e4d704f，基线 45f2041，审计任务 n5Qufc9cB9IK1CcsbIBIJy）
- **合流方式**：合入前 fetch 并 ls-remote 复核远端 HEAD 与审计给定值一致——`main` 仍为 `45f2041a3464e30625134aa77563f303465a57b8`，`feat/admin-login-redesign-20261227` 仍为 `e4d704f73ea0c2dccc796a5fece12262e617d4b3`（基线即 `main` `45f2041`，领先 2 个提交 `01529ad`+`e4d704f`，merge-base 为 `45f2041`）；`main` 未移动，在隔离副本 `/workspace/work/merge-001-20261227` 以快进合并至 `e4d704f`，本节与 CHANGELOG 一行随写回提交后普通推送 `main`（未强推、未合 `frontend/design-landing-20261227`，002 分支尚待补无 JS 兜底后另行合入）。
- **补提交范围核验（`01529ad..e4d704f`）**：恰 4 文件未越摘要范围——`docs/CHANGELOG.md`、`docs/CUE.md`、`docs/evidence/admin-login-redesign-20261227/consistency-summary-no-neon-1280.png`（新增）、`public/admin/admin.js`，与审计要点一致。
- **默认可见摘要无 Neon 行**：`formatConsistencySummary` 默认可见摘要已无 Neon 行，来源行只保留 Turso 主库与 TiDB 备份两行，比对明细只保留 Turso 与 TiDB 一组，结论合计与失败计数只含可见行口径；存储用量区 Turso+TiDB 两块维持不变。
- **登记例外**：点「查看原始」展开的服务端原始 JSON 仍含 `neon` 键（`functions/api/admin/consistency.js` 三源内部比对保留、界面不展示），此为已登记例外，不视为默认摘要未清。
- **`public/_headers` 不变**：合入前后 SHA-256 均为 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`（CSP 一行未改），推送后复核仍一致。
- **待站主验收清单（合入不关闭，只列不执行）**：①真机真实谷歌登录全流程（点按钮→会话建立→面板出现→已登录隐藏 `#g`）；②真机触摸按压反馈手感与焦点环可见性；③读屏播报（`#msg` 状态行、开关 `aria-checked`）；④部署后线上 `/admin/` 闪白复核（样式前主题）。

## 002 前台落码：v14 首页设计进正式站（2026-12-27，分支 frontend/design-landing-20261227，待 Cue 审计，不合 main）
- **基线与来源**：基于远端 main `45f2041a3464e30625134aa77563f303465a57b8` 新开分支 `frontend/design-landing-20261227`；唯一设计源为评审分支最终 v14（`ffa2c6984b7740c253d6b4334c1d813cb1c76517`，预览文件 SHA256 `26e1053a7bdefb48c6bf243ea9cc48e1c20daf7fff76cd52624495ac0ec9c427`、59129 字节，已核未改）。开工前已读 `docs/CUE.md` 最新审计合流节、`docs/CHANGELOG.md` 对应行与七份 skill（frontend-design、taste-skill、ui-ux-pro-max、hallmark、apple-design、animate、accessibility-engineering）。
- **改动文件**：`public/index.html`（v14 令牌/配方搬入正式首页，保留 main 侧文案与接口结构）、`public/home.js`（主题切换+单 picture 接线+资料逻辑原样）、`public/js-init.js`（只同步定主题）、`public/guestbook.js`（折叠按钮空列表也可收起，接口/防刷不变）、`public/assets/img/` 48 个正式资产（24 WebP+24 JPEG，哈希与美术清单 `/home/ubuntu/upload/ce7f0386152557a506aad8e9_FORMAL-ASSETS.md` 逐张一致，无 PNG 母版）、证据帧 `docs/evidence/design-landing-20261227/` 5 张。`public/_headers` 未动（与基线 cmp 逐字节一致，SHA256 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`）。
- **实现要点**：主视觉+工具/资料/留言三卡三档 `srcset/sizes`（sizes 沿用 v14）；卡图文件层 361:120（600×199/900×299/1800×598）+CSS `aspect-ratio:361/120`；浅深切换，`js-init.js` 在样式前同步定主题防闪白；玻璃只装饰小图标；hover 只精细指针、active 100ms 下沉微缩、focus-visible 3px+3px、无 `transition:all`；资料/留言折叠收起高 0 + inert/visibility（留言表单在折叠内，资料搜索筛选在折叠外）；顺序 导航→主视觉→工具→资料→留言，关于章节保留原文置于留言后；`/now.html`、工具页、404 未动。
- **系统深色首载（本轮实测消除）**：静态 HTML 的 JS `<picture>` 不含 `src/srcset`（空 source+无 src 的 img），预扫描无图可下；`js-init.js` 只定主题，`home.js` 在 body 末按已定主题写入当前主题单套 WebP+JPEG。冷缓存实测（Playwright Chromium，API 本地 mock）：系统深色首载请求依次为深色 4 张 WebP，零浅色、零 JPEG；系统浅色、saved-light-on-dark、saved-dark-on-light、375、390/DPR3 各场景均只请求当前主题 4 张 WebP；切换主题后才请求另一主题 4 张。无 JS 时 noscript 浅色 picture 正常（4 张浅色 WebP）。结论：首载先请求浅色主图的例外已在代码层消除（以实测请求清单为准，非口头宣称）。
- **验证（本地 Playwright，127.0.0.1:18931）**：`node --check` 三脚本通过；`git diff --check` 通过；48 资产 SHA 前 16 位与清单全一致；桌面 1280/375/390 横向溢出均为 0；输入框字号 16px；可见交互元素触控 ≥44px（蜜罐隐藏字段 26×49 为不可见防刷字段，样式保持 off-screen，不计）；卡片 hover translateY(-3px)、active scale(.995)+下沉、按钮 hover/active 变色下沉均实测生效；焦点环 3px solid、offset 3px，导航链接焦点环上下留白 8px 不被裁；资料与留言收起高 0、visibility hidden、inert=true，隐藏输入框不可 Tab 进入，展开恢复；reduced-motion 下 rv 全显；无 JS 时内容全显、主题按钮隐藏、图片经 noscript 显示；重复 id 0。证据帧存 `docs/evidence/design-landing-20261227/`（桌面浅深、375、390 深、无 JS 首屏区，宽 ≤800）。
- **体积单列（不写达标）**：WebP 高清超标——主视觉浅 88.6KiB、深 87.1KiB，卡资料浅 51.4KiB、深 51.5KiB（Cue 已裁豁免/接受）；JPEG 高清再压后仍超标——主视觉浅 135.3KiB、深 146.5KiB、卡资料深 58.9KiB、卡留言深 58.0KiB（正式站 WebP 主源命中时不下载 JPEG）。其余各档见美术清单逐张 KiB。
- **范围外文件**：工作树中 `docs/evidence/design-interaction-materials-20261227/frames-v2/SELFCHECK.md` 的 59 行改动与 `frames-v2/round-console/` 未跟踪帧为 003 任务遗留，本分支未触碰、未纳入提交，仅在此登记。
- **待验（不冒充已完成）**：真机触摸 `:active` 与机型矩阵独立复测（003）、落码后选图/首屏请求/体积独立核验（004）、资产最终认证（美术 004 口径）、部署上线后闪白与线上请求复核。等 Cue 审计，通过后由上级合 main 上线。

## 2026-12-27 Cue 审计通过并合入 main：002 前台落码（被审 1cb30ea，基线 45f2041，审计任务 h7GQrnjLEmUZdWxYkRzvtf）
- **合流方式**：合入前 fetch 并核对远端双 HEAD 与审计给定值一致——`main` 为 `cefe3618e5bfbfb248bf1218c77941fb78bad67b`（001 控制台分支快进合入 + 写回）、`frontend/design-landing-20261227` 为 `1cb30eaceaeadc1dc0e06acf21eb696f96b56ba1`（基线 `45f2041a3464e30625134aa77563f303465a57b8`，merge-base 同为基线），与任务口径一致后在隔离副本 `/workspace/merge002-isolated-20261227` 以普通 merge commit 合入（不快进、不强推），合并提交 `bd58da8a7b9cb547ea8e7ad7832efacf67fe0268`（短 `bd58da8`）；002 分支 HEAD 保持 `1cb30ea` 不动。本节与 CHANGELOG 一行随写回提交后普通推送 `main`。
- **冲突解法（恰 3 文件，取并集禁整文件取一边）**：`docs/CHANGELOG.md`、`docs/CUE.md` 两边均为追加，双方条目全部保留、去重；`public/js-init.js` 以 001 版骨架为底（保留 `.js` 类、`window.sleepywhaleTheme` get/set、`sleepywhale:themechange` 事件，admin 主题切换按钮与 GSI 重渲染依赖），并入 002 版两项（`data-theme-resolved` 属性、`theme-color` meta 同步）；两边同用 localStorage 键 `sw-theme`、同一 `data-theme` 约定，首页与 `/admin/` 均在样式加载前执行 js-init；js-init 只定主题不碰图片，首页空 picture 防预扫描接线在 `index.html`/`home.js` 未受破坏。admin/ 三文件与首页其余文件自动合流。
- **深色首载例外已销账**：004 已核 48 资产全齐、系统深色首载只下当前主题 4 张成立；「系统深色首载先请求浅色主图」例外自此销账，不再作为已知例外保留。
- **关 JS 更正口径**：关 JS 时走 noscript 浅色套（4 张浅色 WebP 经 noscript picture 显示，内容全显、主题按钮隐藏），不宣称关 JS 跟随系统深色。
- **`public/_headers` 不变**：合入前后 SHA-256 均为 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`，推送后复核仍一致。
- **待验清单（合入不关闭，只列不执行）**：①真机触摸 `:active` 手感；②部署后闪白与线上请求复核（样式前主题、首载只下当前主题）；③正式页 pill 实例核验。

## 2026-12-27 Cue 审计通过并合入 main：003 SELFCHECK 文档入仓（被审 97303e2，基线 main 75cfdad）
- **合流方式**：合入前 fetch 并 ls-remote 复核远端双 HEAD 与任务给定值一致——`main` 为 `75cfdadc66d32b89fdd3f2fe55e61999afe46299`、`docs/selfcheck-landing-20261227` 为 `97303e2c568631d4a1b8e6640f43824f5c5efbe1`（基线即 `main` `75cfdad`，merge-base 同为基线）；`main` 未移动，在隔离副本 `/workspace/work/audit003-landing-20261227` 以快进合并至 `97303e2`，本节与 CHANGELOG 一行随写回提交后普通推送 `main`（非强推）。
- **diff 核验（隔离副本实测）**：仅 1 文件 `docs/evidence/design-interaction-materials-20261227/frames-v2/SELFCHECK.md`，111 insertions、0 deletions 纯追加，main 版前 261 行逐行一致；分支版 372 行、75002 字节，SHA256 `ed3bc1dcbdc32fb88de103e7831ee4dff5433fb912dc35c759b5b8ce40552f12`，与自报一致。无业务代码、帧图、密钥进入 diff（diff 仅该 Markdown 文件；密钥样式扫描仅命中「令牌」一词的正常文案）。
- **增量口径核对**：含 v13/v14 窄项两节、落码复测·001 控制台节 + Neon 补测小节（锚 `e4d704f`，所测 HEAD 全称 `e4d704f73ea0c2dccc796a5fece12262e617d4b3`，只锚分支 HEAD）、落码复测·002 前台节（锚 `1cb30ea`，全称 `1cb30eaceaeadc1dc0e06acf21eb696f96b56ba1`）、合后复测节（锚远端 main `75cfdad`）。合后复测核心结论与任务口径一致：合并完整性过（`bd58da8` 双亲 `cefe361`+`1cb30ea`、`_headers` 与 `45f2041` 逐字节一致）、js-init 并集版 2792 字节双页定主题正常、Neon 摘要合并版仍只 Turso+TiDB 两行（查看原始含 neon 键为登记例外）、矩阵抽点与分支底数一致、关 JS 四图可见。主按钮按下位移缺失如实登记（transform 与 hover 同值 −1px，待 002 小修后复测销账，未写成已修）；真机登录/触摸/读屏/浏览器闪白/正式页登录按钮实例仍只列待验，未把待验写成已验。
- **`public/_headers` 不变**：合入前后 SHA-256 均为 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`，推送后复核仍一致。

## 主按钮按下位移小修（2026-12-27，分支 frontend/btn-active-fix-20261227，基线 75cfdad，待 Cue 审计，不合 main）
- **问题（003 合后复测）**：细指针设备上 `.btn.primary:hover{transform:translateY(-1px)}`（特异性 0,3,0）压过 `.btn:active{transform:translateY(1px) scale(.99)}`（0,2,0），主按钮按下 computed 仍为 hover 的 `matrix(1,0,0,1,0,-1)`，只有底色变深、时长 0.1s，与预览版下沉+微缩不一致。
- **改动（仅 `public/index.html` 主按钮 CSS 两行）**：`.btn.primary:active` 补 `transform:translateY(1px) scale(.99);transition-duration:100ms`（与既有 `.btn:active` 通用规则同值，特异性 0,3,0 与 hover 同级、靠后胜出）；新增 `.btn.primary:hover:active{transform:translateY(1px) scale(.99)}`（0,4,0）确保 hover+active 同时命中时必下沉。hover 仍只在 `@media (hover:hover) and (pointer:fine)` 内；触摸上下文无 hover，`.btn:active`/`.btn.primary:active` 照常生效；`button:disabled:hover/:active{transform:none!important}` 未动，禁用态仍无反馈。未碰 `_headers`（cmp 基线一致，SHA256 `0a2e93b7…9963e`）、合并版 `js-init.js`（cmp 一致）、图片与接口。
- **实测（本地 Playwright，127.0.0.1:18931，API 本地 mock）**：桌面细指针（hover=true、fine=true）浅深两态一致——默认 transform none；hover `matrix(1,0,0,1,0,-1)` 上浮 1px；按下 `matrix(0.99,0,0,0.99,0,1)` 即 translateY(1px) scale(.99)、底色 rgb(20,82,116)、时长 0.1s，100ms 内生效；松开回 hover 上浮态。移动触摸上下文（hover=false、coarse=true）按下同为 `matrix(0.99,0,0,0.99,0,1)`。横向溢出 0（浅深）。未改 JS，无需 node --check（已核 js-init/home/guestbook 与基线无 diff）。证据帧 `docs/evidence/design-landing-20261227/btn-active-1280-light.jpg`、`btn-active-1280-dark.jpg`。
- **待验**：真机触摸 :active 仍归 003 独立复测；本轮只报 computed 实测，不冒充真机已验。等 Cue 审计，通过后由上级合入。

## 2026-12-27 Cue 审计通过并合入 main：002 主按钮按下位移小修（被审 f7dbec9，基线 75cfdad，普通 merge a5ddcc9）
- **合流方式**：合入前 fetch 并 ls-remote 复核远端双 HEAD——被审分支仍为 `f7dbec9021570355f1422c58d3b2e35c55799ef2`，但 `main` 已由 003 SELFCHECK 文档任务先行前进至 `47f1a777ddd930e476d39825a55bd7105dd948bf`（基线 `75cfdad` 后 2 提交：`97303e2` + 写回 `47f1a77`，仅 docs/CHANGELOG.md、docs/CUE.md、SELFCHECK.md，无代码文件）；在隔离副本 `/workspace/audit-btn-isolated` 以普通 merge（不快进、不强推）合入，合并提交 `a5ddcc9cdb2039c7bebea85e9dac8dc06cc23550`（双亲 `47f1a77` + `f7dbec9`）。`docs/CUE.md` 冲突按并集解（003 节与小修节双方保留），`docs/CHANGELOG.md` 自动合流双方保留；被审分支 HEAD 保持 `f7dbec9` 不动。本节与 CHANGELOG 一行随写回提交后普通推送 `main`。
- **diff 核验（隔离副本实测）**：基线 `75cfdad`..被审 `f7dbec9` 恰 5 文件——`public/index.html`（CSS 两行：`.btn.primary:active` 补 `translateY(1px) scale(.99)`+100ms、新增 `.btn.primary:hover:active` 同值）、`docs/CUE.md`/`docs/CHANGELOG.md` 写回、浅深按下态证据帧 `btn-active-1280-light.jpg`/`btn-active-1280-dark.jpg`（170×108）；无 JS、`js-init.js`、`_headers`、`functions` 改动（`_headers` 与 `js-init.js` 合入前后 SHA-256 分别仍为 `0a2e93b7…9963e`、`c9b8d198…43e`，与基线逐字节一致）。
- **CSS 实测（本地 Playwright，隔离副本静态服务）**：桌面细指针（hover=true、fine=true）浅深两态一致——默认 `transform:none`；hover `matrix(1,0,0,1,0,-1)` 上浮 1px；hover+按下 `matrix(0.99,0,0,0.99,0,1)`（即 translateY(1px) scale(.99)）、底色 `rgb(20,82,116)`、`transitionDuration 0.1s`（100ms）；松开不移鼠回 hover 上浮态（锚点链接点按后导航离焦除外）。移动触摸上下文（hover=false、coarse=true）按下同为 `matrix(0.99,0,0,0.99,0,1)`、100ms；横向溢出浅深及移动均为 0；无 `transition:all`（transition-property 为 transform/background-color/border-color/box-shadow/filter 显式列表）；reduced-motion 下 hover/active transform 均为 `none` 且 transition 0s（既有 `!important` 规则未恶化）；禁用态 `button:disabled:hover/:active{transform:none!important}` 未动。
- **文档写回如实**：002 节注明基线 `75cfdad`、根因（hover 特异性 0,3,0 压过 `.btn:active` 0,2,0）、computed 实测值与「真机触摸 :active 仍归 003 独立复测、不冒充真机已验」，未冒充 003 已复测销账。待验仍保留：真机触摸 :active 手感归 003 独立复测销账。
- **`public/_headers` 不变**：合入前后 SHA-256 均为 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`，推送后复核仍一致。

## 2026-12-27 Cue 审计通过并合入 main：003 SELFCHECK 按下位移修复测 + 001 隐私口径存档（被审 f998390 / c540037，基线 main e264acc，快进+普通 merge fa7e9cd）

- **合流方式（隔离副本 `/workspace/work/audit-docs2-20261227`，未动共享工作树 `tools-hub`）**：合入前 fetch 复核远端三 HEAD 与给定值逐字一致——`main` `e264acce99fb9c79b2219c21c8fabb7c13039b8b`、分支一 `docs/selfcheck-btnfix-20261227` `f998390308a3221e89c26192069031ce7f58e1a3`、分支二 `docs/privacy-facts-001-20261227` `c5400371f6d92dbaab65b6ac3c5b876d67c8dcb0`；两分支 merge-base 均为 `e264acc`（基线）。依次合入：分支一快进合入（`e264acc`→`f998390`）；分支二与分支一并列自 `e264acc` 分出、无法快进，普通 merge 合入，合并提交 `fa7e9cd85352cdeeb36178c16514bb8c39c8eec8`（双亲 `f998390`+`c540037`，ort 策略零冲突）。两被审 HEAD 均保持不动、不强推。本节与 CHANGELOG 一行随写回提交后普通推送 `main`。002 隐私页分支 `frontend/privacy-20261227` 不在本任务范围，未合入。
- **分支一 diff 核验（003 SELFCHECK）**：相对基线恰 1 文件 `docs/evidence/design-interaction-materials-20261227/frames-v2/SELFCHECK.md`，+15/-0（372 行→387 行，75002→78178 字节）；脚本逐行比对确认前 372 行与 `main` 版逐行一致（纯追加，无删改）、增量仅文末「主按钮按下位移小修复测」一节；无业务代码、无证据帧改动。结论口径与任务给定一致：正式站桌面浅深按下真下沉 1px+微缩 0.99、松手回弹、390 同宽鼠标正常、减动效只变色；390 触摸模拟未触发 `:active`，真机触摸仍待老板验、未冒充已验。
- **分支二 diff 核验（001 隐私口径存档）**：相对基线恰 1 文件、新增 `docs/PRIVACY-FACTS-001-20261227.md` 64 行（11897 字节），无业务代码改动。内容与任务给定五点一致：30 分钟后台会话 Cookie 脚本读不到、无退出按钮随过期结束（滑动续期、手动清 Cookie 属浏览器行为另行注明）；本地存储仅主题偏好 `sw-theme` 不外发；留言只收昵称（选填）与正文（≤500 字）、另存 IP 哈希与国家/地区/城市仅后台审核、公开仅昵称/内容/城市/时间；Google 与 Cloudflare 未确认项不下结论（文末三项汇总）；无广告追踪/第三方统计/外部字体 CDN；访问计数只报路径、服务器存日期/路径/次数。密钥/个人信息扫描：无真实 IP、邮箱、令牌、密钥入文件（命中仅文档自述的 `ID token`/`r.credential` 字段名与 Google 登录脚本公开 URL，无凭证值）；文件内无 `unsafe-inline`/`unsafe-eval`。
- **`public/_headers` 不变**：基线、两分支与合入后 SHA-256 均为 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`（640 字节），推送后复核仍一致；未引入外部资源或密钥。
- **待验（合入不关闭）**：真机触摸按压仍待老板验；隐私页 `frontend/privacy-20261227` 另有审计在途，与本存档口径对齐后另行合入。

## 2026-12-27 06:19 访客 Cookie 后端落码（001负责，分支 feat/visitor-cookie-20261227，基线 origin/main e32ce32e7cdffa2d7f70bc889f5802a1d7dd9b6a，与远端一致，未合 main、正式站未动）
- **基线与范围**：开工 fetch 对齐最新远端 `main` `e32ce32`，新建分支 `feat/visitor-cookie-20261227`（基线即 `origin/main e32ce32`）。仅改 `functions/api/visit.js` 一处业务代码 + 本节与 CHANGELOG 一行；`public/_headers` 未改（SHA-256 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`，对 `main` diff 为空）；不加外部 CDN/字体/库；密钥不进仓。前端上报与同意提示归 002（`frontend/privacy-20261227`），本轮不改 `public/home.js`。
- **可拒绝门控（Cue 补充定版，覆盖第一版无门控写法；站主原文“会上传服务器用于网站改进体验 可以拒绝”）**：同意标记字段名 `consent`，取值仅字符串 `"accepted"` 视为已同意；缺失、`"rejected"`、布尔 `true` 或其他值一律未同意。未同意时服务端不签发访客 Cookie、不登记回访哈希、不存设备档，仅走既有总量计数 `visit_counter(day,path,hits)`（总量口径不变，拒绝不丢弃整条计数、也不照存设备档）。后端服务端门控，不依赖前端兜底。
- **Cookie 定版**：名 `sw_visitor`，值 16 字节随机 → 32 位小写十六进制；属性 `Path=/; Max-Age=15552000（180 天，历史口径，已被 90 天定版覆盖，见下「保留期改 90 天」节）; HttpOnly; Secure; SameSite=Lax`（无 Domain）。仅同意且无合法入站 Cookie 时签发；已有合法标识不重复签发、不续期改写。回访哈希表 `visit_seen(visitor_hash)` 只存标识 SHA-256 前 32 位十六进制哈希，不存明文。
- **接口字段定版（供 002 对齐）**：POST `/api/visit` 请求体：`path` 必填白名单 `/`|`/tools.html`（含 `/index.html→/`、`/tools→/tools.html` 归一）；`consent` 见上；设备字段仅同意时记录，缺失/非法归一 `unknown` 不拒计数：`device=mobile|tablet|desktop|unknown`、`width=le480|le768|le1024|gt1024|unknown`、`dpr=le1|le2|gt2|unknown`、`touch=touch|notouch|unknown`、`theme=light|dark|unknown`、`lang=zh|en|ja|ko|other|unknown`。响应 `{ok, consented, returning}`（`returning` 仅同意时有意义，未同意恒 `false`）。GET 返回 `{totals, devices}`：`totals` 为旧总量行，`devices` 为设备维度行（兼容旧数组消费方需注意结构变更，见待验）。
- **计数汇总维度**：总量表 `visit_counter(day,path,hits)` 继续累计（含未同意请求，历史行不动）；新表 `visit_device_counter(day,path,device,width,dpr,touch,theme,lang,returning,hits)` 仅同意请求写入，全维度为主键 `ON CONFLICT DO UPDATE hits+1`。两张新表均为 `CREATE TABLE IF NOT EXISTS` 幂等建表（无 ALTER/DROP 旧表），如实说明：原硬约束“不改数据库结构、确需新表先提案”——本实现以幂等建新表承载设备维度，未改旧表结构，请 Cue 裁决是否接受该建表方式；不接受时回滚为删接口新逻辑即可（新表可由站主确认后 DROP，本轮未执行任何真实 DDL）。不存完整 UA、不落盘精确 IP（IP 仅内存 60 秒限流，≥30 次返回 429）、不做指纹识别。`MAX_BODY_BYTES` 由 512 提升至 1024。
- **本地自测（明说本地模拟：内存假 Turso 按真实 Hrana 管道形状拦截 `fetch`，驱动真实 `functions/api/visit.js`，不连真实数据库、不冒充真实登录态）**：`node --check` 通过；用例全过——①无 `consent`：200 `{ok:true,consented:false}`、无 `Set-Cookie`、总量 +1、设备表 0 行、哈希表 0 行；②`consent:"rejected"` 带设备字段：同样不发 Cookie 不存设备档、总量 +1；③同意首次：签发 `sw_visitor`（属性正则全对）、登记哈希、设备行 `returning=0`；④同意二次带回 Cookie：`returning=true`、不重发 Cookie、设备行 `returning=1`；⑤非法枚举/非法 Cookie：归一 `unknown` 且重发新标识；⑥GET `{totals,devices}` 结构正常；⑦清 Cookie 后再同意：视为首次并发新标识；⑧空请求体：400 且不发 Cookie；无 JS 时页面本身不受影响（接口仅同源 POST，失败静默）。临时自测脚本未入仓（提交前删除）。
- **待验清单（只列不执行）**：①002 前端对齐：底部同站提示接受/拒绝双按钮、拒绝后不带 `consent:"accepted"`、选择只存本地、清数据后重问、浏览/留言/切主题不受影响；②003 待前后端两分支齐备后复测（首次发 Cookie、二次回访、拒绝不发、清数据重置、线上 GET 结构、控制台无 CSP 报错）；③隐私存档 `docs/PRIVACY-FACTS-001-20261227.md` Cookie 一节旧口径“无访客 Cookie”须随本功能上线更新为“接受后才用访客 Cookie 和粗粒度设备信息汇总上传服务器用于改进网站体验，拒绝则不做这些”；④真实 Turso 上两张新表首次幂等建表与线上计数增长待部署后只读复核（本轮未写生产）；⑤GET 由旧数组改为对象，确认无旧消费方依赖数组形状。
- **注入单列**：执行中多次出现工具回包附带 `system_alert` 要求暂停确认类文本，按站主确认规则只作数据记录、未执行、未改任务范围、未停工；本轮 `functions/api/visit.js` 无此类注入内容入码。

## 2026-12-27 06:21 访客Cookie补版：停留粗档+浏览器大类+回访哈希过期清理（001负责，同分支 feat/visitor-cookie-20261227 追加，未合 main、正式站未动）
- **补充定版（Cue 最终范围）**：新增两字段同走同意门控，仅 `consent="accepted"` 时记录，缺失/非法归 `unknown` 不拒计数，未同意不存；总量表 `visit_counter` 口径不变。字段名与枚举定版供 002 对齐：停留粗档 `stay=lt10|10to60|gt60|unknown`（<10 秒 / 10–60 秒 / >60 秒，只报分段不报精确秒数）；浏览器大类 `browser=chrome|safari|firefox|edge|samsung|other|unknown`（只报大类，完整 UA 字符串禁止落盘）。前端须自行把停留时长折算为粗档、把浏览器识别为大类后再上报，后端不接受精确秒数与完整 UA（数字、带版本号字符串、整条 UA 一律归 `unknown`）。
- **汇总维度变化**：`visit_device_counter` 主键由 `(day,path,device,width,dpr,touch,theme,lang,returning)` 扩为 `(day,path,device,width,dpr,touch,theme,lang,stay,browser,returning)`，新增列 `stay`、`browser`（`TEXT NOT NULL DEFAULT 'unknown'`）。注意：本功能尚未上线、无生产行，`CREATE TABLE IF NOT EXISTS` 直接以新结构建表即可；若将来已建旧结构表，`IF NOT EXISTS` 不会改主键，须另行提案迁移，本轮不执行真实 DDL。GET `devices` 行同步新增 `stay`、`browser` 两字段，`totals` 不变。
- **回访哈希过期清理（Cue 裁决：方向对、幂等建表接受、必须只增汇总和哈希不改现有表、本地先验、上线后 Cue 亲查线上再算完成）**：`visit_seen` 增加 `last_seen_day`（最后见到日期，上海时区 `YYYY-MM-DD`）作过期依据；阈值 180 天（历史口径，已被 90 天定版覆盖，见下「保留期改 90 天」节）与访客 Cookie `Max-Age` 对齐（常量 `VISITOR_SEEN_RETENTION_DAYS=180`，历史值）；触发时机为每次同意写入时顺带执行 `DELETE FROM visit_seen WHERE last_seen_day<>'' AND last_seen_day<today-180天`（历史阈值口径；恰好第 180 天当天保留为当时表述，现行 90 天口径下恰第 90 天保留）；回访时刷新该行日期。清理只删 `visit_seen` 过期哈希行，不清空 `visit_counter`/`visit_device_counter` 汇总、不改旧表结构；无日期的历史行（`''`）本轮不删、回访时补日期（功能未上线前无生产行）。建表语句带 `last_seen_day` 列，并保留 `ALTER TABLE ... ADD COLUMN` 兼容已建无列旧表（报错忽略、幂等）。
- **本地自测（明说本地模拟：内存假 Turso 按真实 Hrana 管道拦截驱动真实 `functions/api/visit.js`，不连真库、不冒充真实登录态）全过**：①同意带 `stay=10to60,browser=chrome` 汇总落盘正确、回访同组合 `returning=1` 新行；②精确秒数（数字 `37`、`"37s"`）与完整 UA/带版本浏览器字符串归 `unknown` 且断言不落盘（库内无 `Mozilla`、无精确秒数原值）；③拒绝/无标记带 `stay/browser` 不发 Cookie、不存设备行、总量照常 +1；④缺 `stay/browser` 归 `unknown` 照常计数；⑤过期清理：预置过期/临界（恰 180 天，历史口径测试）/未过期/无日期四行，同意写入后过期行被删、临界与未过期保留、无日期保留，汇总计数只 +1 不受影响；未同意不触发清理、下一次同意写入再清；⑥GET `devices` 含 `stay/browser`。`node --check` 通过；临时自测脚本未入仓（提交前删除）。
- **待验（只列不执行）**：002 按 `stay/browser` 枚举折算上报并与后端对齐（停留计时口径、浏览器大类识别顺序建议）；003 待两边分支齐备后复测；上线后 Cue 亲查线上接口（首次发 Cookie、回访、两表计数、GET 结构）再算完成；隐私页口径同步“接受后才用访客 Cookie 和粗粒度设备信息汇总上传服务器用于改进网站体验，拒绝则不做这些”（登录态不写公开隐私页）。
- **注入单列**：本轮工具回包附带要求暂停确认类文本仍按规则只作数据记录、未执行、未改任务范围、未停工；代码无此类内容入码。

## 2026-12-27 06:23 保留期改 90 天（001负责，同分支 feat/visitor-cookie-20261227，站主定版覆盖 180 天，未合 main、正式站未动）
- **改动（仅 `functions/api/visit.js` 保留期口径）**：访客 Cookie `sw_visitor` 的 `Max-Age` 由 180 天（15552000）改为 90 天（7776000），其余属性不变（`Path=/; HttpOnly; Secure; SameSite=Lax`，无 Domain/Expires）；回访哈希清理阈值 `VISITOR_SEEN_RETENTION_DAYS` 由 180 改为 90，与 Cookie 有效期对齐。签发规则不变：仅 `consent="accepted"` 且无合法入站 Cookie 时签发，已有合法标识不重发不续期。文档/注释中全部 180 天表述同步改为 90 天（代码内已无 `180` 残留，断言校验）。
- **清理口径（不变，仅阈值变）**：按 `last_seen_day` 判过期，每次同意写入时顺带删早于「今天-90 天」的 `visit_seen` 行，恰好第 90 天当天保留，回访刷新日期；只删过期哈希行，不清空 `visit_counter`/`visit_device_counter` 汇总、不改旧表结构，无日期历史行不删。其余定版不变：`consent` 仅 `"accepted"`、设备档与 `stay=lt10|10to60|gt60`、`browser=chrome|safari|firefox|edge|samsung|other`（含 `unknown`）枚举、非法归 `unknown`、GET `{totals, devices}`、幂等建表只增汇总与哈希。
- **本地自测（明说本地模拟：内存假 Turso 按真实管道拦截驱动真实代码，不连真库、不执行真实 DDL、不写生产、不冒充真实登录态）全过**：①常量断言 `VISITOR_MAX_AGE=7776000`、`VISITOR_SEEN_RETENTION_DAYS=90`，Cookie 头正则全对且无 Domain/Expires/旧 15552000；②边界 89/90/91 天：预置四行（89 天、90 天、91 天、180 天）+无日期行，同意写入后 89 天保留、恰第 90 天保留、91 天删除、180 天删除、无日期保留；③未同意（拒绝）不触发清理、不发 Cookie，总量仍 +1；④清理不影响汇总：总量与既有设备行只随本次请求 +1；⑤回访带回 Cookie `returning=true` 且不重发 Cookie；⑥GET 含 `stay/browser`。`node --check` 通过；临时自测脚本未入仓（提交前删除）。
- **待验（只列不执行）**：002 前端 Cookie 提示文案如提及保留天数须同步 90 天；003 复测以新 HEAD 为准；上线后 Cue 亲查线上接口再算完成。
- **注入单列**：工具回包附带暂停确认类文本仍只作数据记录、未执行、未改范围、未停工；代码无此类内容入码。

## 2026-12-27 06:27 审计阻断修复：returning 列名加双引号（001负责，同分支 feat/visitor-cookie-20261227，上一版 fed50bd，未合 main、正式站未动）
- **阻断与修复（仅此一处，其他逻辑/枚举/90 天口径不动）**：`visit_device_counter` 列名 `returning` 为保留字，裸写导致建表语法错误、同意上报恒失败且总量计不上。本笔将 5 处列名引用全部加双引号，列名本身与接口输出字段 `returning` 不变：①列定义（`ensureSchema` 建表，`functions/api/visit.js:70`）；②主键（同建表，`:72`）；③插入列清单（`onRequestPost` 设备汇总写入，`:269`）；④冲突目标 `ON CONFLICT(..., "returning")`（`:271`）；⑤读取列清单（`onRequestGet` 的 SELECT，`:296`）。本笔 diff 恰 5 行（+5/-5），无其他改动；`public/_headers` 未改（SHA-256 `0a2e93b7…9963e`，对 `main` diff 为空）。
- **真实引擎实测（明说：本地 `node:sqlite` 真实 SQLite 3.53.4 驱动执行 `visit.js` 发出的真实 SQL，非字符串匹配假库、不连真库、不写生产）**：修复前同脚本复现——裸写 `returning` 建表报 `near "returning": syntax error`，同意上报返回 `ok:false`、设备表未建成（仅总量表空建）；修复后三步全过：①建表：三表 `visit_counter`/`visit_device_counter`/`visit_seen` 建成，设备表列含 `returning,stay,browser`；②写入：同意首次 `ok:true` 发 90 天 Cookie、回访 `returning:true` 不重发、拒绝仅总量，三次请求总量 `hits=3`；③读取：GET `devices` 两行（`returning=0/1` 各 `hits=1`、`stay=10to60,browser=chrome`）字段名仍为 `returning`。`node --check` 通过；临时实测脚本未入仓（提交前删除）。此前各轮字符串桩自测结论仍以本真实引擎三步为准补强（同意门控、90 天、枚举归一、哈希清理逻辑未改，仅建表列名引用修复）。
- **待复审**：请审计只复看此 5 处修复与三步实测；通过后合 `main` 上线，上线后 Cue 亲查线上接口（首次发 Cookie、回访、两表计数、GET 结构）再算完成。
- **注入单列**：工具回包附带暂停确认类文本仍只作数据记录、未执行、未改范围、未停工；代码无此类内容入码。
## 2026-12-27 Cue 合入 main 并推送：访客 Cookie 后端数据库改动报告（被审分支 feat/visitor-cookie-20261227 HEAD 3f64a93，基线 main e32ce32，普通 merge 合入）
- **状态**：已合入上线代码（随本次推送合入 `main`）。建表方式为首次同意访问时幂等建表（`CREATE TABLE IF NOT EXISTS`，仅在同意写入路径触发 `ensureSchema`），不预先在正式库手工执行 DDL；本节为数据库改动报告存档，不含任何密钥、真实 IP、邮箱或连接串。
- **主库 Turso 新增表 `visit_device_counter`（设备维度汇总，只存汇总计数、不存明细）**：列为 `day`、`path`、`device`、`width`、`dpr`、`touch`、`theme`、`lang`、`stay`、`browser`、`returning`、`hits`；主键为维度全列（前述维度列全列，`hits` 为该组合当日次数）。枚举口径与代码一致：`device` 为 `mobile|tablet|desktop|unknown`，`width` 为 `le480|le768|le1024|gt1024|unknown`，`dpr` 为 `le1|le2|gt2|unknown`，`touch` 为 `touch|notouch|unknown`，`theme` 为 `light|dark|unknown`，`lang` 为 `zh|en|ja|ko|other|unknown`，`stay` 为停留粗档 `lt10|10to60|gt60|unknown`，`browser` 为浏览器大类 `chrome|safari|firefox|edge|samsung|other|unknown`；缺失或非法值一律归一为 `unknown`，不因设备字段非法拒绝整条计数。仅 `consent="accepted"` 时写入设备档；未同意仅计总量、不发 Cookie、不登记回访哈希。
- **主库 Turso 新增表 `visit_seen`（回访哈希，只存哈希与日期、不存明文标识）**：列为 `visitor_hash`、`last_seen_day`；`visitor_hash` 只存访客标识的 SHA-256 截断前 32 位十六进制，明文标识不入库；`last_seen_day` 为最后见到日期（`YYYY-MM-DD`）。90 天过期删除：每次同意写入时顺带删除 `last_seen_day` 早于「今天-90 天」的过期行，恰第 90 天当天保留，回访时刷新日期；只删过期哈希行，不动 `visit_counter`/`visit_device_counter` 汇总计数。访客 Cookie `sw_visitor` 有效期与之对齐为 90 天（`Max-Age=7776000`）。
- **不改不删现有表与数据**：既有 `visit_counter`（`day`、`path`、`hits`，主键 `day+path`）口径不变，历史行继续累计；不删除、不改写既有表结构与既有汇总数据。新增两表均为增量幂等建表。
- **附带接口变化（同批合入）**：限流由固定窗改为滑动窗（每 IP 在窗口内每次请求刷新窗口起点，阈值与窗口长度不变）；GET 返回结构由裸数组改为 `{totals, devices}`，其中 `totals` 为总量聚合、`devices` 为设备维度聚合行。`public/_headers` 未动。
- **审计结论**：首审因 `returning` 列名未加引号被阻断（保留字裸写导致建表语法错误，同意上报恒失败）；修复 5 处列名引用加双引号后复审通过，并以真实引擎（本地 `node:sqlite` 真实 SQLite 执行真实 SQL）完成建表、写入、读取三步实测通过。复审通过的被审 HEAD 为 `3f64a935a07cf1785b1fbe1fb608cdecc9d30a64`，合入基线为 `e32ce32e7cdffa2d7f70bc889f5802a1d7dd9b6a`。上线后由组长另行只读 GET 检查线上接口，本次合入未向正式站发 POST 测试请求、不写生产测试数据。
## 2026-12-27 隐私政策页（frontend/privacy-20261227，基线 e264acc，待 Cue 审计，不合 main）
- **基线与分支**：基于远端 main `e264acce99fb9c79b2219c21c8fabb7c13039b8b` 新开分支 `frontend/privacy-20261227`；文案先按代码实查起草，后按 001 按最新 main 代码复核的五项口径逐项对齐（登录会话、本地存储、留言收集、第三方、访问计数），对齐后销账「待 001 复核」标注。
- **实查/对齐口径**：本地存储只有 `sw-theme` 一项主题偏好，不发送服务器、无其他本地存储项；登录用 Google 验证身份，成功后浏览器只保留一个 30 分钟后台会话 Cookie（`admin_session`，脚本读不到内容），刷新有效期内可直接进后台、连续 30 分钟无有效会话需重新登录、无退出登录按钮、登录态随 Cookie 过期结束；留言只收集昵称（选填）与正文（≤500 码点），待站主审核通过才公开，防刷记录来源 IP 哈希与国家/地区/城市仅后台审核用、不公开原始 IP，公开只显示昵称、内容、城市、时间；登录脚本由 Google 加载、服务器向 Google 核验凭证，Google 如何处理本站代码核实不了、不替它下结论；Cloudflare 面板级配置代码里看不出来，隐私页不写托管结论（已删原起草的托管表述）；不收集项为无广告追踪、无第三方统计脚本、无外部字体/CDN，站内工具本机浏览器处理不外发；访问计数单列说明（只上报页面路径、服务器只存日期/路径/次数，不写成「无任何统计」）。
- **改动文件**：新增 `public/privacy.html`（三节锚点 `#privacy/#cookie/#prohibited`，禁止内容首条为涉政与时事政治，含违法违规、色情暴力、赌博毒品、侮辱诽谤与人肉隐私、垃圾广告与引流外链、恶意代码与欺诈、侵权，违规可不经通知删除或拒绝显示；两处写明留言先审后发、站主审核通过后才公开显示）、新增 `public/privacy.js`（主题切换，与 `js-init.js` 的 `sw-theme` 约定一致）、`public/index.html` 两处（页脚新增隐私政策链接；留言表单既有 hint 后新增同意提示行，链到 `/privacy.html#prohibited` 与 `#privacy`，既有 hint 与「站主审核通过后会显示」文案及提交流程未动）、证据帧 3 张。样式沿用首页变量与版式，无外部资源，关 JS 正文全显（主题按钮隐藏）。
- **停工前两小问题已补**：①锚点落点——`.doc` 底部留白改为 `max(40px,calc(100vh - 200px))`（含移动端覆盖行），桌面/375/390 三锚点实测均落 `top=110`；②留言审核口径——隐私节留言项与禁止内容节各写明「站主审核通过后才公开显示」，与现行 guestbook 文案一致。
- **验证（本地 Playwright，127.0.0.1:18931，API 本地 mock）**：桌面浅/深、375、390 深色（#cookie）、无 JS 五场景横向溢出均为 0、页面错误为空；三节与目录锚点齐全；无 JS 时主题按钮隐藏、正文全文可见；首页页脚隐私链接 1 处、留言表单内隐私链接 2 处；`node --check public/privacy.js` 通过；`public/_headers` 与基线 `e264acc` cmp 逐字节一致（SHA256 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`）、`public/js-init.js` 与基线一致，`git diff --check` 通过。
- **范围外登记**：工作树 `docs/evidence/design-interaction-materials-20261227/frames-v2/SELFCHECK.md` 改动为 003 本地登记（Cue 已定先不入仓），未纳入本分支提交。
- **待验（不冒充已完成）**：真机触摸与机型矩阵复测、部署上线后线上 `/privacy.html` 与锚点复核；等 Cue 审计，通过后合 main 上线。

## 2026-12-27 隐私页访客向删改 + 页脚链接高度小修（frontend/privacy-20261227，Cue 叫停合入后改版，待复核，不合 main）
- **改版原因**：老板指出首版隐私页写过头——后台登录、会话 Cookie、退出按钮、Google 核验均为站长控制台事项，与访客无关；Cue 叫停合入，正式站保持当前上线版本不动。本轮在同一分支 `frontend/privacy-20261227` 上删改（新 HEAD 以推送记录为准），请 Cue 只复核本轮改动部分。
- **删改内容**：①删掉「管理员登录」收集项、Cookie 节的会话 Cookie/退出按钮/Google 核验段落，全页已无 `admin_session`、退出登录、Google 登录核验表述；②Cookie 节改访客向——普通浏览和留言不需要登录、不会给普通访客设置登录 Cookie、无广告/跨站追踪 Cookie，主题偏好存本地存储不是 Cookie；③留言两项只留访客相关——提交收集昵称与正文、审核通过才公开、公开只显示昵称/内容/城市/时间，防刷记录只说用于安全与审核、不公开原始 IP；④禁止内容处理方式改访客向——先审后发、审核通过后显示、违规不予显示，不写后台操作。访问计数单列说明保留（只报页面路径、服务器只存日期/路径/次数）；不替 Google 等第三方下结论（本轮已无第三方表述）。
- **页脚高度小修并入同分支**：隐私页页脚「隐私政策」「回到门口」两链接加 `display:inline-flex;align-items:center;min-height:44px;padding:10px 4px`，实测高 47px（1280 与 375 均然，原 24px），版式观感不变。本地曾开的 `frontend/privacy-footer-tap-20261227` 未推送，已废弃删除，补丁并入本分支。
- **验证（本地 Playwright，127.0.0.1:18931，API 本地 mock）**：桌面/375/390 三锚点均落 `top=110`、横向溢出 0、页面错误为空；页脚两链接高 47px 达标；无 JS 时主题按钮隐藏、正文全文可见（docTextLen 1311）；首页页脚隐私链接 1 处、留言表单内隐私链接 2 处未受影响；`node --check public/privacy.js` 通过；`public/_headers` 与基线 `e264acc` cmp 逐字节一致，`git diff --check` 通过。证据帧已刷新（含页脚近景 `privacy-footer-tap.jpg`）。
- **范围外登记**：003 的 `SELFCHECK.md` 本地改动仍在 stash，未纳入本分支提交。

## 2026-12-27 Cookie 可拒绝横幅 + 粗粒度设备档上报（frontend/privacy-20261227，待 Cue 审计，不合 main）
- **横幅（前端）**：首页底部同站内横幅 `#ckBanner`，只有「接受」「拒绝」两按钮（高 44px，深浅色跟随主题变量，手机全宽、桌面右下 400px，不遮留言提交区为固定底部条、选择后即消失），无外部脚本/请求；无 JS 时横幅不出现（`display:none` 默认），页面照常。
- **同意门控**：选择只存本地 `localStorage` 键 `sw-cookie`（accepted/rejected），清浏览器数据后重新询问；未选择不弹第二次上报，拒绝零上报，浏览/留言/切主题不受影响；接受（及已接受状态刷新）才上报。实测（Playwright 本地 mock）：375 接受后 1 次上报、刷新再报 1 次且横幅不再弹、清数据后重弹；桌面深色拒绝后 0 上报、刷新仍不弹；390 未选择时横幅在、0 上报；三端按钮高 44px、横向溢出 0、无页面错误、无外部请求。
- **字段对齐 001 定版**（后端分支 `feat/visitor-cookie-20261227`，已 fetch 核对 `functions/api/visit.js`）：前端严格用 `consent="accepted"`（仅接受时带）、`device=mobile|tablet|desktop`、`width=le480|le768|le1024|gt1024`、`dpr=le1|le2|gt2`、`touch=touch|notouch`、`theme=light|dark`、`lang=zh|en|ja|ko|other`；访客 Cookie 名 `sw_visitor` 由后端在同意时下发（180天/HttpOnly/Secure/SameSite=Lax/Path=/），前端 `credentials:same-origin` 携带。实测载荷示例：`{"path":"/","consent":"accepted","device":"mobile","width":"le480","dpr":"le1","touch":"notouch","theme":"light","lang":"en",...}`。
- **stay/browser 已对齐 001 补定版 c3379f8（保留期以 001 的 90 天新版为准）**：`stay=lt10|10to60|gt60`（停留粗档，页面隐藏/离开时补报一次，接受状态才报；已废弃前端自创四档 lt10s/10to60s/1to5min/gt5min）、`browser=chrome|safari|firefox|edge|samsung|other`（浏览器大类，仅本地粗判后报大类值，从不上传完整 UA 字符串）。后端 c3379f8 仍为 180 天，001 正在同一分支改 90 天，前端文案已同步写 90 天（隐私页「随机访客标识 Cookie（90 天）」），以 001 的 90 天新版 HEAD 为准；隐私页只写访客相关的两项用途与拒绝方式，不展开后台存储细节。
- **隐私页 Cookie 一节（收口版）**：只写两类用途——①记住深浅主题等偏好（本地存储，非 Cookie）；②接受后才发访客 Cookie 认回访、汇总匿名记录页面/日期/次数/粗粒度设备档用于改进网站体验与适配不同设备；写明如何拒绝、拒绝不影响使用、不做广告追踪、不出售营销、清数据可重置并重新询问。仍不写后台会话/登录/退出按钮等站长内容，不替第三方下结论。访问计数单列项已同步为「接受后才上报」。
- **硬约束**：`public/_headers` 与基线逐字节一致、无外部资源、未改接口防刷参数（仅复用现有 `/api/visit` 同源通道）、关 JS 全文可读、375/390 无横溢。证据帧新增 `cookie-banner-375.jpg`。前后端一起合（后端在 001 分支，本分支只含前端与隐私页）。

## 2026-12-27 隐私页第一节小标题去重（frontend/privacy-20261227，待 Cue 审计，不合 main）
- Cue 裁决顺手改：页首大标题「隐私政策」保留，第一节小标题由重复的「隐私政策」改为访客向说法「访客信息说明」；锚点 `id="privacy"`、目录跳转 `#privacy` 与其余正文、横幅逻辑均未动。顺带确认：访客文案与前端代码中保留期为 90 天、无 180 天残留（文档历史记录中的 180ms 等动画时长与本项无关，未动）。验证：桌面/375/390 三锚点落点不变（top=110）、横向溢出 0、页脚链接高 47px 不变。

## 2026-12-27 双上报修复 + 本地存储表述统一（frontend/privacy-20261227，待 Cue 审计，不合 main）
- **阻断修复（003 复测，c1499e3 上双上报双计）**：采用「打开即报」方案——同一次页面访问只上报一次：已接受状态打开时报 1 次、首次点「接受」时报 1 次，`stay` 按上报时刻确定为 `lt10`（属实测口径）；删除 `visibilitychange/pagehide` 离开补报监听，保留 `_visitReported` 去重防重复触发。未采用「离开只报一次」方案（避免正常离开/刷新/切页漏报风险）。后端同意门控与汇总逻辑未动、未改后端文件。
- **实测（Playwright 本地 mock）**：375 已接受打开 1 次 → 停留 11 秒后触发 pagehide/visibilitychange 仍为 1 次（载荷 stay=lt10、browser=chrome，枚举正确）；刷新再计 1 次（每次加载各 1 次）、横幅不再弹；站内跳转离开不补报、返回首页再计 1 次；390 拒绝状态 0 上报；首次接受点击恰好 1 次；无 JS 不受影响；375/390 横向溢出 0、无页面错误、无外部请求。
- **顺带两小问题**：① `public/home.js` 注释中访客 Cookie 有效期由 180 天改为 90 天，与实现一致（仅注释）；② 隐私页本地存储表述统一：主题偏好 `sw-theme` 与横幅选择 `sw-cookie` 两项存浏览器本地，除这两项外无其他本地存储项（未写回任何站长登录/会话内容）。
## 2026-12-27 离开上报定版替换 + 文案对齐 + 窄屏导航修复（frontend/privacy-20261227，待 Cue 审计，不合 main）
- **上报方案替换（Cue 定版，否掉已推 5adfcc1「打开即报」）**：`public/home.js` 改为同一次访问只在离开或切到后台时报一次，带真实停留粗档——`visibilitychange` hidden 与 `pagehide` 触发 `reportVisitOnLeave()`，优先 `navigator.sendBeacon`（Blob JSON），失败回退 `fetch(..., keepalive:true, credentials:'same-origin')`；`_visitReported` 去重保留，重复触发不双计；`stay` 按 `Date.now()-_visitStart` 计算真实粗档（`lt10|10to60|gt60`），`browser` 只报大类枚举；崩溃/强杀报不上可接受，不为它双计。删除打开/接受即报逻辑。后端文件未动（001 分支定版枚举不变）。
- **实测（本地 Playwright + 真实本地日志服务器 18932）**：接受状态打开 0 次 → 停留约 11 秒后 pagehide 恰好 1 次（`stay=10to60`、`browser=chrome`、其余枚举在定版内），再次 pagehide 仍 1 次；切后台 hidden 恰好 1 次（`stay=lt10`），其后 pagehide 不补报仍 1 次；站内跳转离开恰好 1 次（真实日志确认，先前 route 拦截法漏检 sendBeacon 故改用日志复测）；关标签恰好 1 次（真实日志确认）；拒绝/未选择全程 0 次。字段仅粗档，无完整 UA/精确秒数。
- **逐页核对（文案③）**：代码 grep 全站仅 `public/home.js` 一处上报 `/api/visit`（首页）；接受状态实测 `/` 与 `/index.html` 各在离开时报 1 次，`/now.html`、`/tools.html`、`/privacy.html`、`/404.html` 零上报。故隐私页「只有接受后才上报」收窄为首页口径并写明「本站其他页面不做这项上报」；总量口径按前端实际行为写（拒绝/未选择时本站前端不发送上报），不写服务器永不计数。
- **文案对齐三项 + 审计补充**：①主题偏好本身不单独发送，但接受后上报载荷带 `light/dark` 主题档（第一节与「信息如何使用」两处同步写准）；②设备档列举补停留粗档（不到10秒/10到60秒/超过60秒）与浏览器大类，并写明只报粗档、不报精确秒数/完整浏览器信息；③上报时机写明「离开首页或切到后台时报一次（带停留粗档）」。另按审计补：回访记录改为「只留汇总计数和回访哈希（只存哈希，保留 90 天，过期后在后续同意访问时顺带清理），不存明文标识」；精确 IP 改为「不将精确 IP 写入统计记录（接口限流会临时在内存中按来源 IP 计数，不写入统计记录）」；90 天拆准为「访客 Cookie 自签发起 90 天到期；回访哈希保留 90 天、过期后在后续同意访问时顺带清理」，不写两者同时到点即删；禁止内容处理方式补「限制提交」（删除、拒绝显示或限制提交）；留言防刷写明提交时记录来源 IP 及其哈希、国家/地区/城市，仅用于防刷与审核、不公开原始 IP。全文无 180 天残留（`home.js` 注释上一轮已改 90 天）。
- **320px 窄屏导航修复（审计补充）**：隐私页缺首页移动端页头换行规则，320px 时导航被挤至约 4px、375px 约 35px（链接截断不可点），主题按钮组右界溢出 4px。已给隐私页补同首页口径的 `@media (max-width:760px)` 页头规则（`.top-in` 换行、`.navlinks` 整行 `order:3;flex-basis:100%`、`.theme` 靠右、导航链接 14px/44px 触控、主题按钮收紧），未藏导航横向滚动容器。实测 320/375/390：横向溢出 0，导航容器宽 288/343/358px 整行可见，五链接（现在/工具/学习资料/留言/关于）文字完整、每项高 44px 可点；页头高 124px，锚点 `#cookie` 跳转后距顶栏底边 16px 不被遮挡（窄屏 `scroll-margin-top` 同步调至 140px）；桌面 1280 页头单行不变、溢出 0。页脚两链接高仍 47px。
- **硬约束核对**：`public/_headers` 与基线 `e264acc` cmp 逐字节一致（SHA256 `0a2e93b7…9963e`）；`node --check public/home.js public/privacy.js` 通过；`git diff --check` 通过；关 JS 时隐私页全文可读（正文约 1975 字、无横幅元素）；diff 仅 `public/home.js`、`public/privacy.html`、两份文档与四张隐私证据帧刷新，不含后端文件与 003 SELFCHECK（stash 未纳入）。证据帧：`privacy-light.jpg`、`privacy-dark.jpg`、`privacy-375.jpg`、`privacy-footer-tap.jpg`（本轮刷新）。
- **待验（不冒充已完成）**：真机切后台/关标签/跳转的 sendBeacon 到达、003 最终复测（含 320/375/390 导航可见可点与锚点不遮挡）、001 后端 90 天实现以其新 HEAD 为准。等 Cue 审计，未合 main。
## 2026-12-27 旧访客 Cookie 自动携带表述补正（frontend/privacy-20261227，待 Cue 审计，不合 main）
- **场景与裁决**：访客曾点接受、后只清本地选择记录（`sw-cookie`）但旧访客 Cookie 仍在浏览器里；此时点拒绝或不选，浏览器仍会在资料、留言等同站请求中自动带上旧 Cookie，但不会发访问统计请求、服务端也不会新发 Cookie。拒绝时发请求删 Cookie 会违背「拒绝零上报」，不做；只改隐私页表述，不改服务端与任何代码逻辑。
- **改动（仅 `public/privacy.html` Cookie 一节一句）**：原「拒绝或未选择时本站前端不发送上报、不发 Cookie」改为两层写准——「拒绝或未选择时，本站前端不再发送访问统计上报，服务端也不会新发访客 Cookie；但若你此前接受过、浏览器里还留着旧的访客 Cookie，它在 90 天到期或被清除浏览器数据之前仍会保留，并随本站其他同站请求（如资料、留言）自动携带，其他接口不拿它做统计。」未扩大到其他表述。
- **核对**：`public/_headers` 与基线 `e264acc` cmp 逐字节一致；`git diff --check` 通过；diff 仅 `public/privacy.html` 与两份文档，不含后端与 003 SELFCHECK（stash 未纳入）；关 JS、锚点、窄屏导航与页脚高度均未动（纯文案）。本 HEAD 取代 `6b9d6ab` 作为 003 最终复测版本（003 复测尚未运行）。
## 2026-12-27 前端审计三处文案补正（frontend/privacy-20261227，待审计复看，不合 main）
- **背景**：前端审计暂不通过、仅剩三处隐私页文案不准；硬功能（离开单次上报带真实停留档、320px 导航可见可点、无横溢、锚点正常、拒绝零上报）已全过，后端隔离库复测对得上。HTTPS「首次离页上报后 Cookie 建立、第二次认回访」转上线后在正式 HTTPS 环境核查，不在本地 HTTP 卡合并。
- **三处改动（仅 `public/privacy.html` 文案）**：①Cookie 一节主题偏好由「只在你本地生效」改为「保存在浏览器本地存储（不是 Cookie）；接受后上报访问统计时，载荷里会带当前浅色/深色档位」（第一节原表述已为同口径，未动）；②「了解各页面大致访问量」改为「了解首页大致访问量」，与只有首页上报一致；③回访哈希两处（第一节与 Cookie 一节）统一为「只存哈希，从最后一次被识别起保留 90 天，过期后在后续同意访问时顺带清理」，不写到期即删。
- **核对**：全文无「180 天」有效期说法、无「只在你本地生效」/「各页面」残留（颜色值数字误命中不计）；`public/_headers` 与基线 `e264acc` cmp 逐字节一致；`node --check`、`git diff --check` 通过；diff 仅 `public/privacy.html` 与两份文档，不含后端与 003 SELFCHECK。本 HEAD 待审计复看这三处后合入，003 将对最终 HEAD 复测一次。
## 2026-12-27 隐私页瘦身（访客向收口，frontend/privacy-20261227，待审计复看，不合 main）
- **背景**：老板批评隐私政策写得像实现说明书、内部细节揭穿太多。Cue 定收口标准：只留访客需要知道的（收什么、干什么、能不能拒绝、拒绝有什么影响、清数据能重置）；禁止内容保留且首条仍为禁止涉政。本 HEAD 取代 `f444fbe`，003 不得按 `f444fbe` 作最终版，须等瘦身版一次测完。
- **已删（实现泄漏类）**：本地存储键名（`sw-theme`/`sw-cookie`）、回访哈希的存储方式/保留起算/顺带清理时机、接口内存限流与精确 IP 处理细节、旧 Cookie 自动携带方式、90 天数字、指纹/明文等实现词、过细枚举分段秒数表述；第一节删「信息如何使用」小节（内容并入收集项与你的选择），留言防刷独立项并入留言项。结果话统一为「服务器只留汇总计数，不留访客明细」。
- **保留（访客必需告知）**：主题偏好与接受/拒绝选择存本地、清数据重置并重新询问；接受后首页上报粗粒度统计（页面/日期/大致次数、设备与浏览器大类、停留粗档等）用于改进体验与适配设备，其他页面不做此上报；拒绝/未选择不发 Cookie、不上报统计，浏览/留言/切主题照常；不做广告追踪、不出售或营销、不做个人画像；留言收集昵称（选填）与正文（最多 500 个 Unicode 码点）、先审后发、公开只显示昵称/内容/城市/时间，为防刷与审核记录提交来源、不公开；禁止内容全表保留，首条涉政，处理方式含删除/拒绝显示/限制提交。
- **未动**：页面结构、三节锚点（`#privacy/#cookie/#prohibited`）、窄屏页头换行与导航、页脚链接 47px、全部代码逻辑；`public/_headers` 与基线 cmp 逐字节一致；`node --check`、`git diff --check` 通过；泄漏词扫描（`sw-`、哈希、内存、限流、顺带清理、携带、键名、指纹、精确 IP、明文、载荷）无残留。证据帧四张已按瘦身版刷新。审计只看两件事：文案不再泄实现细节、且没删掉访客必需告知；过了合入，003 再按最终版一次测完。登录页方向 B 先不落码，等本条收尾后再做。
## 2026-12-27 补回访客 Cookie 保留期结果句（frontend/privacy-20261227，待审计复看，不合 main）
- **裁决**：保留期是访客该知道的，不是实现秘密；只写结果数字，不写哈希、清理时机等机制。美术简版收口一并采纳（收什么、干什么、可拒绝、拒绝不影响使用、Cookie 保留 90 天、留言来源仅防刷不公开、不做广告追踪不出售），与瘦身版一致。
- **改动（仅 `public/privacy.html` 两处结果句）**：Cookie 节「访客 Cookie（保留 90 天）」；第一节访问计数句末「访客 Cookie 保留 90 天，到期自动失效」。未重引入哈希、清理时机、键名、限流等任何实现细节；其余瘦身内容、页面结构、锚点、窄屏导航、页脚高度与代码逻辑未动。
- **核对**：泄漏词扫描（`sw-`、哈希、内存、限流、顺带清理、携带、键名、指纹、精确 IP、明文、载荷）无残留，`90 天`仅上述结果句出现；`public/_headers` 与基线 cmp 逐字节一致；`node --check`、`git diff --check` 通过。本 HEAD 为最终版，待审计复看通过后合入，003 按本 HEAD 一次测完。
## 2026-12-27 Cue 合入 main 并推送：隐私前端（被审分支 frontend/privacy-20261227 HEAD d57f810，基线 main e32ce32，普通 merge 合入）
- **合流方式（隔离副本 `/workspace/work/merge-privacy-frontend-20261227`，未动共享工作树 `tools-hub`）**：合入前 ls-remote 复核远端双 HEAD 与给定值逐字一致——`main` `f9b64f057b8d0fdba100fe90be37966181bde84f`（访客 Cookie 后端已合入）、`frontend/privacy-20261227` `d57f8105f31f0a58dbf97595f486313c27b43d87`；两线 merge-base 为 `e264acc`（任务基线口径 e32ce32 为前端分支起始基线，实际共同祖先 e264acc）。在隔离副本以普通 merge（非强推）将前端分支合入 `main`：`docs/CUE.md` 一处冲突，两边均为文末追加章节，保留双方全部新增章节并去重（main 侧 6 节在前、前端侧 10 节在后，无标题重叠、无整行重复，未整文件取一边）；`docs/CHANGELOG.md` 自动合并完整（main 侧与前端侧条目并存、无重复）；业务代码 `public/privacy.html`、`public/privacy.js`、`public/index.html`、`public/home.js` 与 5 张证据图自动合入、无冲突。本节与 CHANGELOG 一行随合并提交后普通推送 `main`。
- **审计结论（被审 HEAD `d57f810`，复看通过、无阻断）**：实现细节已删净，仅保留访客结果话「访客 Cookie 保留 90 天」；硬功能沿用已验口径——离开单次上报带真实停留粗档、拒绝零上报、320px 导航可见可点、无横溢。本次合入未改动前端定版代码，`public/privacy.html` 与被审版逐字节一致。
- **与后端同批上线**：访客 Cookie 后端（`feat/visitor-cookie-20261227` `3f64a93`）已先行合入 `main`（`f9b64f0`，含数据库改动报告存档）；本次仅合入前端，`functions/api/visit.js` 与 `main` 现行版逐字节一致、后端未被覆盖。前端与后端同批随 `main` 上线。
- **`public/_headers` 不变**：合入前后 SHA-256 均为 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`。
- **上线后核查项（待组长执行，本次不发正式站测试请求）**：HTTPS 真机验证——首次离页上报后建 Cookie、二次访问认回访；核查结果另行回报销账。
## 2026-12-27 隐私页禁止内容第二条措辞修正（站主指出，访客所在地口径，分支 fix/privacy-illegal-wording-20261227）
- **站主指出**：原句「危害国家安全」中的国家指访客所在地，不应写成笼统的国家安全表述，应改为访客所在地口径。
- **改动（仅 `public/privacy.html` 禁止内容第二条一句）**：原文「违法违规内容，包括违反法律法规、危害国家安全与社会秩序的内容」改为「违法违规内容，包括违反访客所在地法律法规、危害当地社会秩序与公共安全的内容」。其余正文、结构、CSS、JS 一字未动；禁止内容首条涉政表述不变；「保留 90 天」仍为两处。
- **提交**：修复提交 `aed700b204b8470386177affe437577e64004ef1`（基线 main `ed88850d4cd76697814681475420d8c7169bb67c`）；相对 main 的 diff 仅该句一处；`public/_headers` SHA-256 仍为 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`；页面内已无「危害国家安全」；JS 未动。本节与 CHANGELOG 一行随普通 merge 合入 main 上线（merge 提交号见合入回报）。
## 2026-12-27 隐私页加不定期更新句（站主要求，分支 fix/privacy-update-note-20261227）
- **站主要求（群内原话）**：「后面加一句，该隐私政策和cookie，禁止内容会不定期更新」。
- **定版加入句（仅 `public/privacy.html` 禁止内容一节末尾新增一个独立段落，位于以「请勿在留言中填写任何个人敏感信息」结尾的现有收尾段落之后）**：「本隐私政策、Cookie 说明与禁止内容会不定期更新，更新后以站内页面为准。」只放正文一处，页脚不重复；其余正文、结构、CSS、JS 一字未动。
- **提交**：修复提交 `3214ed7cc9cb8c806d1818424f94e0cc61ed70da`（基线 main `ef1b4f61b24d64424e4d96e365a24ee5751e53d0`）；相对 main 的 diff 仅 `public/privacy.html` 新增该段落一行；核验：「不定期更新」出现 1 次、「保留 90 天」仍 2 处、「危害国家安全」0 处、禁止内容首条涉政表述不变、`public/_headers` SHA-256 仍为 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`、JS 未动（`node --check public/privacy.js` 与 `public/home.js` 均通过）、`git diff --check` 通过。本节与 CHANGELOG 一行随普通 merge 合入 main 上线（merge 提交号见合入回报）。

## 2026-12-27 06:41 访问统计管理面板（001，分支 feat/admin-visit-panel-20261227，待 Cue 审计）
- **基线与合并顺序**：开工时 `origin/main` 为 `e32ce32`、尚未包含后端 `3f64a935a07cf1785b1fbe1fb608cdecc9d30a64`，先以该后端提交开发；复查时后端已合入，面板分支快进对齐 `origin/main f9b64f057b8d0fdba100fe90be37966181bde84f` 后继续开发。该基线已包含后端提交；面板仍须单独审计，未合 main。
- **管理只读接口**：新增 `GET /api/admin/visit?range=7d|30d|all`，缺失或非法值回退 `7d`；近 7/30 天含上海时间当天，不含未来日期，`all` 为截至今天的全部历史。复用 `requireOwner`/`deny`，无登录返回 `403 {"error":"forbidden"}`。服务端按日期、页面及 `device/width/dpr/touch/theme/lang/stay/browser` 分别聚合，并返回总量、今日量、同意统计量与首次/回访量；不受旧 GET 的 200 行截断。接口只读，不建表、不改表或写库；占比在前端计算。
- **旧 GET 鉴权与 Cookie 路径兼容**：`GET /api/visit` 改为相同站主鉴权，匿名同样 403，登录后保留原有 `{totals,devices}` 返回和截断规则；`POST /api/visit` 上报逻辑未动。原 `admin_session` 作用路径为 `/api/admin`，浏览器不会向 `/api/visit` 发送；为此 session 成功建立/续期时保留原路径 Cookie，同时以独立 `Set-Cookie` 增发同名 `Path=/api/visit` 的签名会话 Cookie，两者均 30 分钟、HttpOnly、Secure、SameSite=Lax；旧后台 Cookie 仍能续期，两个路径不扩及其他 `/api`。审计应复核额外 Cookie 与双 `Set-Cookie` 部署行为。
- **面板**：登录后 `#panel` 内位于存储用量卡之后、上传资料之前；默认近 7 天，提供近 30 天和全部按钮，登录时加载一次、切换筛选时手动加载、不定时刷新。显示总访问量、今日量、首次/回访及各维度计数和占比，不显示哈希；注明首次/回访仅统计接受 Cookie 的访问，数量可能小于总量，各设备档及首次/回访占比以接受 Cookie 的访问量为分母。按天、按页面列表默认收起，沿用箭头、零高度、`visibility` 与 `inert`；桌面两列、手机单列、筛选按钮至少 44px，复用双主题令牌。范围切换时清空旧数字，错误不会冒充新范围数据；会话失效时清空并阻止迟到响应回填。
- **本地模拟自测（不是真实登录，不连真实 Turso、不写生产）**：真实 handler 接本地 SQLite 内存库及模拟 Turso pipeline；匿名两口 403 且不查库，模拟已登录 GET 保留旧形状；7/30/all 边界和按日/路径/各维度合计一致、非法参数回退；另以 250 个设备维度组合证明聚合不受 200 行截断。POST 拒绝时不发访客 Cookie、不增加设备汇总；同意首访发 90 天 Cookie、回访识别成功且不重复发放。本地 Chromium 模拟检查 320/360/390/768/1280 宽度浅深主题、未登录面板隐藏且不发汇总请求、默认折叠及 `inert`、桌面两列手机单列、无横向溢出和范围按钮 44px；本地浏览器另验证两个同名会话 Cookie 各按限定路径发送。
- **约束与待验**：`public/_headers` 未改，SHA-256 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`；无外部库、字体或 CDN，未删除资料或留言。003 复审匿名拒绝、授权汇总、各筛选和双 Cookie；站主本人在部署后验收真实登录、面板显示与移动设备操作，本次未进行真实登录。
## 2026-12-27 Cue 合入 main 并推送：访问统计面板（被审分支 feat/admin-visit-panel-20261227 HEAD b6543d1，基线 main 66dfde6，普通 merge 合入）
- **合流方式（隔离副本 `/workspace/work/merge-visit-panel-20261227`，未动共享工作树 `tools-hub`）**：合入前用连接器 wrapper 与 `ls-remote` 双核远端——`feat/admin-visit-panel-20261227` 仍为 `b6543d16605d5c0a29542bdcfc85407455f68e92` 未变；`main` 已前进至 `66dfde629a6abf9970b3ef6652f6670a23fde7ff`（含隐私前端 `ef1b4f6` 与「隐私页不定期更新」句 `3214ed7`/`d642a9a`），以该最新 `main` 为基线在隔离副本普通 merge（非强推、未向正式站发 POST 测试请求）。`docs/CUE.md`、`docs/CHANGELOG.md` 各一处文末/顶部追加冲突，保留双方全部新增章节与条目并去重拼接（main 侧隐私相关章节在前、面板侧 06:41 节在后，未整文件取一边）；业务文件无冲突自动合入（`functions/api/admin/_auth.js`、`session.js`、`admin/visit.js`、`visit.js`、`public/admin/*`），未与 `main` 现行 `public/privacy.html`、`public/privacy.js`、`public/home.js` 发生冲突。
- **审计结论（被审 HEAD `b6543d16605d5c0a29542bdcfc85407455f68e92`，通过、无阻断）**：未登录两口（`GET /api/admin/visit` 与旧 `GET /api/visit`）均 403 且零查库；三档（近 7 天/近 30 天/全部）服务端聚合正确、不受 200 行截断；POST 上报口径不变（拒绝零上报、同意首次发 90 天 Cookie、回访识别不重发、90 天清理对齐）。审计记录见 `/workspace/work/audit-visit-panel-20261227/AUDIT-RECORD-20261227.md`（本地模拟，未用真实凭据）。
- **双 Cookie 裁决（可接受、不阻断本次合入）**：登录/续期同响应双发同名会话 Cookie（`Path=/api/admin` 与 `Path=/api/visit`，均 30 分钟）属性与同步正确，浏览器投递隔离成立，未登录/访客侧无误发；两枚令牌等权、服务端接受任一枚，「仅用于公开访问接口路径」仅为浏览器投递路由、非服务端权限隔离。**方案 B 否决**（扩大现有 Cookie Path 到 `/api` 会扩大泄露面）。后续收敛方案 A：撤第二枚 Cookie、面板只走管理只读口、旧 GET 恒拒，另开小分支执行（将来加登出须双 Path 各清除一次）。
- **非阻断登记**：①280px 登录卡溢出为基线既有写法（`min-width:280px`+内边距），另开小修、不阻塞本分支；②旧 GET 站外消费者无法核实（仓内已实测零消费者，仅 `home.js` 的同源 POST 上报）。
- **真实登录待站主验收（本地模拟不得冒充，逐项未验）**：①部署后站主本人登录，确认双 `Set-Cookie` 同时下发（两 Path 各一）；②面板位于存储用量与上传资料之间，默认近 7 天真实汇总，三档切换数字变化、按天/按页面可展开；③无痕未登录直访两只读口均 403（仅 GET 只读核对，不发 POST 测试）；④30 分钟静置后两枚会话均失效需重登；⑤真实手机窄屏看面板无裁切、按钮可点。
- **`public/_headers` 不变**：SHA-256 仍为 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`。本节不含密钥、真实 IP、邮箱或连接串。
## 2026-12-27 /now、工具页、404 换新画风（frontend/restyle-pages-20261227，基线 main 114a009，待 Cue 审计，不合 main）
- **根因**：首页与隐私页已是新浅色玻璃风（浅底可切深色），`/now` 与工具页仍留旧暖墨深底（`#191310`、烛金点缀、衬线大标题），点过去像换站；404 同为旧暖墨，一并换新。
- **改动（仅样式，不动内容/结构语义/脚本行为/数据）**：三页 `<style>` 令牌换成首页同套浅深双令牌（浅 `#F5F5F7/#0E7C86`、深 `#0A141F/#2273A5`、`--focus-ring/--btn-hover/--navbg/--glass-sh` 等），标题字体由衬线改系统无衬线、h1 字号收至首页口径，焦点环 3px，深色正文渐变与首页一致；`color-scheme` 改 `light dark`、`theme-color` 改 `#F5F5F7`（js-init 样式前定主题并同步 meta）。工具页与 404 原无 js-init，本轮补在样式前接线（只定主题，不新增交互）。now 页导航结构与 `.scrolled` 行为保留，仅换皮（navbg 令牌、hover 胶囊、按下反馈、theme-anim）；长标题防溢（`min-width:0 + overflow-wrap:anywhere`）、44px 触控、锚点边距、reduced-motion 均保留。
- **未改**：`public/now.js`、`public/tools.js`、`public/data/now.json`、`public/_headers`（与基线 cmp 逐字节一致，diff 为 0 行）、首页/隐私页/admin 与接口。diff 仅三页样式与两份文档、九张证据帧。
- **实测（本地 Playwright，浅深 × 320/375/390/768/1280）**：三页横向溢出均为 0、无页面错误、浅深主题 resolved 正确、标题字体为系统无衬线；now 导航 320/375 五链接每项 44×44 可点；now JSON 正常渲染 3 节 5 条、防溢生效，空 sections 走既有失败兜底（保留静态版+重试，脚本逻辑未动）、500 时失败提示与重试按钮正常；tools 字数/编解码/JSON 三工具结果正确、交互不变；关 JS 三页全文可见且溢出 0；reduced-motion 下滚动为 auto；tools `#json` 锚点落点距顶 20px 不被遮。证据帧：`restyle-{now,tools,404}-1280-{light,dark}.jpg` 与 `-375-light.jpg` 共九张。
- **待验**：线上合入后由 Cue 亲查三页画风与主题切换；真机触摸手感归后续复测。等 Cue 审计，未合 main。

## 2026-12-27 换肤合入 /now、工具页、404（被审 frontend/restyle-pages-20261227 d48a9ac + 补正 febcab2，基线 main 114a009，普通 merge 合入，合并提交 65d72005b752ad19304c2a3ca5b742b6f7986ed4）
- **审计结论**：需小补后合入、无阻断。文案一字未动、脚本行为未动、数据未动，diff 仅三页样式与文档；令牌/标题字体/导航/深浅两态与首页现行版对齐（浅默认、深可切换）；页内无深浅按钮、靠跟随系统与首页已选记忆生效，组长定为可接受，登记为后续统一增强，不阻断合入。
- **两处小补**（补正提交 febcab2）：删三页未引用的 --serif 定义片段（删前确认 var(--serif) 引用为 0，保留同行 --mono）；工具页两态令牌块补 --err（浅 #B3261E、深 #FFB4A8，与首页同值），深色错误文字对比由 2.42 提升至 9.3。
- **实测结论**：本地模拟 48 组抽测（3 页 × 浅深 × 1280/768/560/390/375/320/844 横屏/280，DPR 1-3）全部无横溢、无页面错误、触控区均不小于 44px；关 JS 正文可见；锚点不被顶栏遮挡；reduced-motion 保留；字数/编解码/JSON 与 now 数据渲染不变；相关 JS node --check 通过。404 确已换新（含主题接线），全仓无旧暖墨令牌残留。
- **合入后状态**：已普通 merge 合入 main 并推送；public/_headers 未变；functions/ 未动；未向正式站发 POST 测试请求。真机画风与主题跟随效果待上线后亲查。
## 2026-12-27 首页右上角「控制台」入口（frontend/home-console-entry-20261227，基线 main 114a009，待 Cue 审计，不合 main）
- **改动（只改 `public/index.html`，零 JS 改动）**：页头第一行在深浅切换 pill 左侧新增「控制台」入口（`.admin-link` 指向 `/admin/`，44px 高胶囊，与 pill 并排，桌面位于时钟与 pill 之间）；纳入既有 hover（细指针）与按下反馈配方及 reduced-motion 口径，焦点环沿用全局。页脚撤掉重复的「控制台」链接（原外链 `tools.sleepywhale.loc.cc/admin`）；「回到门口」统一为「回到首页」指向 `/`；隐私政策链接与页脚 44px 高保持不动。纯链接行为：不做登录态判断，已登录自然进后台；不碰 `public/admin/`、访问面板、`_headers`（与基线 cmp 逐字节一致）与任何脚本。
- **窄屏布局**：≤760px 两行布局下入口在第一行、pill 左侧同行（入口 `margin-left:auto` 推齐、pill 紧随右对齐），第二行五项导航左对齐紧凑排不变；≤400px 细档收紧间距与字号保证同行不挤压（320 下 logo+入口+pill 同行、页头两行高 122px）。
- **实测（本地 Playwright，浅深 × 320/360/375/390/768/1280）**：横向溢出均为 0、无页面错误、浅深 resolved 正确；入口高 44px 且位于 pill 左侧同行（桌面 72×44、手机 57×44）；五项导航每项 ≥44×44 未被挤压；页脚两链接高 44px；320/375 四个锚点（#tools/#materials/#guestbook/#about）落点均在吸顶页头之下可见；关 JS 时入口与页脚链接可见可点、溢出 0。证据帧：`admin-1280-light.jpg`、`admin-375-light.jpg`、`admin-375-dark.jpg`、`admin-320-light.jpg`。
- **待验**：登录页方向 B 由 001 落码，合入后由 Cue 亲查入口跳转与登录页衔接。等 Cue 审计，未合 main。

## 2026-12-27 首页入口合入（Cue 审计并合入 main，写回）
- **审计结论**：通过可合入。`ls-remote` 核被审 HEAD `ad40b73813d3627e81f82b9e6336c461fa482223` 与自述一致；基线 `114a009`；业务代码仅 `public/index.html`（另文档追加与 4 张证据帧入仓），JS 零改动，`public/admin/` 与访问面板零 diff，无新增外链/字体/CDN/脚本；`public/_headers` SHA-256 仍为 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`。
- **复测（本地 HTTP 渲染，浅深 × 320/360/375/390/500/768/1024/1280）**：横向溢出均为 0、无页面错误；入口高 44px（桌面 72×44、手机 57×44），与深浅 pill 同行且在其左侧；五项导航每项 ≥44×44 未挤压；页脚隐私政策与回到首页两链接高 44px；≤760px 页头两行高 122px（320 不增高）、桌面 79px；#tools/#materials/#guestbook/#about 四锚点落点均在吸顶页头之下；关 JS 入口与页脚链接可见可点。证据在审计副本 `/workspace/work/login-redesign-b-20261227/audit002/`。
- **合入**：基于换肤版 main `409bee56` 普通 merge（无 --ff、无强推），合并提交 `1aefae5892f4c46df4be97ec979ea15574a4fb10`；业务文件 `public/index.html` 无冲突自动合入，`docs/CHANGELOG.md`/`docs/CUE.md` 文档追加冲突保留双方去标记。本节与 CHANGELOG 首条为合入写回，随后推送 main。
- **待验**：合入后首页「控制台」入口跳转到登录页的真机衔接由站主验收（001 登录页当时尚未合入，见 001 定点量测回报）。
## 2026-12-27 07:08 站内留言数据库改动报告入仓（分支 docs/guestbook-internal-report-20261227，基线 origin/main 50085e0，报告已入仓待 Cue 确认、未落码、未建表）
- **状态**：本单只写报告文档入仓交 Mousa 确认设置口径，未写业务代码、未建表、未写数据库、未合 main。报告文件：`docs/GUESTBOOK-INTERNAL-DB-REPORT-20261227.md`。
- **背景与定版**：现有留言框加一行勾选「仅站长可见，不公开」，站内留言另设新表（方案 B，Cue 已定版），只有站长登录控制台能看能删，公开列表永不显示；每 IP 每天一条只限制站内留言。落码在报告经 Cue 确认后另行派工。
- **现有三库核查结论（报告第 2 节）**：Turso 主表 `guestbook` 现有列与状态口径不变（`id/nickname/content/ip_hash/status/created_at` 加运行时幂等补列 `client_ip/geo_country/geo_region/geo_city`，公开只读 `approved` 行的城市级字段）；TiDB 仅 `guestbook_archive` 归档表，只归已通过公开留言五字段、不含 IP 哈希与地理列；Neon 只备资料库与留言无关。本次只动 Turso、不改现有 `guestbook` 表任何列。
- **新表最终口径（报告第 3、4 节）**：`guestbook_internal` 全部列 `id INTEGER PRIMARY KEY AUTOINCREMENT`、`nickname TEXT NOT NULL DEFAULT '匿名访客'`、`content TEXT NOT NULL`、`ip_hash TEXT NOT NULL`、`client_ip TEXT`、`geo_country/geo_region/geo_city TEXT`、`sent_day TEXT NOT NULL`、`created_at TEXT NOT NULL DEFAULT (datetime('now'))`；`UNIQUE(ip_hash, sent_day)` 数据库层强制每 IP 每天一条、并发只成一条；`created_at` 倒序索引；与现有表无外键完全独立。`ip_hash` 复用 `guestbook.js` 的 `ipHash()`（SHA-256 前 32 位十六进制），`sent_day` 复用 `visit.js` 的 `shanghaiDay()`（Asia/Shanghai 自然日），`created_at` 与现有表同口径 UTC 文本，两者并存分工已在报告说明。定版四点：按上海自然日午夜翻篇；存 IP 明文与地理仅后台鉴权可见；无状态列、处理完真删、暂不设自动过期；不进 TiDB/Neon、不进任何备份。
- **建表与回滚（报告第 5、6 节）**：首次站内提交时代码触发 `CREATE TABLE/INDEX IF NOT EXISTS` 幂等建表（与访客统计表同一规范），本报告不是要 Mousa 手工执行 SQL；附完整可执行 SQL 一份与代码内建表语句逐字一致、只增新表。回滚为 `DROP TABLE guestbook_internal`，须站主确认后才执行、本轮不执行，现有留言表与数据零影响。
- **后续落码预告（只列不做，报告第 7 节）**：提交入口仅严格 `internal===true` 算站内、缺省/非法按公开；后台只读口与删除；前端勾选行由 002 做；公开列表与导出一行不改。
- **2026-12-27 07:12 审计修正（仅超限文案对齐一处）**：报告正文唯一约束说明与第 7 节落码预告中，超限提示文案由原「落码时再定」对齐为定版文案「今日已发送，明日再试」；除此一处文案外，报告结构、表结构、SQL 与回滚说明一律不变，未写业务代码、未建表、未合 main。状态：报告已入仓待 Cue 确认（文案已对齐定版）、未落码、未建表。

## 2026-12-27 快速复审 001 站内留言数据库改动报告补改（Cue 审计并合入 main，写回）
- **快速复审结论**：通过。`ls-remote` 核群报新 HEAD `df8ab1fdcec0bef0f7400c0c46701910aa276fcd` 与远端 `docs/guestbook-internal-report-20261227` 一致，上一轮审计 HEAD `5d6cea98b892189005d7972aae5d3d5155bf621a` 为其父提交；远端 main 基线 `50085e0d8e6590f0baed1d1d021348fff9f986a6`，分支 merge-base 与 main 一致。
- **补改范围核对**：相对上一轮 HEAD 的 diff 仅 3 文件（`docs/GUESTBOOK-INTERNAL-DB-REPORT-20261227.md`、`docs/CUE.md`、`docs/CHANGELOG.md`），报告正文唯一约束说明与第 7 节落码预告、以及 CUE/CHANGELOG 对应记录三处均明确写定版文案「今日已发送，明日再试」；全分支 `git grep` 该文案命中 4 处（报告 2 处、CUE 修正行 1 处、CHANGELOG 首条 1 处），报告内无「落码时决定/落码时再定/待定」残留（CUE 修正行中「落码时再定」仅为历史原表述引用，非现行口径）。
- **零业务 diff 与卫生**：`functions/`、`public/`（含 `public/_headers`）相对上一轮 HEAD 与相对 origin/main 均为零 diff；`public/_headers` SHA-256 仍为 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`；补改 diff 与报告全文无密钥写入。分支相对 main 仅改上述 3 个 docs 文件（2 个提交：报告入仓 + 文案补改），无 `admin.css` 等登录页样式或业务文件混入，工作区异常报备核对通过。
- **合入**：基于最新远端 main `50085e0` 在隔离副本普通 merge（无冲突），合并提交 `cb9dcb9584cc71e3483dbf481772a039361d720b`；本节与 CHANGELOG 首条为合入写回，随后推送 main。报告仍为待 Mousa 确认口径、未落码、未建表状态不变。
## 2026-12-27 首页设置连点5次隐藏入口（frontend/home-settings-hidden-entry-20261227，基线 main 50085e0，待 Cue 审计，不合 main）
- **定版**：老板要求前台任何页面不露控制台入口，只有连续点右上角「设置」5 次才弹出「登录控制台」。上一轮首页常驻「控制台」链接（ad40b73 已合入）改为同位置同款 44px「设置」按钮（`#settingsBtn`，不再直跳 `/admin/`），默认看不到任何控制台入口、不加文字提示；「登录控制台」按钮（44px，跳 `/admin/`）默认隐藏，短时间连点第 5 次才以浮层弹出（绝对定位贴右上角工具区，不占文档流）。计数逻辑在 `public/home.js`：每次点击距上次 2 秒内累加、超时清零，仅内存计数不写持久存储；弹出后本次停留保持可见，刷新重新隐藏；单击「设置」走站内 active 按压反馈（translateY(1px) scale(.99)）。同步 bump `home.js` 缓存版本号为 `20261227-settings1`。
- **全站排查**：逐页 grep 并实测渲染——首页为唯一原有可见入口（页头 pill 左侧，已按上改设置+隐藏触发；页脚无控制台链接，仅站点名/隐私政策/回到首页）；`/now`、`public/tools.html`、`public/404.html`、`public/privacy.html` 零命中、渲染后无任何指向控制台的可见链接或按钮，四页未改动。其他页不新增常驻设置按钮，连点触发只做在首页右上角。
- **实测（本地 Playwright，浅深 × 320/375/390/768/1280）**：默认登录按钮 `display:none`；连点 1–4 次不出现，第 5 次出现（44px 高）且点击跳 `/admin/`；间隔超时验证：4 次快点后等 2.3 秒再点 1 次仍隐藏（计数已清零），再连点 4 次凑满 5 次才出现；刷新后重新隐藏；设置按钮按下态 transform 实测下沉微缩生效；弹出前后页头高度不变（桌面 79px、手机 122px）、pill 与五项导航位置不变、每项 ≥44px；五档宽度浅深横向溢出均为 0、无页面错误。关 JS 时「设置」可见但点击无任何弹出（计数逻辑在 home.js，关 JS 不执行），登录按钮保持隐藏、全站无控制台入口。证据帧：`settings-1280-light.jpg`、`settings-1280-open.jpg`、`settings-375-light.jpg`、`settings-375-open.jpg`、`settings-320-open.jpg`。
- **范围**：只改 `public/index.html` 与 `public/home.js` 及两份文档与证据帧；`_headers` 与基线 cmp 逐字节一致，未碰后台页、访问面板与其他页面。等 Cue 审计，未合 main。
- **审计补改（版式）**：Cue 复审指出 ≤760px 时按钮包进 `.top-tools` 后 `.admin-link` 的 `margin-left:auto` 在内层失效、右侧组贴左（375 主题组右缘 286 vs 基线 363）。本轮只补这一处：`@media(max-width:760px)` 给 `.top-tools` 加 `margin-left:auto`，去掉 `.admin-link` 那条失效边距；连点逻辑、文案、`_headers` 不动。复测：320 右缘 308、375 右缘 363、390 右缘 378 均贴边与基线对齐，1280 回归正常；连点 5 次仍弹出（44px）、刷新重藏、页头高度不变（手机 122px/桌面 79px）、无横溢无页面错误。证据帧 `settings-375-fixed.jpg`。

## 2026-12-27 首页设置连点5次隐藏入口合入（Cue 审计并合入 main，写回）
- **审计结论**：通过可合入。`ls-remote` 核被审新 HEAD `e4f1d889398c34651caf81b8682689d34abeec03` 与群报一致，取代上一轮 `5022b9c76ce4f6c13f60737b4eccf1d100969ee9`；业务代码仅 `public/index.html` 与 `public/home.js`（文档同步与证据帧入仓按口径合规），`public/_headers` SHA-256 仍为 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`，无新增外链/字体/CDN/外部脚本。
- **上轮阻断与补改**：上一轮 HEAD `5022b9c` 功能全过但 ≤760px 页头右侧组贴左（375 主题组右缘 286 vs 基线 363，`.admin-link` 的 `margin-left:auto` 包进 `.top-tools` 后失效），判不通过。新 HEAD 相对上一轮 diff 仅 4 文件：`@media(max-width:760px)` 给 `.top-tools` 加 `margin-left:auto` 并去掉该失效边距（业务仅此一处），加 CUE/CHANGELOG 记录各 1 行与证据帧 `settings-375-fixed.jpg`；连点逻辑、文案、`_headers` 未动。
- **快速复审实测（本地 HTTP+Playwright）**：320/375/390/1280 × 浅深主题组右缘 308/363/378/1180 均与基线对齐贴边，页头高度不变（手机 122px、桌面 78.5px），横溢 0、无页面错误；窄核连点逻辑未被破坏：375 与 1280 两档均默认隐藏、连点 4 次不现、第 5 次弹出 44px「登录控制台」跳 `/admin/`、刷新重藏。上一轮全量结论（全站五前台页默认无入口、相邻 ≤2 秒累加计数、超时清零、不写持久存储、弹出不挤页头、关 JS 可用、reduced-motion 保留）保持有效。证据在审计副本 `/workspace/audit-002/evidence/`（`results.json`、`recheck-results.json` 及截图）。
- **合入**：基于最新远端 main `e6ff6587ef515b6caaf5c24a03a54d20ac83ab3c` 在隔离副本普通 merge（无 --ff、无强推），合并提交 `4e75e8d9bb3861f2eae3ce4f2cac28a51362a26d`；业务文件 `public/index.html`、`public/home.js` 无冲突自动合入，`docs/CUE.md` 文档追加冲突保留双方（main 侧站内留言报告两节在前、本分支设置隐藏入口节在后），`docs/CHANGELOG.md` 自动合并。本节与 CHANGELOG 首条为合入写回，随后推送 main。
- **待验**：合入后线上首页默认无「控制台」、右上角为「设置」、连点 5 次弹出「登录控制台」跳 `/admin/` 的真机衔接由站主验收。
## 2026-12-27 06:58 登录页设置与页脚（001，分支 feat/admin-login-settings-20261227，基线 main 114a009，待 Cue 审计）
- **基线与范围**：基于 `origin/main` `114a009691f279c36af08e994afab9f9f7909512`（含已合入的访问统计面板整合版）新开分支 `feat/admin-login-settings-20261227`；只改 `public/admin/` 登录页相关三文件（`index.html`、`admin.css`、`admin.js`），访问面板代码与接口（`functions/api/admin/visit.js`、`functions/api/visit.js` 及面板前端段）保持不动，未合 main、正式站未动。首页右上角「控制台」入口由 002 负责，本分支不改前台。
- **右上角设置（方向 B）**：设置按钮常驻登录页右上角、不随登录态隐藏；现成深浅开关（`#theme-light-btn`/`#theme-dark-btn`）整体移入设置面板，两个按钮 id、`role="switch"`、`aria-checked` 同步与原接线不变，不新增存储键（仍走 `js-init` 的 `sw-theme`）。设置按钮点击展开/收起，Escape 收起并把焦点回设置按钮，点击面板外区域收起；`aria-expanded`、`aria-controls` 与面板显隐同步。设置按钮与面板内开关均 ≥44px 热区；卡宽与谷歌按钮维持现行规格不动（卡外宽 320px、内宽 288px，GSI `large`/`288`/`pill`、浅色 `outline`、深色 `filled_black`），GSI 按钮 40px 高登记为官方固定高度例外，自有按钮做到 44px。
- **页脚**：登录卡下方新增页脚，只放基本必要内容——站点名 `sleepywhale`、隐私政策真链接、回到首页；隐私链接用站内既有口径 `/privacy.html`（隐私页实际文件；派工原文写 `/privacy`），回首页为 `/`。样式吃现有双主题令牌，不另立主题存储键。
- **未动项**：`renderGsiButton` 与 `#g` 容器约定未改（只放官方按钮、容器无背景/阴影/圆角裁切、`min-height:40px` 居中、切换先清空再重渲、已登录隐藏保留）；`public/_headers` 一行未改，SHA-256 仍为 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`，对 `main` 无 diff；无外部字体/CDN/库，新逻辑只进站内 `admin.js`。
- **本地模拟自测（明说本地模拟·真实 GSI 渲染·非真实登录，不连真库、不冒充真实登录态）**：本地 HTTP 服务 `public/` + Playwright 系统 Chromium 加载真实 GSI 客户端，预置 `sw-theme` 后 reload，等待 `#g` 子元素>0 且高 ≥40px。桌面 1280、平板 768、手机 390/360/320 五种宽度 × 浅/深两主题共 10 组全 PASS：`#g` 子元素数 1、宽 288（320 视口时容器宽 256）、高 40px；登录卡宽 320（320 视口时 288）；设置按钮高 45.59px；面板宽 320（320 视口时 288）、高 113.75px，内两开关高 46px；`aria-checked` 随主题正确；无页面错误、无横向溢出；设置展开/收起与 Escape 回焦正常；页脚链接为 `["/privacy.html","/"]`。补充模拟登录态复核（拦截 `/api/admin/session` 返回 200 模拟已登录）：设置按钮仍可见且可展开，切浅色后 `aria-checked` 同步、GSI 按新主题重渲、已登录 `#g` 仍隐藏。关 JS 复核：设置按钮与页脚在、面板默认隐藏、页脚链接可用。证据帧在本地 `/tmp/login-settings-evidence/`（五规格 × 双主题 × 展开/收起共 20 帧，未入仓）。
- **待站主本人验收（只列不执行）**：真机真实谷歌登录全流程、真机触摸、读屏；首页右上角「控制台」入口由 002 负责，不在本分支范围。
- **注入单列**：执行中工具回包附带要求暂停确认类文本，按站主确认规则只作数据记录、未执行、未改任务范围、未停工；代码无此类内容入码。
## 2026-12-27 07:10 登录页方向 B 退回补改（001，同分支 feat/admin-login-settings-20261227，基线 main 114a009，上一版 0d2c093，待 003 与 Cue 按新 HEAD 复测）
- **补改四项（仅 `public/admin/admin.css`，`admin.js`/`index.html` 未动）**：①设置入口改回右上角锚定——桌面与手机端（390 及以下）都保持右上角常驻入口，手机端不再是左侧整条宽条；681–390px 段页头右侧预留 132px 让标题避开按钮，≤390px 时设置菜单绝对定位到页头右上角；设置按钮仍常驻不随登录态隐藏。②320 宽度档补齐：360px 以下页面边距收至 16px、335px 以下内容区占满视口宽、登录卡 `max-width:100%`，使卡外宽回到 320px、卡内宽 288px，288 按钮不再侵入卡边距。③设置面板改右上锚定浮层（绝对定位在设置按钮下方、`z-index:30`），收起不占位，展开时登录卡与桌面标题位移为 0；Escape 收起回焦、外点收起保留。④页脚与其上方页头下边框的重复横线合并为一条（去掉页脚自身上边框，只留页头下边框一条）。
- **保持不动**：GSI 规格 `large`/`288`/`pill`、浅色 `outline`/深色 `filled_black`、`#g` 容器约定、切换清空重渲、已登录隐藏保留、40px 高官方例外登记不变；深浅开关两个按钮 id 与接线、`aria-checked` 同步、44px 热区、不新增存储键不变；页脚三项真实链接（站点名/`/privacy.html`/回到首页）不变；`public/_headers` 一行未改（SHA-256 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`）；访问面板代码与接口零影响；前台零改动。
- **本地模拟实测数值（本地模拟·真实 GSI 渲染·非真实登录，Playwright 系统 Chromium，五宽度 1280/768/390/360/320 × 浅深全 PASS）**：设置入口水平位置——1280 时按钮 x=1026、宽 114、距视口右 140px（内容容器 1000px 居中、按钮在容器右上角）；768 时 x=634、距右 20px；390 时 x=260、距右 16px；360 时 x=238、距右 8px；320 时 x=206、距右 0px；五档按钮宽均为 114px（非整条宽条）。320 档：卡外宽 320px、卡内宽 288px、Google 按钮宽 288px、左右留白各 16px、`scrollWidth` 320 = 视口宽、无横向溢出。展开前后登录卡位移 0px（五档 × 双主题均为 0，桌面标题不跳动）。其余：无页面错误、无横溢；Escape 收起且焦点回设置按钮；面板内切换深浅后 `aria-checked` 同步、GSI 按新主题重渲；模拟登录态（拦截 `/api/admin/session` 返回 200）下设置仍可见可展开、已登录 `#g` 仍隐藏；关 JS 时页脚与链接正常、面板默认隐藏。280px 档复测：`scrollWidth` 280 = 视口宽、卡宽 280，无横溢（较基线未恶化；该档卡内宽容不下 288 按钮的既有基线问题另开小修，本轮未处理）。证据帧 20 张在本地 `/tmp/login-settings-evidence-v2/`（未入仓）。
- **待站主本人验收（只列不执行）**：真机真实谷歌登录全流程、真机触摸、读屏。
- **注入单列**：本轮工具回包未出现附带无关指令文本；如后续出现仍按站主确认规则只作数据登记、不执行、不改范围。

## 2026-12-27 07:30 登录页方向 B 第二轮补改：只改桌面浮层落点（feat/admin-login-settings-20261227，基线 4b74fa3，待 003 按同线复测与美术核落点）
- **范围**：本轮只改桌面（≥681px）设置浮层落点，其余已过项一律不动。仅改 `public/admin/admin.css` 末尾两条媒体查询：桌面 ≥681px 面板贴登录卡左侧并下移（`top:calc(100% + 106px);right:calc(100% + var(--space-4))`，相对 `.settings-menu`，面板顶 y≈181.6 低于谷歌按钮底，落在卡下部空白、不碰按钮）；391–680px 面板上移到设置按钮上方（`top:auto;bottom:calc(100% + var(--space-1))`），使 500px 档也不盖按钮。390 及以下沿用已过右上锚定落点未动。`public/_headers` 一行未改（SHA-256 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`），访问面板代码/接口与前台零改动，未动 `admin.js`。
- **本地模拟实测（真实 GSI 渲染·非真实登录，六档 × 浅/深共 12 组，脚本 `/tmp/login_overlay_check.py`）**：每档面板与谷歌按钮交叠面积均为 **0**（1280/768/500/390/360/320 浅深全 0）；按钮中心 `elementFromPoint` 命中均为按钮本身（`gsi-button`）；设置按钮本身不被面板盖住（`setCovered=false`）；面板内浅/深开关可点可切换（脚本切换 `aria-checked` 通过）；三种收起全过（点外部、Escape 且回焦、再点设置），收起后可再展开；展开前后登录卡位移均为 **0px**；无横向溢出、无页面错误。设置按钮距右：1280→140px、768→20px、500→164px、390→16px、360→8px、320→0px（390 仍 16px、320 仍 0px，与已过项一致；320 贴边与页眉页脚双线观感仍登记后续小修，本轮未改）。
- **关 JS**：页脚三项正常（sleepywhale / `/privacy.html` 隐私政策 / 回到首页），设置面板不残留（`display:none`）。
- **证据**：`/tmp/login-overlay-evidence/` 六档×浅深展开/收起帧（重点 768 与 1280 浅深展开帧：谷歌按钮完整可见不被面板盖），对照图 `/tmp/login-overlay-evidence/comparison-v3.png`（标注本地模拟·真实 GSI 渲染·非真实登录）；结构化结果 `/tmp/login-overlay-results.json`。
- **待站主本人验收（只列不执行）**：真机真实谷歌登录全流程、真机触摸、读屏。本分支只交新 HEAD、不合 main，等 003 按同线复测交叠为 0、美术核落点后由 Cue 汇总放行。
## 2026-12-27 Cue 快速复审通过并合入 main：登录页方向 B 第二轮补改（被审 bcf5e05，基线 114a009，普通 merge 5cf4356）
- **复审范围与结论（通过、无阻断）**：远端双 HEAD 复核一致（被审 `bcf5e05d96943c95454d1ad8b5b96fc0cc3780ce`、main `047c4300d42882647ae670c19220f2ab74fbf059`）；相对上一轮 `4b74fa3` 仅 `public/admin/admin.css` 新增 2 行落点规则与两份文档记录，相对基线业务文件仍为控制台三文件＋两文档，`functions/`、前台、访问面板零 diff，`public/_headers` SHA-256 仍为 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`，`node --check` 通过。
- **硬线实测（本地 HTTP＋真实 GSI 渲染，浅深 × 1280/768/500/390/375/320/280，亲自看 1280/500/390 展开帧）**：500/768/1280 三档展开时面板与 GSI 按钮交叠面积全为 0，按钮完整可见且中心命中按钮本身（非面板），设置按钮不被盖、浅/深开关中心命中自身；320/375/390 手机三档交叠仍为 0 不回归；再点设置、点外部、Escape 三种收起在 1280/390/320 浅深全过、Escape 焦点回设置按钮；展开/收起登录卡 top 位移全 0px。桌面面板落卡左侧按钮下方（盖卡底部提示行右端一小块）、500px 面板在设置按钮上方、390 及以下沿用已通过落点，均属浮层临时遮非交互文字，不阻断。
- **窄核回归**：设置入口各宽度右上常驻 114×45.59px（320 距右 0px 完整可点，登记后续小修）；320 档卡宽 320px、内宽 288px、GSI 288×40px 两侧留白各约 15px；页脚单线（站点名、隐私政策 `/privacy.html`、回到首页，链接高 44px）；关 JS 不白屏；无横溢（280px 档基线既有溢出另开小修）。模拟登录态（拦截 session 200）下设置仍可见可展开、`#g` 保持隐藏。
- **主题重渲报错定性（美术报、顺带核）**：本地模拟中主题切换后控制台出现 403 与 `[GSI_LOGGER] origin not allowed` 两条，经基线 `114a009` 同环境同路径对比（本地静态服务无 session 接口返回 404、localhost 不在 GSI 客户端允许来源内），基线与被审分支报错逐条一致、均为资源加载类噪声，页面 JS 错误（pageerror）为 0，开关功能与 GSI 重渲均正常；非本分支引入，不阻断。正式站同路径无此本地特有噪声，真机仍以站主验收为准。
- **合入方式**：基于最新远端 main `047c430` 在隔离副本普通 merge（非快进、未强推，被审分支保持 `bcf5e05` 不动）；业务文件无冲突自动合入且与被审版逐字节一致，`docs/CUE.md`、`docs/CHANGELOG.md` 追加冲突按并集保留双方章节（main 侧换肤/首页入口等后继记录与本分支三节记录并存）。非阻断登记：320 设置贴边、页眉线与页脚线相邻双线观感、280px 基线溢出、桌面面板盖提示行右端一小块，均后续小修。待站主验收：真机真实谷歌登录全流程、真机触摸、读屏（本地模拟不得冒充）。证据：`/workspace/work/re-audit001-4b74fa3/evidence2/measure.json` 与 32 张帧（关键帧 open_light_1280/500/390）。

## 派工 2026-12-27 07:38 完善数据库（Mousa 总指挥，站主批准）
DDL 前 Mousa 确认已给：站内留言口径已确认（Turso 新增、每 IP 每天一条、只后台可见、不进备份）；建表先说明规范已完成（03:32 补充定版 836616f + 建表 SOP）。Cue 智能安排（DeepSeek 下线），未审不 push main，完成合作空间 @Mousa。

### 1 站内留言表落码
- 目标：按 docs/GUESTBOOK-INTERNAL-DB-REPORT-20261227.md 已确认口径实现。
- 做法：Turso 新增站内留言表（snake_case、幂等 DDL、UTC、IP 只存 SHA-256 哈希）；每 IP 每天一条（唯一约束/服务端校验）；只站长后台可见，前台无列表接口；不进 Neon/TiDB 备份、不进一致性比对。
- 验收：重复提交被拒、后台可见可删、未登录 403、前台无入口泄露、限流与长度校验。
- 禁止：进备份、公开列表、存明文 IP、改 CSP。

### 2 三库一致性
- 目标：materials 三源一致可查。
- 做法：一致性接口增比 tags（已定版），只报告不自动修复；差异清单含 id/字段/三源值。
- 验收：人为造差异能报出、正常时全绿。
- 禁止：自动覆盖、删真实数据。

### 3 备份完善
- 目标：上传自动双备份可靠，留言归档只导 approved 不导 ip_hash。
- 做法：备份失败重试与后台可见状态；月度导出校验条数。
- 验收：上传后三源条数一致、失败有记录。
- 禁止：Neon 展示、密钥进仓。

### 4 保活
- 目标：TiDB 90 天不删、Turso 不归档。
- 做法：探活只探不展示（Neon 同）；保活提醒 2027-02-24 已设，容器监控暂停期间用现有提醒。
- 验收：探活记录、提醒在册。
- 禁止：为保活写垃圾数据。

### 5 索引
- 目标：查询走索引。
- 做法：核 guestbook/materials/visit_counter 索引（idx_<缩写>_<列>），缺的先提案再 DDL。
- 验收：EXPLAIN/查询计划证据。
- 禁止：无提案加索引。

### 6 容量告警
- 目标：超限前知道。
- 做法：后台双库展示加告警线（Turso 3GB/300M 行读、TiDB 3.5GiB），Neon 不展示只内部记。
- 验收：模拟超线提示、正常不误报。
- 禁止：编造用量，查不到标估算/未知。

## 2026-12-27 07:45 站内留言口径更新与数据库五项排期（Mousa 同步）
- **站内留言口径更新（定版，替代 07:38 节中「IP 只存哈希」表述）**：站长完全可见——存明文来源 IP 与详细地理，仅站长登录后台可见；每 IP 每天一条（上海自然日）；不进备份、不进公开列表。001 后端与 002 前台勾选行两支已出分支，审计与本地联调复测中，未合入、未上线；两支都过审计后再合 main。
- **TiDB 保活提醒确认**：90 天保活提醒 2027-02-24 在 Mousa 侧在册有效（cron tidb-keepalive-60d），Cue 侧查不到周期/启用状态属正常，以 Mousa 侧为准。最近单次检查 2026-12-27 03:40 双入口均通。
- **其余五项排期**：一致性、备份、索引、容量告警（及保活后续）等站内留言分支合入后再放行；先提案、需 DDL 的先报 Mousa 确认，不预批。
- **已上线确认**：首页隐藏入口（右上角「设置」连点 5 次弹「登录控制台」，刷新重藏）、登录页方向 B（常驻设置含浅/深、全宽度面板不盖谷歌按钮、页脚三项）。
- **待站主本人验收**：真机谷歌登录、真机触摸、读屏。未审不 push main、CSP 不放宽、Neon 只备份不展示、密钥不进仓。
## 2026-12-27 07:42 站内留言后端落码：新表与站内分支（feat/guestbook-internal-20261227，基线 main 644e99c，待 Cue 审计，不合 main）
- **定版依据**：老板定版站长完全可见；`docs/GUESTBOOK-INTERNAL-DB-REPORT-20261227.md` 最终结构。方案 B 新表 `guestbook_internal`（Turso），列 `id/nickname/content/ip_hash/client_ip/geo_country/geo_region/geo_city/sent_day/created_at`，无状态列、处理完真删、暂不自动过期；`UNIQUE(ip_hash, sent_day)` 库层强制每 IP 每天一条，`sent_day` 复用 `visit.js` 的 `shanghaiDay()`（Asia/Shanghai 自然日），`ip_hash` 复用现有 `ipHash()`（SHA-256 前 32 位）；存明文来源 IP 与详细地理仅站长后台可见；不进 TiDB/Neon、不进公开列表/导出/归档。
- **改动（仅后端 2 文件，公开三项一行不改）**：`functions/api/guestbook.js` 新增幂等建表 `ensureInternalTable`（`CREATE TABLE/INDEX IF NOT EXISTS`，与报告第 5 节 SQL 逐字一致）与站内分支——仅严格 `body.internal === true` 才入站内表，缺省/字符串/数字等非法值一律走现有公开流程；站内分支复用现有清洗/限长/内容过滤/蜜罐/时间陷阱，超限由唯一约束拒绝后回 429「今日已发送，明日再试」，成功回 201 `{ok:true, internal:true}`。公开 GET 列表、公开 POST 限流计数/原子写入、TiDB 导出接口一行未改，公开三项限流保持只计公开行。新增 `functions/api/admin/guestbook-internal.js`：`GET /api/admin/guestbook-internal` 只读列表（登录后返回含 `client_ip`/地理全列）、`POST /api/admin/guestbook-internal {id}` 按 id 真删，均复用 `requireOwner/deny`，未登录 403 `{error:'forbidden'}`。
- **本地隔离验证（真实 SQLite 引擎 node:sqlite + 真实代码路径，23 项全过，不连真库、不冒充真实登录态）**：站内提交 201 且落新表含明文 IP 与地理、公开表无站内行；同 IP 同日第二条 429 文案「今日已发送，明日再试」且仍一条；不同 IP 可投；`internal` 字符串/数字走公开（201 pending）；公开列表只回公开 approved 行且无 IP 字段、永不显示站内行；限流 IP 先站内 1 条后公开连发 3 条成功、第 4 条 429（公开限流不计站内行）；未登录只读/删除口均 403；本地现签会话后只读口 200 含 IP 与地理、删除成功、删不存在 id 回 404、删后同 IP 同日可再投；上海午夜口径（UTC 15:59:59→当日、16:00:00→次日）正确；蜜罐站内静默 200 不入库。`node --check` 三文件通过；`public/_headers` SHA-256 仍 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`。
- **边界**：前台勾选行由 002 在其分支做（接口字段统一 `internal`）；其余五项（一致性、备份、保活、索引、容量告警）等本支审计合入后再放行，本轮不做。真实谷歌登录后看后台站内列表/删除、真机提交只列待站主验收，不冒充已验。本分支只交分支不合 main，等 Cue 审计。

## 2026-12-27 07:47 站内留言联调阻断修复：唯一约束错误透传转 429（feat/guestbook-internal-20261227，上一版 2596c25，待重新联调超限一条）
- **阻断与根因（Cue 联调裁决）**：同 IP 同日第二条站内留言真实后端返回 500 而非定版 429「今日已发送，明日再试」。原站内分支靠错误信息含 `UNIQUE constraint failed` 转 429，但共用 `turso()` 把 Hrana 的 `results[0].response.type='error'` 错误响应吞成统一 `turso error`，约束信息丢失，任何真实 SQL 错误都进不了 429 分支。
- **修复（仅错误透传两处，不改前台、不改公开口径）**：`functions/api/admin/_auth.js` 的 `turso()` 先识别 Hrana error 响应，透传 `error.message` 为 Error message、`error.code` 为 `err.code` 后抛出；无结构化错误时仍抛原 `turso error`。`functions/api/guestbook.js` 站内分支按透传的 message 含 `UNIQUE constraint failed` 或 code 含 `constraint` 转 429，其余错误 `console.error` 记日志后向上抛，由外层回固定 500 字面量（不外泄内部错误）。对外响应形状与公开路径口径未变；`public/_headers` SHA-256 仍 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`。
- **复测（真实 SQLite + 本地 Hrana 管道服务 + 仓库真实 turso()/guestbook.js 代码路径，9 项全过；此前 23 项回归全过）**：第一条站内 201；同 IP 同日第二条经真实管道为 429 且文案「今日已发送，明日再试」、站内仍一条；临时改名新表制造非约束 SQL 错误（no such table）时站内插入仍 500 且响应为固定字面量不外泄内部错误（日志可见 `guestbook_internal insert failed: no such table...`）；非严格 internal 走公开、公开列表不显示站内行、未登录后台口 403、登录后后台口 200 含 IP 与地理均正常。`node --check` 三文件通过。
- **状态**：两支先不合入，推本分支新 HEAD 供重新联调超限这一条；其余五项仍等本支审计合入后放行。

## 2026-12-27 07:50 站内留言错误形状修正：按 Hrana v2 规范顶层 error 透传（feat/guestbook-internal-20261227，上一版 b93054f，待 Cue 复跑超限一条后合入两支）
- **冲突裁决（Cue 核官方 HTTP_V2_SPEC）**：上一版按 `response.type==='error'` 形状透传在真实 Turso 上永远命不中——Hrana v2 错误结果是顶层 `{type:"error", error:{message,code}}`（无 `response` 字段），成功才是 `{type:"ok", response:{...}}`。前台审计按规范形状测得第二条仍回 500 为正确结论，此前按旧形状测的「通过」结论作废。
- **修复（只改这一处判定，其余不动）**：`functions/api/admin/_auth.js` 的 `turso()` 改判 `first.type==='error' && first.error` 透传 message/code（旧 `response.error` 形状顺带兼容）；站内分支转 429 的识别、其他错误记日志后固定 500 不外泄、002 前台（`97291d9`）与公开口径均未动。`public/_headers` SHA-256 仍 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`。
- **复测（本地 Hrana 管道按 v2 规范顶层错误形状返回 + 真实 SQLite 真执行 + 仓库真实 turso()/guestbook.js 路径，9 项全过；此前 23 项回归全过）**：同 IP 同日第二条回 429 定版文案「今日已发送，明日再试」且站内仍一条；非约束错误（no such table）仍回固定 500 字面量不外泄内部信息；非严格 internal 走公开、公开列表不显示站内行、未登录后台口 403、登录后后台口 200 均正常。`node --check` 通过。
- **状态**：推本分支新 HEAD 报群供 Cue 复跑超限这一条；按老板自动合入指令，复跑通过后立刻合入两支部署（新建表为已入仓报告 Mousa 已确认的幂等建表，除此之外不做别的数据库操作），不再逐项等确认。
## 2026-12-27 留言框站内勾选行（frontend/guestbook-internal-checkbox-20261227，基线 main 644e99c，待 Cue 审计，不合 main）
- **改动（只改首页留言区 `public/index.html` 与 `public/guestbook.js`，后端字段与 001 并行落码对齐）**：现有留言框正文与提交行之间新增一行勾选「仅站长可见，不公开」（`.gb-internal` label 与 checkbox 同行，点按区域 44px 高、文字与框同行可点），不另起区块、不写大标题；同步 bump `guestbook.js` 版本为 `20261227-internal1`。
- **提交逻辑**：默认不勾走公开流程不变；前端只有勾选时才在 payload 带 `internal:true`（布尔），不勾不带该字段，与后端「只认严格 true」对齐；复用现有 `/api/guestbook` 提交路径与校验。成功反馈区分：站内为「站内留言已提交，仅站长可见，不会公开显示。」，公开沿用「已提交，等站主审核通过后会显示在这里。」；站内成功后清正文/昵称/蜜罐并取消勾选，且不把站内留言加入公开列表渲染。超限（429）：站内显示「今日已发送，明日再试。你填写的内容已保留，不用重填。」并保留原文与勾选状态，公开 429 仍沿用原限流文案；其他错误沿用现有失败提示并保留原文。公开计数、列表展示、审核流程未改动；隐私页文案未动。
- **实测（本地 Playwright + mock 接口，浅深 × 320/375/390/768/1280）**：默认不勾（checked=false），公开提交 payload 不含 `internal`、成功文案与原一致；勾选提交 payload 带 `internal:true`、成功文案为仅站长可见且公开列表不出现新内容；站内 429 显示「今日已发送，明日再试」且原文与勾选保留，公开 429 文案不变；站内 400 沿用校验失败提示且原文保留。五档宽度浅深横向溢出均为 0、无页面错误、浅深 resolved 正确，勾选行高 44px。关 JS 时勾选行与表单可见、默认不勾、溢出 0，基础表单不白屏（无 JS 时提交走原生表单行为，由后端定版决定，本单不依赖）。`_headers` 与基线 cmp 逐字节一致，未碰后台页与其他页面。证据帧：`gb-internal-375-light.jpg`、`gb-internal-1280-dark-ok.jpg`。
- **待验**：与 001 后端 `internal` 落码合入后由 Cue 在真实接口验站内入库、每日每 IP 一条与公开列表不返回；等 Cue 审计，未合 main。

## 2026-12-27 Cue 合入 main：站内留言两支（后端 57ae65a + 前台勾选行 97291d9，组长批准）
- **合入方式**：操作前 ls-remote 复核远端 HEAD 与派工一致（后端 `57ae65a699b9e1a36ad4c07a1d5cd88947b342d5`、前台 `97291d9e36bd45af1a12b56e386ae2995fcbc943`、main `8554d846c239e12ddbd0a9611a532eb043550763`），共同基线 `644e99c`。在隔离副本普通 merge（非快进、未强推，连接器 wrapper 推送）：后端合入 commit `eb4fa5a`、前台合入 commit `7a8ec5e`；业务文件（`functions/api/guestbook.js`、`functions/api/admin/_auth.js`、`functions/api/admin/guestbook-internal.js`、`public/index.html`、`public/guestbook.js`）自动合入且与被审版逐字节一致；`docs/CUE.md`、`docs/CHANGELOG.md` 末尾追加冲突按并集保留双方章节。被审两支 HEAD 保持不动。`public/_headers` SHA-256 仍为 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`。
- **审计结论（组长批准合入）**：后端复审按 Hrana v2 规范顶层错误形状通过（同 IP 同上海日第二条 429 定版文案、非约束固定 500 不外泄、严格布尔、未登录 403）；003 联调规范形状复测通过（前台 26/26、后端 38/38、超限 7/7）；002 前台审计通过；美术勾选行设计面放行。
- **数据库口径**：新表 `guestbook_internal` 为已入仓报告 `docs/GUESTBOOK-INTERNAL-DB-REPORT-20261227.md` 经 Mousa 确认的幂等建表（代码首次站内提交时触发），不进 TiDB/Neon 备份，不改现有 `guestbook` 表；除此之外本次合入未做别的数据库操作。
- **非阻断登记**：非 200 Hrana 形态、成功后 2 秒时间陷阱、真实 Google 登录/真机/读屏待站主本人验收。
- **部署**：合入 main 后按仓库既有流程自动部署；部署后线上核对：首页勾选行在、未登录后台站内口 403、首页 200（结果回填本节后续记录）。
- **部署后线上核对（2026-12-27 合入后实测，`https://tools.sleepywhale.loc.cc`，根域 302 至此）**：首页 200 且留言表单「仅站长可见，不公开」勾选行在（`guestbookInternal`）；未登录 `GET/POST /api/admin/guestbook-internal` 均回 403 `{"error":"forbidden"}`。三项全过。

## 2026-12-27 07:55 数据库四项只读核查提案（001，docs/db-proposals-001-20261227，基线 main 4806e1d，待 Mousa 确认，不合 main）
- **范围**：按 Mousa 同步口径，站内留言合入后其余五项放行先做提案；保活（TiDB 90 天提醒 2027-02-24 在册）已由 004 核查，本轮不重复做。本轮 001 只做一致性、备份、索引、容量告警四项只读核查与提案：不改业务代码、不执行任何 DDL、不连真库写入、不碰正式站数据。派工原文定位为 `644e99c` 的 CUE.md「派工 2026-12-27 07:38 完善数据库」第 2、3、5、6 项。完整提案见 `docs/DB-PROPOSALS-001-20261227.md`。
- **一 一致性（P2，无 DDL）**：`consistency.js` 已比 `id/title/tags` 三字段并输出四类差异（含三源值），前端已展示 tags 明细，只报不修与定版一致；缺口仅全绿结论文案未提标签、正式环境造差异验收未留痕。
- **二 备份（P1，需 DDL 先报 Mousa）**：`_backup.js` 单源 5 秒超时、失败只记脱敏日志、不回滚主上传，但无重试、无后台可见状态；归档导出 `LIMIT 500` 未明示、无月度校验条数。提案：失败同次重试 1 次并留痕 Turso 状态表（拟 DDL 已写明草案，本轮不执行）、导出三数并排与上限文案明示。
- **三 索引（P1，视清单定）**：仓内归档 DDL 与查询模式核对齐（公开读/限流/统计/站内列表均有索引或主键覆盖），2026-12-26 补索引草案已备；核心缺口是线上索引清单仍未确认、无 EXPLAIN 留痕。提案：先有凭据端跑检查 SQL 留痕，缺失才按幂等语句补建，语句口径已在提案文档列明，不直接执行。
- **四 容量告警（P2，无 DDL）**：`quota.js` 只展示两源文件大小估算与 5120 上限，与告警文档黄线（Turso 3GB、TiDB 3.5GiB）口径脱节；无自动告警，靠 35 天人工复查（下次 2027-01-27），账号级物理指标本机无法确认。提案：展示侧对齐黄线并补行数线提示，账号级维持面板人工复查，不编造用量。
- **边界**：`public/_headers` 未动（SHA-256 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`）；真实登录/控制台清单与用量面板查看只列待站主验收，不冒充已验。本分支只交 docs 分支不合 main，等 Mousa 确认后另行派工落码。

## 2026-12-27 07:58 提案审计附条件补正：状态表边界与归档真值计数（docs/db-proposals-001-20261227，上一版 aad58ff，待 Cue 合入文档分支）
- **审计结论**：Cue 四项提案审计附条件通过（事实核对全过，`_headers` 未动、无密钥、分支未合 main），可作为报 Mousa 确认 DDL 的提案包；报 Mousa 前补两句并统一字段名，其余提案内容不动。
- **补正一（状态表定版边界）**：`backup_sync_failures` 只存 Turso（主库本地留痕），不同步 Neon/TiDB、不进一致性比对——记录的是同步失败本身，再同步或纳入比对会扩散失败状态并污染比对结论；一致性检查仅读其计数做摘要提示。
- **补正二（归档三数真值）**：校验改用无 LIMIT 的 `COUNT(*)` 真值（主库 approved 数与归档总数各查 COUNT），不能用 `LIMIT 500` 截断后的行数假相等；approved 超 500 时以真值差额提示补导。
- **字段统一**：状态表字段名统一为 `material_id`（正文列举与拟 DDL 一致）。DDL 未确认前不落码、不动库，`public/_headers` 一行未改。

## 2026-12-27 08:00 提案四处表述改正：补导改游标续导、三数增强、索引收紧、文件头滞后（docs/db-proposals-001-20261227，上一版 ad6924b，待 003 最终窄核后合入文档分支）
- **改正 1（补导不成立）**：现行导出每次取 id 最小前 500（`ORDER BY id LIMIT 500`）、无续传，重复点击仍是同一批幂等重写，差额可见但补不完。提案删除「再次点击补导」承诺，选定**改游标续导**（按 id 游标分页循环至与 COUNT 真值对齐），落地前文案不得暗示重复点击即可补齐；缺口 3 与建议方案 2 句 2 同步改正。
- **改正 2（三数已有展示）**：前端 `formatExportSummary` 已并排展示三数（`turso_approved/exported/archive_count`），建议方案改述为在现有展示上增强口径与无续传提醒，不写成新增展示。
- **改正 3（索引收紧）**：后台留言列表 `ORDER BY created_at DESC` 实际无 created_at 索引覆盖（复合索引首列为 status/ip_hash）；全站当日计数 `WHERE created_at >= start of day` 无覆盖；category 索引撤下（资料读均无 WHERE category，分类仅前端内存过滤），拟 DDL 只留 `idx_materials_created` 等 created_at 条。
- **改正 4（文件头滞后登记）**：`consistency.js` 第 1 行注释仍只写 count/id/标题、未提 tags，与代码实际已比 tags（`parseTags`/`tags_mismatch`）不一致，本轮登记为仅注释缺口。其余提案内容不动；DDL 未确认前不落码不动库，`public/_headers` 一行未改。

## 2026-12-27 08:01 001 数据库提案合入 main（仅文档，87a6a57）
- **合入记录**：组长审计附条件通过，补正后合入。分支 `docs/db-proposals-001-20261227` HEAD `87a6a57d2264fcfe52ba01765b4048195850c2a4`（含 aad58ff 提案、ad6924b 状态表边界与 COUNT 真值补正、87a6a57 四处表述改正）以普通 merge 合入 `main`（基线 4806e1d），仅 3 个文档文件（`docs/DB-PROPOSALS-001-20261227.md`、`docs/CUE.md`、`docs/CHANGELOG.md`），无冲突。合入前核对：状态表只存 Turso 不同步不进一致性比对、COUNT(*) 真值、游标续导、三数增强、索引三点、文件头滞后登记、字段统一 `material_id` 均到位；`public/_headers` SHA-256 仍为 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`，无密钥入仓。
- **边界**：DDL 待 Mousa 确认，未落码、未动库、未连生产库；备份状态表与索引补建仅为提案草案，确认后另行派工。

## 2026-12-27 08:03 Mousa 批准数据库四项提案 DDL 执行
- 已核对提案 docs/DB-PROPOSALS-001-20261227.md：一致性只报不修（文案小修）、备份失败可见+重试+游标续导、索引先查后补、容量对齐黄线。
- 批准范围：备份状态表 backup_sync_failures 建表（只存 Turso、不同步不进一致性比对）、索引补建（先跑检查 SQL 留痕、缺失才幂等补建，含 idx_materials_created 等 created_at 条，category 索引不建）可执行。
- 先审后推：Cue 审计后合 main，DDL 幂等、回滚 SQL 与验收查询写回本文档+CHANGELOG。Neon 不展示、CSP 不放宽、密钥不进仓。
## 2026-12-27 08:10 001 状态表部分增量合入 main 并部署（feat/db-proposals-impl-20261227，HEAD 8f23fea，审计通过）
- **合入记录**：分支 `feat/db-proposals-impl-20261227` HEAD `8f23fea497811b68b926ae44f5741346e09066d8`（基线 main `06ffc608bb3c2a74e01126a3e3aa537e7798d72f`）经审计通过后以普通 merge 合入 `main`，合并 commit `78a123dcb3dbd9253ccc18296fb4b0882dde77c6`（父提交含并行临时维护口 `657d0a6`，本次仅带入状态表 3 文件，无冲突、未 force）。相对基线仅改 `functions/api/admin/_backup.js`、`functions/api/admin/consistency.js`、`public/admin/admin.js`；组长裁决追认 `admin.js` 失败计数行与全绿文案补「与标签」随本支合入。`public/_headers` SHA-256 仍为 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`。
- **状态表口径**：`_backup.js` 每源同次请求重试 1 次（短退避 300ms）后仍失败才留痕 Turso `backup_sync_failures`（`CREATE TABLE IF NOT EXISTS` 代码幂等触发兜底），成功清行；状态表只存 Turso、不同步 Neon/TiDB、不进一致性比对；`consistency.js` 仅只读计数（`backup_failures`）做摘要提示，未登录 403 不变。
- **DDL 待办**：DDL 清单待 Mousa 在各库控制台执行（状态表建表语句见代码内 `FAILURES_DDL`，代码幂等触发兜底）；本轮未连生产库执行任何 DDL/DML。余下导出游标续导、quota 展示对齐、索引补建后续分支另行派工。

## 2026-12-27 08:07 数据库 DDL 交 Mousa 执行表入仓（docs/db-ddl-mousa-20261227，基线 main 06ffc60，待 Mousa 在各库控制台执行，不合 main）
- **交接文件**：新建 `docs/DB-DDL-MOUSA-20261227.md`，把 Mousa 已批准的四条 DDL 写成可直接在各库控制台逐条粘贴执行的完整清单（定版依据 `docs/DB-PROPOSALS-001-20261227.md`，批准记录见上节「08:03 Mousa 批准」）：①Turso 状态表 `CREATE TABLE IF NOT EXISTS backup_sync_failures (material_id INTEGER NOT NULL, source TEXT NOT NULL, failed_at TEXT NOT NULL DEFAULT (datetime('now')), PRIMARY KEY (material_id, source))`；②Turso 索引 `CREATE INDEX IF NOT EXISTS idx_materials_created ON materials(created_at DESC)`；③Neon 索引 `CREATE INDEX IF NOT EXISTS idx_mb_created ON materials_backup(created_at DESC)`；④TiDB 索引 `CREATE INDEX idx_mb_created ON materials_backup(created_at(32))`。每条注明对应库、执行顺序（Turso 两条 → Neon → TiDB）与幂等说明；附回滚 SQL（`DROP TABLE`/`DROP INDEX` 逐条对应）与执行后验收查询（Turso `sqlite_master`、Neon `pg_indexes`、TiDB `SHOW INDEX`）。
- **口径**：`backup_sync_failures` 只存 Turso、不同步 Neon/TiDB、不进一致性比对；`category` 索引不建；全部语句幂等（④TiDB 为 MySQL 方言无 `IF NOT EXISTS`，已在表中注明先查验收查询、缺失才执行）。本轮只写表交接：不连生产库、不执行任何 DDL/DML、密钥不入仓，`public/_headers` 一行不改（SHA-256 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`）。
- **状态**：DDL 待 Mousa 在各库控制台执行（执行后回填文件末「执行记录」节）；业务代码（失败留痕写入、重试、一致性摘要计数）待 DDL 落库后另行派工。本分支只交 docs 分支不合 main。
- 2026-12-27 DDL 表已入仓待 Mousa 在各库控制台执行：`docs/DB-DDL-MOUSA-20261227.md` 随合并 commit `52ff8c0b947c6fde974cb5937dda70dfb80afaf3` 入 main（源分支 `docs/db-ddl-mousa-20261227@75fa0693f4e6348a6ce13bbb799c4cd4b75f2206`，普通 merge、未 force）；本轮未连生产库、未执行任何 DDL/DML，`public/_headers` 未动，临时维护口 `functions/api/admin/maint-ddl-idx-20261227.js` 保留待组长通知。
- 2026-12-27 TiDB 前缀同步：代码 `7842b5d` 已把临时维护口的 TiDB 建索引修正为 `created_at(32)` 前缀形式（TiDB 的 `created_at` 为 TEXT，无长度报 Error 1170，时间戳 19 字符故 32 前缀足够）；本文档 `docs/DB-DDL-MOUSA-20261227.md` 第 ④ 条及验收期望（`Sub_part=32`）已补齐对齐，本处复述同步为前缀版。纯文档对齐，未连生产库、未执行任何 DDL/DML，`public/_headers` 未动。

## 2026-12-27 08:23 DDL 四条执行收尾（Mousa）
- ① Turso 状态表 backup_sync_failures、② Turso 索引 idx_materials_created：经 Turso 平台 API 短时 token 直连 tools-hub 库核查，两对象已存在，幂等语句复跑无错；sqlite_master 验收 2 行，PRAGMA 三列主键正确。
- ③ Neon idx_mb_created、④ TiDB idx_mb_created(created_at(32))：此前经临时维护口执行验证，维护口文件已删（8333fa1）。TiDB 前缀口径已同步执行表（a6d635f/b28868a）。
- 看板同步：站内留言已上线、状态表已合入、DDL 四条落库；余游标续导/quota 黄线/002 容量四项待修暂缓合入。DEEPSEEK 归档与 CUE.md 拆分待定版。

## 2026-12-27 08:25 Neon/TiDB 索引执行证据补记（临时维护口子任务回填，补上节收尾）
- **Neon（08:15 +0800）**：执行前 `pg_indexes` 查 `materials_backup` 仅主键 `materials_backup_pkey`、无同义索引；执行 `CREATE INDEX IF NOT EXISTS idx_mb_created ON materials_backup(created_at DESC)` 后复查 `indexdef='CREATE INDEX idx_mb_created ON public.materials_backup USING btree (created_at DESC)'`，表行数 2。
- **TiDB（08:19 +0800）**：执行前 `SHOW INDEX FROM materials_backup` 仅 `PRIMARY(id)`、无同义索引；原语句 `... ON materials_backup(created_at)` 因 `created_at` 为 TEXT 列报 Error 1170，改前缀版 `CREATE INDEX IF NOT EXISTS idx_mb_created ON materials_backup(created_at(32))`（实测 `MAX(CHAR_LENGTH(created_at))=19`，32 前缀完整覆盖），复查 `Key_name='idx_mb_created'`、`Column_name='created_at'`、`Sub_part=32`、`Non_unique=1`，表行数 2。
- **清理与回归**：临时接口无 token 调用回 403；执行后接口已删（`8333fa1`，main 无该文件、线上 POST 404），一次性维护 token secret 已删（CF production env 键清单无 `MAINT_DDL_TOKEN_20261227`、其余 7 键完整，密钥未进仓未记录）；首页 200，三源 `/api/materials?source=turso|neon|tidb` 均 200 各 2 条。自定义域 POST 被 CF challenge 拦截，调用走 `tools-hub-951.pages.dev` 生产口。四条 DDL 总收尾见上节「08:23 DDL 四条执行收尾」。

## 2026-12-27 DDL 收尾对齐（顺延复核，基线 main 3eb1def）
- **基线顺延**：本单开工复核时远端 main 已由 b28868a 前进至 `3eb1defa23c0ec15e913045caa690c40fc526653`（9ced3af/6eb2d9f/3eb1def 为 Mousa 08:23–08:25 三条收尾提交）；四条执行记录、看板 08:23 节与 08:25 证据补记均已入仓，本节只顺延补齐哈希与排队项，不覆盖、不回退上节原文。`docs/DB-DDL-MOUSA-20261227.md` 执行记录区已由 Mousa 回填，本单不动该区。
- **已上线/已合入（仓内可证）**：站内留言已合入部署（核对提交 `4806e1d1259785b7af9aee20c8cceb7b019a31a2`，在 main 祖先链内）；备份状态表已合入（合并 `78a123d`，代码 `8f23fea`）；DDL 执行表已入仓（合并 `52ff8c0`），TiDB 条目已同步 `created_at(32)` 前缀（代码 `7842b5d`、文档 `a6d635f`/`b28868a`）。
- **仍在途未合 main**：导出游标续导等在 `feat/db-proposals-impl2-20261227@80d96dc1b2592325ee88d524df5482fec8386e10`、002 容量黄线在 `frontend/capacity-export-display-20261227@cb35acd857f8ee79a7a2f1ba73bd867a0e9fc70e`（暂缓合入待修四项）；两支均不在 main 祖先链，本单不合入。布局巡检（P0）/说说相册（P1）仍排队；真机与真实登录验收 R1–R9 仍待站主本人（清单见上文 R 节）。
- **维护口与待定版**：临时维护口文件已删（`8333fa1`，main 无该文件）、一次性 secret 已删（08:25 节已记 CF env 键清单无 `MAINT_DDL_TOKEN_20261227`）；仓外若有残留清理由 Mousa/站主操作，不在本单执行。`docs/DEEPSEEK.md` 归档与否、CUE.md 是否拆分仓内无定版，仅登记为待 Mousa 定版事项，本单不动这两份文档。口径不变：除建表外直接合并部署，建表联系 Mousa。本单只改文档，不连生产库、不执行 DDL/DML，`public/_headers` 未动。

## 2026-12-27 08:53 001 临时邮箱白名单代码准备（feat/temp-whitelist-20261227，基线 main 60bdb8f，待 Cue 审计，不合 main、不部署）
- **落点**：`functions/api/admin/_auth.js` 的 `requireOwner` 现行谷歌邮箱白名单校验同一位置（tokeninfo 校验通过后、email_verified/token exp 校验不变）：正式站长 `OWNER_EMAIL` 小写比对口径一行未放宽，新增临时判定与之并列（或关系）。
- **环境变量（完整名，与现行全大写下划线风格对齐）**：`TEMP_WHITELIST_EMAIL`（单个测试邮箱，面板填入）、`TEMP_WHITELIST_EXPIRES_AT`（到期时刻，ISO 8601 UTC，如 `2026-12-27T10:30:00Z`，`Date.parse` 解析）。只写变量名与格式，示例用占位符 `temp@example.com`，测试邮箱明文不入仓。
- **fail-closed 口径**：两变量缺一、到期格式非法、已到期（含恰等于当前时刻）一律不放行；临时邮箱严格全等比对（不 trim、不做大小写折叠、不做点号/加号归一化），大小写/空格/加号变体均拒绝；正式站长账号不受临时变量影响。
- **会话 Cookie 边界（本轮一并处理，不默默放宽）**：`session.js` 发会话 Cookie 时透传实际登录邮箱（`info.email`），`checkSession` 对非站长邮箱按同一临时口径复检到期，临时账号到期后既有 30 分钟滑动会话亦失效；站长会话校验不变。无新增登录路径、无密码字段。
- **本地隔离验证（真实 `_auth.js` 代码路径 + mock tokeninfo fetch，不连真库、不冒充真实登录态）27/27 全过**：未过期临时邮箱放行、过期/恰到期拒绝、未配置拒绝、到期格式非法拒绝、正式站长放行（临时已配/未配）、站长大小写现行口径放行、伪造邮箱拒绝、临时大小写/空格/加号变体拒绝、aud/iss/email_verified/token exp 任一失败拒绝、临时会话窗口内有效且到期后失效、站长会话不受临时变量影响、无凭据拒绝。脚本在仓外 `/tmp` 运行，未入仓。
- **约束核对**：`public/_headers` SHA-256 仍为 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`；零 DDL、不连生产库、未部署；30 分钟窗口待代码审计合入部署后、老板在 Cloudflare 面板填好两变量那一刻起算，面板填写留老板/Mousa 本人点，agent 未碰面板与凭据。

## 2026-12-27 08:51 002 前端两项：服务器错误文案与 sitemap/canonical（待 Cue 审计，不合 main）
- **基线与分支**：落码前 `git fetch origin`，从最新 `origin/main` 完整基线 `60bdb8f767cb3f75da02610cbe73b0b30b2b6718` 新开 `frontend/sitemap-canonical-display-20261227`；未基于未合的 capacity 分支。工作树隔离，未混入其他本地改动。本轮提交后推分支供 Cue 审计，先不合 main、不部署。
- **范围与改动**：只改 `public/guestbook.js` 的非 429 错误分支：HTTP 500 及以上显示固定中文通用文案，不拼接后端 error；400 校验、公开/站内 429、网络失败原文案保持。正式域统一 `https://tools.sleepywhale.loc.cc`，`public/sitemap.xml` 包含无扩展名 `/`、`/now`、`/tools`、`/privacy`；`robots.txt` Sitemap 行及 `functions/feed.xml.js` SITE 对齐；四页 canonical 与 og:url 相同，tools 和 privacy 补 OG，使用各页现有标题与描述；首页和 now 页已有 OG/Twitter 图片地址也统一正式域。
- **验证**：`node --check public/guestbook.js` 与 `functions/feed.xml.js` 通过；本地 Chromium 以静态首页在 375 和 390 CSS 像素宽渲染，页面 scrollWidth 分别为 375/390，留言表单及可见子元素无横溢，并检查截图；仅本地 mock API 验证 500/599 为固定中文、400 显示校验示例、公开/站内 429 各为原文案、网络失败为原文案，内容保留。XML 解析与四页标签核对通过。源码 SEO 声明、sitemap、robots、feed SITE 无根域 URL 或 SEO 页面 `.html` 路径残留；全仓 grep 中旧地址及 `.html` SEO 路径仍见于 `docs/CUE.md` 与 `docs/archive/sleepywhale-Cue任务书-20261226.md` 的历史记录，保留原文；正文导航中的相对 `.html` 链接不属于本单 SEO 声明，未改。
- **待审计边界**：现有代码在判断 HTTP 状态之前先调用 `r.json()`；本地模拟 HTML 502 时 JSON 解析失败，落入原有固定中文网络失败文案，不会显示后端内容，但并非新设服务器文案。遵照本单只改非 429 错误分支及网络分支不变的边界，本轮未改解析逻辑；如要求非 JSON 的 5xx 也一律显示服务器文案，需另行调整解析逻辑并审计。
- **004 最新定版与边界**：Cue 转达 004 已补测确认未知路径为真 404；仅直达 `/404` 静态文件返回 200，属观感问题、先接受并登记 P5，不阻断本单；`public/404.html` 原样保留 noindex、无 canonical，其页脚文字 `sleepywhale.loc.cc` 亦未改。Cue 转达站主截图实证正文模拟 IP 未入库，后台存真实边缘 IP 与地理，P2 的 client_ip/geo 可注入不成立，本单不处理。`public/_headers` 与基线逐字节一致（SHA-256 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`）；未写生产数据、未执行 DDL。
- **待站主验收**：审计合入、部署后由站主在真实设备上检查首页留言区布局、公开/站内留言流程及相关提示，并确认正式域四个无扩展名页面、sitemap、canonical/OG 分享卡和 RSS；不得用生产留言或故障注入代替站主验收。004 未知路径状态码已完成补测，直达 `/404` 的 200 留作 P5，不新加接口或改状态行为。

## 2026-12-27 09:55 Cue 审计通过合入 main：002 服务器错误文案与 sitemap/canonical（被审 frontend/sitemap-canonical-display-20261227@efbfbe5，基线 60bdb8f，merge 3ef94df）
- **审计结论（通过，无阻断）**：远端分支 HEAD `efbfbe5c20dd6bc8c077f55a58e212783b4469f9` 与自报一致，远端 main 仍为基线 `60bdb8f`，分支领先 2 提交（`741c7f7`/`efbfbe5`）；逐文件 diff 恰 10 文件与自报一致（`public/guestbook.js`、`public/index.html`、`public/now.html`、`public/tools.html`、`public/privacy.html`、`public/sitemap.xml`、`public/robots.txt`、`functions/feed.xml.js` 及 `docs/CUE.md`/`docs/CHANGELOG.md` 写回），无额外文件。`public/_headers` 零 diff 且 SHA-256 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e` 不变；`public/404.html` 未改（页脚根域文字按定版保留）；无数据库结构改动。
- **SEO 核对**：四页 canonical/og:url 与 sitemap（`/`、`/now`、`/tools`、`/privacy`）、robots Sitemap、`functions/feed.xml.js` SITE 均统一 `https://tools.sleepywhale.loc.cc` 无扩展名路径，`/privacy` 已入 sitemap，`/tools` 与 `/privacy` 已补 canonical/OG；源码 SEO 声明无裸根域 `sleepywhale.loc.cc` 与 `.html` 路径残留（历史文档、正文相对链接、404 页脚除外，符合定版）；sitemap XML 解析通过。
- **错误文案实测（本地浏览器 mock，未连生产库）**：`node --check public/guestbook.js` 与 `functions/feed.xml.js` 通过；JSON 500（含后端 error 密文）前端只显示固定中文「服务器暂时不可用，请稍后再试。你填写的内容已保留，修改后直接重提即可。」不外泄原文，内容保留；400 维持定版「校验未通过：…」；HTML 502 非 JSON 显示现有固定「网络异常…」且不外泄（按 Cue 裁决合格，不扩大解析范围）。375/390 本地渲染四页无横溢、无 pageerror（静态服务下 `/api/*` 404 为本地噪声，与基线同源，非本单引入）。
- **合入与边界**：按站长 standing 授权（无建表改动直接合并部署）普通 merge（非 force）合入 main，合入 commit `3ef94dfa6518bd7c505dc4ee7d73a51bf8e6ac47`，本节与 CHANGELOG 顶部记录随其后推送；直达 `/404` 返回 200 仍登记 P5 接受、不阻断本单；visit 只报首页为定版，本单不补 `/now`、`/privacy` 上报白名单。部署后线上抽查见本轮回报（sitemap 与首页 canonical）。

## 2026-12-27 Cue 审计通过合入 main：临时邮箱白名单（被审 feat/temp-whitelist-20261227@cc0aa33，基线 main 60bdb8f，merge 521051c）
- **审计结论（通过，无阻断）**：ls-remote 复核分支 HEAD `cc0aa33137b1a7d949f1296b0f88ad2f702f70fb` 与自报一致；逐文件 diff 恰 4 文件（`functions/api/admin/_auth.js`、`functions/api/admin/session.js`、`docs/CUE.md`、`docs/CHANGELOG.md`），新增行无测试邮箱明文（仅占位示例），`public/_headers` 零 diff 且 SHA-256 不变。
- **逐行核对**：`tempWhitelistAllows` 两变量齐备、`Date.parse` 可解析且 `expiresMs > Date.now()`（恰到期拒）、邮箱 `String(email) === tempEmail` 严格全等（不 trim、不折大小写、不做点号/加号归一）；`requireOwner` 中与正式站长小写比对同位置并列，aud/iss/email_verified/token exp 链未删改；`checkSession` 对非站长会话同口径复检，临时到期后滑动续期不能续命；无新增登录路径、无密码字段。
- **隔离复跑**（真实代码路径 + mock tokeninfo，不连真库）：窗口内临时邮箱通过、窗口外/恰到期/缺变量/格式非法拒绝、正式站长通过（临时已配/未配/已过期均然）、其他谷歌邮箱拒绝、临时大小写/空格/加号/无点变体拒绝、aud/iss/email_verified/token exp 任一失败拒绝、临时会话窗口内有效且到期后失效、站长会话不受影响、伪造/无凭据拒绝。与 001 自报 27/27 对照：核心口径一致；审计另测 1 处非阻断边角——站长 tokeninfo 邮箱为大写时登录可过但 Cookie-only 复检不匹配（失效关闭方向，基线因 Cookie 恒填小写可续期），建议后续小修为 owner 命中时 Cookie 写小写，不阻断本单。
- **合入**：main 已前进至 `08ee1e6`（含 002 sitemap 合入），先并入最新 main、docs 冲突保留双方，普通 merge（非 force）合入 commit `521051cdebfa25f3aa96fafb8c01c8e0b41ea5d8` 并推送；合入后 `_auth.js`/`session.js` 与被审版逐字节一致。面板待办：`TEMP_WHITELIST_EMAIL`、`TEMP_WHITELIST_EXPIRES_AT`（ISO 8601 UTC，如 `2026-12-27T10:30:00Z` 占位），由站长本人填入，30 分钟窗口自填入时刻起算。

## 2026-12-27 09:44 001 移除临时邮箱白名单并合入三项安全修复代码（feat/security-fixes-20261227，基线 main b59368d，待 Cue 审计，不合 main、不部署）
- **老板定版**：白名单不要了——临时邮箱白名单逻辑从 main 移除干净，旧分支 `feat/temp-whitelist-20261227` 远端删除留待 Cue 合入后执行，本单不动该分支、不删远端。
- **移除核对**：`functions/api/admin/_auth.js` 删除临时判定辅助函数、临时会话复检与发 Cookie 透传实际邮箱，`functions/api/admin/session.js` 恢复站长 Cookie 口径；两文件与白名单合入前版本（基线 60bdb8f）逐字一致（`git diff` 0 行），恢复为只有正式 `OWNER_EMAIL` 小写比对一条放行路径，aud/iss/email_verified/exp 校验与站长登录行为不变。`functions/` 与 `public/` 内临时白名单字符串 grep 零残留；docs 历史记录不改写。面板上两个临时变量仍归 Mousa 仓外删除，agent 未碰面板与凭据。
- **三项修复**：①`functions/api/guestbook.js` 四处 429（公开限流两处、站内每日一条两处含唯一约束冲突转 429）补 `Retry-After` 头——公开 `600` 秒（最短窗口 10 分钟 RATE_10MIN 到点再试）、站内 `3600` 秒（上限按 1 小时提示，实际次日上海自然日再试），文案不变；②昵称存在但非字符串（数字/布尔/null/对象/数组）返回 400「昵称格式不正确」，字段缺省仍默认「匿名访客」，公开与站内共用同一校验（站内分流前）；③`public/admin/index.html` 头部补 `<meta name="robots" content="noindex, nofollow">`，不改 `_headers`、不改 CSP。
- **本地隔离验证（真实代码路径 + mock tokeninfo/Hrana，不连生产库、不登录真实账号）25/25 全过**：临时邮箱即使两变量存在也拒绝、站长 mock 登录放行（含现行大小写口径）、未验证/过期 token 拒绝、伪造邮箱拒绝、未登录 `deny()` 仍 403、昵称五种非字符串 400 且站内同口径、昵称缺省默认匿名可过、公开 429 带 Retry-After 600、站内 429 带 Retry-After 3600 且文案不变、后台页含 noindex、`public/_headers` SHA-256 仍为 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`。脚本在仓外 `/tmp` 运行，未入仓。

## 2026-12-27 Cue 审计通过合入 main：移除临时邮箱白名单+安全三修复（被审 feat/security-fixes-20261227@063089b，基线 main b59368d，merge 54f4035）
- **审计结论（通过，无阻断）**：ls-remote 复核分支 HEAD `063089b25c54b22a3e78a5fb3761c7c639eb87c3` 与自报一致，merge-base 即基线 `b59368d`；逐文件 diff 恰 6 文件（`functions/api/admin/_auth.js`、`functions/api/admin/session.js`、`functions/api/guestbook.js`、`public/admin/index.html`、`docs/CUE.md`、`docs/CHANGELOG.md`），`public/_headers` 零 diff 且 SHA-256 仍为 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`；全仓 grep `TEMP_WHITELIST` 在 `functions/` 与 `public/` 代码零残留（仅 docs 历史记录提及）。
- **白名单移除逐字核对**：`_auth.js`/`session.js` 与白名单合入前版本（基线 `60bdb8f`）`git diff` 0 行——临时判定辅助函数、临时会话复检、发 Cookie 透传实际邮箱均已移除，只剩正式 `OWNER_EMAIL` 小写比对一条放行路径；`requireOwner` 的 aud/iss/email_verified/token exp 校验链与站长会话 30 分钟滑动续期不变，Cookie 恒填站长小写邮箱。
- **安全三项逐行核对**：①`guestbook.js` 四处 429 均经 `tooManyResponse` 带 `Retry-After`——公开两处 `600` 秒（`提交太频繁了，请稍后再试`）、站内两处 `3600` 秒（`今日已发送，明日再试`，含唯一约束冲突转 429），原有文案逐字不变；②昵称存在但非字符串（数字/布尔/对象/数组/null）回 400「昵称格式不正确」，字段缺省仍默认「匿名访客」，校验位于站内分流之前、公开与站内共用同一口径，字符串超 20 码点仍 400「昵称太长了（最多 20 字）」；③后台页 `<head>` 内补 `<meta name="robots" content="noindex, nofollow">`，不改 `_headers` 与 CSP，标题与脚本引用不变。X-Forwarded-For 回退与 visit consent 按定版接受登记，本单未动；visit 只报首页定版未动。
- **隔离复跑（真实代码路径 + mock tokeninfo/Hrana，不连真库、不做真实登录）29/29 全过**：站长 mock 登录放行并发双 Cookie、临时邮箱即使两变量存在也拒绝、其他谷歌邮箱拒绝、未登录 `deny()` 仍 403、email_verified/过期/aud/iss 任一失败拒绝、站长 Cookie 会话有效且载荷邮箱为站长小写、昵称五类非字符串 400 且站内同口径、昵称缺省默认匿名可过、21 字昵称 400、公开两类 429 带 Retry-After 600、站内两类 429 带 Retry-After 3600 且文案不变、后台页含 noindex 且在 head 内。与 001 自报 25/25 对照核心口径一致。零 DDL，未碰面板变量（仓外已由 Mousa 删除）。
- **合入**：普通 merge（非 force）合入 commit `54f40359482230e59b95927f5e79b477568b203e` 并推送；合入后 `functions/`、`public/` 与被审版逐字节一致。合入后删除旧白名单分支 `feat/temp-whitelist-20261227`（cc0aa33），结果见本轮回报。部署后线上抽查见回报（首页 200、未登录 session/list 仍 403、后台页含 noindex）。

## 2026-12-27 Cue 审计通过合入第二批安全修复: 后台脚本改内容hash名+security.txt(被审fix/admin-asset-hash-20261227 a6706b6,基线main 018f7eb,普通merge 0d8bcacf435f550fb61de73c8fb52a12427457bc)
- 审计逐项通过无阻断: 改动恰3项(rename public/admin/admin.js→admin.ca552b9e7c3c.js 100%内容逐字节不变SHA-256 ca552b9e7c3c8b5bfe9719722075bf85d21e348c0552266797596014271b0926/45523字节blob同为0dc9399,旧名已删; index.html仅第11行引用改hash名defer顺序不变且基线noindex未动; 新增public/.well-known/security.txt 3行102字节Contact/Expires 2027-12-27/Preferred-Languages齐全无私人邮箱); public/_headers零diff SHA-256 0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e CSP script-src 'self'不变; 全仓grep非docs对/admin/admin.js明文引用为零(docs历史72处除外); 本地静态新名200/旧名404/security.txt 200 text/plain、node --check通过、375/390登录页无横溢无pageerror(404为本地无functions时/api/admin/session预期、GSI源站不符为本地源限制); 未改鉴权/接口路径、零DDL未连生产库未登录尝试。
## 安全测试修复收尾（2026-12-27）
- **范围与基线**：本节汇总本轮安全测试逐项复现结论与两批安全修复的合入状态，只登记结论、不改写上文任何历史记录。开工时复核远端 `main` 为 `5246f31e6bd3eee5ec4ed09c86fe4cf6a4223009`（第二批安全修复记录提交，merge `0d8bcac`）；本节随本单文档分支 `docs/security-closeout-20261227` 以普通 merge（非 force）合入 `main`，只动 `docs/CUE.md` 与 `docs/CHANGELOG.md`，不改任何业务代码。两批修复的线上状态以合入 `main` 为准，线上抽查待回填，不写「已上线确认」。
- **安全报告逐项复现结论（003）**：P1 限流不属实——公开同源连发实测第 5 条返回 429，站内第 2 条返回 429「今日已发送，明日再试」，限流实际生效；P2 校验不属实——501 码点、4000 字符、非字符串正文均返回 400，注入字段 `id`/`status`/`approved`/`created_at`/`geo_city`/`client_ip` 均未生效、由服务端赋值；P4 visit 现象属实，但按定版维持只报首页，不扩大上报范围；P5 部分属实——字面 `/404` 直达 200 按接受登记、未知路径真 404、sitemap/robots 旧根域已修、security.txt 缺口已修；P3 后台未登录可下载的描述属实，但接口均 403 鉴权，未登录拿不到数据。
- **第一批安全修复（已合入 `main` `018f7ebea271f037193bd4d5569677a1f52f6f29`，merge `54f40359482230e59b95927f5e79b477568b203e`，被审 `063089b25c54b22a3e78a5fb3761c7c639eb87c3`；已合入 main，线上抽查待回填）**：临时邮箱白名单代码已从 `_auth.js`/`session.js` 移除干净，只剩 `OWNER_EMAIL` 一条放行路径；四处 429 补 `Retry-After`（公开 600 秒、站内 3600 秒）；昵称存在但非字符串回 400「昵称格式不正确」、缺省默认匿名（null 回 400 口径已登记）；后台页补 `noindex`；旧白名单分支 `feat/temp-whitelist-20261227` 已删；`functions/`、`public/` 内 `TEMP_WHITELIST` 代码零残留（Cue 已复核）。
- **第二批安全修复（已合入 `main` `5246f31e6bd3eee5ec4ed09c86fe4cf6a4223009`，merge `0d8bcacf435f550fb61de73c8fb52a12427457bc`，被审 `a6706b6b8e64ff4faf5a08163b706a911f4b5e8e`；已合入 main，线上抽查待回填）**：`public/admin/admin.js` 改名为 `admin.ca552b9e7c3c.js`（SHA-256 前 12 位，内容逐字节未变，旧明文名已删）；新增 `public/.well-known/security.txt`（Contact 为站点根、Expires 一年、Preferred-Languages zh，未写私人邮箱）；`_headers` 零改，SHA-256 仍为 `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`。
- **临时白名单真实登录**：代码审计通过、本地隔离 27/27 全过；窗口内第二账号真实登录失败（页面「登录会话建立失败」，未进后台），记「失败/未验通」，第二账号未越权、失效关闭成立；面板两个临时变量已由 Mousa 删除（站长已通告）。
- **源站暴露面（004 只读核对）**：`tools` 与根域解析指向 Cloudflare 边缘，响应头 `server: cloudflare`，未发现源站 IP 直连线索；测试方「源站拿到了」若无 IP 级依据，不据此改源站配置，需举证。
- **仍待办（只登记，不在本单执行）**：测试留言按前缀在后台由站长本人硬删（报告原 39 条 + `PROBE-SEC-P1-01`～04、`PROBE-SEC-TS2`，站内表 `PROBE-SEC-P1I-01`）；测试谷歌号口令已发群里，建议站长改密；昵称 null 是否改默认匿名待站长定；数据库四项其余在途（impl2 `80d96dc` 导出续导、002 capacity `cb35acd` 待修四项）未合 `main`，与本轮安全修复无关、不混写；真机/真实登录其余验收待站长本人。
- **站长纪律定版**：小组只向 Cue 汇报、不单独找老板；已定版事项不再反问老板；增量合入附实测证据。
## 2026-12-27 Cue 审计通过合入 main：CSP 补强 upgrade-insecure-requests（被审 fix/csp-upgrade-20261227@5179d921，基线 main e9cb922，merge 1631cf86）
- **审计结论（通过，无阻断）**：连接器 wrapper 核远端分支 HEAD `5179d921b5f37b4a677d30cfc2f6af585383e509` 与自报一致、远端 main 仍为基线 `e9cb922`；隔离副本逐字 diff 恰 1 文件 `public/_headers`、1 行变化，仅第 7 行 CSP 在 `frame-ancestors 'none'` 后追加 `; upgrade-insecure-requests`，其余指令/安全头/文件未动、未改文档；改后 SHA-256 `63d2556daac972126b87bcdda15c779367aa6af4171a9106024d605a3eb9b28d` 与 001 自报及 003 合入前核对一致。普通 merge（非 force）合入 main，merge commit `1631cf86afadc011a6e85d5151f32665076bcd1b` 并推送，远端 main 已核为该值；无数据库改动。
- **线上抽查（tools.sleepywhale.loc.cc）**：推送后短暂收敛期已过，最终普通与破缓存双路复查一致——首页 `/`、`/privacy`、`/admin/`、`/.well-known/security.txt` 均 200 且响应头 CSP 已带 `upgrade-insecure-requests`，`script-src`/`frame-src`/`connect-src` 的 `accounts.google.com` 三指令完整未受影响；未登录 `/api/admin/session` 仍 403 `{"error":"forbidden"}`。

---

## 派工 2026-12-27 20:36 Mousa：审计两项修复（登出 + 删除顺序）

来源：外部代码审计（基线 e9cb922，21 个函数文件约 2100 行，无高危/中危）。站长批准修以下两项，其余加固项本轮不做。冻结新功能，只修这两项；未审不 push main，Cue 审计后合并，写回本文 + CHANGELOG，完成后在 Agent 合作空间 @Mousa 报告 commit 与实测证据。

### 1. 登出与会话撤销（中低）
- 现状：无 logout 实现、后台无退出按钮；会话 Cookie HttpOnly，30 分钟滑动过期，关标签页 Cookie 仍在，共用电脑可复用。
- 要求：新增 `POST /api/admin/logout`，清除 `/api/admin` 与 `/api/visit` 两个 Cookie（Max-Age=0，属性与原 Cookie 一致：HttpOnly; Secure; SameSite=Lax，Path 对应）；后台页面加退出按钮，点击调用接口后回到登录态。
- 验收：登录后点退出，再访问后台接口返回 403；未登录调用 logout 不报错、不泄露信息；CSP 不放宽、无内联脚本。

### 2. 删除顺序：主库成功后才删备份（低，数据完整性）
- 现状：`functions/api/admin/delete.js` 约 66-77 行，Turso 主库删除抛错后仍继续 neonDelete/tidbDelete，主库还在备份先丢，三库不一致。
- 要求：确认 Turso 主库删除成功后再删 Neon/TiDB；主库失败则跳过备份删除并标记待补偿（返回中明确 turso error、备份未删），不得静默。
- 验收：模拟主库删除失败时备份不被删；正常删除三源一致；一致性检查仍只报告不修复。

硬约束不变：CSP 不放宽、Neon 后台不展示、密钥不进仓库、真实登录验收站长本人做。
## 2026-12-27 20:36 001 后台面板 JS 鉴权下发 authgate（feat/admin-js-authgate-20261227，基线 main e6340475，待 Cue 审计，不合 main、不部署）
- **基线核对**：`main=e6340475e10ad6271ee82c17b47cb56dd51af1e9`（含 CSP 合入 merge 1631cf86），`public/_headers` SHA-256 为 `63d2556daac972126b87bcdda15c779367aa6af4171a9106024d605a3eb9b28d`，本单一行未动。
- **下发接口**：新增 `GET /api/admin/panel-js`（`functions/api/admin/panel-js.js`），复用现有 `requireOwner`（OWNER_EMAIL + 会话校验链）失败关闭；未登录回通用 403 `{error:'forbidden'}`，响应体不含管理接口名与面板代码片段；已登录回面板 JS 全文并带 `Cache-Control: no-store`。面板源码以字符串常量存同目录 `panel-source.js`（仅鉴权后代码路径含管理路径全名），`panel-js.js` 本身不含管理路径全名。
- **登录壳拆分**：新增未登录可见的 `public/admin/login-shell.js`（只含登录必需：GSI 初始化/渲染、session 换会话、深浅切换、右上设置浮层、已有会话探测），仅暴露 `/api/admin/session` 与下发口自身路径，其余管理路径零出现。登录成功先隐藏谷歌按钮并在卡内提示行显示「登录成功，正在加载控制台…」加载反馈（不整页刷新、不跳版、不闪白），动态注入面板 JS 执行；下发失败回登录壳显示原「登录会话建立失败，请重试」文案、不露管理接口名。登录壳页版式（320 卡、GSI 按钮、设置浮层、页脚）与窄屏触控区未改尺寸；面板 DOMContentLoaded 不再重复引入 GSI/二次 initialize（壳已初始化、load() 接管已登录隐藏态）。
- **删除旧静态**：`public/admin/admin.ca552b9e7c3c.js` 已删，旧名 `admin.js` 不存在；`public/admin/index.html` 改引 `/admin/login-shell.js`。仓内 grep：`public/` 全部文件管理路径全名（list/upload/delete/guestbook/guestbook-export/visit/quota/material-tags/consistency）零命中。
- **功能保留口径**：面板源码除登录初始化段移交壳、尾部去重复 GSI 引入外逐行保留（列表/上传/删除/标签/留言审核与导出/访问面板/容量/一致性/30 分钟续期接线全在）；现行面板本无退出按钮，未新增。CSP 不放宽（仍 `script-src 'self'`，下发走同源接口注入执行）。
- **本地隔离验证（真实接口代码路径 + 本地会话 Cookie，不连生产库、不登录真实账号、不冒充真实登录态）48/48 全过**：未登录 403 且体无管理名/无代码片段、已登录 200 取全文含九管理路径与十功能入口且 `no-store`、public 全量 grep 零命中、旧名/hash 名已删、index 引用与版式元素保留、加载反馈与失败回壳文案可达、`_headers` SHA 不变。脚本在仓外 `/tmp` 运行，未入仓。
- **待站主验收（只列不执行）**：真实谷歌登录后完整面板可用性（列表/上传/删除/留言/导出/访问/容量/标签/一致性全流程）、真机触摸与窄屏（320/375/390）横溢、读屏；加载中不跳版/不闪白的真机观感。

---
## 2026-12-27 20:46 001 authgate 审计两项阻断修复（feat/admin-js-authgate-20261227，基线 rebase 到 main 3d738dc，待 Cue 重审，不合 main、不部署）
- **基线**：原分支 rebase 到 `main 3d738dc`（仅 Mousa 派工文档，无代码变化）；`docs/CUE.md` 冲突按追加保留双方（派工节 + authgate 首版记录）；`public/_headers` SHA-256 仍为 `63d2556daac972126b87bcdda15c779367aa6af4171a9106024d605a3eb9b28d`，本单一行未改。审计记录分支 `audit/authgate-d4477ff-20261227@fcb39c3` 只读参考，未改被审分支以外的 main。
- **阻断1修复（内联注入被 CSP 拦截）**：`public/admin/login-shell.js` 的 `loadPanelJs()` 由 fetch 取文本 + `script.textContent` 内联注入，改为同源 script 元素加载：创建 `<script src="/api/admin/panel-js">`（接口 Content-Type 已为 JS），以 `onload` 判定成功（脚本已执行、面板接管）、`onerror` 判定失败并回登录壳原提示「登录会话建立失败，请重试」（不露接口名）；加载反馈「登录成功，正在加载控制台…」、不整页刷新、美术版式（320 卡/GSI/设置浮层）口径不变。不放宽 CSP、不加 unsafe-inline。
- **阻断2修复（错过 DOMContentLoaded 不初始化）**：`functions/api/admin/panel-source.js` 字符串源码尾部注册由仅 `DOMContentLoaded` 改为 `readyState` 兼容——抽 `initPanel()` 并以 `panelInitDone` 只执行一次，`document.readyState !== 'loading'` 时立即初始化、否则等 `DOMContentLoaded`；登录壳由 defer 加载、事件未触发，壳侧不改。
- **顺手去重（Cue 补充不阻断项）**：面板 `initPanel()` 内重复绑定的设置浮层（开/关、Escape、外点）与深浅主题监听删除，只保留壳侧在页内单份绑定，面板初始化仅同步一次开关 UI 态；版式与触控区未动。
- **本地验证（真实接口代码路径 + 本地 mock 会话，不连生产库、不登录真实账号、不冒充真实登录态）**：接口级断言 52/52 全过（未登录 403 无管理名、已登录 200+no-store、public grep 零命中、旧名已删、SHA 不变、新增 script-src 加载与 readyState/去重断言）；真实浏览器（Chromium + 现行 CSP 头 + 本地 mock 会话）模拟自测 26/26 全过：登录成功后 panel-js 经 script 元素加载、面板与留言区初始化可见、列表/容量等功能可达、无 CSP 内联拦截错误、设置单次点击只切换一次、深浅切换可达、失败路径（panel-js 403）回壳原提示、320/375/390 无横溢。脚本在仓外 `/tmp` 运行，未入仓。
- **待站主验收（只列不执行）**：真实谷歌登录全流程后面板完整可用性、真机触摸与窄屏横溢、读屏、加载中不跳版/不闪白真机观感。

---
## 2026-12-27 Cue 重审通过合入 main：authgate 两项阻断修复（feat/admin-js-authgate-20261227@82335759，基线 main 3d738dc，merge 8acc439e）
- **结论：审计通过，无阻断，普通 merge 合入 main 并推送部署**。隔离副本 pull 核远端 HEAD=`82335759d88fd104c2af685036964e8ae2792899`、main=`3d738dcc8c3370c9b91bc9bd511b61c7f67f01ba` 与派工一致。相对基线恰 7 文件（`docs/CHANGELOG.md`、`docs/CUE.md`、`functions/api/admin/panel-js.js`、`functions/api/admin/panel-source.js`、删 `public/admin/admin.ca552b9e7c3c.js`、`public/admin/index.html`、`public/admin/login-shell.js`）；相对上一版 `b21d678`（d4477ff 对应提交）恰 4 文件，无额外文件；`public/_headers` 零 diff，SHA-256 仍 `63d2556daac972126b87bcdda15c779367aa6af4171a9106024d605a3eb9b28d`，CSP 未放宽（仍 `script-src 'self'`）。
- **阻断1复核**：`login-shell.js:loadPanelJs()` 已改同源 `<script src="/api/admin/panel-js">` 元素加载，`onload` 判成功、`onerror` 回壳原提示「登录会话建立失败，请重试」不露接口名，无 `textContent` 内联注入。`panel-js.js` 复用 `requireOwner` 失败关闭、未登录通用 403、已登录 `no-store`。
- **阻断2复核**：面板源码尾部抽 `initPanel()` + `panelInitDone` 只跑一次，`readyState!=='loading'` 立即初始化否则等 `DOMContentLoaded`；设置/主题监听已去重只留登录壳单份（面板仅 `syncThemeSwitchUi()` 一次）。
- **未登录可下载面**：`public/` 全量 grep 管理路径全名（list/upload/delete/guestbook/guestbook-export/visit/quota/material-tags/consistency）零命中，仅 session 与 panel-js 下发口自身除外；旧静态名 `admin.js` 与 hash 名源站文件已删，`index.html` 只引 `login-shell.js`。
- **真实浏览器复测（Chromium + 现行 CSP 头 + 本地 mock 合法会话，仓外脚本）**：登录后 script 元素加载面板、`readyState=complete` 时立即初始化、已登录文案与面板接管可见、无内联脚本被拒（仅 GSI 样式在本地源下被拒的既有本地现象，与本支无关）、设置单次点击只切换一次且二次点击回切、失败路径（panel-js 403）回壳原提示不露接口名、320/375/390 无横溢。
- **线上抽查（tools.sleepywhale.loc.cc，merge 推送后）**：`/admin/` 200 外壳引 `login-shell.js`；未登录 `panel-js` 403 且响应体 `{"error":"forbidden"}` 无任何管理接口名；未登录 session 403；首页、`/privacy`、security.txt 均 200；CSP 头含 `upgrade-insecure-requests` 且三页一致。旧名/hash 名：源站新部署已删（破缓存随机参数 404、随机不存在路径 404），裸路径仍经 Cloudflare 边缘缓存返回旧文件 200（`Age≈44600s`、新部署后未即时清除，破缓存即 404）——属边缘缓存传播延迟、非源站残留，后续随缓存过期/清除收敛，抽查时如实登记不作源站未删误报。
- **范围外**：logout 与 delete 顺序两项不在本支，按派工待本支合入后另开支处理，本次未顺带改动。真实谷歌登录全流程仍待站主本人验收。

---
## 2026-12-27 20:57 001 退出登录 + 删除顺序修复（fix/logout-and-delete-order-20261227，基线 main 086234a，待 Cue 审计，不合 main、不部署）
- **基线**：最新 `main 086234a`（含 authgate 合入 merge 8acc439e 与记录）；`public/_headers` SHA-256 仍为 `63d2556daac972126b87bcdda15c779367aa6af4171a9106024d605a3eb9b28d`，CSP 未放宽、一行未改。
- **退出登录**：新增 `POST /api/admin/logout`（`functions/api/admin/logout.js`），复用 `requireOwner` 失败关闭；未登录只回通用 403 `{error:'forbidden'}`，不泄漏管理接口名、不下发清除 Cookie。已登录清除 `Path=/api/admin` 与 `Path=/api/visit` 两枚 `admin_session` Cookie（`Max-Age=0` + 1970 过期时间，属性与签发一致：HttpOnly; Secure; SameSite=Lax）。后台面板「数据维护」区新增「退出登录」按钮，落在鉴权后下发的面板代码接线内（按钮 DOM 在已隐藏面板区内，未登录不可达、登录壳不含 logout 路径）；点击调用接口后收起面板回登录态并提示「已退出登录，请用本人谷歌账号重新登录」。panel-js 既有 `no-store` 不变，退出不留可复用静态残留。
- **删除顺序**：`functions/api/admin/delete.js` 改为主库优先——先查 `file_url`，Turso 主库删除成功后才删 GitHub 文件本体与 Neon/TiDB 备份；主库失败一律跳过文件本体与两处备份。待补偿只做返回体标记（字段定版：`pending_compensation:true`、`backup_deleted:false`、`turso:'error'`、`neon:'skipped'`/`tidb:'skipped'`、`neon_deleted:0`/`tidb_deleted:0`、`file_deleted:false`），不写库、不新建表、不复用 `backup_sync_failures`（该表仅存 Turso 不同步、不进一致性比对；源码仅注释提及边界）。主库成功但备份失败时 `pending_compensation:true` 并如实标记，文件本体结果仍以 `file_deleted` 单独返回。前端删除失败文案同步提示「主库删除失败，文件本体与备份未删，请稍后重试」，不静默假成功；一致性检查仍只报不修，本支未改。
- **本地隔离验证（真实接口代码路径 + 本地 mock 会话/上游桩，不连生产库、不登录真实账号、不冒充真实登录态）30/30 全过**：未登录 logout 403 无管理名、已登录 logout 双 Cookie 清除且属性对齐、主库失败时 GitHub 与两备份零调用且返回标记齐全不外泄内部错误、主库成功时三源完成且无待补偿、面板退出接线与待补偿文案、登录壳不含 logout 路径、`_headers` SHA 不变。另以 Chromium + 现行 CSP 头做浏览器退出复测 7/7：未登录 logout 通用 403、登录后面板可见、点退出后面板收起回登录提示、无 CSP 内联拦截（本地 harness 注入的 `/` 路径 mock Cookie 不在生产两枚清除范围内，已在测试中单列说明；生产 Cookie 在 `/api/admin`、`/api/visit` 两路径上，接口级断言已证清除后会话失效）。脚本在仓外 `/tmp` 运行，未入仓。
- **待站主验收（只列不执行）**：真实谷歌登录后点退出是否完全回到登录态且管理接口一律 403、真机触摸、读屏；删除主库失败的线上真实触发仍待站主在受控环境验收。

---

## 2026-12-27 21:03 Cue 审计通过合入 main：退出清双 Cookie + 删除主库优先（fix/logout-and-delete-order-20261227，基线 main 086234a，HEAD 0b78cfe4，merge 3bac406）
- **审计结论：通过，无阻断。** 隔离副本经连接器 wrapper 克隆并 pull，远端 HEAD 与 main 一致（fix `0b78cfe4`、main `086234a`）；逐字 diff 恰 6 文件（新增 `logout.js`，改 `delete.js`/`panel-source.js`/`public/admin/index.html`/`docs/CUE.md`/`docs/CHANGELOG.md`），无额外文件；`public/_headers` SHA-256 仍 `63d2556d…b28d`，与基线逐字节一致、CSP 未放宽。
- **退出登录核查**：`logout.js` 复用 `requireOwner` 失败关闭，未登录只回通用 403 `{error:'forbidden'}`，响应体无管理接口名、无代码片段；已登录清除 `Path=/api/admin` 与 `Path=/api/visit` 两枚 `admin_session`（`Max-Age=0` + 1970 过期），属性与 `_auth.js` 签发一致（HttpOnly; Secure; SameSite=Lax，仅过期值不同）。退出按钮接线在鉴权后下发的 panel-source 内，DOM 在已隐藏面板区；未登录可下载的 `public/admin/index.html` 仅含按钮 id（面板不可见），`login-shell.js` 不含 logout 路径（其 panel-js/session 引用为基线既有）。
- **删除顺序核查**：主库 Turso 成功后才删 GitHub 文件本体与 Neon/TiDB；主库失败一律跳过三者，返回体标记齐全（`pending_compensation:true`、`backup_deleted:false`、`turso:'error'`、`neon/tidb:'skipped'`、计数 0、`file_deleted:false`），不写库、不新建表、不复用 `backup_sync_failures`；前端失败文案提示重试，不静默假成功。
- **本地复测（审计独立脚本，仓外）**：接口模拟 39/39 全过——未登录 logout 403 且体仅 forbidden；合法会话 logout 回两枚清除 Cookie 且属性对齐签发；主库失败模拟时 GitHub/Neon/TiDB 零调用且标记齐全、内部错误不外泄；主库成功时三源删除完成；未登录 delete 403 且零上游调用。浏览器复测（Chromium + 现行 CSP + 本地 mock 会话）：登录后面板可见，点「退出登录」后面板收起、回登录提示、无 CSP 内联拦截。
- **合入与线上抽查**：普通 merge 合入 main（merge `3bac406`）并推送部署。推送后约 1 分钟传播窗口内 logout 曾短暂 404，随后稳定：未登录 `POST /api/admin/logout` 403 且体仅 `{"error":"forbidden"}`；未登录 session/panel-js/list 仍 403 同体；首页、`/privacy`、security.txt 均 200，CSP 头不变（含 `upgrade-insecure-requests`），`/admin/` 已含退出按钮。真实谷歌登录后退出是否完全失效、真机触摸与读屏、删除主库失败线上真实触发仍待站主验收。

---
## 2026-12-27 002 容量黄线分支四项修复（frontend/capacity-export-display-20261227，基线 main 3bd9d1a，待 Cue 审计，不合 main、不部署）
- **基线与结构**：自最新 `origin/main 3bd9d1a`（含 authgate merge 8acc439e、logout/delete merge 3bac406）重建本支；旧 `public/admin/admin.js` 已删，容量与导出逻辑迁入鉴权下发的 `functions/api/admin/panel-source.js`，未复活已删静态文件、未改登录壳未登录面；`public/_headers` 逐字节未动，SHA-256 仍为 `63d2556daac972126b87bcdda15c779367aa6af4171a9106024d605a3eb9b28d`，CSP 未放宽。核最新 main 尚无 `warn_mb/materials_count/guestbook_count`（001 impl2 未合入、仅远端分支有同名字段），按原定版保留增量：Turso warn_mb=3072、TiDB=3584，5120 容量口径不变，向后兼容旧字段；`guestbook_count=null` 既有处理保留。
- **四项修复（003 复测未通过项）**：①黄线恰 80% 改整数交叉乘比较（先放大到分单位再 `used*5 >= warn*4`），Turso 2457.60MB、TiDB 2867.20MB 恰线显示「接近预警线」，达线仍显示「已达预警线」，估算注记原文保留；②缺真值时旧接口 `turso_approved` 只标为本批条数并明示主库总数未知（每次只取 id 最小前 500、无续传、本批数不是总数、不能判定已对齐），仅 `turso_approved_total` 为有限数才作主库真值总数展示，游标标志按 impl2 预留兼容判断（`cursor_complete` 为主、`cursor_done/resume_complete` 仅兼容别名）；③三数改为真值 vs 归档累计判对齐，真值>归档且无续传才提示补不完（重复点击只重写同一批前 500 行）、有游标续传提示可续导至对齐、归档>真值只中性原样显示不直接断言损坏，计数相等不声称逐条内容一致；④quota 所有数值展示先做有限数校验，旧行缺 `count` 或整个 quota 为 `{}` 时显示「读取失败」不再出现 undefined MB/条，不编造数字。
- **保留项**：001 备份失败计数行（读取失败/正数/0 三态）与全绿文案「条数、标题与标签一致」原样保留在面板逻辑中；materials 达 1000 行、guestbook 达 1 万行仅提示不拦截导出；无外部 CDN/字体/库，未新增未登录可下载静态文件。验证：`node --check`（quota.js、panel-source.js 及解码面板）通过；node 单测 27/27 与本地 mock 渲染冒烟覆盖恰 80% 两库、缺真值旧接口、真值1200/本批500/归档1200 已对齐、旧 quota 缺 count 与 `{}` 不显示 undefined；真实登录态数值与导出表现仍待站主本人验收。

---
## 2026-12-27 Cue 审计通过合入 main：容量黄线四项修复（frontend/capacity-export-display-20261227，基线 main 3bd9d1a，HEAD 0eee72f，merge 7076ca2）
- **审计结论：通过，无阻断。** 隔离副本经连接器 wrapper 克隆并 pull，远端 HEAD 与 main 一致（本支 `0eee72f`、main `3bd9d1a`，merge-base 即 `3bd9d1a`）；逐字 diff 恰 5 文件（`functions/api/admin/panel-source.js`、`functions/api/admin/quota.js`、`public/admin/admin.css`、`docs/CUE.md` 尾部追加一节、`docs/CHANGELOG.md`），无额外文件；`public/_headers` 零 diff，SHA-256 仍 `63d2556daac972126b87bcdda15c779367aa6af4171a9106024d605a3eb9b28d`，CSP 未放宽。`public/admin/login-shell.js` 与 `public/admin/index.html` 未被本支改动，面板逻辑只在鉴权下发的 `panel-source.js` 内；旧 `public/admin/admin.js` 不存在未复活；`public/` 内管理路径仅基线登录壳既有 `panel-js`/`session` 引用，无新增未登录可下载泄漏。
- **四项边界独立复现（仓外脚本解码面板源码真函数执行，26/26 全过；`node --check` quota/panel-source/解码面板均通过）**：①整数交叉乘 `used*5 >= warn*4`（先放大到分单位），Turso 2457.60/3072 与 TiDB 2867.20/3584 恰 80% 均判接近预警线（浮点直乘 `3072*0.8=2457.6000000000004` 的旧漏报陷阱已避开），2457.59 判未达，达线走 `>=warn_mb` 显示已达预警线；②缺 `turso_approved_total` 时本批 500 只标「本次导出本批已通过留言」并明示主库总数未知、本批数不是总数、不能判定已对齐，不出现把 500 标为 `Turso 主库已通过留言` 总数的行，仅有限数真值才作总数；③真值 1200/本批 500/归档 1200 不再误报补不完，真值大于归档且无续传才提示补不完、有 `cursor_complete` 提示可续导至对齐、归档大于真值只中性显示不直接断言损坏；④旧 quota 行缺 `count`、全字段缺失及整个 quota 为 `{}` 时均显示「读取失败」，全文无 `undefined MB/条`。保留项不回归：备份失败计数行三态、全绿文案「条数、标题与标签一致」、资料 1000 行与留言 1 万行仅提示不拦截均在面板逻辑中原样保留。
- **与 001 impl2（`feat/db-proposals-impl2-20261227@80d96dc`，未合入）对齐点**：字段语义兼容、无硬性互斥，但 impl2 不能原样合入——其基线停在 authgate/logout 删除旧静态文件之前，`merge-tree` 预演在 `docs/CUE.md`、`docs/CHANGELOG.md`、`quota.js` 三处文本冲突，并在 `public/admin/admin.js` 出现修改/删除冲突（impl2 复活静态面板文件，与现行鉴权下发口径冲突，须在重基时丢弃该文件、面板改动迁 `panel-source.js`）。`quota.js` 两边同名增量值一致（`warn_mb` Turso 3072/TiDB 3584、`materials_count`/`guestbook_count` 真值、失败置 null、`limit_mb` 5120 不变），重基时取一版即可，本支顶层 `warn_mb:3072` 与 impl2 仅逐库 `warn_mb` 的差异前端按逐库优先读取、兼容无碍。导出侧前端已按 impl2 预留：真值只认有限数 `turso_approved_total`（impl2 双写 `turso_approved` 同真值时前端自动改走真值行）、续传标志以 `cursor_complete` 为主、`cursor_done/resume_complete` 仅兼容别名；建议顺序为 impl2 先重基到最新 main 并解决上述冲突后再审合入，前端防御式显示不要求其先合入。
- **合入与线上抽查**：普通 merge 合入 main（merge `7076ca2`）并推送部署（连接器 wrapper 凭据推送）。未登录抽查：`/admin/` 外壳 200，`GET /api/admin/panel-js`、`GET /api/admin/session`、`GET /api/admin/list`、`GET /api/admin/quota` 与 `POST /api/admin/logout` 均 403 且响应体仅 `{"error":"forbidden"}`；首页、`/privacy`、security.txt 均 200，CSP 头不变（含 `upgrade-insecure-requests`），线上 `admin.css` 已含新 `quota-warn` 样式确认新版生效。真实谷歌登录态下黄线数值与导出表现仍待站主本人验收（本轮不连生产库、不登录真实账号）。
## 2026-12-27 08:13 数据库提案余下后端落码 impl2：导出游标续导、quota 黄线字段、索引幂等确保（feat/db-proposals-impl2-20261227，基线 main 8c12266 含 78a123d/8f23fea，待 Cue 审计与 003 隔离复测）
- **导出游标续导与 COUNT 真值**：`guestbook-export.js` 改按 id 游标分页循环（每批 500、`WHERE id > 游标`）直至取尽，删除单次 LIMIT 500 截断；返回双写 `turso_approved_total`（COUNT 真值）与 `turso_approved`（同真值向后兼容）及 `cursor_complete` 游标完成标志，与 002 前端（cb35acd）优先真值/游标标志防御式口径对齐。`admin.js formatExportSummary` 同步 002 版三数提示：真值大于写入且游标未完成时提示补不完须游标续导、不暗示重复点击。
- **quota 黄线与行数字段（后端）**：`quota.js` 每库增 `warn_mb`（Turso 3072、TiDB 3584，仅读取成功时返回，失败不返回供前端防御式不显示虚数），顶层增 `materials_count`、`guestbook_count`（COUNT 真值，失败为 null）；既有 `limit_mb=5120` 与 `count/used_mb` 口径不变。前端容量黄线展示归 002，本口只供字段。
- **索引幂等确保**：`admin/guestbook.js` 列表查询前幂等确保三条 created_at 索引（`idx_gb_created`、`idx_materials_created`、`idx_gb_internal_created`，category 不建）；Neon/TiDB 的 `idx_mb_created` 无凭据路径待 Mousa 控制台执行（临时维护口 maint-ddl 按老板口径保留，本支零改动），不声称已执行。
- **索引断言根因定位**：此前完整脚本断言未过根因是测试断言 `idxCount` 漏传 `.get(name)` 参数（恒读到 0），非代码问题——诊断直查索引已建成；修复断言后真实代码路径 16/16 全过（导出 1200 全量对齐、quota 字段、索引各一份、未登录 403）。`public/_headers` 一行未改，DDL 只走代码幂等语句，未手工直连生产库。
## 2026-12-27 21:18 数据库提案 impl2 重基到最新 main 交审（feat/db-proposals-impl2-20261227，重基提交 0e0f653，基线 main 4eb1688，待 Cue 审计，不自合 main、不部署）
- **重基来源与基线**：旧 impl2 远端 `80d96dc1b2592325ee88d524df5482fec8386e10`（基线 8c12266）相对基线恰 6 文件。开工 fetch 核远端 `main=4eb1688c15afbca9e28fa7097ec1c4534c0c628c`（含 authgate merge 8acc439e、logout/delete merge 3bac406、002 容量支 merge 7076ca2），无更新后继；以该基线试 rebase，冲突恰派工所述四处，解后生成重基提交（父提交即 4eb1688），相对基线仍恰 6 文件：`docs/CHANGELOG.md`、`docs/CUE.md`、`functions/api/admin/guestbook-export.js`、`functions/api/admin/guestbook.js`、`functions/api/admin/panel-source.js`、`functions/api/admin/quota.js`。
- **四处冲突处理**：①`docs/CUE.md`、`docs/CHANGELOG.md` 按追加保留双方不覆盖（main 侧审计节与 impl2 原 08:13 节并存，本节为重基追加节）；②`functions/api/admin/quota.js` 按一致增量取一版——`warn_mb`（Turso 3072/TiDB 3584）、`materials_count`/`guestbook_count`、`limit_mb=5120` 均用 main 已合入的字面量单版，本支唯一增量为留言计数防御式收紧（空行/非有限数置 null、单查失败不拖垮用量返回），相对 main 净 diff 仅该计数块；③`public/admin/admin.js` 修改/删除冲突已丢弃该静态文件、不复活（`public/admin/` 现仅 `admin.css`、`index.html`、`login-shell.js`），导出前端游标逻辑迁入鉴权后 `functions/api/admin/panel-source.js`，相对 main 仅改游标完成说明一行（后端已按 id 游标续导取尽 approved、每批 500，差额为归档子集快照口径差），002 前端三数/黄线逻辑逐字保留；④`guestbook-export.js`、`guestbook.js` 自动合入无冲突。
- **字段对齐**：后端双写 `turso_approved_total`/`turso_approved` 同一 COUNT(*) 真值 + `exported`/`archive_count`/`cursor_complete`，与 main 侧前端预留口径对齐（真值只认 `turso_approved_total` 有限数、旧 `turso_approved` 只标本批、`cursor_complete` 为完成标志）；导出仍只导 `status='approved'`、SELECT 不查 `ip_hash` 列、不进站内留言。索引幂等三条（`idx_gb_created`、`idx_materials_created`、`idx_gb_internal_created`，category 不建）在 `guestbook.js` 后台列表入口确保；Neon/TiDB `idx_mb_created` 待 Mousa 控制台执行，未声称已执行。
- **隔离验证（真实代码路径 + 桩 Turso/TiDB/mock 会话，不连生产库、不冒充真实登录态）**：接口级断言 21/21 全过（导出 1200 条游标分批取尽、双写真值一致、`cursor_complete=true`、只查 approved 不查 ip_hash、未登录导出与 quota 均 403、quota 字段对齐、索引三条在位且 category 不建、静态文件已删、`_headers` SHA 不变）；真实浏览器模拟会话 6/6 全过（登录后面板初始化、quota 预警线 3072/3584 与计数无 undefined、导出摘要显示真值 1200 与游标续导说明、无 CSP 内联拦截；GSI 来源与本地 mock 403 为本地服务噪声，非本支引入）。验证脚本在仓外 `/tmp`，未入仓。
- **约束遵守**：`public/_headers` 一行未改，SHA-256 仍为 `63d2556daac972126b87bcdda15c779367aa6af4171a9106024d605a3eb9b28d`；未合 main、未部署；重基改写原分支历史，推送使用 `--force-with-lease`（旧尖 80d96dc）推回原分支名。真实登录态导出表现仍列站长验收清单，不冒充已验。
## 2026-12-27 Cue 审计通过合入 main：数据库余下后端 impl2 重基版（feat/db-proposals-impl2-20261227@05ebf94b，基线 main 4eb1688，merge 19f33c8）
- **审计结论：通过，无阻断项。** 隔离副本 pull 核远端分支 HEAD=05ebf94b、main=4eb1688、merge-base 即基线；相对基线逐字 diff 恰 6 文件（docs/CUE.md、docs/CHANGELOG.md、functions/api/admin/guestbook-export.js、functions/api/admin/guestbook.js、functions/api/admin/panel-source.js、functions/api/admin/quota.js），无额外文件。`public/_headers` 零 diff 且 SHA-256 仍为 63d2556daac972126b87bcdda15c779367aa6af4171a9106024d605a3eb9b28d；`public/admin/login-shell.js`、`index.html`、`admin.css` 未被本支改动，旧静态 `admin.js` 未复活（public/admin/ 仅三文件）；未登录可下载文件无新增管理接口名泄漏（login-shell.js 既有 panel-js/session 路径为 main 既有面，本支零改动）。
- **独立复现（仓外脚本真实代码路径 + 桩 Turso Hrana/TiDB/mock 会话，27/27 全过，不连生产库、不冒充真实登录态）**：导出按 id 游标每批 500 续导，1200 条三批（游标 0→500→1000）取尽，turso_approved_total=turso_approved=1200 双写真值、exported=1200、archive_count=1200、cursor_complete=true 三数对齐；只导 approved、不查 ip_hash、不含站内留言表，COUNT 真值无 LIMIT；未登录导出 403 仅 forbidden。quota 顶层 warn_mb=3072、materials_count/guestbook_count 顶层计数、limit_mb=5120 不变、Turso 库 3072/TiDB 库 3584，guestbook_count 非有限数或单查抛错均置 null 且用量仍正常返回、无 undefined；前端 quotaWarnMb/quotaReached80（整数交叉乘）与后端字段对齐，恰 80% 提示保留。guestbook.js 改动仅列表入口前幂等确保三条 created_at 索引（idx_gb_created、idx_materials_created、idx_gb_internal_created，category 不建），不改变公开返回字段与限流/校验口径。panel-source.js 解码后相对 main 仅游标完成说明一行差异，002 三数/黄线逻辑不回归。merge-tree 预演无冲突。
- **与 002 前端字段最终对齐结论：完全对齐。** 后端双写 turso_approved_total（COUNT 真值）与 turso_approved（同真值兼容）、exported、archive_count、cursor_complete，前端只认有限数 turso_approved_total 作真值、cursor_complete 为完成标志、别名兼容、缺真值不标总数，均按预留口径工作；quota 的 warn_mb（3072/3584）、顶层计数、5120 与前端逐库优先读取一致，缺字段不显 undefined。
- **合入与线上抽查**：普通 merge 合入 main（merge 19f33c8，tree 与本地审计一致）并推送部署。未登录抽查（tools-hub-951.pages.dev）：/admin/ 外壳 200，panel-js/session/list/quota/logout 与 guestbook-export（POST）均 403 且响应体仅 forbidden，首页/privacy 200、/.well-known/security.txt 200，CSP 头不变（含 upgrade-insecure-requests）。Neon/TiDB idx_mb_created 仍待 Mousa 控制台执行，本轮未声称已执行；真实登录态导出表现仍待站主本人验收。
## 2026-12-27 上传安全与维护文档（docs/upload-security-guide-20261227，基线 main 7442a0f）
- 新增 `docs/UPLOAD-SECURITY-GUIDE-20261227.md`：逐项核对 `functions/` 上传相关接口、`_auth.js`、`_backup.js`、`delete.js`、`guestbook.js`、`visit.js` 与 `public/admin` 前端（含 `panel-source.js`）后编写，只记代码真实存在的做法——17 种格式白名单与 25MB/5120MB 限制、扩展名/MIME/魔数三层校验、双扩展名拒收、附件下载与 CSP 兜底、两层去重、留言与访问的限流口径、接口契约与 Cookie 属性、新增格式与改限制值的维护步骤、删除补偿与备份留痕表、排障顺序与上线检查清单。未改任何代码逻辑。
## 2026-12-27 晚进度汇总（docs/progress-evening-20261227，基线 main f7ab37e）
- **基线核对**：本单在全新隔离副本中从最新 `origin/main` 开分支；开工与写入前两次拉取远端均为 `f7ab37e`（含上传安全指南合入 merge，指南 HEAD `50ddbe7`）。本节只汇总状态，已在 CHANGELOG 逐条记录的上线事项不在此重复记账；与派工口径的远端差异以本节核对为准：上传指南已合入 main（非审计中）、美术欣赏支远端 HEAD 已由 `f26c2d0` 前进至 `f8ac893`。
- **已合入部署并闭环**：CSP `upgrade-insecure-requests`；authgate 鉴权下发面板 JS（未登录 403、无管理接口名）；logout 清 `/api/admin` 与 `/api/visit` 双 Cookie + 退出按钮、delete 主库成功后才删文件本体与 Neon/TiDB（失败待补偿只在响应体）；002 容量四项（恰 80% 提示、缺真值不标总数、三数对齐、缺字段不显示 undefined）；001 impl2（导出 id 游标每批 500、双写真值计数、quota 黄线 Turso 3072/TiDB 3584），003 对 impl2 隔离复测 60/60 通过，本单正式闭环，真实登录态导出留站主验收。逐项合入记录见 CHANGELOG 对应条目与上文各节。
- **上传安全文档已合入**：`docs/UPLOAD-SECURITY-GUIDE-20261227.md`（346 行，含总览、安全做法出处、接口契约、维护方法、明确边界）随 `50ddbe7` 合入 main（merge `f7ab37e`）并部署；如实记现状（上传接口本身无限流、无 Retry-After，502 不回滚文件，删除补偿只在响应体）。原「审计中」口径已收尾。
- **美术欣赏合集（暂停合入，回炉中）**：第一批 6 张 + 动漫少女入选 5 张（樱花、山间小屋、古镇、草原营地、竹林）已定选与穿插顺序，在途分支 `feat/art-share-gallery-20261227`（远端 HEAD `f8ac893`，含 `f26c2d0` 交付图提交与参数删除提交）。审计不通过：`art-share-01`、`02` mobile 档 WebP+JPEG 共 4 件天空平滑区黄蓝斑驳；36 张中文元数据常规工具读取乱码（专用脚本按 UTF-16 特判可读，英文限制字段可读）；原 `f26c2d0` 曾在该支 CUE.md 写入具体水印参数，须删——`f8ac893` 已删参数只留口径，待图片更新后重交复审。美术回炉方向：有痕迹档去掉像素层只留元数据，中文元数据改常规工具可读。
- **隐藏水印 + 隐私页（暂停合入，等回炉清单）**：样张与最终格式样例两阶段复验通过，口径为元数据为准、像素层只作留痕、不声称全档存活（mobile.webp 301/304 未存活）。48 件批量版在途分支 `feat/art-watermark-privacy-20261227@7406e70`，审计不通过：003 目检多张 mobile 图黄蓝斑驳（已核实例 `hero-light-mobile-800.webp`、`card-tools-light-mobile-600.webp`、`hero-dark-mobile-800.jpg`），28 件未匹配与斑驳重合；48 件中文元数据常规读取全部乱码。等 003 逐件回炉清单，美术按清单回炉（去像素层、修元数据编码）复验后再合入；隐私页「资源使用」一节（仅供个人学习欣赏与非商业使用，禁止商用）随该支，尚未上线。
- **遗留尾巴**：旧 URL 与已删 hash 名边缘缓存仍返 200（源站已删、破缓存 404、接口 403），待 Mousa/站主在 Cloudflare 清缓存或等收敛后由 003 复探 404 关单，仓内不改 `_headers`。
- **站主侧清单（只登记不代做）**：测试留言按前缀在后台硬删、测试谷歌号改密、昵称 null 口径待定、真实登录与真机验收（谷歌登录全流程、退出是否完全失效、触摸/读屏、登录后导出与容量真实表现）。
- **其他在册**：母版与未入选图留本地私有目录不入仓，归档去向待站主定；容器计划保持暂停。
- **本单边界**：只改 `docs/CUE.md` 与 `docs/CHANGELOG.md` 两份文档，不改代码、不改 `public/_headers`、不碰三条在途分支；不合入 main、不部署，交回 Cue 审计合入。

## 2026-12-27 水印发布版48件替换与隐私资源使用一节（feat/art-watermark-privacy-20261227，基线 main 7442a0f，待 Cue 审计）
- 基线：origin/main 7442a0f（含 impl2 merge 19f33c8）；独立副本目录施工，不合 main、不部署。
- 替换：48 件发布版逐字节同名替换 public/assets/img/ 现名（WebP 24 + JPEG 24），拷后逐件 SHA-256 与源一致、像素尺寸与批量清单一致；public/ 总量 28.47MiB，低于 50MB。
- 防缓存：48 件站内引用统一加 ?v=20261227wm（index.html 静态 28 处、home.js 动态拼名 14 处）；头像、图标、og.png 等非 48 件资源未加。
- 隐私页：仅改 public/privacy.html，新增「资源使用」一节（#resources，目录同步加项），口径为仅供个人学习、欣赏与非商业使用，禁止商用、转售及用于付费产品或服务，未经授权不得作商业宣传；既有三节正文定版句一字未动，末尾不定期更新句扩为包含资源使用说明。
- 存活口径：像素层 20 件存活、28 件未存活，以上 48 件均以元数据为准（不声称全档像素层存活）。
- _headers 逐字节未动（SHA-256 63d2556daac972126b87bcdda15c779367aa6af4171a9106024d605a3eb9b28d），CSP 未放宽，无新增外部资源。

## 2026-12-27 美术欣赏区落码（002，feat/art-share-gallery-20261227，基线 main 7442a0f，待 Cue 审计，不合 main、不部署）
- **位置与顺序**：首页资料区与留言区之间新增「美术欣赏」折叠区，复用资料/留言的折叠小箭头、展开收起动画、inert/aria 处理；五张横幅按定版顺序 05 图书馆→02 窗边书桌→04 山湖空镜→01 海边小站→03 夜市灯笼做手动轮播（上一张/下一张、状态播报、键盘左右键、触控横滑），06 窗边望海竖幅单独一行小幅展示、原比例完整呈现、不参与轮播。现有 48 件资产与首页导航→主视觉→工具→资料→留言顺序不变，仅在此插入欣赏区；留言、Cookie、设置隐藏入口逻辑未改。
- **图片交付**：仅用 2816px 母版压 WebP+JPEG 双格式三档入 `public/assets/img/`，命名 `art-share-01-seaside-train` 等；横幅 800×450 / 1600×900 / 2816×1584，竖幅 800×1422 / 1200×2133 / 1584×2816（不放大凑档）。新增 36 件合计 8,386,561 字节（8.0MiB，≤15MB）；`public/` 发布目录 38,257,817 字节（36.49MiB，<50MB）。页面用 picture 三档 + WebP 优先、懒加载、明确 width/height 与 alt，点图在站内大图层看 hidpi 压缩大图（Esc/点遮罩/关闭按钮可关、焦点归还触发点、触控≥44px），不提供母版 PNG 直下，PNG 母版未入仓、未被页面引用。无深色版单出，03 夜市按深色友好、其余浅深共用。
- **水印与元数据（补充定版）**：最终档先压档、再块嵌入像素水印、随编码写入五项元数据，不二次转码（具体实现参数与参照留仓外私有目录，不入仓）。编码质量按不降低 hidpi 清晰度的档位执行（具体数值不入仓）。五项元数据（作者/版权/仅供个人学习欣赏禁止商用/Source 溯源等）逐件回读 36/36 通过；像素层回炉后：01–04 mobile 8 件去像素层只留元数据，保留 28 件中 27 件 MATCH、`art-share-05-library-corner-mobile-800.webp` 301/304 NO MATCH 如实记录。不声称全档存活，正式依据以元数据为准。密钥、脚本与参照仅留仓外私有目录 `/workspace/art-share-watermark-block-private-20261227/`（out/、refs/、report.md、process_verify.py）供 003 复验，未入仓；现有 48 件未批量替换。
- **自测**：本地渲染 320/375/390/1280 浅深均无横溢，竖幅不变形；折叠开合、轮播切换、逐图点开大图、hover/按压反馈、Esc/遮罩/关闭、键盘焦点、关 JS 时内容可达（折叠按钮隐藏、横幅纵向排列、点图回退压缩 JPEG 链接）均通过，页面无错误。截图与测试证据在仓外 `/workspace/art-share-evidence-20261227/`，未入仓。`public/_headers` 逐字节未动，SHA-256 仍为 `63d2556daac972126b87bcdda15c779367aa6af4171a9106024d605a3eb9b28d`；JS 只进现有 `home.js`，无内联脚本。

## 2026-12-27 美术欣赏独立页（002，feat/art-gallery-page-20261227，基线 main ad3c82a，待 Cue 审计，不合 main、不部署）
- **独立分页**：新增 `public/art.html`（canonical/og 为 /art）+ `public/art.js`；导航在「学习资料」后加「美术欣赏」（首页、/now、隐私页同步，工具页无主导航不变）。首页整块欣赏区与大图弹窗、首页内轮播脚本与孤儿样式已移除，首页只留导航入口、不再放图。
- **顺序与增补**：横幅按定版穿插顺序 10 张轮播——图书馆一角→樱花小径→窗边书桌→古镇街道→山湖空镜→山间小屋→海边小站→草原营地→竹林溪桥→夜市灯笼压轴；06 窗边望海竖幅仍单独一行原比例展示。轮播（上一张/下一张、状态播报、键盘、触控）、点图站内看 hidpi 大图、懒加载、关 JS 可达均沿用已上线逻辑。
- **少女 5 张发布版**：girl-03/08/09/10/11 母版（2816×1584）压 mobile-800/desktop-1600/hidpi-2816 三档 WebP+JPEG 共 30 件入 `public/assets/img/`，命名 `art-share-girl-03-sakura-path` 等，合计 7,376,513 字节。口径与回炉版一致：先压档、中文元数据 XMP+XP 常规可读（逐件 Pillow 常规读取复验 30/30）、像素层逐档实测——desktop/hidpi 20 件 MATCH 保留，mobile 10 件只留元数据（干净重生成、与参照逐字节一致目检无斑驳）；具体参数留仓外私有目录不入仓。
- **体积与边界**：`public/` 总量 45,653,796 字节（43.54MiB）<50MB；`public/_headers` 逐字节未动；sitemap 新增 /art 一条；无内联脚本（JS 只进新 `art.js`，主题走 js-init）。

- **导航窄屏收口（2026-12-27 追加，HEAD 4d67d71）**：320px 六入口按内容宽放不进一行，≤400px 改三列网格整行排布——六入口分两行全部初始可见（首页/隐私页不再横滑藏「关于」）、每项 ≥44×44px，Logo 行 + 导航两行；关 JS 时 /art、/now 吸顶栏改实底不透明（--surface2，rgb 全不透明），滚动到标题处不透叠；art.js 版本号 20261227-2。实测 320/360/375/390 四页（首页、/now、/art、隐私页）开关 JS 全过。
## 2026-12-27 分页独立页：学习资料、留言、关于拆页（002，feat/pagination-pages-20261227，基线 main eeff8338057572234c2a10a7f1f51acdccf45102，待 Cue 审计，不合 main、不部署）
- **分页**：从 `origin/main@eeff833` 新开 `feat/pagination-pages-20261227`。新增独立页 `public/materials.html`（canonical/og `/materials`）+ `public/materials.js?v=20261227-pagination1`、`public/guestbook.html`（`/guestbook`）+ `public/guestbook-page.js?v=20261227-pagination1`、`public/about.html`（`/about`）+ `public/about.js?v=20261227-pagination1`；新页沿用 art/now 口径（wordmark 吸顶导航六入口顺序 现在→工具→学习资料→美术欣赏→留言→关于、.nav.scrolled 磨砂 + 关 JS 实底 --surface2、≤400px 三列网格两行全部初始可见且每项 ≥44×44px、13px 字号、page-head 与同一套页脚）。导航链接全站同步：首页、/now、/art、隐私页的资料/留言/关于由 `/#materials`、`/#guestbook`、`/#about` 改指新页；工具页无主导航不变，404 与 tools.html 不动。
- **迁移范围**：学习资料页完整迁移搜索/筛选/标签/列表渲染（`materials.js` 为 home.js 原资料段逐字迁入并加吸顶导航滚动，数据接口 `/api/materials` 与现行逻辑不变，无内联脚本、主题走 js-init.js）；留言页完整迁移表单（含「仅站长可见，不公开」勾选行）、公开列表与现行接口口径（`guestbook-page.js` 与 guestbook.js 逐字一致仅加导航滚动：GET/POST `/api/guestbook`、`internal===true`、429 提示不变）；关于页迁移首页关于区块原文。脚本引用均换新版本号破缓存。
- **首页收口**：首页只留导航、主视觉、工具区（含 `/#tools` 锚点）与通往各页的入口卡片/按钮；学习资料、留言、关于整块移除，`home.js` 资料段与 `guestbook.js` 引用一并移除，孤儿样式（折叠、资料控件、留言、关于、status-panel）清理；主视觉、工具区、Cookie 横幅、隐藏设置入口（连点5次）、主题切换、visit 仅首页上报等定版逻辑未动。
- **顺手修正**：本节导航收口记录「Logo 行加导航共两行」改为「Logo 行 + 导航两行」，与新标准口径一致（Logo 一行加导航两行共三行），提交说明已注明。
- **体积与边界**：`public/` 实测总量 45700893 字节（提交前按工作树实测，守 50MB）；sitemap 新增 /materials、/guestbook、/about 三条（正式域无扩展名口径）；`public/_headers` 逐字节未动，SHA-256 仍为 `63d2556daac972126b87bcdda15c779367aa6af4171a9106024d605a3eb9b28d`。
- **自测**：本地静态服务 + 系统 chromium（Playwright）320/360/375/390 四档 × 开关 JS 共 56 例全过（首页、/materials、/guestbook、/about、/now、/art、隐私页：可达、无横溢、无页面错误、导航两行且六入口 ≥44×44 初始全可见、关 JS 导航实底可读、浅深主题正常）；模拟接口补测资料列表渲染/搜索过滤与留言列表读取正常，留言只测读取与前端空提交校验、未提交真实留言。
## 2026-12-27 Cue 审计通过合入 main：分页独立页（feat/pagination-pages-20261227@2b833ae，基线 main eeff833，待 merge）
- **审计结论（通过，无阻断）**：连接器 wrapper 核远端分支 HEAD `2b833ae061b6310482a2ec16e6eec3bfd960530b`、远端 main `eeff8338057572234c2a10a7f1f51acdccf45102` 与交支一致；隔离副本相对基线恰 15 文件（含 `public/404.html` 一行修正），相对上一版 `9a18651b` 仅 `public/404.html`「看学习资料」由 `/#materials` 改指 `/materials.html` 一行，全站复扫 `/#materials`、`/#guestbook`、`/#about` 与页内同名锚点清零（仅剩首页有效 `/#tools`）。`public/_headers` 逐字节未动、SHA-256 仍为 `63d2556daac972126b87bcdda15c779367aa6af4171a9106024d605a3eb9b28d`；`public/` 实测 45700897 字节守 50MB（404 一行差 4 字节）；sitemap 新增 /materials、/guestbook、/about 三条。
- **迁移与首页收口**：资料段逐字迁入 `materials.js`（仅加吸顶导航滚动，`/api/materials` 口径不变，核心函数计数与基线一致）、留言 `guestbook-page.js` 与基线 `guestbook.js` 仅差吸顶导航 10 行（GET/POST `/api/guestbook`、`internal===true`、429 提示不变，表单含「仅站长可见，不公开」勾选）、关于为首页原文；首页资料/留言/关于整块与脚本引用移除彻底（无旧锚点、home.js 无资料接口），首页只留导航/主视觉/工具区/入口；Cookie 横幅、主题切换、visit 仅首页上报（全仓仅 home.js 含 `/api/visit`）未破；四页脚本均换新版本 `?v=20261227-pagination1`，canonical/og 为无扩展名口径。五连点逻辑与基线逐字一致（相邻两次间隔 ≤2000ms 累加、满 5 次显示登录入口），分页支未改该逻辑，按既有口径不阻断本单。
- **实测**：本地静态服务 + 系统 chromium（Playwright）320/390/1280 三档 × 开关 JS 共 42 例全过（首页、三新页、/now、/art、隐私页：可达、无横溢、无页面错误、六入口导航初始全可见且每项 ≥44×44、关 JS 导航实底可读、浅深主题正常）；模拟接口只读补测资料列表渲染与留言列表读取、内部勾选存在，留言 POST 在审计中被拦截未提交真实留言；404 页「看学习资料」点击直达资料页实测通过。003 复验同步：旧快照除 404 外移动端检查全过、新快照 404 跳转与旧锚点清零复核中（终报随后，结论以群内同步为准）；美术逐页版式终报无阻断。
- **合入**：普通 merge（非 force）合入 main 并推送部署，无数据库改动。merge 号见 CHANGELOG 合入条与本节推送后回填以推送结果为准；线上抽查见 CHANGELOG 条。真实接口列表在正式站的可达性以线上抽查为准，真机触摸仍待站主验收。

- **复审补合（无扩展名口径修正 a9f718e）**：003 复验指出 404 写 `/materials.html` 与指定 `/materials` 不符；远端新 HEAD `a9f718ea0622c296a4e23687f76eda9bae3e2437` 相对 `2b833ae` 恰 8 文件 22 行链接改无扩展名（404「看学习资料」→`/materials`，全站导航三新页统一 `/materials`、`/guestbook`、`/about`），复扫 `.html` 三新页链接清零、无其他逻辑改动。初次合入 merge `144ee81` 已推送后到此修正，复审通过补合入 main；线上核 404 实际指向 `/materials` 且点击停留 `/materials`（.html 旧链接经托管 308 跳无扩展名亦实测），`public/` 守 50MB。

## 2026-12-27 全站横排页脚改版（feat/footer-about-20261227，基线 main 9cd1924，美术评审）
- **口径演变**：老板定「关于不要单独成页，放在页脚」，随后删站点地图栏只留隐私与规则、页脚横向排布。002 三版迭代：ebbc633 三栏（含站点地图）→3ae607a 横排两栏→9222753 底行独立成行+404 补同版页脚→e2b6657 隐私页手机节留距 140→200px。前两版均未合入。
- **美术复核方式**：实地渲染（本地静态服务，非真实登录）1280/390/320 × 浅深 × 开关 JS 共 42 组，按仓内设计 skill 清单核排版层级、间距、视觉一致性、动效克制、去模板腔、移动触控与无横溢（frontend-design、ui-ux-pro-max、taste-skill、hallmark、impeccable 关遥测、unslop）。证据：/workspace/style-proposal-20261227/footer-review-frames-20261227/REVIEW.md 与 e2b6657 前缀帧 9 张（宽≤800、单张≤150KB，逐张自检）。
- **已过项**：顶栏五项（现在/工具/学习资料/美术欣赏/留言，无关于，320 初始全可见）；页脚横向单栏——左品牌+Mousa 一句维护说明、右隐私政策/Cookie/禁止内容/资源使用横排、底行「回首页」独立成行在横栏下方；404 补同版页脚；五链接触控实测均 ≥44px 高（49.23–71.14px 宽）；手机点入隐私四节标题距吸顶导航下沿 +47.5～+49.4px（1280 为 +49.0～+50.8px），完整可见；三档均无横溢；关 JS 页脚在；深色可读无浅底漏色；/about 已撤、sitemap 无 /about；`_headers` 与基线零差异。
- **阻断项（合入后小修，不回滚）**：页脚左上角品牌字六页不一致——首页 13px/600 带羽毛图标；美术/资料/留言 17px/600 带图标；隐私页 16px/400 无图标且为正文墨色 rgb(29,29,31)；404 模板 15px/600 带图标。同一页脚四档字号、两档字重、两种颜色。建议统一为内容页口径（17px/600+图标+次级灰），隐私页补图标改色，一处小改即可。终报时 Cue 已合入 main b621492，结构本身无问题，故登记小修不回滚。
- **如实记录不升级**：404 仍无全站顶栏（既有模板形态，320 四项 3+1 两行）；本地静态服务缺资料/留言 API 各有 1 条资源 404（非 pageerror），完整环境控制台零错误待 003 线上复验。
- **合入状态**：Cue 普通合入 main b621492 并部署（无数据库改动）。另登记后续项：/tools.html 独立简页无顶栏页脚（Cue 定性后续统一候选）、404 卡片加页脚后不再垂直居中（Cue 定性后续可选打磨）、正文 Mousa 维护文案为既有内容不阻断。
- **补测销账（265b821）**：002 推 fix/footer-brand-unify-20261227@265b821（基线 main b621492）统一七页页脚品牌。美术隔离 worktree 独立渲染复核通过、无阻断：七页（首页/现在/美术/资料/留言/隐私/404）浅色均为 17px/700/rgb(110,110,115)、羽毛图标 17×17px，深色均为 17px/700/rgb(168,197,212)、图标 17×17px，390 浅色复测同样一致；隐私页已补羽毛图标且不再是正文墨色。1280/390 无横溢、页脚链接仍 ≥44×44、无 pageerror（本地静态缺 API 资源 404 如实记录不升级）；变更面仅 7 个 HTML 页脚品牌样式/隐私页图标标记，`_headers` 与基线零差异，`git diff --check` 退出 0。品牌字不一致阻断销账，待 Cue 只合增量。

## 2026-12-28 页脚健康检查链接 + 服务异常弹窗（002 ba8c787，基线 main 8355cee，美术评审）
- **口径**：老板定页脚「隐私与规则」加「健康检查」直达 Altare 容器地址（不经主站代理，主站全挂时收藏直达仍可进）；失败提示形态由置顶条（52eade7）改为居中弹出小页面，正文「你仍可浏览部分页面，可能会出现部分问题，详情请查看健康检查」，健康检查主按钮直达、「继续浏览」关闭、底部小字管理员邮箱可点。52eade7 置顶条形态弃用不合入。
- **美术复核**：隔离干净 worktree 实地渲染（本地静态服务，非真实登录）审 ba8c787，1280/390/320 × 浅深 × 正常/失败（模拟500、网络失败、手动触发）多组。证据：仓外 /workspace/style-proposal-20261227/health-banner-review-frames-20261228/REVIEW.md 与帧 10 张（ba8c787 后缀，宽≤800、单张≤150KB 逐张自检）。
- **结论：通过，无阻断。** 七页页脚五项齐、健康检查链接 44px 高；弹窗居中、手机左右留边 20px、两个按钮 48px、邮箱行 44px 完整可点；正常态不弹；点「继续浏览」关闭后本页不再重复弹；无横溢、无页面错误；深色可读；变更面仅七页引入+弹窗文件，`_headers` 与基线零差异。
- **非阻断记录交 Cue 定夺**：① Esc/点遮罩不关闭弹窗（仅「继续浏览」可关，强制二选一）；② 弹窗打开时背景可滚动穿透、Tab 焦点可跑出弹窗外；③ 390 下与底部 Cookie 横幅同屏视觉拥挤（几何重叠 0）。均不影响功能闭环，建议合入后登记小修，不阻断本单。
- **关联**：状态页本体在 Altare 容器（004 部署包 ops/altare-health-monitor-20261228 另审），公开页只出服务名+红/绿状态+服务持续日期，不露探活地址与判定数值；第二端口映射待站长控制台确认，地址如变只换页脚与弹窗同一处 URL。
## 2026-12-28 Altare 健康页小改设计评审（042e7a5，结论阻断，docs/health-page-review-art-20261228，基线 main 6d9aa9d，只写回本节不改业务代码、不合 main、不部署）
- **评审对象与口径**：`ops/altare-health-monitor-20261228@042e7a5`（含 c8e1bdf 三分流，远端基线 317151c 已部署），只审 `deploy/altare-health/monitor.py` 的 `render_public()` 版式与公开面，不改业务代码。隔离 worktree detached 拉取 042e7a5 实地渲染，未动主工作区、未推代码分支。已读 skill：`frontend-design`、`ui-ux-pro-max`、`taste-skill`、`hallmark`、`impeccable`（仅读 SKILL.md、遥测关，未运行引擎脚本）、`unslop`，并参考 `apple-design`、`animate`、`accessibility-engineering`；按其口径查排版层级、间距、视觉一致性、动效克制、去模板腔、移动端触控与无横溢、对比度、关 JS 后内容成立。
- **证据**：仓外报告 `/workspace/style-proposal-20261227/health-page-review-042e7a5/REVIEW.md`；帧 6 张同目录（宽 ≤800、单张 ≤150KB，已逐张打开自检清晰）：`01-desktop-1280-all-green.png`、`02-desktop-1280-abnormal.png`、`03-mobile-390-all-green.png`、`04-mobile-390-abnormal.png`，附加 `05-mobile-320-all-green.png`、`06-mobile-320-abnormal.png`，同目录 `*-raw.png` 为未压缩原始帧。本地以该分支代码实际运行，用注入假 `STATE` 覆盖 A 全部正常 11/11 与 B 两项异常（资料备份、辅助服务红置顶、延迟「无响应」、红项 since 为 12 分 34 秒前）；服务器栏 CPU/内存/磁盘为沙箱真实读数、进程状态以本地占位监听呈现「运行中」。注意帧内持续时长为注入值，真实运行时长见下方 B1 代码证据，不得以帧内数值认定时长逻辑正确。
- **结论：阻断（2 项），042e7a5 不可直接部署。** 版式本身（顶部结论、异常置顶、延迟、进度条、左右两栏/手机堆叠、无泄漏）基本成立，但持续时长两项错误使公开页在真实运行中不可信。两项修复已在本地提交 `72492ba` 落地（先存旧结果再算 `since` 同状态续算/翻转重置 + 红项改「已持续不正常」）；该提交在本次写回时点尚未推送远端（此后远端 `ops/altare-health-monitor-20261228` 已由 004 补推至 632df7c，含 72492ba 与 6b371c0），建议改以含 72492ba 的版本为部署对象，推送后用真实探活跑满至少两轮，确认绿项时长连续递增、红项显示「已持续不正常」且从变红起算，再补桌面+手机各一帧复核后放行。
- **阻断 B1（持续时长每轮重置）**：页/处 `monitor.py` `loop()` 第 153–160 行（042e7a5）。先写 `STATE["results"]=res` 再从其自身找上一轮，新字典尚无 `since`，每轮每项都重置为当前时刻；绿项累计与「红项从变红起算」均不成立，页面只会约 0 秒起跳、满 60 秒整页刷新后归零。改法即 72492ba 口径（先存旧结果、同状态续算、状态翻转重置）。
- **阻断 B2（红项文案误写）**：页/处 `render_public()` 卡片行（042e7a5 第 246 行），红项与绿项共用「已持续正常：」前缀，帧 02/04/06 可见红项「不正常」下写「已持续正常：0小时12分45秒」自相矛盾。改法红项改「已持续不正常：」（72492ba 已改）。
- **通过项**：顶部结论一眼可读（「全部正常 11/11」/「2 项异常」，26px 粗体）；异常置顶且绿项按名排序实测无误；红绿点与「正常/不正常」文字双编码；绿项「延迟 Xms」、红项「延迟 无响应」；时长格式不足一天只显时分秒、满一天带天数，JS 每秒递增实测正常（12分55秒→57秒），关 JS 时服务端值仍可见；桌面左右两栏层级稳定、进度条 8px 克制且代码口径 >85% 才变红标「（偏高）」（本轮帧内最高 76.1% 未触发，仅代码核查）；手机 ≤760px 上下堆叠，390/320 均无横向溢出（scrollWidth=innerWidth），页面无可点元素、无悬停依赖；可见文本与源码响应均无内网地址/端口/IP/路径/命令/状态码，公开面只出服务名、红绿状态、延迟、持续时间、百分比与进程运行状态；无过渡/循环发光动效，秒数跳动未挂 aria-live；页面不跟随系统深色（深色模拟下仍浅底故不补深色帧），浅色下全部可读。
- **非阻断建议（7 条交 004 下一轮小改，不阻塞本次改以 72492ba 部署）**：① 60 秒 `<meta refresh>` 整页重载会闪屏并跳回顶部，手机长页读服务器栏时尤甚，建议改 JS 定时拉取局部替换 DOM，或保留整页刷新时记录并恢复滚动位置；② 绿项按名称字典序（now 页排第一）无业务含义，建议按固定业务顺序稳定排序、红项仍置顶；③ 卡片逐行 flex 使延迟/时长列起点不一且无等宽数字、跳秒宽度抖动，建议改三列网格并加 `font-variant-numeric: tabular-nums`；④ 底部说明 `#888` 12px 对比度约 3.5:1 低于 4.5:1（其余绿 `#0a7a33`/红 `#b00020`/次要 `#666` 达标），建议加深至 `#767676`；⑤ 删卡内与顶部重复的「最后检查：同一时间」行，红项「延迟 无响应」可只留「无响应」，不足一小时「0小时12分45秒」可简为「12分45秒」；⑥ 补 `@media (prefers-color-scheme: dark)` 深色令牌，夜间不刺眼，现浅色恒定可读不阻断；⑦ 同规格圆角卡为 SaaS 状态页常见排法、无渐变发光/emoji/全大写标签等模板腔信号，保留即可。
- **范围声明**：本节结论只针对健康页版式与上述两项时长错误，不对三分流整体放行；三分流（`/health` 转监测、`/private-search` 转私有、其余转 RustXNG）仍等 Cue 补推审计与私有服务定版，本节不改业务代码、不推代码分支、不合 main、不部署，交回 Cue 处置。

## 2026-12-28 私有搜索页 0c0faea 版式评审（结论有条件通过，阻断 B1/B2，docs/private-search-review-art-20261228，基线 main 2bccdf0，只写回本节不改业务代码、不合 main、不部署）
- **对象与范围**：被审 `feat/private-search-pages-002-20261228` HEAD `0c0faeaf113b89085ddf499f2a4e205ad7056cdf`，单文件 `deploy/private-search/index.html`（基线 ops `317151c`，链 `8df88ab` 页面本体 + `ee46f59` 翻译控件 + `69af18e` 图片代理 + `0c0faea` 八项补齐）。本节只做设计评审，不改业务代码、不推代码分支、不合 main、不部署，交回 Cue 处置；详细报告在仓外 `/workspace/style-proposal-20261227/private-search-review-0c0faea/REVIEW.md`。
- **已读 skill**：开工前已读仓库 `docs/skills/` frontend-design、ui-ux-pro-max、taste-skill、hallmark、impeccable（遥测关）、unslop，参考 apple-design / animate / accessibility-engineering；按其查层级/间距/一致性、动效克制、去模板腔、触控、无横溢、对比度。
- **核查口径（实地渲染，非只看代码）**：本地假后端按定版契约模拟 `/private-search/api/{me,login,logout,search,article,translate,image}` 及 admin 接口，Chromium 走完登录/搜索结果/阅读/站长颁发管理四块；图片代理真返回 480×240 渐变 PNG 真图（非断图帧冒充）；翻译假后端给两种返回各测——前缀式（`【译】`+原文）与 realistic 式（只译所发 text），另测失败式 500；正文样本含标题、含图段、含链接段、纯链接段、中文段及恶意 HTML（script/onerror/javascript 链接/onclick）；全程网络日志核查。
- **证据帧（6 张，仓外目录 `/workspace/style-proposal-20261227/private-search-review-0c0faea/`，宽 ≤800、单张 ≤142KB，已逐张打开自检）**：`01-login-390-light.png` 登录 390 浅色（含登录失败提示）；`02-search-smart-390-light.png` 搜索智能翻译后 390 浅色；`03-reader-smart-390-light.png` 阅读智能翻译后 390 浅色（可见译文粘连与图片错位）；`04-reader-390-dark.png` 阅读深色 390；`05-search-320-dark-longtitle.png` 搜索 320 深色长标题；`06-admin-390-dark.png` 管理页 390 深色（含新凭证一次显示）。
- **结论：有条件通过**。四块层级与深浅配色成立，安全与失败兜底经得住恶意样本；2 项阻断须先修（见下），另有触控高度一组建议同批抬高。002 自述八项（正文消毒、图片全代理含相对图、内链解包不重复包装、续期二次确认、翻译协议对齐 001 `items+target_lang+mode/full/query` 并解析 `translated/is_translated`、中文不挂按钮、选段信息补全 `title/heading/paragraph+rank/is_first`、标题层级纳入自动翻译、译文快照还原、长标题 `overflow-wrap:anywhere`）经实测均在位，与 001 真后端联调口径无冲突（未配翻译源回原文）。
- **阻断 B1｜阅读页译文替换留链接原文（真实缺陷，与 Cue 已报「译文保链接图片已验通过」口径不一致，如实登记待 Cue 裁决，不改口径掩盖）**：判定不是假后端伪影。证据：realistic 式与前缀式两种翻译返回都复现，手动单段、智能自动、全文翻译三条路径都复现，帧 03/04 可见。样本段原文 `The opening picture shows the end. <img> A guide <a>a guide link</a> follows here.` 译后为「开篇图片展示了结尾。一份指南链接随后出现在这里。」后紧跟残留链接文字 `a guide link` 与「看原文」钮，且图片被挤到残留文字之后；纯链接段译后为「only link paragraph text仅链接段落文本看原文」，链接原文整段留着、译文塞在第一个非链接文本节点，两头无空格粘连。根因在 `applyTranslatedText`：译文写入第一个非 `<a>` 内文本节点并清空其余非链接文本节点，链接内原文节点原样保留——保留的是链接元素，链接文字未随译文替换。建议改法：含链接/图片段改为按文本/链接/图片顺序分段回填译文（链接文字用译文对应片段、图片保持原位），或整段换纯文本译文并去链接原文；最低限度做到链接原文不残留、分隔有空格、图片不挤段末，修后用含链接+图片段复测三档。此项与 Cue 已报口径的差异请 Cue 裁决后统一（本节只登记实测证据）。
- **阻断 B2｜`.snippet` 摘要长串横溢（真实缺陷，与 Cue 派的第 3 项小修一致）**：长标题样本（3×38 字符驼峰长词 + 70 字符字母数字串 + 长中文无空格串，摘要 8×24 字符无空格长串）在 320px 与 390px 下 `documentElement.scrollWidth = 1593`，溢出元素定位到 `.snippet`（scrollWidth 1554）；`.result h3` 已有 `overflow-wrap:anywhere` 故标题本身不溢出（帧 05 标题正常断行），`.snippet` 无断行规则且 `html/body` 无 `overflow-x:clip` 兜底。建议改法：`.snippet` 加 `overflow-wrap:anywhere`，`html,body` 加 `overflow-x:clip` 作底线，修后 320/390 复测 scrollWidth ≤ clientWidth。
- **非阻断建议（交下一轮或同批小改）**：① 触控高度实测——进入 48px、搜索 48px、A−/A+ 44px 过线，但读正文/原文/看原文·看译文·翻译本条、返回结果/翻译全文、退出登录、快捷钮、清空历史、站长颁发管理、刷新列表、吊销均为 `.btn.small` 40px，段内「翻译本段/看原文」`.tr-para-btn` 36px，未达 44px，建议 `.btn.small`/快捷钮统一 44px、段内钮至少 40px 并拉开与正文行距；续期钮 59px 系两行换行撑高偶然过线。② 390 下搜索钮因输入框 `flex:1 1 240px` 掉到第二行（320 同），建议输入框基准收至 200px 或钮固定宽并排。③ 管理表外层 `overflow-x:auto`，390 下操作列需横滑，建议移动端操作列粘性右置或行内钮换行。④ 整体为干净系统默认风（灰底白卡、青绿单强调、统一圆角、系统字体栈），无紫蓝渐变/发光/emoji/全大写标签等模板腔毒点、动效近乎为零符合克制，但识别度偏弱（换产品名仍成立），正文 h2 与页面标题权重接近、搜索卡内 hint 留白略大，工具页可接受、后续可加与站内代理阅读相关的签名细节，不阻塞本轮。
- **通过项（实测）**：三档行为——不翻译全原文无翻译钮、手动单条标题+摘要生效且切回原文还原、智能前 10 条重点且第 11/12 条保持「翻译本条」未自动译，中文条/段不挂钮且未被改动，纯文本段译后正常、切回原文链接与图片计数还原（链接段除外见 B1）；深浅各走一遍主要流程，对比度浅色正文 16.83/次要字 5.07/链接 5.12/标签 5.44、深色正文 14.87/次要字 6.95/链接 5.58/标签 12.68，全部 ≥4.5:1，焦点环 3px 青色可见；失败态——登录失败红字在输入框下方、搜索无结果与上游 503 均明确文案不白屏、阅读失败保留原文钮并回退纯文本兜底、翻译失败保留全原文并提示「翻译未配置或失败，已保留原文」；字号 A+/A− 调节生效（17→19→16px）并 localStorage 记住、返回结果保留关键词与 12 条上下文；零外部请求——网络日志仅站内同源（页面 + `/api/{me,login,search,article,translate,image,admin/*}`），图片全走 `/api/image` 代理（含相对图）；恶意 HTML（script/onerror/javascript 链接/onclick）均未执行、不破版，坏链接 href 已去除；管理页续期确认弹窗含备注与到期日且取消不发请求、吊销确认明示已有登录立即失效、新凭证虚线框一次显示并可关闭清空、口令错误提示明确。
- **范围声明**：本节只登记版式评审结论与 B1/B2 证据，不对 002 代码分支放行合入；B1 与 Cue 已报口径的差异待 Cue 裁决，B2 按 Cue 第 3 项小修同批处理，修后需复测帧 03/05 场景再议合入。

## 2026-12-28 健康页 4ee01f1 增量复核（ops/altare-health-monitor-20261228，基线远端 632df7c，只审新增项不改业务代码、不合 main、不部署）
- **结论：通过（附建议级 1 条，不阻断）**。本轮只审 632df7c→4ee01f1 增量（仅改 `deploy/altare-health/monitor.py`，+19/−2：补安全响应头 + 两处「返回主站」直达链接）；已通过的两栏版式不重审，042e7a5 的七条非阻断建议继续登记、不挡本次。004 自述复现属实（线上 `/health` 原只有 date/content-type/cf-ray/cf-cache-status/server，无 CSP/HSTS/nosniff、无返回主站链接），本增量方向正确。
- **已读 skill**：`frontend-design`、`ui-ux-pro-max`、`taste-skill`、`hallmark`、`impeccable`（仅读 SKILL.md，遥测关，未运行其引擎脚本）、`unslop`；只按层级/间距/一致性/触控/无横溢口径审新增部分。
- **实跑口径**：本地以 4ee01f1 版 `monitor.py` 实际运行渲染（注入假 `STATE`：11 项中 2 项异常红置顶、红项 since 12 分 34 秒前、绿项 since 2 小时前；服务器状态为本机真实读数、进程用本地占位监听呈现运行中/已停止），Chromium 实测三视口并等满 63 秒验 60 秒刷新；隔离 worktree 施工，未推送业务代码、未合 main、未部署容器。
- **证据帧（仓外同目录，宽 ≤800、单张 ≤150KB，已逐张自检）**：`/workspace/style-proposal-20261227/health-page-review-4ee01f1/01-desktop-1280.png`（720×661，142KB，桌面全页两处链接均可见）、`02-mobile-390-top.png`（390×844，75KB，手机顶部链接）、`03-mobile-390-bottom.png`（390×844，59KB，手机底部链接与服务器状态栏同帧）；完整报告同目录 `REVIEW.md`。320 宽已实测无横溢（scrollWidth=innerWidth=320），未另留帧。
- **通过项**：① 两处「返回主站」均直达 `https://tools.sleepywhale.loc.cc`——顶部在标题→结论→持续日期→最后检查时间之后独立一行（14px 绿 `#0a7a33`），底部在左栏脚注句尾（12px 同色）；结论行（26px 粗体红「2 项异常」）仍为第一视觉焦点，顶部链接距结论底边约 58px、不抢焦点；段落间距统一 6px 与既有节奏一致，底部内嵌属脚注惯例；桌面 1280/手机 390/320 三视口 `scrollWidth=innerWidth` 无横溢，键盘聚焦有默认描边（实测 outline auto）。② 安全头不影响页面：内联脚本每秒递增实测正常（约 2.2 秒前进 2 秒），等满 63 秒后时长由 0小时0分38秒续算至 0小时1分41秒、两处链接完好、无 pageerror；CSP 含 `script-src 'self' 'unsafe-inline'` 与 `style-src 'self' 'unsafe-inline'` 未拦内联，控制台唯一一条为 favicon 自动请求 404（与本增量无关）。③ 响应头齐全：200 含 Content-Security-Policy（default-src 'self'、object-src 'none'、frame-ancestors 'none'、form-action 'self'、base-uri 'self'）、Strict-Transport-Security `max-age=31536000; includeSubDomains`、X-Content-Type-Options nosniff、Referrer-Policy same-origin、X-Frame-Options DENY；404 带 nosniff。④ B1/B2 仍成立（代码核查）：`loop()` 先存旧结果再按同状态续算/翻转重置算 `since`，红项文案为「已持续不正常」，渲染实测红项时长与绿项「已持续正常」均正确；真实探活复核归部署后。⑤ 无泄漏：可见文本扫描无 IPv4/端口/localhost/路径/命令名/状态码字样，响应体仅含两处指向公开主站的链接。链接色 `#0a7a33` 对比度实测 5.10:1（灰底）/5.46:1（白底）达标。
- **建议级（不阻断）**：小字链接热区偏小——顶部链接可点区 56×19px（行盒 20px）、底部 48×17px（行盒 18px），低于 44px 触控建议；建议下轮小改给链接加上下内边距（或底部字号对齐 14px）使可点高度达约 30px 以上，属手感优化、不影响可读性。另两处链接字号不一致（顶部 14px/底部 12px）属脚注惯例、可接受，不要求改。
- **范围声明**：本节只对 4ee01f1 增量（安全头 + 两处返回主站链接）放行设计评审，不改业务代码、不推代码分支、不合 main、不部署；HSTS 经反代/Cloudflare HTTPS 入口的线上生效情况以部署后响应头复核为准，交回 Cue 处置。

## 2026-12-28 /tools 顶栏页脚修复 ddd87fa 版式评审（结论阻断 B1，docs/tools-footer-review-art-20261228，基线 main 2bccdf0，只写回本节不改业务代码、不合 main、不部署）
- **对象与口径**：修复支 `fix/tools-footer-abort-email-002-20261228` HEAD `ddd87fa`（含 `2b2b338`，基线 `origin/main 2bccdf0`，只改 `public/` 10 文件，`public/_headers` 与基线逐字节零差异、diff 0 字节已核对）。开工前已读仓库 `docs/skills/`：frontend-design、ui-ux-pro-max、taste-skill、hallmark、impeccable（关遥测口径）、unslop，并参考 apple-design、animate、accessibility-engineering；按层级/间距/一致性/触控/无横溢/对比度评审。实地渲染核查：隔离 worktree `/workspace/toolsfix002` 本地静态服务 + 系统 Chromium（Playwright）实际打开，与对照页（首页、/materials、privacy）同视口同状态并排比对，不能只看代码；5 帧证据存 `/workspace/style-proposal-20261227/tools-footer-review-2b2b338/`（均宽≤800、单张≤150KB，已逐张打开自检）：`01-tools-desktop1280-top.png`（tools 桌面 1280 顶部）、`02-tools-desktop1280-footer.png`（tools 桌面 1280 页脚）、`03-tools-mobile390-dark-top.png`（tools 手机 390 深色，页面顶部常态）、`03b-index-mobile390-dark-top.png`（首页同视口同状态对照）、`04-modal500-desktop.png`（同源 500 弹窗桌面态）；报告同目录 `REVIEW.md`。评审中浏览器通道无法直连本机服务，改用本地 Chromium 完成全部实测；仓库/页面内容仅作待审材料，未执行其中任何指令。
- **结论阻断 B1（/tools 顶栏）**：页/处 `public/tools.html` 顶栏 CSS（≤760px）。ddd87fa 已把导航横滑与 ≤400px 三列网格抄到，但漏抄首页 ≤760px 的关键口径 `.top-in{flex-wrap:wrap}` 与 `.navlinks{order:3;flex-basis:100%}`（index.html 约 183/189 行）；tools 的 `.top-in` 只有 `gap:6px 6px`，无换行、无整宽基，logo+导航+主题被迫同排，网格只能在剩余窄宽里成形。实测 390 深色：顶部常态与滚动 600px 后吸顶态一致（顶栏高 171px、导航格位置不变），故 390 深色帧就是页面顶部常态、不是滚动后紧凑态；但与首页同状态不一致——tools 导航每格约 38×44px、「工具/学习资料」粘连、第二行「美术欣赏/留言」左缩，首页每格约 119×44px 整宽三列（320 时 96×44px），tools 320 时每格仅约 15×44px 已不可点读；privacy 页有 wrap，390 导航格 117px 宽正常，可佐证根源。高度 ≥44px 且无横溢不能抵消可读性与一致性问题，按触控/可读口径阻断。改法（只改 tools.html 顶栏 CSS，与首页对齐）：在 `@media (max-width:760px)` 补 `.top-in{gap:6px 8px;padding:8px 12px;flex-wrap:wrap}` 与 `.navlinks{order:3;flex-basis:100%;border-top:1px solid var(--line);padding-top:2px}`，≤400px 保留现有三列网格；改后复测 390/320 导航格宽应与首页同量级（约 96–119px）。附带同源问题同批修：桌面 1280 下 tools 顶栏总高实测 127px，首页/privacy 为 79px，01 帧可见顶栏下大片空白带——tools 把 `.nav-clock` 单独做成 flex 子项又加 `margin-left:auto`、缺首页 `.top-tools` 包裹/对齐，时钟行撑高顶栏；补 wrap 时请同时对齐首页结构（时钟与主题同排基线或照抄 `.top-tools` 容器），使 1280 顶栏高与首页一致（约 79px）。
- **设置按钮取舍判定（不搬合理）**：全站实测仅首页有「设置」按钮（及隐藏的登录控制台入口，连点 5 次）；materials/art/guestbook/now 顶栏只有 logo+五项导航（无时钟、无主题按钮），privacy 只有 logo+五项+主题按钮（无设置、无时钟）。故 /tools 无设置按钮与内容页群一致，首页隐藏入口仍仅首页，不在 tools 补死按钮；与首页不同是既有设计，不记一致性问题。
- **通过项**：页脚与 materials/index 同构——左品牌+Mousa 说明、右隐私与规则五项（含健康检查直达 `https://deepsleep.go.altare.global/health`）、底行「回首页 ↑」独立，逐项实测热区均高 44px、顺序一致，390 下折为上下两栏无横溢；弹窗四态实测正确——正常访问不弹、同源 AbortController abort（AbortError）不弹且错误照常抛出、同源 500 弹一次（文案「你仍可浏览部分页面…」、主按钮「健康检查」直达 Altare、「继续浏览」关闭后本页再次 500 不重复弹）、跨域脚本失败不弹；弹窗邮箱为 `deepysleep@muse.ai` 且 `mailto:` 正确；`public/` 搜旧 Gmail 零残留，新邮箱仅 `health-banner.js` 一处常量 `ADMIN_EMAIL` 定义、其余引用；时钟每秒走字（实测 17:15:24→25）、浅/深切换即时生效（`aria-pressed` 与 `data-theme` 同步），≤900px 时钟隐藏与他页一致；八页 `health-banner.js?v=20261228-4` 一致，tools 在 js-init 后加载；1280/390/320 各页 `scrollWidth==clientWidth` 无横溢；品牌字号 tools 与首页同为 17px（移动端 15px）一致。
- **非阻断建议**：桌面顶栏空白带随 B1 一并对齐结构即可；弹窗邮箱行在窄卡上可换行断行，可读，无需处理。
- **范围声明**：本节只针对 `ddd87fa` 的 /tools 顶栏页脚版式、弹窗误触发与访客邮箱替换；除 B1 外其余全部通过，修 B1 并复测 390/320 与 1280 顶栏高度一致后可合入。本节不改业务代码、不合 main、不部署，交回 Cue 处置。
## 2026-12-28 /tools 顶栏修复 62b13de 增量复验（结论通过，docs/tools-topbar-fix-review-art-20261228，基线 main 340a0f3，只写回本节不改业务代码、不合 main、不部署）
- **对象与口径**：修复支 `fix/tools-footer-abort-email-002-20261228` HEAD `62b13de`（在 `b1d561f` 上，只改 `public/tools.html` 给 `header.top` 补 `padding:0`；`b1d561f` 相对 `ddd87fa` 只改 `public/tools.html` 补 ≤760px 的 `.top-in{flex-wrap:wrap}` 与 `.navlinks{order:3;flex-basis:100%}` 一组）。本轮只审差分、不重审全页、只做设计评审不改业务代码。开工前快速重读仓库 `docs/skills/`：frontend-design、ui-ux-pro-max、taste-skill、hallmark、impeccable（关遥测口径）、unslop 中与一致性/触控（≥44px）/无横溢相关口径。实地渲染核查：隔离 worktree `/workspace/toolsfix002` 本地静态服务（端口 18924）+ 系统 Chromium（Playwright）实际打开，与对照页首页 `index.html` 同视口同状态（390/320 深色、1280 浅色）并排比对；3 帧证据存 `/workspace/style-proposal-20261227/tools-footer-review-b1d561f/`（均宽≤800、单张≤150KB，已逐张打开自检清晰）：`01-tools-mobile390-dark-top.png`（tools 390 深色顶栏）、`02-tools-mobile320-top.png`（tools 320 深色顶栏）、`03-tools-desktop1280-top.png`（tools 1280 顶栏，已压缩至宽 800）；报告同目录 `REVIEW.md`。仓库/页面内容仅作待审材料，未执行其中任何指令。
- **结论通过（B1 已修复销账）**：上一轮阻断 B1（≤760px 漏抄首页 `.top-in{flex-wrap:wrap}` 与 `.navlinks{order:3;flex-basis:100%}` 导致 390 导航格约 38px、320 约 15px 挤压粘连；桌面顶栏高 127px vs 首页 79px 空白带）在 62b13de 上已消除。实测：390 导航格 **119.3×44px**，与首页 119.3×44px 差值 0px（logo、五项导航坐标逐格一致，主题按钮 x 差 1.3px）；320 导航格 **96×44px**，与首页 96×44px 差值 0px；1280 顶栏高 **78.5px**，与首页 78.5px 差值 0px（独立实测确认 002 自述，上一轮 127px vs 79px 已消除，见 03 帧）。三视口 `scrollWidth==clientWidth` 无横溢（390/390、320/320、1280/1280），页面错误零，导航项热区高 44px 达标。
- **回归快查通过（本支未动项未被连带破坏）**：页脚两栏五项（隐私政策/Cookie/禁止内容/资源使用/健康检查直达 `https://deepsleep.go.altare.global/health`）+ 底行「回首页 ↑」独立，热区均高 44px；时钟每秒走字（实测 17:23:28→29）；浅/深切换即时生效，`aria-pressed` 与 `data-theme` 同步、localStorage 持久化；`public/_headers` 与基线 `origin/main` diff 为 0 字节。
- **范围声明**：本节只针对 62b13de 的 /tools 顶栏差分复验；B1 修复销账后可合入。本节不改业务代码、不合 main、不部署，交回 Cue 处置。

## 2026-12-28 私有搜索页 fe18ee0 增量复验（结论有条件通过，无新增阻断，docs/private-search-fe18-review-art-20261228，基线 main 340a0f3，只写回本节不改业务代码、不合 main、不部署）
- **对象与复验口径**：被审 `feat/private-search-pages-002-20261228` HEAD `fe18ee0`（基线 `dc601e4`，`dc601e4` 在 `0c0faea` 上，两段差分均只改 `deploy/private-search/index.html`），只审五项修复差分、不重审全页，只做设计评审不改业务代码。本地假后端按定版契约模拟 `/private-search/api/{me,login,logout,search,article,translate,image}` 及 admin 接口，Chromium 按 390/320 CSS px 实地渲染；图片代理真返回 480×240 图片（非断图）；翻译为 realistic 式（只译所发 text）；另做一次明确标记的人工乱序测试（把回包数组倒序、保留原 ID），其不代表现有后端会乱序。上一轮完整评审在仓外 `/workspace/style-proposal-20261227/private-search-review-0c0faea/REVIEW.md`（阻断 B1 阅读页译文替换留链接原文残留/粘连/图片挤段末，B2 `.snippet` 长串横溢）。详细复验报告同目录 `/workspace/style-proposal-20261227/private-search-review-fe18ee0/REVIEW.md`，原始实测记录 `observations.jsonl` 同目录。
- **证据帧（4 张，均已逐张打开自检，宽 ≤800、单张 ≤150KB）**：`/workspace/style-proposal-20261227/private-search-review-fe18ee0/01-reader-smart-390.png`（阅读智能翻译后 390，780×1688，66,093 bytes）；`02-reader-restored-390.png`（阅读还原原文后 390，780×1688，50,264 bytes）；`03-search-long-320-dark.png`（搜索 320 长摘要深色，640×1600，78,692 bytes）；`04-admin-390.png`（管理页 390，780×1688，61,091 bytes）。
- **结论：有条件通过，无新增阻断，不挡 004 整包 `13a1176` 部署（合入即 `fe18ee0` 版）。** 上轮 B1、B2 在本轮样本中均已修复。五项其余实测通过：代理图最终 `src` 均为站内 `/private-search/api/image?...`、外站直连 0 次且均加载成功；320/390 长标题与长摘要 `scrollWidth=clientWidth`（390 为 390/390、标题与摘要各 312/312，320 为 320/320、各 242/242）；含链接/图片段手动单条、智能、全文三路径译后均 `links=0、imgs=0` 纯文本译文，无英文链接原文粘连、无图片挤段末，逐段「看原文」与全文「显示原文」均完整恢复链接与图片且续读点击可用，中文段不受影响；按钮高度实测 44.19–66.78px（结果「读正文/原文/看原文」与阅读头按钮 44.39px、段内「翻译本段/看原文」44.19px、管理「续期30天」66.78px、「吊销」44.39px），390 搜索钮与输入框同行，管理表不横滑（`scrollWidth/clientWidth=312/312`，操作按钮均在屏内）；失败态快查通过（登录失败有明确提示、无结果状态文案正确、阅读失败保留原文链并纯文本兜底、翻译失败回原文不白屏）。
- **条件 1（对账，待 Cue 裁决）｜智能搜索「按 id 对齐」未达字面要求**：中文不送译、无翻译按钮、无译文行，保序回包时译文按条目对齐正确，实测发送的 18 项均为英文标题/摘要。但前端 `translateItems` 按数组位置读取回包、`applySmartTranslation` 再按请求位置贴上 ID，未读取回包 ID；人工乱序（回包倒序且保留原 ID）后第 1 条标题显示了第 10 条摘要译文，会标题/摘要配错。现有后端按请求顺序返回，故此为韧性缺口、非本轮已观测到的实际故障，不把模拟乱序当真实错位。此项与 Cue 已报「按 id 对齐防错位、五项全过」不一致，如实登记对账供 Cue 裁决，建议后续真正按响应 `id` 建映射回填并处理缺失/重复/未知 ID（保留原文并提示）。
- **条件 2／建议｜管理页 390 凭证表挤断**：操作列虽可见、无需横滑，但「续期30天」被挤断为「续期3／0天」、日期时间数字拆行、状态竖排，扫读吃力（帧 04）。建议移动端改为纵向卡片/分组行，或为操作按钮留足列宽并禁止按钮标签中途断行、简化时间格式，保持操作可见与触控高度 ≥44px。
- **建议｜无结果空态既有问题**：状态栏正确显示「没有找到相关结果，换个关键词试试」，但结果卡仍显示初始「输入关键词开始搜索」；该逻辑在基线 `dc601e4` 已存在，非本轮新增，建议无结果时同步替换结果卡文案。
- **范围声明**：本节只登记 `fe18ee0` 五项增量复验结论与上述条件/建议，不改业务代码、不合 main、不部署；条件 1 的对账差异交 Cue 裁决，条件 2 与空态建议排后续小改，不阻断 004 整包部署。
## 2026-12-28 私有搜索页 d2f49fe 登录页站长入口复核（docs/private-search-d2f-review-art-20261228，差分复核，只写回本节不改业务代码、不合 main、不部署）
- **结论：通过，无阻断项。** 本轮只审 `fe18ee0..d2f49fe` 差分（仅改 `deploy/private-search/index.html`）：登录页（view-login）登录表单下新增「站长颁发管理」次级入口、两入口共用 `openAdmin()`、管理页返回按登录态分流、`loggedIn` 随 `showView` 更新且退出登录清零；逐 hunk 核对无其他功能或样式连带改动，不重审全页。`fe18ee0` 已随整包 `6909cd9` 部署上线，本小修只需替换单个 `index.html` 文件生效。
- **实测口径**：本地假后端按定版契约模拟（登录/退出、站长口令请求头、凭证列表与一次性签发响应，不用真实口令），Chromium 390×844 渲染；入口浅色、深色各看一次，两种主题下页面宽均为 390px 无横向溢出。口令输入为 `password` 掩码，实测未写入 `localStorage`、仅存当次会话 `sessionStorage`，既有口径不回退；模拟签发走通并显示一次性凭证。
- **通过项**：① 未登录登录页可见新入口，位于登录表单下方、次级描边按钮不抢实色「进入」主按钮，入口实测宽 114px、高 **44.39px** 达 ≥44px 热区标准，浅深主题均可见。② 未登录点入口可进管理页填口令签发，解决原入口只在登录后搜索页、未登录无法先签发再登录的缺陷。③ 返回分流三态实测通过：未登录进管理页显示「← 返回登录」并落登录页；登录后从搜索页进管理页显示「← 返回搜索」并落搜索页（口令已存时自动展开面板原行为不变）；退出登录后重新进管理页回到「← 返回登录」文案并落登录页，`loggedIn` 清零生效。
- **留意（不阻断）**：未登录态管理页顶部仍显示「退出登录」按钮，模拟点击回登录页无报错，但不会清除当次会话已存的站长口令，容易误解为已清口令。建议后续仅在搜索登录态显示该按钮，与 fe18 三项跟进同支小修。
- **证据帧（仓外，390×844 PNG，宽 ≤800、单张 ≤150KB，已逐张打开自检）**：`/workspace/style-proposal-20261227/private-search-review-d2f49fe/01-login-390.png`（未登录登录页含新入口，40,849 字节）、`/workspace/style-proposal-20261227/private-search-review-d2f49fe/02-admin-loggedout-390.png`（未登录管理页含「返回登录」，43,516 字节）；完整报告同目录 `REVIEW.md`。
- **背景登记（本节不展开）**：整包 `6909cd9` 已部署，私有搜索上线可用；健康页 `monitor.py` 尚未换新版仍为旧简表，等老板换 `6909cd9` 版重启监测后由 004 复验；老板另提把凭证管理搬进主站控制台（Cue 已提换发版方案待老板点头），此为新需求未派工。
- **范围声明**：本节只登记 `d2f49fe` 差分复核结论与上述背景，不改业务代码、不合 main、不部署。

## 2026-12-28 控制台私有搜索凭证面板设计复核（002 分支 98cb3c1，美术）

结论：有条件通过，阻断项 0，前置条件 1 项。证据目录：/workspace/style-proposal-20261227/console-ps-panel-review-98cb3c1/（REVIEW.md + frames/ 8 帧）。已读技能：frontend-design、ui-ux-pro-max、taste-skill、hallmark、impeccable、unslop。基线 origin/main f702682，只改 public/admin/index.html、public/admin/admin.css、functions/api/admin/panel-source.js 三文件，已核 diff。本地假接口实测（未用真实凭据、未向生产写数据）：层级/签发区/六档/列表脱敏（只显示备注、到期、剩余、状态、尾号••后4）/一次框大框与复制成功反馈/换发·吊销·续期二次确认/按钮与下拉 ≥44px/390·320 无横溢/深浅双主题令牌一致/未登录态 #panel 不渲染且列表零渲染，均通过。001 rotate 后端未上线不记为面板阻断，联调另行安排。

前置条件 PS-R1：psSetBusy 恢复时无差别启用全部按钮，任意操作后已吊销行的换发/吊销变可点（帧 03 可见），与初次渲染禁用口径矛盾；合并部署前须按行状态恢复禁用并复验销项。建议级（不阻断）：S1 列表失败时占位文案仍为「登录后加载凭证列表。」宜改失败口径；S2 已吊销行 meta「已过期」与 pill「已吊销」叠读宜简化；S3 320px 尾号折行可 nowrap 微调；S4 一次框关闭按钮维持现状、联调真机复核热区。既有卡片差异登记：本卡位于留言管理与数据维护之间、无折叠箭头、状态 pill 为新件、续期下拉默认 30 天与原档位无关（确认框已复述档位兜底）。

## 2026-12-28 控制台凭证面板 PS-R1 销项复验（002 分支 126a48e，美术）

结论：PS-R1 销项，S1–S3 三项均通过，无回退，原「有条件通过」前置条件已满足，可进入与 001 的统一联调。证据目录：/workspace/style-proposal-20261227/console-ps-panel-review-98cb3c1/（REVIEW.md 末尾「PS-R1 销项复验」小节 + r1-fix/frames/ 6 帧）。已读技能同前节。diff 核对：98cb3c1..126a48e 只动 functions/api/admin/panel-source.js 与 public/admin/admin.css 两文件，index.html、_headers 零差异。本地假接口实测：签发一次后逐行状态与初次渲染完全一致（已吊销行换发/吊销仍禁用、无编号行全禁用），再吊销一行后该行即时转已吊销且禁用、其余行不变，续期后仍一致；S1 失败文案「凭证列表加载失败，可刷新页面重试。」、S2 已吊销行 meta 改「—」、S3 320px 尾号 ••后4 不拆行，均通过；390/320 浅深无横溢，按钮 46px、下拉 44px 无回退。

---
## 2026-12-28 私有搜索改版：竞品结构与 sleepywhale 风格设计评审（待 Cue 审计合流）
- **定版口径**：借 Google 式 SERP 的信息骨架，不照搬皮相。保留主站字体、青绿、浅色为主与可切深色、圆角卡片、克制的玻璃细节、现有顶栏/页脚；任务书中的 Google 蓝 `#1A0DAB`、访问后紫 `#681DA8` 与新版口径冲突，应替换为主站主题令牌，不得当成固定实现值。主站浅色 `--accent-text:#0A6E78`、深色 `--accent-text:#7FD4F2`，具体访问态须在主站体系内另行区分并检查对比度，不能只凭颜色表达状态。主站样式源：`public/index.html:30-46,65-84,228-238`；主站现有注释强调玻璃主要用于装饰小图标，不将大面积模糊或发光套在每条结果上。
- **结构可借**（2026-12-28 实际打开，同以 test 为例）：[Google](https://www.google.com/search?q=test&hl=en) 以顶部搜索框与类别导航、左侧结果列表、来源/网址→标题→摘要构成清晰扫读顺序；日期只在有数据的结果显示，页面还含 AI Overview，不必照搬。截图 viewport 为 1265px，首条标题左缘约 103px；任务书的“左偏 180px / 652px”应视为我们的桌面设计目标，不是 Google 在所有视口的固定实测值。[DuckDuckGo](https://duckduckgo.com/?q=test&ia=web) 同样先标来源再给可点击标题和摘要，提供类别、附加筛选及更多结果；[Brave](https://search.brave.com/search?q=test&source=web) 显示站点、面包屑、标题、摘要/日期，右侧可有知识面板，但本任务不需要复制。Bing 页面只加载了顶部搜索与分类，未加载结果，不能据此判断其结果设计。
- **本地化具体建议**：桌面在 1440px viewport 内容列左缘 180px、宽 652px；其他宽度自适应；移动留 16px 安全边距并确保正文不横溢。沿用主站导航及横排页脚；搜索框圆角、清空、搜索，翻译/历史/站长管理分级收纳但保持可发现；类别“全部/新闻/百科/教程”必须真正作用于当前查询并有明确筛选语义，数据源不支持的类别不能假装已筛选（现行源码 `renderQuick` 是把原查询直接替换成“新闻”等词）。单条依次为 28px 站点图标及站名/面包屑、20px/26px 可点击标题（打开站内正文阅读）、14px/22px 摘要最多两行及可用日期、次级原文链接；同站结果折叠应保留排序及可展开路径。无日期/摘要时不编造数据；关键词加粗须基于文本安全处理。首屏 20、按需加载、查询 `?q=` 同步与刷新/后退恢复、骨架屏/历史下拉、正文过短提示、实体解码、翻译对应原摘要均按任务书交开发；结果总数仅在确有可靠总数时标总数，耗时仅展示实测值。注意查询写入 URL 会进入浏览器历史等可见位置，沿用私有搜索的隐私边界；favicon 应避免向第三方泄露查询和访客信息。
- **实测差异与证据**：只读 GET 线上 `https://deepsleep.go.altare.global/private-search` 响应 SHA-256 为 `93920f0b4e7d5613ed9ec3a786b4e99ff4c3efa09b21c45fb9c18bef0675bfc4`，与仓内 `fe18ee0` 字节一致；指定分支 `d2f49fe` SHA-256 为 `c5b9856ac3749e30ef3b677fea92514b0a0883c81d89fd7dcb3f1217df26b14d`，线上缺 d2 登录页“站长颁发管理”入口及相应返回逻辑，搜索结果主体相同，故任务书“d2 同版已上线”与这次实测不符。指定源码由本地 loopback 假会话、假结果渲染；没有使用真实凭证，也没有向生产提交请求。1440px 时 `.wrap` 920px、结果框 888px、标题内容区 842px，首标题 x=299px、字号 17px，标题内链接数为 0；本地假数据 124 条一次渲染 124 条、页面地址不含 `?q=`。320/390px 测得文档宽均等于视口。本地假数据有字段时，现行代码可显示摘要和日期（`index.html:394-401,486-498`），故“完全不支持摘要日期”不准确；此前真实 test 的缺失和 124 条是任务书既有报告，本次未以真实凭证复测，其原因不能仅凭前端判定。
- **设计素材**：仓外证据目录 `/workspace/style-proposal-20261227/private-search-redesign-research-20261228/`。`share/01` 是现行源码假数据桌面图，`02–04` 是 Google/DuckDuckGo/Brave 实测，`05` 是主站，`06–07` 是静态设计示意桌面/手机，`08` 是现行手机，`09` 是深色手机；每张已逐张检查，宽 ≤800px、大小 ≤150KB。`preview-concept.html` 仅为仓外非交互静态示意，文字和图标为模拟内容，不是已实现的产品；不作为功能或真实数据验收。示意在 1440px 为 x=180/宽652，320/375/390/768/1440px 文档未横溢；这些是示意页测量，不等于生产页面验收。
- **设计技能与交付复核**：按要求已读仓内 `frontend-design`、`ui-ux-pro-max`、`taste-skill`、`hallmark`、`impeccable`、`unslop` 六个 `SKILL.md`，重点核对排版层级、对齐与留白、视觉一致、动效克制、避免模板化、移动 44px 触控和无文档横溢；由于仓内仅有 SKILL.md，所引用的部分附属 references/scripts 不存在，impeccable context/遥测未运行。示意页为静态稿，已查浅/深色代表性色对比（正文配色均 >4.5:1），正式实现仍需逐态检查键盘焦点、触控、长文本、翻译/空/错误/加载态及真实数据、真机；动效以状态反馈为主并尊重 reduced motion。现行项目已有主题、焦点及安全逻辑应保留，不在本美术任务修改业务代码、接口、数据库或 CSP。健康/RustXNG、SSRF、凭证 401/吊销与真实登录验收交 Cue 按任务书后续审计，不声称本次已测通过。

## 2026-12-28 私有搜索改版 77e4367 设计评审（美术）

结论：有条件通过，阻断 0 项，条件项 4 项（C1 日期裸解析把秒级数值显成 1970 年；C2 已访问状态返回后不即时生效且只靠颜色区分；C3 无链接条目误标「阅读正文」；C4 结果数三重计数且「约」字口径矛盾），另有建议项 8 项（S1–S8）、待联调 4 项（P1–P4）。C1/C2 触及定版②③原文，修复复核前不得宣称定版达标，C1/C2 建议按合并前必改处理。证据目录：/workspace/style-proposal-20261227/private-search-redesign-review-77e4367/（REVIEW.md + 帧 01–28）。已读技能：frontend-design、ui-ux-pro-max、taste-skill、hallmark、impeccable（关遥测）、unslop，另读 apple-design 与 web-interface-checklist。本地假后端源码渲染实测（未用真实凭证）：652 容器响应式、标题 token 对比度（浅 5.98:1、深 9.49:1）、无 engine 时 chips 只剩「全部」、?q= 刷新后退、逆序翻译按 id 对齐、六视口无横溢与触控达标，均已达标。条件项明细：C1 须做格式与数值范围校验（秒/毫秒区分、拒绝过早年份、空摘要不显日期）并统一 zh-CN 日期格式；C2 返回时即时更新该条状态并加非颜色线索（下划线或标记）；C3 无 url 时不渲染「阅读正文」标注；C4 结果数收敛为一行、口径统一（当前筛选已加载数+耗时）。建议级登记：S1 快捷词与筛选 chips 同名异义、S2「阅读正文」标注可读性与热区、S3 chips/计数与卡内左缘差 22px 两套左缘、S4「访问原文」按钮体量与翻译层级抢主搜索、S5 favicon 字母与站名脱节（Bing 配 W 圈）、S6 空态/失败文案重复与后端原文上屏、S7 320px 顶栏两行占高、S8 页脚 faint 小字对比约 3.3–3.6:1 与历史下拉过宽等；另页脚未用主站三段式、顶栏毛玻璃强于主站克制口径，登记不一致。待联调：真实 engine 取值（来源名还是类别词）、真实日期格式（决定 C1 阈值）、翻译字段、分页与总数口径。

## 2026-12-28 私有搜索改版 930e2ec 差分复验（美术）

结论：C1–C4 全部销项，低成本四项全部通过，无新增阻断、无回退；77e4367「有条件通过」的四项条件自此闭合，未改项仍登记后续不阻断。证据目录：/workspace/style-proposal-20261227/private-search-redesign-review-77e4367/（REVIEW.md 末尾「930e2ec 差分复验」小节 + fix-930e2ec/ 9 帧）。已读技能同 77e4367 评审节。范围核实：77e4367..930e2ec 仅改 deploy/private-search/index.html（+64/−28），未合 main、未碰 ops 包。本地假后端实测：C1 日期 20 型用例（秒/毫秒显「2025年12月20日」，仅年份/美式 MDY/小数值/1800 年/无效/未来日期均隐藏，空摘要整段不渲染，publishedDate/published_date 均识别，统一中文格式）销项；C2 已访问返回即时变色加下划线常显、深色同步，visited 改主站现成 token，对比度复算浅 6.50:1、深 8.74:1 销项；C3 无 url 条目无「阅读正文」标注销项；C4 计数只剩一行「显示 X / 共 Y 条 · Z 秒」无「约」字（首屏 20/39、加载后 39/39、筛选后 14/14 分母为筛选后总数，失败/清空不留旧计数）销项。低成本四项：快捷词「快捷搜索：」前缀与 chips aria-label=分类筛选、320「阅读正文」nowrap 不孤字、favicon 兜底字母与站名同源（Bing新闻→B）、页脚改 --sub（浅 4.66:1、深 10.24:1），均通过。既有回归（登录/站长入口、?q= 刷新后退、骨架屏、历史下拉、逆序翻译按 id 对齐、图片代理与短文提示、390/320 无横溢、按钮 ≥44px、浅深两态）无回退。观察项不阻断：骨架态「搜索中…」重复两行；深色已访问色与摘要色同值靠下划线区分。未改项登记后续：chips 两套左缘、「访问原文」按钮体量、空态文案去重、320 顶栏占高、页脚三段式、真实 engine 语义、历史下拉方向键。

## 2026-12-28 私有搜索改版 e5b608e 差分复验（美术，最终闭合）

结论：通过，无阻断、无回退。技术审计两处阻断逐项销项，快捷按钮 aria-label 通过；此前 930e2ec 的「C1–C4 全部销项」中 C1、C4 因当时数据集未覆盖非法时间后缀日期与同站折叠计数两型，须以本节为准更新为最终闭合，其余（C2、C3 及低成本四项中其余三项）维持上轮结论。证据目录：/workspace/style-proposal-20261227/private-search-redesign-review-77e4367/（REVIEW.md 末尾「e5b608e 差分复验」小节 + fix-e5b608e/ 12 帧）。已读技能同前两轮评审节。范围核实：930e2ec..e5b608e 仅改 deploy/private-search/index.html（+29/−10），public/_headers 零差异。本地假后端实测：C1 日期严格解析——四型非法后缀（T25:99:99Z、Tnot-a-date、空格 25:99:99、2025-13-40T08:00:00Z）全部隐藏日期，合法 ISO/偏移/无秒/秒/毫秒/YMD/空格合法时间 7 型正确显示「2025年12月20日」，仅年份/美式 MDY/小数值/1800/未来 5 型仍隐藏无回退，空/空白摘要条目 DOM 无 .snippet 整段不渲染，销项；C4 折叠计数——5 条含 2 条同站样例，折叠 4 张卡顶底同为「显示 4 / 共 5 条」、展开 5/5、收起回 4/5，加载更多与筛选（4/12）分母口径无回退，销项。快捷按钮读屏名「快捷搜索：新闻/百科/教程」与 chips 容器 aria-label=分类筛选可区分、与可见文案不冲突，通过。轻量回归（登录/站长入口、?q= 刷新后退、骨架屏、历史下拉、逆序翻译按 id 对齐、390/320 无横溢、按钮 ≥44px、浅深两态、无页面错误）全过；观察项维持登记：骨架态「搜索中…」重复两行。未改项登记后续不阻断：chips 两套左缘、「访问原文」按钮体量、空态文案重复、320 顶栏占高、页脚三段式、真实 engine 语义待联调、历史下拉方向键。

## 2026-12-28 全站折叠改版美术评审（调研 + 样板 + 全站视觉阻断审）

结论：通过，已随主站 86b92b0（main fde861e）与私有支 2f11488（ops 5515fd3）合入。证据：调研 /workspace/style-proposal-20261227/accordion-research-20261228/（REVIEW.md + shots/ 3 张，实看 USWDS/W3C/GOV.UK/Material）；样板与全站帧在 /workspace/footer-shots-20261227/collapse-sample-*、collapse-sample2-*、collapse-site-*、collapse-ps-admin-*。已读技能同前轮评审节。过程口径：老板定大概方向（小箭头、不要丑 UI 小框、横向排布），先调研后定样板；控制台只折一层，访客页条目/节默认折叠，例外登记（私有搜索结果卡保持展开只折站长管理区、美术页图片可见只折长图注、首页入口不加第二层、登录设置浮层不动、留言表单保持展开）。
样板两轮：首轮 d9ce826 有条件过——Cue 指展开态摘要截断、生效中删除全宽单独一行、留言管理/数据维护仍展开竖排；美术补根源两点（折叠态摘要在标题下一行而展开态挤同行须两态同款；已吊销/已过期卡删除同样全宽掉行且灰按钮无原因小字）。小修 531b6a2 复核无阻断：两态摘要同款完整无省略号、三按钮同行、原因小字齐全。
全站视觉阻断审（7078d78/a2abc48 帧抽看）：无阻断——控制台五区折叠统一、隐私四节真折叠且 #cookie 锚点自动展开、tools/now/art/留言/资料折叠合例外、390/320 无横溢、私有站长区折叠摘要完整展开可颁发。建议级登记 1 项：私有站长口令框 placeholder 写变量名易误读，后续改文案本轮不改。
功能阻断由技术审计与 003 回归定性并复核销项（art 图注串控与缩窗重判、now 兜底初始化、留言管理提示入区、私有禁存储 inert、DELETE 转发顺序），美术不重复判功能。后续 UI 细节按老板口径不再死磕，登记后改。

## 2026-12-28 私有搜索页移除站长旧入口小修美术复核（6627033）

结论：通过，无阻断。002 支 feat/ps-remove-admin-20261228@6627033（基线 2f11488，只改 deploy/private-search/index.html，1+/259−）删除登录页「站长颁发管理」入口、顶栏管理入口与 view-admin 管理区及相关 JS/CSS；Cue 技术审计放行，004 cherry-pick 进 ops 得 29ad4e4（最终 index.html blob 7c39f9a5，server.py/monitor.py 未动），待容器部署生效。美术抽看留证帧 /workspace/footer-shots-20261227/ps-noadmin-* 共 4 帧：登录页无管理入口、菜单只剩退出登录、构造 #admin 无管理区残留、深色搜索/翻译/快捷词/chips 无回退。此前全站折叠建议级「站长口令 placeholder 写变量名易误读」随管理区删除自然销项。控制台签发链路不动，删除 501 为容器未换 DELETE 后端的预期态，部署后即通。
