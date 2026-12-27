# 上传安全与维护指南

> 本文档按仓库真实代码逐项核对后编写，基线为 `origin/main` 提交 `7442a0f`。只记录代码里真实存在的做法，不写代码里没有的功能。若本文与代码或 `docs/CUE.md` 的既有定版口径冲突，以代码与 CUE.md 为准，维护时先改代码与 CUE.md 再回改本文。
>
> 本文档只记访客与维护需要的事实：不写任何密钥值、种子、口令或真实账号。文中所有凭据一律只写环境变量名。

## 1. 总览

### 1.1 接口清单

鉴权分两类：后台接口统一走 `_auth.js` 的 `requireOwner`（站主会话 Cookie 或 Google 登录凭据），失败统一返回 `deny()`；公开接口不鉴权，但各自有独立的校验与限流。

| 路径 | 方法 | 鉴权 | 说明 |
| --- | --- | --- | --- |
| `/api/admin/upload` | POST | `requireOwner` | 上传资料文件本体（`upload.js` 的 `onRequestPost`） |
| `/api/admin/delete` | POST | `requireOwner` | 删除资料：主库、文件本体、备份三处（`delete.js` 的 `onRequestPost`） |
| `/api/admin/material-tags` | POST | `requireOwner` | 改存量资料标签（`material-tags.js` 的 `onRequestPost`） |
| `/api/admin/list` | GET | `requireOwner` | 资料列表，最多 100 条（`list.js`） |
| `/api/admin/quota` | GET | `requireOwner` | 存储用量展示（`quota.js`） |
| `/api/admin/consistency` | GET | `requireOwner` | 三库只读一致性比对（`consistency.js`） |
| `/api/admin/guestbook-export` | POST | `requireOwner` | 导出已审核留言到 TiDB 归档（`guestbook-export.js`） |
| `/api/admin/guestbook` | GET | `requireOwner` | 留言后台列表，含明文 IP 与详细地理（`admin/guestbook.js` 的 `onRequestGet`） |
| `/api/admin/guestbook/{approve\|reject\|delete}` | POST | `requireOwner` | 留言审核动作（`[action].js` 转 `performGuestbookAction`） |
| `/api/admin/guestbook-internal` | GET / POST | `requireOwner` | 站内留言列表（GET）与按 id 硬删（POST）（`guestbook-internal.js`） |
| `/api/admin/visit` | GET | `requireOwner` | 访问统计只读汇总（`admin/visit.js`） |
| `/api/visit` | GET | `requireOwner` | 同上口径的兼容读取口（`api/visit.js` 的 `onRequestGet`）；POST 上报则不鉴权，见下 |
| `/api/admin/panel-js` | GET | `requireOwner` | 鉴权后下发面板 JS 源码（`panel-js.js`，源码常量在 `panel-source.js`） |
| `/api/admin/session` | GET / POST | `requireOwner` | 会话检查/续期与换发 Cookie（`session.js`） |
| `/api/admin/logout` | POST | `requireOwner` | 退出登录并清除 Cookie（`logout.js`） |
| `/api/guestbook` | GET | 公开 | 公开留言列表，仅已审核通过（`api/guestbook.js` 的 `onRequestGet`） |
| `/api/guestbook` | POST | 公开 | 公开留言提交与站内留言提交共用此口，靠 `internal` 字段分流 |
| `/api/visit` | POST | 公开（同意门控） | 页面访问计数上报（`api/visit.js` 的 `onRequestPost`） |
| `/api/materials` | GET | 公开 | 资料公开列表（`materials.js`，经 `_materials.js` 按 Turso → Neon → TiDB 顺序读） |
| `/feed.xml` | GET | 公开 | 订阅源，经同一读路径（`feed.xml.js`） |
| `/api/*` 未匹配路径 | 任意 | — | 兜底返回 JSON 404（`[[path]].js`），不回退首页 HTML |

`requireOwner` 的判定顺序（`_auth.js` 的 `requireOwner` 与 `checkSession`）：先验站主会话 Cookie（HMAC 签名、邮箱与过期时间都对上才算通过），再验 `Authorization: Bearer` 的 Google 登录凭据（向 Google 校验端点核对受众、签发方、邮箱、已验证标记与过期时间）。会话 Cookie 的签发与清除见第 3.6 节。

未登录访问后台接口的响应形态完全统一：状态码 `403`，响应体只有 `{"error":"forbidden"}`，响应头为 `Content-Type: application/json; charset=utf-8`、`Cache-Control: no-store`、`X-Content-Type-Options: nosniff`（`_auth.js` 的 `deny` 与 `jsonResponse`）。`panel-js` 未登录时同样只回这串通用响应，不含任何面板代码或管理接口名。

### 1.2 数据流（资料上传的实际顺序）

以 `upload.js` 的 `onRequestPost` 为准，顺序如下。注意文件本体先于主库记录落盘，备份在主库成功之后才同步：

