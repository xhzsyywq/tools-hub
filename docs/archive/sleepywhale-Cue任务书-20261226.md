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
