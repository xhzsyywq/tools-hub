# 给 Muse 的交接任务（sleepywhale 网站完善，2026-12-26）

## 分工（站主已确认）
- Cue 只负责代码和记录。
- 需要站主本人登录、面板确认、勾选删除的事项，Cue 只列清单和步骤，不自行执行：Cloudflare 面板设置、/admin 登录测试、test 数据删除、凭据撤销/轮换。

## 硬约束（不得违反）
- CSP 严格：不放宽 CSP，不加 unsafe-inline/unsafe-eval/外部域名；所有 JS 放站内 .js 文件；不引入外部 CDN 脚本/字体。
- 密钥只进 Cloudflare Pages 环境密钥，永不进代码仓库、聊天、报告；不索要或记录明文。
- 不删除任何资料数据；test 数据清理必须站主确认后才执行。
- 不挂站主真实姓名、学校班级；私藏图不公开。
- 无卡、不付费、不注册需绑卡服务；全站 <50MB，境外栈。

## 仓库与部署
- 仓库：xhzsyywq/tools-hub，push main 自动部署（Cloudflare Pages 项目 tools-hub）。
- 站点：https://sleepywhale.loc.cc（302 到 https://tools.sleepywhale.loc.cc），备份域 sleepwhale.localhost.cc。
- GitHub 操作必须用连接器 wrapper，不要用裸 gh。

## 已完成（均已推送上线并实测）
1. 任务 1 OG 分享卡 + canonical：commit 98f41c4。og.png 1200×630 实测 200。
2. 任务 2 robots.txt + sitemap.xml：commit 5c192ef。两 URL 200，robots 指向 sitemap，屏蔽 /admin/ 与 /api/。
3. 任务 3 真 404 页：commit 961252d。未知路径返回 404 并显示 404.html。
4. 任务 4 favicon 补全：commit c7d2abc。ico/192/512/apple-touch-icon 均 200。
5. 任务 5 纯前端工具：commit e3c3b68e。字数统计、Base64/URL 编解码、JSON 格式化，实测输入输出正确；首页无占位，小Git书仍第一。
6. 任务 6 资料搜索筛选：commit 8ae5aa0c。“花生” 1/4、“行测” 3/4，无匹配空状态，清除恢复全量。
7. 任务 9 RSS：commit 6b25723。/feed.xml 200、XML 合法、4 条，与 /api/materials 一致。
8. 任务 10 PWA：commit a21a0b4。manifest 200 合法，192/512 图标尺寸正确，主题色 #191310。浏览器“添加到主屏幕”UI 未实测。
9. 任务 13 头像抽文件：commit 284f8a99。新增 public/avatar.webp，首页由 220,292 字节降至 26,841 字节（本地），线上 27,955 字节，data:image 为 0。

## 代码完成，待站主本人执行验收
### 任务 7 资料自动同步备份（方案 A）
- 代码已推送：functions/api/admin/upload.js、functions/api/admin/_backup.js；提交 f5ceb4c，加固提交 e65188d。
- 上传成功后同步 upsert 到 Neon + TiDB materials_backup，只增改不删；同步失败仅记录，不影响主上传，失败不自动重试。
- 线上现状：三源强制查询均 200、各返回 4 条；Cloudflare 本次部署成功状态尚未核实。
- 待站主执行：登录 /admin 上传一条标题注明 test-sync 的测试资料，再验证 ?source=neon 与 ?source=tidb 均能查到、三源 count 一致。测试资料验后保留，纳入任务 11 清单等确认，不要自行删除。
- 详细步骤记录：/workspace/task7-sync-report.md（Cue 工作区）。