1. 先鉴权 `requireOwner`，失败直接 `deny()` 返回 403，再查服务端配置是否存在，避免未授权请求探测配置状态。
2. 解析 `multipart/form-data`，解析失败回 400。
3. 依次查文件是否存在、是否为空、是否超过 25MB；再查文件名、扩展名白名单、中间段可执行扩展名、浏览器声明的 MIME 类型。
4. 读取文件字节，按扩展名做魔数（文件头特征）校验；标签在上传到 GitHub 之前先规范化校验，超限直接拦截，避免产生孤儿文件。
5. 生成存储文件名（时间戳 + 随机段 + 清洗后的基名，见第 2 节），先做服务端去重检查，再做存储配额预检查。
6. 把文件本体以 Base64 内容通过 GitHub Contents 接口写入仓库 `xhzsyywq/tools-hub` 的 `public/materials` 目录。请求本身抛错时尝试回滚刚写的文件；GitHub 返回非成功状态时回 502（此分支不做回滚尝试，见第 3.1 节）。
7. 向主库 Turso 条件写入资料记录：只有当现有总大小加本次大小不超过配额时才插入（并发下由这条条件写入兜底）。插入抛错或条件未命中（并发超限）时，都先回滚删除刚上传的 GitHub 文件，再回错误。
8. 主库写入成功后，同步 upsert 到 Neon 与 TiDB 备份表 `materials_backup`（`_backup.js` 的 `syncMaterialBackup`）。这一步失败只记录、不回滚主上传结果、也不向上传者报错。
9. 返回成功响应，字段只有 `ok` 与 `file_url`。访客侧通过公开列表拿到 `file_url`（站内相对路径 `/materials/<存储文件名>`），在首页以普通链接引用、点击后由浏览器下载（见第 2 节的兜底说明）。

删除的顺序与上传相反，见第 4.3 节：先删主库，成功后才删文件本体与两处备份。

## 2. 安全做法逐条对应代码

下表先给出结论，逐项说明随后展开。凡标「服务端强制」的，绕过前端直接调接口也会被拦；标「前端提示」的只是体验层，改掉前端代码不影响服务端结论。

| 事项 | 做法 | 位置 | 强制方 |
| --- | --- | --- | --- |
| 允许格式 | 17 种纯数据类扩展名白名单 | `upload.js` 的 `ALLOWED_EXT` | 服务端 |
| 大小限制 | 单文件 ≤25MB，另有总量配额 5120MB | `upload.js` 的 `MAX_BYTES`、`QUOTA_KB` | 服务端 |
| 扩展名防伪装 | 双扩展名中间段命中可执行扩展名直接拒收 | `upload.js` 的 `EXECUTABLE_EXT` 检查 | 服务端 |
| MIME 校验 | 浏览器声明类型须与扩展名对应表一致（空或通用二进制类型放行到魔数校验） | `upload.js` 的 `MIME_BY_EXT` | 服务端 |
| 魔数校验 | 按扩展名核对文件头字节特征 | `upload.js` 的 `matchesMagic` | 服务端 |
| 文本类防脚本 | txt/md/csv 含 NUL 字节或以 HTML/脚本标签开头则拒收 | `matchesMagic` 的 txt/md/csv 分支 | 服务端 |
| 文件名处理 | 拒路径分隔符与空段；存储名重组为时间戳+随机段+清洗基名 | `upload.js` 文件名段 | 服务端 |
| 重复提交 | 前端上传锁与确认框是第一层，服务端同名同大小去重 409 是第二层 | 面板 `up()` 与 `upload.js` 去重段 | 两层，后端为准 |
| 限流 | 留言与访问上报有明确限流；上传接口本身无限流代码 | `api/guestbook.js`、`api/visit.js` | 服务端 |
| 未登录响应 | 后台接口一律 403 通用体 | `_auth.js` 的 `deny` | 服务端 |
| 密钥边界 | 全部凭据只读环境变量，错误信息固定字面量 | 各文件 `env.*` 读取处 | 服务端 |

### 2.1 允许格式与大小限制

- 白名单扩展名（统一转小写后比对）：`pdf`、`png`、`jpg`、`jpeg`、`gif`、`webp`、`txt`、`md`、`csv`、`doc`、`docx`、`ppt`、`pptx`、`xls`、`xlsx`、`zip`、`epub`，共 17 种（`upload.js` 的 `ALLOWED_EXT`）。不在表内的扩展名一律回 400「type not allowed」。
- 单文件上限 `MAX_BYTES = 25 * 1024 * 1024`（25MiB），超限回 400「file too large (max 25MB)」；空文件回 400「file is empty」。
- 总量配额 `QUOTA_KB = 5120 * 1024`（按 KB 计的 5120MB），上传前先预检查、入库时再用条件写入复核，两处都拦「storage quota exceeded」。资料大小以 KB 计：`sizeKb = max(1, ceil(file.size / 1024))`，去重与配额都用这个取整值。
- 前端文件选择框的 `accept` 属性与提示文案只作筛选提示（`public/admin/index.html`），改掉它不能放行任何服务端不认的格式。

### 2.2 扩展名、MIME 与魔数校验

三道检查依次进行，任何一道不过都回同一个 400「type not allowed」，不告诉调用方具体卡在哪一层：

1. 扩展名层：文件名小写后按 `.` 切段。含路径分隔符 `/` 或 `\`、切段不足 2 段、任一段为空（如 `a..pdf`、尾部点），回 400「invalid file name」。切段的中间段（不含首段基名与末段真扩展名）只要命中 `EXECUTABLE_EXT` 表（`html`、`htm`、`xhtml`、`svg`、`js`、`mjs`、`cjs`、`php`、`phtml`、`phar`、`sh`、`bat`、`cmd`、`ps1`、`exe`、`dll`、`scr`、`com`、`jar`、`vbs`、`py`、`rb`、`pl`、`cgi`、`asp`、`aspx`、`jsp`、`jspx`），直接回 400「type not allowed」——双扩展名伪装（如 `a.js.pdf`）在这里被拦。末段不在白名单同样拒收。
2. MIME 层：浏览器声明的 `file.type` 转小写、去掉分号参数后比对 `MIME_BY_EXT` 的对应表。声明为空或为通用二进制类型 `application/octet-stream` 时放行到下一层；声明了具体类型但不在对应表内，拒收。
3. 魔数层（`matchesMagic`）：按真扩展名核对文件头字节：
   - PDF 须以 `%PDF-` 开头；PNG 须为 8 字节签名；JPEG 须为 `FF D8 FF`；GIF 须为 `GIF8`；WebP 须同时满足前 4 字节 `RIFF` 与第 8–12 字节 `WEBP`。
   - EPUB 是 ZIP 容器：须有 ZIP 本地文件头，且文件头 2048 字节内同时出现 `mimetype` 与 `application/epub+zip`。
   - ZIP 与 Office 新版格式（docx/xlsx/pptx）须为 ZIP 头 `PK\x03\x04` 或空包头 `PK\x05\x06`；Office 旧版格式（doc/xls/ppt）须为 OLE2 头。
   - txt/md/csv：全文件不得含 NUL 字节；文件头 512 字节按 UTF-8 解码、去前导空白转小写后，不得以 `<!doctype html`、`<html`、`<script`、`<svg`、`<iframe`、`<object` 开头。
   - 不在上述分支内的扩展名一律判负（正常路径上到不了这里，因为白名单已先拦）。

也就是说，改名伪装（内容与扩展名对不上）过不了魔数层；把脚本改成 `.txt` 上传也过不了文本分支的 HTML 开头检查。

### 2.3 如何防恶意代码与脚本进入

防线分四层，核心是「只收纯数据、落盘只当附件、页面只当文本」：

1. 入口只收白名单纯数据格式；可执行类扩展名（html/js/svg/php 等）不在白名单内，作末段被拒、作中间段也被拒（见 2.2）。
2. 文件本体以静态文件形式存进仓库的 `public/materials` 目录，不经任何服务端脚本解释执行；数据库里只存站内相对路径 `/materials/<存储文件名>`（`file_url` 列）。
3. 响应头兜底（`public/_headers`，对全站生效）：
   - 全站：`X-Frame-Options: DENY`、`X-Content-Type-Options: nosniff`（按声明类型判定、拒绝嗅探改型）、`Referrer-Policy: strict-origin-when-cross-origin`、`Permissions-Policy: camera=(), microphone=(), geolocation=()`、`Strict-Transport-Security` 一年并含子域。
   - 内容安全策略：`default-src 'self'`，脚本只允许本站与 Google 登录域，`object-src 'none'` 禁插件对象，`base-uri 'self'`、`form-action 'self'`、`frame-ancestors 'none'`，并带 `upgrade-insecure-requests`。
   - `/admin/*` 追加 `Cache-Control: no-store`。
   - `/materials/*` 追加 `Content-Disposition: attachment`：浏览器对这些文件一律走下载，不在页面内导航渲染。配合 `nosniff` 与上述策略，误入的脚本内容也不会被当页面执行。
4. 引用方式只当链接与纯文本：首页资料列表只把符合站内路径白名单正则的 `file_url` 放进普通链接（新窗口打开、`rel="noopener"`），标题与标签一律用 `textContent` 写入（`public/home.js`）；后台列表与留言列表同样全程 `textContent`（面板 `panel-source.js` 的 `renderList`、`renderGuestbook`，公开留言页 `public/guestbook.js` 的 `render`）。标题、正文里混入的 HTML 只会按字面显示，不解析执行。订阅源 `feed.xml.js` 的 `absoluteItemUrl` 也只接受以 `/materials/` 开头的站内路径或同域地址的路径部分。

需要如实说明的边界：CSP 的 `script-src 'self'` 本身并不禁止同源脚本，真正的拦截靠的是「脚本类文件根本进不了白名单 + 附件下载处置 + nosniff」这组组合。维护时不要为图方便放宽 `_headers`，尤其不要给 `/materials/*` 增加内联渲染或脚本放行。

本核对范围内，上传链路没有病毒扫描、没有转码、没有加水印这类处理代码，文档不声称存在这些功能。

### 2.4 文件名处理

- 原始文件名含 `/` 或 `\` 直接拒收；空段规则见 2.2。
- 存储基名清洗：去掉最后一个扩展名后，只保留单词字符、连字符、中文区间字符与【】，其余字符替换为下划线，并截取前 80 个字符（`safeBase`）。
- 最终存储名重组为「毫秒时间戳 + 下划线 + 随机 UUID 前 8 位 + 下划线 + 清洗基名 + 真扩展名」，避免同名覆盖与同毫秒冲突，也杜绝原始文件名里的路径成分进入仓库路径。
- 展示标题与存储名分离：标题字段缺省时才用「清洗基名 + 扩展名」兜底（基名为空时用 `file`），再截取 200 字符。前端选文件后自动填标题（去掉扩展名、手动改过的不覆盖）只是面板的体验逻辑（`titleFromFileName`、`syncTitleFromFile`），服务端不依赖它。

### 2.5 重复提交防护

两层，后端为准：

- 前端第一层：面板 `up()` 用 `uploading` 标志加按钮禁用防连点，并带上传进度；提交前先用本地列表做同名同大小预检（`findDuplicate`），命中时弹窗确认，取消即不发请求。
- 服务端第二层：未带 `force=true` 时，按本次大小（KB 取整值）查同大小资料标题（最多 20 条），若任一标题与原始文件名、清洗基名加扩展名、清洗基名或本次标题相等、或以「下划线 + 上述名称」结尾，判定重复，回 409 且不写 GitHub、不入库。已存在的资料在去重路径上绝不删除、不改动。站主在前端确认后再传时带 `force=true` 放行（大小写不敏感地等于 `true` 才算）。

### 2.6 限流与 Retry-After

如实记录：资料上传接口本身没有频率限制代码，也没有 `Retry-After`。已有限流在两处公开写入接口：

- 留言公开路（`api/guestbook.js` 的 `tooManyResponse`）：触发限流回 429，响应体为对应文案，并带 `Retry-After: 600`（秒，取最短窗口 10 分钟）。站内路每日一条回 429 文案「今日已发送，明日再试」，带 `Retry-After: 3600`。
- 访问上报（`api/visit.js` 的 `onRequestPost`）：内存计数，同 IP 60 秒内第 31 次起回 429，响应体 `{"ok":false}`，代码没有设置 `Retry-After` 头；计数表超过 5000 个 IP 时整表清空，进程重启也会清零。这只是粗粒度防刷，计数失败不影响页面（仍回 200）。

留言的服务端限流阈值（先查后原子条件插入，并发下以条件插入为准）：同 IP 10 分钟最多 3 条、24 小时最多 10 条、全站当日新增最多 200 条；同 IP 10 分钟内正文完全相同判重复。站内路另有库层 `UNIQUE(ip_hash, sent_day)` 强制每 IP 每上海自然日一条，与公开限流完全隔离。

### 2.7 未登录访问的响应

所有后台接口（含上传、删除、面板下发、会话、登出、访问统计读取）未登录一律 403 通用体（见 1.1），不返回字段级信息。公开接口的未登录行为各有定版：留言提交不需要登录（先审后发，落 `pending`），访问上报不需要登录但必须先取得访客同意才发 Cookie 与存设备档（见 3.5），资料公开列表与订阅源完全公开只读。

### 2.8 密钥只在环境变量的边界

- 代码里只出现环境变量名，取值全部来自部署平台的环境绑定：`GITHUB_TOKEN`、`TURSO_DATABASE_URL`、`TURSO_AUTH_TOKEN`、`TURSO_READONLY_TOKEN`（公开读路径的回退）、`NEON_DATABASE_URL`、`TIDB_DATABASE_URL`、`GOOGLE_CLIENT_ID`、`OWNER_EMAIL`、`SESSION_SECRET`。代码内没有硬编码的令牌、连接串或口令（上线前检查清单里有对应的 grep 项）。
- 会话签名密钥优先用 `SESSION_SECRET`，未配置时回退主库令牌（`_auth.js` 的 `hmac`），两种取值都不进代码、不进响应。
- 对外错误一律固定字面量：配置缺失、主库或备份异常都只回通用的内部错误文案，不透传内部异常信息、连接信息或堆栈。备份同步失败的日志只记来源与资料 id（`_backup.js` 明确注释不记请求错误，原因是可能含连接串）。
- GitHub 仓库名与目录（`xhzsyywq/tools-hub` 的 `public/materials`）是代码常量而非密钥，写进文档无妨；任何令牌值不得写入文档、记录或提交信息。

### 2.9 服务端强制与前端提示的划分

服务端强制（前端改掉也绕不过）：登录鉴权、配置存在性、表单解析、文件存在/为空/25MB、文件名规则、双扩展名与白名单、MIME 对照、魔数、标签规范化与上限、去重、配额预检查与条件写入、回滚、备份留痕；留言的请求体上限、清洗、长度（先按原文判超长、超限直接 400 不截断入库）、黑名单词、外链数、连续重复字符、蜜罐与时间陷阱、限流计数与原子写入、站内每日唯一约束；访问上报的路径白名单、请求体上限、同意门控、枚举归一、回访哈希与过期清理。

前端提示（只影响体验）：后台文件框 `accept` 与格式/大小提示文案、标题自动填入、重复确认框与上传进度、失败文案分型映射（`uploadErrorText`，只翻译服务端错误）；公开留言页的字数计数与先行校验（`public/guestbook.js`，文案与服务端对齐但服务端会重查）、站内勾选框把 `internal` 置为 `true` 才走站内路；首页 Cookie 横幅把选择存本地后才上报 `consent`（服务端只认字符串 `"accepted"`）。

## 3. 接口契约

### 3.1 资料上传 `POST /api/admin/upload`

请求为 `multipart/form-data`。字段如下（长度均为字符数，标题/分类的控制字符在服务端剔除）：

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `file` | 文件 | 是 | 文件名非空；大小 1 字节至 25MiB；扩展名、MIME、魔数须全过（见 2.2） |
| `title` | 字符串 | 否 | 去首尾空白、剔控制字符后截取前 200 字；缺省用「清洗基名.扩展名」兜底 |
| `category` | 字符串 | 否 | 去空白、剔控制字符后截取前 60 字；缺省为「未分类」 |
| `tags` | 字符串 | 否 | 服务端规范化（见下）；超限 400，不存不截断，且发生在写 GitHub 之前 |
| `force` | 字符串 | 否 | 仅大小写不敏感地等于 `true` 时跳过去重检查 |

标签规范化（`_tags.js` 的 `normalizeTags`，上传与改标签共用）：全角逗号转半角、剔控制字符、按逗号切段、去首尾空白（含全角空格）、丢空段、拉丁小写折叠后去重（保留首次出现）；单标签最多 20 个 Unicode 码点、每条最多 8 个、规范化整串最多 200 个码点；空值存空串。存量改标签走同一套规则。

成功响应 200：`{"ok":true,"file_url":"/materials/<存储文件名>"}`。

失败响应（`error` 为固定文案，除特别注明外无其他字段）：

| 状态码 | 响应体 | 触发 |
| --- | --- | --- |
| 403 | `{"error":"forbidden"}` | 未登录 |
| 400 | `{"error":"invalid form data"}` | 表单解析失败 |
| 400 | `{"error":"missing file"}` | 无文件字段或字段不是文件或文件名为空 |
| 400 | `{"error":"file is empty"}` | 文件大小为 0 |
| 400 | `{"error":"file too large (max 25MB)"}` | 超过 25MiB |
| 400 | `{"error":"invalid file name"}` | 含路径分隔符、段数不足或有空段 |
| 400 | `{"error":"type not allowed"}` | 双扩展名中间段命中可执行扩展名、扩展名不在白名单、MIME 不匹配或魔数不过 |
| 400 | `{"error":"tag too long (max 20 characters per tag)"}` 等三条 | 标签超限（另两条为 `too many tags (max 8)`、`tags too long (max 200 characters)`） |
| 400 | `{"error":"storage quota exceeded"}` | 配额预检查不过，或并发下条件写入未命中（后者会先回滚文件） |
| 409 | `{"error":"duplicate material exists","duplicate":"<已有标题>"}` | 未带 force 且判定重复 |
| 502 | `{"error":"github <状态码>"}` | GitHub 写入返回非成功（此分支不回滚） |
| 500 | `{"error":"Internal server error"}` | 配置缺失、GitHub 请求抛错（已尝试回滚）、主库插入抛错（已回滚）或未预期异常 |

### 3.2 资料删除 `POST /api/admin/delete`

请求 JSON：`{"ids":[2,3,4]}`。`ids` 必填数组，长度 1–50，每项须为大于 0 的安全整数，否则 400（解析失败为 `bad json`，数组不合规为 `bad ids`）；未登录 403。

成功与部分失败都回 200，靠字段表达结果（删除顺序与补偿语义见 4.3）：

- 主库删除成功后：`turso:"ok"`、`file_deleted`（布尔，文件本体是否全部删净；GitHub 上已不存在计为已删）、`backup_deleted`（布尔，Neon 与 TiDB 是否都未报错）、`pending_compensation`（布尔，等于备份未删净）、以及成功时的 `neon_deleted`、`tidb_deleted` 计数；某备份源失败时该源带 `neon:"error"` 或 `tidb:"error"` 且对应计数缺省。
- 主库删除失败：`{"turso":"error","pending_compensation":true,"backup_deleted":false,"file_deleted":false,"neon_deleted":0,"tidb_deleted":0,"neon":"skipped","tidb":"skipped"}`，此时文件本体与备份一概未删。
- 未预期异常回 500 通用文案。所有错误信息脱敏，只回固定字面量。

### 3.3 改存量标签 `POST /api/admin/material-tags`

请求 JSON：`{"id":123,"tags":"片段阅读,花生"}`。`id` 须为大于 0 的安全整数（非法 400 `invalid id`）；`tags` 须为字符串（非法 400 `invalid tags`）；JSON 解析失败 400 `invalid json`；标签规范化规则与上限同 3.1，超限 400 且不改数据。资料不存在回 404 `material not found`。成功先更新主库 `tags` 列并整行同步两处备份，再回 `{"ok":true,"id":<id>,"tags":"<规范化整串>"}`。未登录 403。

### 3.4 留言接口

公开读 `GET /api/guestbook`：只回已审核通过的留言，按时间倒序最多 50 条，每条只有 `id`、`nickname`、`content`、`geo_city`、`created_at` 五个字段。地理信息只到城市级，不回 IP、哈希、国家、地区或状态。

公开提交 `POST /api/guestbook`（公开路与站内路共用）：请求体上限 4KB（先看 `Content-Length` 预检，再分块读取复核，超限 400「请求内容过大」；解析失败或非对象 400「请求格式不正确」）。

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `content` | 字符串 | 是 | 先按原文判超长：超过 500 个 Unicode 码点回 400「留言太长了（最多 500 字）」；清洗后为空回 400「留言不能为空」 |
| `nickname` | 字符串 | 否 | 存在但非字符串回 400「昵称格式不正确」；原文超过 20 码点回 400「昵称太长了（最多 20 字）」；清洗后截取 20 码点，缺省「匿名访客」 |
| `website` | 字符串 | 否 | 蜜罐字段：非空视为机器人，静默回 200 `{"ok":true}` 且不入库 |
| `ts` | 数字 | 是 | 页面渲染时间戳：缺失/非法/距今不足 2 秒同样静默回 200 不入库 |
| `internal` | 布尔 | 否 | 仅严格等于 `true` 走站内路；缺省或其他值一律走公开路 |

清洗规则（`cleanText`）：去零宽与控制字符、剥 HTML 标签片段、折叠空白。内容过滤：外链超过 2 个、连续相同字符超过 20 个、命中敏感词小词表，任一命中回 400「留言含不允许的内容」；同 IP 10 分钟内正文完全相同（公开路）同样回该文案。

两路差异（照代码口径）：

- 公开路：先审后发，落 `pending` 待审；成功回 201 `{"ok":true,"pending":true}`。受公开三项限流约束（同 IP 10 分钟 3 条、24 小时 10 条、全站当日 200 条），超限回 429「提交太频繁了，请稍后再试」并带 `Retry-After: 600`。
- 站内路：仅严格 `internal === true` 才入独立的 `guestbook_internal` 表（无状态列、不进公开列表与导出、不进备份）；成功回 201 `{"ok":true,"internal":true}`。与公开限流完全隔离，不查不写公开表计数；每 IP 每天（上海自然日）一条，重复提交由库层唯一约束拒绝并转 429「今日已发送，明日再试」带 `Retry-After: 3600`。
- 两路入库口径相同：存 IP 哈希（SHA-256 前 32 位十六进制，用于限流与去重）、明文 `client_ip`、地理三字段（国家/地区/城市，来源为边缘请求信息，清洗后截取 80 字，`--` 视为无）。区别只在公开读接口永不回这些字段、站内表明文 IP 与详细地理只经后台鉴权口返回（站长可见定版）。

后台读与动作（均 `requireOwner`，未登录 403）：

- `GET /api/admin/guestbook`：回含 `client_ip`、`geo_country`、`geo_region`、`geo_city`、`status` 的全量行（最多 100 条）；查询前幂等确保三条 `created_at` 索引。
- `POST /api/admin/guestbook/{approve|reject|delete}`：请求 `{"id":<大于0安全整数>}`；`approve` 只把 `pending` 转 `approved`，`reject` 置 `rejected`，`delete` 硬删。成功回 `{"ok":true,"id":<id>}`；动作名未知、id 非法或无命中行一律回 404 `not found`（注意 id 非法在此回 404 而非 400）；JSON 解析失败回 400 `invalid json`。
- `GET /api/admin/guestbook-internal`：回站内留言行（含明文 IP 与详细地理、`sent_day`），最多 100 条；表未建时先幂等建表再回空列表。
- `POST /api/admin/guestbook-internal`：请求 `{"id":...}`，按 id 真删一行；成功 `{"ok":true,"id":<id>}`，非法或不存在回 404，解析失败回 400。

### 3.5 访问统计与访客 Cookie

上报 `POST /api/visit`：请求体上限 1KB（分块读取复核，超限或解析失败回 400 `bad request`）。字段：

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `path` | 字符串 | 是 | 只接受白名单页面 `/` 与 `/tools.html`（`/index.html` 归一为 `/`，`/tools`、`/tools/` 归一为 `/tools.html`）；含查询串、片段、反斜杠、空白、超长或非字符串回 400 `bad path` |
| `consent` | 字符串 | 否 | 仅字符串 `"accepted"` 视为已同意；其余一律未同意（见下） |
| `device`/`width`/`dpr`/`touch`/`theme`/`lang`/`stay`/`browser` | 字符串枚举 | 否 | 各维度允许值见代码常量表；缺失或非法一律归一为 `unknown`，不因设备字段非法拒收整条计数；只有同意时才记录 |

同意门控：未同意时不发 Cookie、不存设备档、不登记回访哈希，只走既有总量计数；同意时才发访客 Cookie、判回访并存设备维度汇总。成功回 200 `{"ok":true,"consented":<布尔>,"returning":<布尔>}`；计数存储失败时回 200 `{"ok":false}` 不影响页面（同意时仍可能下发 Cookie 以便下次识别回访）。限流 429 见 2.6。服务端不存访客明细、不存完整 UA、不落盘精确 IP：访客标识只存 SHA-256 哈希，最后见到日期早于「今天减 90 天」的哈希行在同意写入时顺带删除（恰好第 90 天保留，无日期的旧行不删）。

读取：`GET /api/visit`（需登录）回 `{"totals":[...],"devices":[...]}`；`GET /api/admin/visit?range=7d|30d|all`（需登录，缺失/非法按 `7d`）回范围、总量/今日/已同意计数、首次与回访拆分、按天、按页面与八个维度的分布。两口未登录均 403。

访客 Cookie（`sw_visitor`）：仅同意且无合法入站标识时签发，属性为 `Path=/; Max-Age=7776000`（90 天，与回访哈希保留期对齐）；`HttpOnly; Secure; SameSite=Lax`，不带 Domain。标识本身为 32 位小写十六进制随机串（16 字节随机数），入库只存其哈希。

### 3.6 会话与面板下发

- `POST /api/admin/session`：以 `Authorization: Bearer <Google 登录凭据>` 换会话；`GET /api/admin/session`：用现有会话检查并续期。两者都先过 `requireOwner`，失败 403。成功回 `{"ok":true,"email":"<站主邮箱>"}`，并同时下发两枚同名会话 Cookie（见下）。
- `POST /api/admin/logout`：先过 `requireOwner`，成功回 `{"ok":true}` 并清除两枚 Cookie（`Max-Age=0` 加过期时间回拨，Path 与签发时一致）。
- `GET /api/admin/panel-js`：登录后才回面板 JS 源码（`Content-Type: application/javascript`，`no-store`，`nosniff`）；未登录回 403 通用体，不含代码片段。登录壳（`public/admin/login-shell.js`）只含登录必需逻辑，登录成功后才动态加载此口。

站主会话 Cookie（`admin_session`）共两枚，只差 Path：

| Cookie | Path | Max-Age | 属性 |
| --- | --- | --- | --- |
| `admin_session` | `/api/admin` | 1800 秒（30 分钟，滑动续期） | `HttpOnly; Secure; SameSite=Lax` |
| `admin_session` | `/api/visit` | 1800 秒 | 同上，仅供只读访问统计口使用，不扩大后台会话作用域 |

Cookie 值结构为「Base64url 负载（邮箱小写 + 过期时间）+ 点 + Base64url 的 HMAC-SHA256 签名」。校验时逐个尝试同名 Cookie 值，任一签名、邮箱与有效期全对才算通过（Path 限定的重复同名 Cookie 不互相混淆）。

### 3.7 维护类只读与导出接口

- `GET /api/admin/list`：主库资料行（最多 100 条），字段为 `id,title,category,type,file_url,tags,size_kb,created_at`。
- `GET /api/admin/quota`：回总量计数、已用估算（`size_kb` 合计，非物理占用）、容量上限 5120 与黄线（主库 3072、TiDB 3584，仅展示对照）、资料与留言行数提示（查不到时为 `null`，前端不显示）及分库明细。Neon 不在此查询、不展示。
- `GET /api/admin/consistency`：只读比对三库的 `id` 集合、标题与标签，只报告差异不自动删改；响应含 `backup_failures` 摘要计数（见 4.4），该状态表不纳入比对。源查询失败时对应项回固定文案「query failed」，计数为 `null`。
- `POST /api/admin/guestbook-export`：把主库已审核留言按 id 游标（每批 500）续导到 TiDB 归档表，只导出必要字段、不导出 IP 哈希；未配齐主库或 TiDB 时回 500。成功回 `{"ok":true,"turso_approved":<真值>,"turso_approved_total":<同真值>,"exported":<本次导出数>,"archive_count":<归档现行数>,"cursor_complete":<布尔>}`。
- `GET /api/materials` 与 `/feed.xml`：公开读，实际顺序为主库 Turso、再 Neon、再 TiDB，首个成功即返回；可用 `source` 参数强制指定源做诊断，强制源失败不回退、回 500。

## 4. 维护方法

### 4.1 新增一种允许格式

以新增扩展名 `xxx` 为例，须改的代码面如下（缺一不可，漏改一处就是「前端能选、后端必拒」或反之）：

1. `upload.js` 的 `ALLOWED_EXT` 加入 `xxx`。
2. `upload.js` 的 `MIME_BY_EXT` 加入 `xxx` 的声明类型对应表（浏览器可能给出的取值列全，通用二进制类型无需列，会自动放行到魔数层）。
3. `upload.js` 的 `matchesMagic` 增加 `xxx` 分支，给出可靠的文件头特征；没有可靠文件头的新格式不要放行，应先评审能否用内容特征替代。新格式若本身可执行（如脚本类），不得加入——白名单只收纯数据格式。
4. 前端 `public/admin/index.html` 文件框 `accept` 属性与提示文案同步加扩展名；面板失败文案的格式清单（`uploadErrorText` 中「仅支持…」一句）按需同步。
5. 确认首页链接白名单正则能放行新存储名字符集（扩展名字母本身在放行集内，一般无需改）；不要放宽 `public/_headers` 的 CSP 与附件处置。
6. 按下表准备样本，在隔离环境先走真实接口代码路径验证，再上线：

| 样本 | 预期 |
| --- | --- |
| 正常文件（真实 `xxx` 文件） | 上传成功，主库有行、仓库有文件、公开列表可下载 |
| 伪造扩展名（把 PDF 改名 `.xxx`，或把真实 `xxx` 改名 `.pdf`） | 魔数不过，回 400「type not allowed」 |
| 脚本伪装（HTML/JS 内容存为 `.xxx` 或 `.txt`；双扩展名 `a.js.xxx`、`a.xxx.js`） | 回 400；双扩展名中间段命中可执行表直接拒 |
| 超限文件（>25MB）与空文件 | 分别回「file too large (max 25MB)」与「file is empty」 |
| 重复提交（同名同大小再传一次） | 先回 409 带 `duplicate` 标题；确认后带 `force=true` 放行；连点只产生一份 |
| 附加回归：MIME 声明与内容不符、含路径分隔符的文件名、标签超限、配额边界 | 分别按 3.1 的对应文案拒绝，且不产生仓库孤儿文件 |

### 4.2 改限制值

限制值集中在少数常量处，但有镜像位置，改一处须查同名镜像：

- 单文件上限与总量配额：`upload.js` 的 `MAX_BYTES`、`QUOTA_KB`。注意 `quota.js` 的展示上限 `5120` 与黄线 `3072/3584` 是独立常量，改配额须同步核对展示口径；前端提示文案里的「25MB」在 `public/admin/index.html` 与面板 `uploadErrorText` 中各有一份镜像。
- 标签上限：`_tags.js` 的 `TAG_LIMITS`（单标签 20、数量 8、整串 200 码点）与三条错误文案；前端镜像在后台页提示与面板 `uploadErrorText`。
- 留言上限与限流：`functions/api/guestbook.js` 顶部常量（正文 500、昵称 20、请求体 4KB、各项限流与 `Retry-After` 秒数、蜜罐时间阈值）；前端镜像在 `public/guestbook.js`（500/20 与提示文案）。改 `Retry-After` 须与最短限流窗口对应（公开路取 10 分钟窗、站内路按上海自然日给 1 小时提示）。
- 访问上报：`api/visit.js` 的请求体上限、路径白名单、90 天保留天数与 Cookie `Max-Age` 必须成对改（保留天数与 Cookie 有效期对齐是定版口径）；枚举集合在同文件常量表，前端 `public/home.js` 的上报字段须与之对齐。
- 任何限制值变更后，按 4.1 的样本表回归，并把新值回写本文与 CUE.md 对应记录。

### 4.3 删除顺序与补偿标记的含义

资料删除定版顺序（`delete.js`）：先删主库 Turso，成功后才删 GitHub 文件本体与 Neon、TiDB 备份；主库失败一律跳过三者。补偿标记只出现在响应体，不写库、不新建表，也不复用备份失败状态表（主库未删时三源一致、无分歧，用户重试即可）：

- `turso:"error"` 且 `pending_compensation:true`、`backup_deleted:false`、`file_deleted:false`、两备份为 `skipped`：主库没删成，文件与备份都没动，直接重试删除即可，不存在半删状态。
- `turso:"ok"` 但 `pending_compensation:true`（即 `backup_deleted:false`）：主库已删、至少一处备份删除报错。此时以一致性检查（`consistency` 的 `only_in_backup`）确认残留行，再人工处理；不要重复删主库（行已不存在）。
- `file_deleted:false`（`turso:"ok"` 时）：数据库记录已删但文件本体删除未确认，须到仓库 `public/materials` 按 `file_url` 末段文件名核对残留并清理。删除文件时只认 `/materials/` 站内路径并取末段防穿越；GitHub 上已不存在（404）计为已删成功。

上传侧的对应补偿在 `upload.js` 的 `rollbackGithubFile`：GitHub 已落盘但主库写入抛错、或并发配额条件未命中时，删除刚写入的文件（拿不到 sha 时先 GET 再删）；补偿本身失败不覆盖原始错误，靠事后对账兜底。GitHub 写入直接返回非成功状态（502 分支）不做回滚，排障时要想到这条路径可能留文件。

### 4.4 备份失败留痕表 `backup_sync_failures` 的用途

- 结构：只建在主库 Turso，列为 `material_id`、`source`、`failed_at`，主键为 `(material_id, source)`（`_backup.js` 的 `FAILURES_DDL`，幂等建表，手工已建时为空操作）。不同步 Neon/TiDB，不进三库一致性比对。
- 写入时机：`syncMaterialBackup` 对 Neon、TiDB 并行各试最多两次（单次 5 秒超时，失败后短暂退避重试一次）；同一来源两次都失败才留痕一行（同源同资料再次失败只更新 `failed_at`），任一次成功则清掉该源的旧失败记录。主库行本身不合法时只记脱敏日志、不留痕。
- 读取方式：`consistency` 接口只读计数回 `backup_failures: {total, by_source}` 做摘要提示；读失败时 `total` 为 `null`，不影响比对结论。排查备份不同步时，先看此计数定位来源，再看 `differences` 里 `only_in_main` 的明细行（备份缺失的资料），最后才考虑重传或手工补同步。注意备份同步只增改不删，删除路径不写此表。

### 4.5 排障顺序

先看响应，再看字段，最后看存储：

1. 先看状态码与 `error` 字段：403 `forbidden` 是登录态问题（回登录壳重新登录，不要先查存储）；400 看文案分型（格式、大小、文件名、标签、配额各有固定文案）；409 看 `duplicate` 字段确认撞名；429 看文案分路并读 `Retry-After` 头（留言）；502 的 `github <状态码>` 是 GitHub 侧问题；500 只有通用文案，须结合下条查服务端配置与日志。
2. 上传类 500 先查三件套配置是否齐备（只查存在性、不打印取值）：GitHub 令牌、主库地址与令牌；再对时间点核仓库 `public/materials` 是否有本次时间戳开头的孤儿文件、主库是否有对应行，以区分「GitHub 写入抛错已回滚」「主库插入失败已回滚」「502 未回滚」三种路径。标签错误发生在写 GitHub 之前，出现标签 400 时不应有新文件落盘。
3. 备份问题看 `consistency`：先看 `backup_failures` 的 `by_source` 定位是 Neon 还是 TiDB，再看对应 `differences` 的 `only_in_main` 明细。不要直接改备份表造数。
4. 删除问题看返回字段组合：`turso`、`file_deleted`、`backup_deleted`、`pending_compensation` 四个字段决定下一步是重试、查备份残留还是查仓库残留（见 4.3）。
5. 留言问题先分路：公开路静默 200（蜜罐或时间陷阱）不入库是预期行为，不要当丢数据处理；201 `pending` 是已入库待审，公开列表看不到是正常结果；站内路 429 看 `Retry-After` 与上海自然日。
6. 访问统计问题先确认 `consent` 是否为字符串 `"accepted"`：未同意时无 Cookie、无设备档、无回访是预期行为；总量计数在未同意时仍增长。

### 4.6 上线前检查清单

- 未登录抽查：逐个后台路径（上传、删除、改标签、列表、配额、一致性、导出、留言后台与站内、访问统计、面板下发、会话、登出）确认回 403 `{"error":"forbidden"}`，且 `panel-js` 响应体不含管理接口名或面板代码。
- 响应头未放宽：`public/_headers` 的 CSP 与全站头未改动（脚本来源未加新域、`object-src 'none'` 在位），`/materials/*` 仍为附件下载，`/admin/*` 仍为 `no-store`。
- 密钥不进仓：对仓库做关键词扫描（令牌前缀、连接串形态、口令字段），确认无命中；本文与提交信息不含任何密钥值。
- 发布目录体积：部署前确认 `public` 总体积小于 50MB（基线提交时实测约 29MB，其中资料目录约 26MB；每次大文件上传后复测，超限先清理孤儿文件再发布）。
- 五类样本回归：正常文件、伪造扩展名、脚本伪装（含双扩展名）、超限与空文件、重复提交（见 4.1 表格），外加登录后上传 → 列表可见 → 公开链接下载为附件的完整链路。
- 留言双路回归：公开路落待审且公开读只回城市级地理；站内路落独立表、公开读不可见、后台可见明文 IP 与详细地理；两路限流互不影响。
- 同意门控回归：拒绝 Cookie 时不下发 `sw_visitor`、不存设备档；接受后才发 90 天 Cookie 并登记回访。
- 删除回归：主库成功后文件本体与两处备份同步消失；模拟主库失败时三处均未动且响应带补偿标记。

## 5. 明确边界

- 本文档只记访客与维护需要的事实，不写任何密钥值、种子、口令与真实账号；站主邮箱、Google 客户端标识等身份值一律只以环境变量名出现。
- 本文档不声称代码里没有的功能：上传接口没有自身的频率限制与 `Retry-After`，访问上报的 429 没有 `Retry-After` 头，上传链路没有病毒扫描、转码或加水印处理，删除失败的补偿标记不落库。新增任何同类能力时，先落代码与测试，再回改本文。
- 口径冲突时以代码与 `docs/CUE.md` 为准：本文是基线 `7442a0f` 的事实快照，代码变更合入后须同步更新本文相应章节（接口清单、限制值、响应字段），并在 CUE.md 追加记录注明文档位置；未同步更新的章节不得作为变更依据。
- 内部留言的明文 IP 与详细地理只在后台鉴权口可见，公开接口只回城市级地理；任何新增读取路径都不得改变这条口径。访客侧页面与隐私文案只写访客相关信息，不写后台运维细节。