### 任务 12 留言板（默认方案已开工）
- 状态：代码与无需登录的线上测试完成，最终提交 a307c368 已推 main 并部署；主功能 c3af417a，审核路由修复 248a4aa0。
- 已确认默认项：先审后发、昵称选填（空则“匿名访客”）、昵称 ≤20 字、正文 ≤500 字、请求体 ≤4KB、同 IP 10 分钟 ≤3 条 / 24 小时 ≤10 条、蜜罐+提交 <2 秒静默丢弃、外链 >2 个拦截、重复内容拦截、只存 IP 的 SHA-256 哈希。
- 线上实测通过：正常/无昵称提交 201 pending；同 IP 第 4 条 429；超长/空正文/超限/3 外链/过滤词/重复正文均 400；蜜罐与过快提交假成功不入库；未登录管理接口与审核子路径均 403（修复前曾 404）；隔离测试 ALL PASSED；CSP 未改，materials 表未动，留言未进 Neon/TiDB 备份。
- 待站主执行：登录 /admin 后台验证 3 条测试 pending 留言的通过 / 拒绝下架 / 硬删全流程，并确认留言 HTML 按纯文本显示。测试留言在站主处理前不要自行删除。

## 待站主确认 / 执行（不要自行做）
### 任务 8 Cloudflare 统计（卡住）
- 面板在 Cue 环境一直加载，无法确认 Web Analytics 是否开通；未改代码、未改 CSP。
- 线上线索：首页 HTML 未发现 beacon 标记，但不足以判断；现有 CSP 为 script-src 'self' https://accounts.google.com；Cloudflare 注入的内联/统计脚本正被现有 CSP 拦截（任务 5/6、12 实测均见此报错）。
- 待站主查看：Cloudflare Workers & Pages → tools-hub → Metrics 的 Web Analytics 状态，以及域名 Analytics → Traffic，提供结论或截图。不要为 beacon 放宽 CSP，不要上 GA4/cookie 横幅。

### 任务 11 test 数据清理（只列清单，未删除）
当前 materials 共 4 条。候选 3 条，标题精确等于 test/test1：
- id 4，test1，分类 test，PDF，/materials/1797613243493_af66cfb3_社会学的想象力-C__赖特_米尔斯.pdf，2260 KB，2026-12-18 17:00:47
- id 3，test，分类行测，PDF，/materials/1797613164362_399e7743_加入厨得快.pdf，314 KB，2026-12-18 16:59:26
- id 2，test，分类行测，PDF，/materials/1797613162364_7dd72dd8_加入厨得快.pdf，314 KB，2026-12-18 16:59:25
另：public/materials/ 中还有 1797613246795_89ab281e_社会学的想象力-C__赖特_米尔斯.pdf，不在 API 返回内，不计候选，未确认不删。
待站主勾选要删的 id 后，才删库记录+文件并同步三库；无确认不删。

### 凭据风险项（待站主确认）
- 留言板执行中曾提到 GitHub 连接器凭据在工具输出中出现。Cue 复核时连接器显示 enabled 且 wrapper 登录正常（repo view 成功）。未自行撤销、轮换或修改任何连接器。是否轮换由站主决定。

## 数据库备忘（勿动密钥、勿新注册）
- Turso Tokyo 主库 materials 表；Neon 新加坡 materials_backup；TiDB 东京 materials_backup（90 天无活跃删号，保活提醒 2027-02-24 已在 Mousa 侧设置）。
- 不要碰任务书第 5 节列出的未开通/需绑卡服务。

## Muse 接下来做什么
1. 先读本交接和任务书 /home/ubuntu/upload/saf5XoSrH32KTYHFGVNdIf/pasted_file_9ZYFK6_sleepywhale-Cue任务书-20261226.md。
2. 不要重做已完成项，不要删除任何数据，不要改 CSP，不要动密钥和 Cloudflare 面板设置。
3. 等站主完成：任务 7 登录上传验收、任务 8 面板确认、任务 11 勾选删除、任务 12 登录审核验证后，再按站主指示继续；每项完成按任务书第 6 节格式回报（任务编号+状态、改动文件+commit SHA、curl/测试证据、卡点与下一步）。
