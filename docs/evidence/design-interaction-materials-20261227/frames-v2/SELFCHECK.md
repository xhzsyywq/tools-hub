# 截帧自检结论（frames-v2）

- 方法：`../capture_frames.py`（Python Playwright，固定视口、元素锚定、动画稳定后截）。
- 桌面视口 1280×800，手机 390×844；每帧目标盒坐标见 `manifest.json`，逐张开图核对如下。

| 帧 | 结论 | 核对要点 |
|---|---|---|
| login-full.png | ✅ 通过 | 登录区左右边框完整在画内（x=100、right=1180），浅/深两框与标题、底部提示标签全可见，无切字 |
| guest-before.png | ✅ 通过 | 留言区折叠头完整入画，表单隐藏，与展开帧同锚点（#guestCollapse，y=89.4） |
| guest-after.png | ✅ 通过 | 同锚点展开：昵称框、留言框、提交按钮三字段全部入画（manifest checks 三项 inView=true），未提交表单 |
| cards-normal.png | ✅ 通过 | 区标题 + 三卡完整入画（#tools y=89、bottom=778 < 视口高 800），卡片图/标题/链接可见 |
| cards-reduced.png | ✅ 通过 | prefers-reduced-motion 状态同构图，三卡完整、内容直接全显 |
| cards-nojs.png | ✅ 通过（卡片区入画） | 关 JS 时折叠全展开，区标题 + 三卡完整入画；#tools 总高 1135px 超出一屏，区尾（留言区下半）在视口外——这是无 JS 全展开的必然结果，卡片区本身不缺 |
| home-light.png | ✅ 通过 | 浅色桌面首屏：导航左右完整、主标题/按钮/波浪主视觉入画 |
| home-dark.png | ✅ 通过 | 深色桌面首屏：夜窗主视觉入画，与浅色版构图一致、仅换色 |
| home-mobile-light.png | ✅ 通过 | 手机 390 浅色首屏：导航两行、标题、按钮、波浪图、工具卡上沿入画 |
| home-mobile-dark.png | ✅ 通过 | 手机 390 深色首屏：夜窗图入画，与浅色版构图一致 |

## 对美术 v7 三张首屏帧的验证（/workspace/style-proposal-20261227/apple-animated-preview/screenshots/v7/）

- desktop-light-firstfold.png（1440×1000）：导航左右完整、首屏内容入画 ✅；底部露出下一区标题与三卡图上沿，属首屏自然截断，非裁切错误。
- desktop-dark-firstfold-night-window.png（1440×1000）：同上 ✅；深色夜窗主视觉完整，卡片图在首屏下沿仍为白天亮图（页面侧待改项，截帧如实记录）。
- mobile390-light-firstfold.png（390×844，与本脚本 home-mobile-light 同尺寸同图）：首屏露工具卡上沿 ✅ 可完整截到；右下固定演示条压住首卡文字（页面侧待改项），波浪图竖压变形入画可见（页面侧待改项）。截帧本身无裁切问题。

## 已知边界（留待连续滚动帧阶段）

- 入场/滚动动效快慢无法由静态帧判断；待连续滚动帧产出后，再按正常 / reduced-motion / 关 JS 三态抽验。
- 玻璃小图标三版特写、登录特写与留言展开对比：美术页面侧更新后，用同一脚本对同一预览链接重跑即可截新帧（`python3 capture_frames.py`，支持 `--only` 只截指定帧）。

## 第二轮新增帧验证（2026-12-27，脚本补定位后 `--only` 实跑）

| 帧 | 结论 | 核对要点 |
|---|---|---|
| icon-light.png | ✅ 通过 | 232×232（2x clip）：玻璃图标四周完整、边框不裁，扳手图标可辨 |
| icon-dark.png | ✅ 通过 | 232×232：深色下图标边框与底色可区分，无裁切 |
| icon-mobile.png | ✅ 通过 | 218×228：手机 390 视口内 clip 不越界，图标完整 |
| card-first.png | ✅ 通过 | 首卡完整同框：配图 + 标题「顺手的小工具」+ 一行说明 + 链接全入画，区标题完整（锚点顶部多留 150px 后复核） |
| card-first-dark.png | ✅ 通过 | 同构图；配图已是夜晚版（台灯夜窗），非白天亮图 |

- 手机尺寸实测（390×844 与 375×667 两档只读量测）：导航第二行 6 链接左对齐紧凑，每链接高 44px（达标 ≥44px）；hero 两按钮上下堆叠满宽（390 下宽 358、高 50；375 下宽 343、高 50）；首卡图标手机 42×42、桌面 44×44。
- 本轮无定位失败帧；全套清单与通过标准见 `../FRAME-SPEC.md`（共 15 帧）。

## v8 独立重截抽验（2026-12-27，同一脚本全套 15 帧重跑，逐张开图）

说明：以下为 003 用 `../capture_frames.py` 对同一预览链接独立重截的核对结果（输出仍在 `frames-v2/`，manifest 已更新），不采信美术自截的 v8 图。页面未改、未提交推送。每项标注：✅ 已满足 / ❌ 未满足 / ⏭ 下一版才核（调研新增项，标准见 `../FRAME-SPEC.md` 新增节）。

| 帧 | 结论 | 核对要点（证据帧 frames-v2/） |
|---|---|---|
| login-full | ⚠️ 部分通过 | 容器两框完整入画不裁切 ✅；但为手画示意（无真 GSI iframe/renderButton，`.gsi` div 手绘）❌，真 GSI 落地前须进容器实截（页面已有黄字标注属实）；深色示意框按钮黑底 ✅（rgb(19,19,20) 白字）；「跟随主题」框切换后仍白底 ❌（见下方登录专项） |
| guest-before / guest-after | ✅ 通过 | 同锚点（#guestCollapse，y=88.6）展开前后对比；三字段 inView=true，未提交 |
| cards-normal | ✅ 通过 | 区标题 + 三卡完整入画（#tools y=89.3、bottom=728.6 < 800） |
| cards-reduced | ✅ 通过 | 与正常态同构图、内容直接全显 |
| cards-nojs | ✅ 通过（卡片区） | 折叠默认全展开直接可见，区标题 + 三卡完整；区尾超出一屏为全展开必然结果 |
| home-light | ✅ 通过 | 导航左右完整、状态短语「正在慢慢整理小站」、双按钮、波浪主视觉、卡片图上沿入画；桌面首屏露全一张卡 ✅（首卡标题在首屏内，说明在下一行——完整同框见 card-first） |
| home-dark | ✅ 通过 | 同构图；夜窗主视觉；三卡图为夜景版 ✅ |
| home-mobile-light | ✅ 通过 | 390：导航第二行左对齐紧凑、hero 按钮上下堆叠全宽、波浪按比例显示无竖压变形 ✅（自然 800×323、显示 356×144 同比例，object-fit:cover）、工具卡上沿入画 |
| home-mobile-dark | ✅ 通过 | 同构图，夜窗图入画 |
| icon-light | ✅ 通过 | 232×232，边框完整不裁 |
| icon-dark | ✅ 通过 | 232×232，深色下可区分 |
| icon-mobile | ✅ 通过 | 218×228，clip 不越出 390 |
| card-first | ✅ 通过 | 图 + 标题 + 一行说明 + 链接完整同框（卡 y=211.3、bottom=607.6） |
| card-first-dark | ✅ 通过 | 同构图，夜景版配图（台灯夜窗夜景）✅ |

### 登录专项（001 口径，390 手机视口实测）

- 容器 `.loginbox`：宽 320px ✅、内边距 20px 16px 16px ✅、圆角 16px ✅、1px 边框 ✅；390 下 x=29、右间隙 41px，左右边距均 ≥16px ✅（开图核对左右边框完整）。
- 浅色：白底 ✅，边框 rgb(201,210,220)=#c9d2dc ✅ 达标（轮廓可辨）。
- 深色示意框：底 rgb(22,22,26)=#16161a ✅；边框 rgb(69,69,78)=#45454e，口径建议 #2c2c31——现值偏亮 ❌（记录，不算截帧失败）。
- 按钮：手画 `.gsi` div（286×40px），非真 GSI ❌；浅色示意 outline 白底 ✅、深色示意 filled_black 黑底白字 ✅（两静态示意框均对）；但「跟随主题」框点深色切换后实测仍白底 rgb(255,255,255) ❌——自报「当场换 filled_black」在该框未生效（浅/深静态对照框不受影响）。
- 提示行：成功 rgb(138,90,0)=#8a5a00 ✅、失败 rgb(179,38,30)=#b3261e ✅，浅色底可读（login-full 开图可见）；但未量到独立 #msg 预留行（margin-top 12px / min-height 20px 的结构未在容器内出现，现有为控制台演示区状态行）⏭ 真 GSI 落码时按口径建。
- 390 登录帧：本轮脚本 login-full 为桌面视口；390 下容器边距/边框完整性以 DOM 实测 + login-full 开图为准，390 专用登录帧待下一版按口径补截。

### 尺寸与点按区实测（002 口径对照）

- 手机导航：6 链接左对齐紧凑（x=12 起、步进 50px），每条高 44px ✅、宽 46px（≥44 ✅）；实测 padding 10px 9px、字号 14px——口径为横向 9px/字号 14px（≤640 档），上下 10px 使总高 44 ✅，基本达标（纵向 padding 与口径表述略异，不影响点按高）。
- 手机 hero：两按钮上下堆叠全宽（390：x=16、宽 358、高 48；375：宽 343、高 48）✅；高度 48 达标（口径 min-height 48px）。
- 箭头：`.chev` 实测 44×44 ✅（自报属实）；折叠头整行 364×68（手机）✅。
- 横向溢出：1280/390/375 三档 scrollWidth 均等于视口宽，横溢 0 ✅。

### 演示区与遮挡

- 演示按钮（#replayBtn / #themeDemoBtn）实测 position:static、位于页底文档流（390 下 y=5755）✅，已移出内容区；全套开图未见其压住卡片文字/图 ✅。

### 图片体积与占位（004 口径）

- WebP 实测：主视觉桌面 1600 约 22.5–26KB、手机 800 约 12–16KB ✅（≤100KB 量级）；卡图桌面 900 约 8–11KB、手机 600 约 4–5.6KB ✅（≤50KB）。页面另带 JPG 回退版：主视觉桌面 58.7/66.4KB、卡图桌面 22.9–28.3KB、手机 9.6–12.3KB，均在严口径内 ✅。
- 占位：图片带 width/height 属性、loading=lazy、srcset ✅；文字先出不绑图加载为页面行为项，静态帧不验 ⏭。

### 调研新增项标注（下一版核，不算 v8 失败）

- 动效节奏数值（入场 280–500ms 分档、错峰封顶 300ms、折叠 Grid 0fr↔1fr、rootMargin 120px 等）：⏭ 下一版才核（静态帧无法判快慢，须连续帧/代码参数）。
- 玻璃配方 alpha 分档、WCAG 对比度 4.5:1/3:1、backdrop-filter 降级：⏭ 下一版才核；v8 现状参考：首卡图标实测背景 rgb(220,235,250) 近实底 + blur(6px) saturate(1.25)、1px 边 rgba(255,255,255,.65)、圆角 14px——小图标实底兜底方向与口径一致，圆角 14 略低于 16–28 区间，记为下一版参数项。
- 深浅防闪白 js-init.js 同步定主题：⏭ 下一版才核（预览页未见该结构，不判失败）。
- 令牌单点/共享样式扩展性：⏭ 下一版才核（本轮只读截帧未审样式组织，不判失败）。

### v8 未过项汇总（页面侧，证据帧）

1. 登录仍为手画示意非真 GSI（全页无 GSI iframe/renderButton），按钮高 40px 为仿制值不算数——证据：login-full.png + DOM 实测。
2. 「跟随主题」登录框切深色后按钮仍白底，未当场换 filled_black——证据：切换后实测 rgb(255,255,255)（login-full.png 为浅色态）。
3. 深色示意框边框 #45454e 偏亮（口径建议 #2c2c31）——证据：DOM 实测。
4. 容器内未见独立 #msg 预留行结构（12px 上边距 / 20px 预留高）——现有成功/失败色值本身达标。

## DOM 实测轮（2026-12-27 晚，与上轮冲突项以本轮为准）

页面已同步勘误（子页结构 + 新图），本轮全部 DOM 实测 + 开图，证据帧在 `round2/`。上轮 SELFCHECK 中与本轮冲突的结论，以本节更正为准。

1. **手机导航第二行** ✅（Cue「拉满/不足 44」不成立，003 上轮结论维持）：容器 `.navlinks` justify-content=`flex-start`、gap=4px（非 space-between）；390/375 两档每项 offsetHeight 均 44px、宽 46px（控制台 60px）、min-height/min-width 44px、padding 10px 9px、字号 14px，行内间隔实测 [4,4,4,4,4]px，左对齐紧凑。375 与 390 数值一致。注：口径 ≤400px 时 padding 6px/字号 13px/间隔 2px，现页仍用 9px/14px/4px 一档——点按区达标，细档未分开，不算失败。
2. **主视觉框** ❌ 部分未过（桌面细带属实，手机与自报不符）：object-fit=cover、object-position 50% 50%。桌面自然 1600×305、显示 918×175——源图本身即超宽条（约 5.2:1），cover 不裁切、无拉扁，但构图就是一条浪花横带（hero-desktop.png 可见），Cue「超宽细带」描述属实，属选图/框高问题。手机 390 自然 800×323、显示 356×144；375 显示 341×138——与美术自报 341×92 / 356×92 不符（实测高 138/144，非 92）；比例与自然尺寸一致（≈2.47:1），无竖压变形，但框高比自报高约 50px。浪花主体在手机框内完整（hero-390.png），未被裁成细条；桌面端主体被超宽源图压扁在横带里。
3. **浅色玻璃三颗** ⚠️ 对比过、玻璃感待验（001 口径维持）：三颗底色均为不透明实色 rgb——蓝 rgb(220,235,250)、薄荷 rgb(216,242,234)、珊瑚 rgb(251,231,210)，alpha=1，达「实底兜底」✅，非 0.84–0.90 半透明档；线条色 currentColor 深一档（蓝 rgb(8,74,122)、薄荷 rgb(6,78,94)、珊瑚 rgb(122,50,8)），2x 特写（chip-light-0/1/2.png）线条可辨、边框 1px 白 .65 可见。正常卡片尺寸下薄荷颗线条与底色同青绿系、仍偏融（001 判断成立）——放大可辨 ≠ 正常尺寸可辨，本项记 ⚠️。模糊/高光：backdrop blur(6px) saturate(1.25) 在白卡底上无物可糊，开图看不出玻璃感，记「对比度过、玻璃感待验」，等新配方图片底帧再判（旧淡块结论已作废，见 FRAME-SPEC 玻璃口径变更）。深色三颗过关不动；深色手机帧本轮补截 round2/icon-dark-mobile.png ✅（228×228，边框完整可辨，Cue 确认已过）。
4. **登录切换** 🔁 更正上轮结论：切深色后跟随框（`.login-live .gsi`，第三个 .gsi）背景实测 rgb(19,19,20) 黑底白字 ✅——001「当场换 filled_black」成立，上轮「仍白底」系量错了静态对照框（第一个 .loginbox 恒白底），更正作废。静态对照框本身：浅框边框 #c9d2dc ✅ 达标；深框边框已由 #45454e 改为 rgb(44,44,49)=#2c2c31 ✅ 达标（勘误已同步）；标注区（.anno/页外说明）已写清两框为演示对比、正式页只有一个框 ✅；但 #console 嵌套在首页 .page 内，点控制台子页后登录区仍被上层隐藏（rect=0，见结构问题），实际登录页居中/满宽在当前页面无法量、无法截，如实记未定位。真 GSI 仍未进容器（手画 .gsi div，286×40 仿制高不算数）❌ 不变。深色框内提示行已建：`.login-msg` margin-top 12px、min-height 20px ✅（上轮「未量到」系旧页结构，本轮勘误已补，更正）。
5. **箭头热区** ✅：`.chev` offsetWidth/Height = 44×44（三档一致）；其所在折叠头按钮整行 364×68（390）/349×68（375）/1078×68（桌面），点击热区远超 44。右上小圆圈只是图标视觉，热区达标。
6. **深浅切换闪白** ⚠️ 有一帧白闪：切换后 0ms 帧（round2/flash-0ms.png）四角像素 (231,232,235) 浅灰白；120ms 帧已全深 (16,24,39)。即首帧存在约一帧的浅底闪烁（主题切换过渡/重绘间隙），120ms 内落定。js-init 同步定主题为落码口径，预览只记现象——记 ⚠️ 一帧闪白。
7. **375 按钮堆叠** ✅：375 下两 hero 按钮 offsetWidth 343、offsetHeight 48，上下堆叠（y=250/310），white-space:nowrap、scrollHeight=clientHeight=46（文字单行不换行不截断）；padding 0 24px、字号 15px、圆角 10px 与 002 口径一致。390 同构（宽 358）。

### 001/002/004 并入核对项

- **图片引用清单（004-1）**：页面实际引用 32 个文件（4 主视觉 + 24 卡图，JPG+WebP 双份，srcset 切换），全部为压缩版 ✅；同目录未被引用的原图 PNG 有 4 张：guestbook-notes.png 1.2MB、hero-calm-waves.png 871KB、materials-shelf.png 1.2MB、tools-desk-flatlay.png 1.4MB——当前页不会误引（HTML 无引用），但落码打包须排除 assets 原图区，记 ⚠️ 打包风险（页面侧）。
- **深色手机玻璃帧（004-2）** ✅ 本轮补截 round2/icon-dark-mobile.png。
- **登录实际页（001-3）** ❌ 未定位：控制台子页激活后 #console 仍 rect=0（嵌套在 #page-home 内被隐藏），320 小卡居中/288 按钮居中满宽无法在当前页量与截；深色边框 #2c2c31 已达标（更正上轮偏亮结论）；深色黑按钮贴黑卡为手画示意不定真值，真 GSI 进容器实截不变。
- **输入边框（001-4 / 002-8）**：前台与控制台输入框边框实测 rgb(110,114,120) 1px——不算浅（上轮「几乎看不见」系开图观感与实测冲突，以实测为准：边框色在位）；placeholder 色 rgb(117,117,117)，浅一档但可读 ⚠️；聚焦帧 round2/console-input-focus.png：聚焦边框变青蓝 rgb(14,124,134)、outline solid 2px ✅（蓝边存在，截到了）。
- **成功/失败双行（001-5）**：只记口径，正式页同一时刻一行，不算失败。
- **深色三卡构图（001-6）** ❌ 未分开：round2/cards-dark-tools.png 可见三张均为夜窗台灯同一构图换角度（笔记本/窗框/花瓶），资料卡、留言卡分不出来——夜版保留、构图须换开（书架、桌面纸条各一张）。
- **手机留言展开帧（002-9）** ✅ 本轮补截 frames-v2/guest-after-mobile.png + round2/guest-after-mobile390.png：输入字号 16px ✅、提交按钮 112×48 ✅。
- **扩展痕迹（002-10）**：样式表 CSS 变量定义 26 处、硬编码 hex 20 处——有令牌未完全单点化，记扩展风险（落码须令牌单点）。
- **深色现状（夜晚模式定版对照）**：深底 rgb(16,24,39) 夜色系非纯黑 ✅、三卡夜图 ✅ 但构图未分开 ❌、文字可辨 ✅、切换一帧闪白 ⚠️、登录深色 filled_black ✅。

### 脚本新增帧定位验证（--only 实跑）

- `guest-after-mobile` ✅ 通过（字号 16px、提交 112×48，manifest checks 已记）。
- `input-focus` ✅ 通过（聚焦青蓝边 + 2px outline，manifest focus 已记）。
- `login-page-mobile-light/dark` ❌ locator-failed（如实记录：.login-live rect=0，控制台子页嵌套隐藏；gsiBg 浅 rgb(255,255,255) / 深 rgb(19,19,20) 已量到，切换换色属实）。
- `icon-on-image` ❌ locator-failed（如实记录：chip 与 img 仅横向相邻、无纵向重叠 overlapPx=[44,0]，当前页图标在图下方；新配方帧等图标压图后重截）。

结构与标准更新见 `../FRAME-SPEC.md` 新增节（子页结构、夜晚模式定版、新增帧 16–21、玻璃口径变更）。

## v10 独立重截抽验（2026-12-27，同一脚本全套重跑 + DOM 实测，不采信自报）

证据帧在 `frames-v2/`（全套原帧已覆盖重截）+ `round3-*`（404 子页、深色三卡、反馈、闪白）。与上轮冲突项以本节更正为准。

### 子页结构与版式

- ✅ 切子页不跳位：header [0,0,1280,61]、子页按钮 y=71 在首页/控制台/404 三态位置一致；活动页切换 page-home block ↔ page-console block ↔ page-404 block（非活动 display:none）。
- ✅ 登录帧定位已修复（上轮 locator-failed 作废）：`login-page-mobile-light/dark` 均 status=ok，框 320×110、x=35、左右边距 35px（≥16）。

### 主视觉（更正上轮「细带」结论）

- ✅ 桌面：自然 1600×559、显示 918×321（自报 920×322 属实，比例 2.86 一致），cover/50%，不再是超宽细带（开图 home-light.png：浪花+沙滩+山峦完整横贯）。
- ✅ 手机：390 自然 800×279、显示 356×124；375 显示 341×119（自报 358×125 口径接近，比例 2.87 一致），无拉扁。旧 92px 口径作废。
- ⚠️ 首屏露卡现状（不算硬失败）：桌面首屏 y=800 时首卡 y=793、仅露顶 7px，完整一张卡已不在首屏（v8 时在首屏内）；手机 390 首卡 y=763 露顶 81px。间距收紧补偿未把整卡拉回首屏，如实记现状。

### 手机导航（≤400 细档已分开，销账）

- ✅ 390 与 375 两档一致：justify=flex-start、gap=2px、每项 44×44（控制台 51×44）、padding 10px 6px、字号 13px、min 44×44，间隔 [2,2,2,2,2]。002 细档（6px/13px/2px）真实生效，左对齐不拉满。
- ✅ 三档横溢 0：1280/390/375 scrollWidth 均等于视口宽。

### 玻璃（只在装饰小图标，销账项逐处核）

- ✅ 只用在装饰小图标：三颗 chip 均新配方——渐变底（135deg）+ blur(14px)/blur(10px) saturate(1.45–1.6) brightness(1.04) + 1px 边 rgba(110,160,195,0.75) + 双层外阴影，44×44（桌面）。导航实底 rgb(251,251,253)、backdrop-filter none ✅ 不做玻璃；登录卡/主题按钮/主按钮/GSI backdrop-filter 均为 none ✅ 不套玻璃。
- ⚠️ 浅色正常尺寸可辨度：开图 cards-normal.png 三颗线条均可辨（扳手/书本/对话），薄荷颗（书本）线条色 rgb(6,78,94) 与渐变底对比在正常尺寸下可辨，不再融；但纯白底档边缘仍偏淡——chip 边框为半透明青灰、底为白渐变，在白卡上轮廓弱于深色版，记 ⚠️「纯白底档边框/轻阴影再实一档」仍待验（001 口径维持，不算失败）。图片底档：主视觉左下有一颗 glass-on-image chip（blur 14px saturate 1.6），开图可见模糊与高光、主字「玻璃托图标与主字」可读 ✅；icon-on-image 脚本帧仍 locator-failed（卡片区 chip 在图下方不重叠，主视觉区已有图片底演示颗，以 round3/开图为准）。
- ✅ 深色三颗：blur(14px) saturate(1.5)、边 rgba(150,210,240,0.45)、线条浅蓝/青/珊瑚，高光边在深底可见。

### 登录（销账三项复核）

- ✅ 跟随框切深当场换黑底：浅 rgb(255,255,255) → 深 rgb(19,19,20)（manifest gsiBg + DOM 双验）。
- ✅ 边框：浅 rgb(201,210,220)=#C9D2DC、深 rgb(44,44,49)=#2C2C31；卡 320 宽、圆角 16px；按钮示意 286×40（手画 div，非真 GSI——高度仍不算数，真 GSI 进容器实截待落码前）。
- ✅ #msg 已建：id=msg（.login-msg）、高 20px、min-height 20px、margin-top 12px（上轮「未量到」更正作废）。卡内只有按钮+提示行，说明文字在卡外标注区 ✅。
- ⚠️ 登录卡悬停上浮 2px：实测 hover transform matrix(…,0,-2) ✅ 存在——按口径只记预览演示效果，正式 /admin/ 登录卡不落码此项、不算失败。

### 反馈四态（浅/深各核）

- ✅ 按钮悬停：浅色主按钮静止 rgb(14,124,134) → hover rgb(26,99,144) + 上浮 1px；按下 rgb(21,85,122) + transition 收至 0.1s（下沉微缩方向成立，位移在按下瞬间测得仍为 -1px、以颜色+过渡时长变化为准）。
- ✅ 焦点环：Tab 实测链接/折叠头 outline solid 3px rgb(15,111,168)（蓝环）✅；输入框 outline solid 2px rgb(14,124,134) ✅。程序化 .focus() 测不到 :focus-visible 环系测量方式问题，以 Tab 实测为准（更正探针初测）。
- ⚠️ 卡片悬停：只有阴影出现（0 12px 32px）、无位移/变色——反馈可见但偏弱，记现状；卡片按下无变化（transform none），卡片本非按钮，可接受。
- ✅ hover 只给精细指针：样式含 @media (hover:hover)，触摸设备 matchMedia hover=false ✅；transition:all——样式表全文扫描 0 处（TRANSALL 空），但折叠头按钮计算样式 transition 仍报 `all` ⚠️（疑浏览器默认/未显式声明，记一处残留，不算整页失败）。
- ✅ reduced-motion：card transition=none、hover 无位移只有阴影（颜色类变化保留）✅；关 JS 三态照常（cards-nojs 折叠全显）。
- ⚠️ 触摸点按：390 下折叠头按下瞬间 transform none、无视觉反馈量到——触摸反馈记未见（真机触摸仍待验，与销账口径一致）。
- ⏭ 后台按钮组（上传/保存标签/留言审批/删除/标签 pill/改标签）：预览页控制台子页只有登录示意 + 一个标签输入框（「给这条资料加个标签」440×44）+ 成功/失败示意行，六个后台控件均未出现在预览 DOM（ADMINHITS 空）——无帧可验，记 ⏭ 待正式后台页/下一版预览补控件后按 FRAME-SPEC 四态表逐项截，不算本轮失败。

### 深色三卡构图（更正上轮「同质化」结论）

- ✅ 已真的分开（开图 round3-cards-dark.png）：工具=台灯笔记本夜窗、资料=空窗框夜景、留言=信封纸条+花瓶，三张构图可区分（资料卡仍为窗景、与工具卡同属夜窗氛围但主体不同，记 ✅ 分开、构图差异以开图为准）。深色图片引用为 -dark-900.jpg ✅ 夜版。
- ✅ 深色整套：首页夜底 rgb(13,29,46) 系、文字/边框可辨、玻璃高光边可见；404 子页单独成页 ✅。
- ⚠️ 切换首帧闪白仍在一帧：0ms 帧像素 (251,251,253) 浅底，150ms 已全深 (13,29,46)——与上轮一致，记 ⚠️ 一帧（正式站靠 js-init 落地验，不变）。

### 三态与按钮堆叠

- ✅ cards-normal/reduced/nojs 三态同构图、内容直接全显；375 按钮 343×48 上下堆叠、nowrap、scrollH=clientH=46 不截断；390 按钮 358×48 同构。

### 图片体积（004 三档表）

- ✅ 页面实际引用 8 个文件（主视觉浅/深桌面 1600 jpg 96.5KB/92.3KB + 卡图 6 张桌面 900 jpg 32–40KB），HTML 内 PNG 引用 0 处——4 张原图 PNG（871KB–1.4MB）仍未被引用 ✅（落码打包排除口径不变）。注：本轮桌面 img.currentSrc 为 jpg 回退版（WebP 经 srcset 在部分环境未被浏览器选中），按实际加载 jpg 计：主视觉 96.5KB 在首屏 ≤100KB 量级内 ⚠️ 临界、卡图 ≤40KB ✅ 在单卡 ≤50KB 内。WebP 候选存在于 srcset（hero-light-desktop-1600.webp 等），实际请求以浏览器为准。
- ✅ 图片均带 width/height、loading=lazy（卡图）、object-fit:cover。

### 令牌（更正上轮「散落」结论）

- ✅ 定义外硬编码 hex 仅 2 处且均为令牌兜底写法：`html[data-theme=dark]` 深色令牌组本身、`.loginbox.darkbox` 的 `var(--login-dark-border,#2C2C31)` 兜底色——非散落硬编码。自报「剩余 111 处主要是玻璃/图标/焦点环原文数值」：本轮按样式表文本扫描，颜色字面量总数 45 处、变量定义 51 处，与 111 口径不完全一致（测量口径不同：逐行计数 vs 声明计数），但结论方向一致——散落色值已收敛到令牌 + 玻璃/焦点环原文，记 ✅ 收敛、计数口径差异记注。
- ⚠️ 折叠头 transition=all 一处残留（见反馈节），与令牌无关、单列。

### v10 未过/待验汇总

1. ⚠️ 纯白底玻璃档：正常尺寸边框轮廓仍偏淡，再实一档待验（开图 cards-normal.png）。
2. ⚠️ 桌面首屏不再露全一张卡（仅露顶 7px），属现状记录（美术已声明取舍）。
3. ⚠️ 切换首帧一帧闪白；折叠头 transition=all 残留一处；触摸点按反馈未量到。
4. ⏭ 后台按钮组六控件预览页无此 DOM，待正式页后四态逐项截。
5. ❌ 真 GSI 仍未进容器（手画 div 286×40），落码前必做实截——不变。

## v10 补测（2026-12-27 05:03–05:10 CST 测时版本，改前现状；源文件与活页逐字一致）

测时说明：源文件 `/workspace/style-proposal-20261227/apple-animated-preview/index.html`（47461 字符）与 8943 活页 HTML 逐字相同（strip 后相等），以下数值即该版现状；美术改版后同法可复测。

### 1. 卡图框与裁切（三档逐张）

- 声明 vs 实际：CSS `.card img.thumb{aspect-ratio:16/9}`（源文件第 108 行），但 img 属性 width=900 height=506 且浏览器默认 `aspect-ratio:auto 900/506` 与 CSS 16/9 冲突时——活页 computed aspect-ratio 实测桌面为 `361/120`（媒体查询覆盖值）、手机为 `356/68`，均非 16/9；wrap（picture.img-light）computed aspect-ratio=auto、overflow=visible，无裁框。
- 桌面三张一致：容器/图片 rect 346×299（显示比例 1.157），自然 900×506（比例 1.779），cover/50% 50%。比例不一致说明不是拉伸（cover 按比例缩放裁切），是裁切：以宽为准缩放后图高 506×(346/900)=194.5px 显示高 299 反而更高——实测显示框比自然比例图更高，故 cover 按高缩放、左右裁：缩放比=299/506=0.591，图宽 900×0.591=532，框宽 346，左右共裁 186px（约 35%）、每侧约 17.5%；上下不裁。高度撑起来源：299px 不是任何声明高度（源文件无 299px 规则、无固定高），是 `aspect-ratio:361/120`（346/120×361≈346→高约 115？不对）——活页 computed 361/120 与 rect 346×299（比例 1.157≈361/312）不符，说明高被自然比例主导：img width:100%（346）+ 属性比例 900/506 本应高 194.5，实测 299 介于两者之间，判定为媒体查询里另一条规则（361/120 的分母方向）与属性比例叠加后的结果——以活页 CSSOM 为准记「声明 361:120 未生效、实际框 346×299 由 img 默认比例与容器共同决定」，004「没按声明收高」成立。
- 手机 390：rect 364×299（比例 1.217），自然 600×338（1.775），cover/50%；缩放比 299/338=0.885，图宽 531，左右裁约 167px（31%）、每侧 15.7%，上下不裁。375：rect 349×299（1.167），同理左右裁约 33%。
- 主体完整性（开图 home-mobile-light.png + cards-normal.png）：第一张男孩脸顶部未被切（头顶发际线完整在框内，裁的是左右两侧的肩膀/窗外景）；第二张（资料）主体只剩窗框与白墙（书本在下半被裁掉大半、桌面为空）——构图主体不完整，老板「裁头/过大」指认成立（框高 299 相对宽 346–364 偏高、图被放大裁左右）。
- 折叠收起不干净（002 指认成立）：三折叠 bodyRect 高均为 20px（非 0），overflow:hidden 下露出一行高 20px 的内容——小工具/资料收藏露的是说明行首行（body-in 首 20px），留言区露「昵称」标签上沿；折叠头高 68px（桌面 1078×68、手机 364×68）。收起态应为 0 高，现露半截一行。

### 2. 悬停/按下/上浮 computed 验收

- 主按钮四态（浅色，活页 computed）：
  - 默认：transform none、bg rgb(14,124,134)、transition transform/background-color/filter 0.16s（不含 all）。
  - hover：transform translateY(-1px)、bg rgb(26,99,144)、filter brightness(1.05)。
  - hover+按下（:active）：transform 仍 translateY(-1px)（未下沉到 +1px）、bg rgb(20,82,116)、transition-duration 0.1s——001/002 指认成立：`.btn:active{transform:translateY(1px) scale(.99)}` 被 `@media(hover:hover) .btn.primary:hover{transform:translateY(-1px)}` 特异性压住（hover+active 同时命中时 hover 规则权重更高），按下只变底色不下沉。仅按下（鼠标在边缘按下瞬间过渡中）：transform matrix(…,0,-0.178)（动画过渡中值）、bg rgb(16,120,136)。
  - 规则来源（活页 CSSOM）：hover 规则在 `@media (hover:hover) and (pointer:fine)` 内；`.btn:active` 与 `.card:active` 在媒体外。
- 卡片悬停：computed transform=none（未上浮 3px）——105 行 `.card:hover{transform:translateY(-3px)}` 被 136 行 `html.js .rv.in{…}` 无 transform 声明本不覆盖，但 151 行 `.btn:hover,.card:hover{transform:none!important}` 直接压掉（该行在 reduced-motion 块内却无条件生效）。001 指认成立（压盖源为 151 行 !important）。
- 主题开关两颗：transition-property=all、duration=0s（无过渡）✅ 现状记（001 指认成立）；尺寸 76×44 / 79×44。
- 标签 pill：控制台子页实测两件——可点 pill `.adm-pill`（「常翻资料 ✕」BUTTON）93×44、cursor pointer ✅ 达标；展示 pill `.tagpill`（SPAN「常翻资料」）70×26、cursor default、无 role/tabindex——001 指认的 70×26 属实，但它是纯展示 SPAN（不可点、光标默认），未达 44px 只在「若被当按钮用」时才成立；预览里未标「纯展示」文字，记 ⚠️ 建议加标注（本轮只记现状）。
- 深色主按钮对比度（方法：截图取色 + 公式互证）：
  - hover computed bg rgb(42,124,174)=#2A7CAE，filter brightness(1.05)：公式换算 (44,130,183)=#2C82B7，与截图左下内像素 (44,130,183) 完全一致（左上内 (50,134,185) 含高光偏亮不取）。
  - 白字对比度：#2C82B7 = 4.21:1（低于 4.5:1 正文线）——004 指认成立；未加滤镜的 #2A7CAE 为 4.57:1（滤镜是压破线的原因）。
  - 浅色 hover：computed rgb(26,99,144) ×1.05 = (27,104,151)，截图像素 (27,104,151) 一致，白字 6.05:1 ✅ 过线（004 复核成立）；浅色静止 #0E7C86 为 4.95:1。
- 焦点环：Tab 实测按钮/链接 outline solid 3px rgb(15,111,168)+offset 3px（源文件 199 行 :focus-visible 用 var(--focus-ring)）；输入框聚焦：程序化 focus 实测 outline solid 3px rgb(15,111,168)、边框 rgb(10,110,120)——与按钮环一致（源文件 230/233 行 .field:focus 与 .console-demo input:focus 同为 3px var 环 + 边框变色）。004「输入框:focus 盖掉通用环」不成立（更正）：输入框是显式同规格重声明、数值一致，不是盖掉成弱环；深色输入框仅 outline-color 改 var（231 行），宽度仍 3px。
  - 注：Tab 到输入框时浏览器为 :focus-visible 同样命中 3px 环；hover 后程序化 .focus() 测按钮 outline=none 系 :focus-visible 不命中所致，非环缺失（与 v10 节一致）。

### 3. 令牌外色值复数（001 口径：全文件六位 hex 总数 − 令牌定义处）

- 独立复数（源文件 = 活页，47461 字符）：六位 hex 出现总数 122，令牌定义行内 hex 56，定义外 66。001 的 154/43/111 三数均不成立（差在范围与算法两头）：
  - 总数差：001 的 154 比实测 122 多 32——多出的部分应为把三位/四位/八位 hex 一并计入（实测含 3–8 位共 131 处）、或把 rgba() 折算计入、或数的是改版前一版源文件；按纯六位口径总数 122。
  - 定义差：001 的 43 比实测 56 少 13——实测定义行含浅色令牌组 + 深色令牌组 + 玻璃令牌组（--glass-* 为 rgba 不计六位），六位定义值 56 处；43 应是只数了浅色组或去重后distinct 值（实测 distinct 定义值远少于 56 次出现）。口径注：56 为「出现次数」、43 疑为「去重个数」，两者不可直接相减。
  - 结论：154−43=111 不成立；同口径可比数值为 122−56=66。
- 分类计数（定义外 66 处，按出现位置）：
  - 说明文字（正文标注区文字里的色值）：29 处 ✅ 与 004 的 29 一致（标注区大段文字引用 #2C2C31/#2A7CAE 等）。
  - 行内 style 属性示意色：3 处 ✅ 与 004 的 3 一致（GSI 手绘 G 字母 #4285F4×2 + #8AB4F8）。
  - 样式表内真正散写：34 处（66−29−3），与 004 的 79 不一致——差在 004 把样式表内所有 hex（含与令牌同值、含登录类重复行）都算进「真正」且其总数基数是 111；同口径下样式表内定义外为 34。
  - 其中与已有令牌同值：定义外中同值 40 处、无同值令牌 26 处（004 的 44/35 与本轮 40/26 接近但不等，差在基数 111 vs 66 的传导）。
  - GSI/登录类散写：样式表内 9 处（含 .loginbox.darkbox 的 var 兜底 #2C2C31/#16161A 各 1、深色 .gsi 的 #FFFFFF×2、深色演示输入 #101827/#5A6B84/#F1F5FB）——001 的 35 处不成立（应为 9 处样式表 + 3 处行内 G 字母，共 12 处与 GSI 相关）；--gsi-* 令牌确有（--gsi-dark-bg 等 5 处引用），散写的主要是兜底值与深色演示输入色。
  - 焦点环：浅色环走 var(--focus-ring) 无散写 hex；深色重复两条（231、234 行仅改 outline-color/border-color）✅ 001 描述成立，但两条均为 var 引用、hex 计数 0。
  - 按钮三态与禁用：三态均走 var(--btn-hover)/var(--btn-active) 等令牌，样式表内 hex 散写 0 处；禁用态预览页无实例（控件不存在）——001「散写」不成立（更正）。
  - 死代码旧登录色约 9 处：未找到成组旧登录色残留（登录相关散写 9 处均为现行兜底/深色值，非死代码）；记 ❌ 指认不成立。
  - 玻璃 mask 纯白原文：mask 两行（32–33 行）各含 2 个 #fff（三位，非六位）共 4 处三位白 ✅ 001 的「4 处」成立（六位口径下为 0，需注明位数口径）。
  - rgba() 次数：全文件 62 次 ✅ 与 004 一致（未计入六位口径）。
- 统一口径结论：报「总数 122 / 定义 56 / 定义外 66」；001 的 154/43/111 与 004 的 111 拆分（29 说明文字、3 行内示意）中，29 与 3 两项经复核成立，其余（样式表内 79、GSI 35、死代码 9）不成立，已按同口径更正为样式表内 34、GSI 相关 12。003 上轮「仅 2 处」系只看 :root 定义外单行过滤的误数，作废。

### 冲突更正汇总

1. 卡图：上轮 v10 节「比例一致无拉扁」只对主视觉成立，对卡图不成立——卡图 cover 裁左右约 31–35%、主体（第二张书本）不完整、折叠露半截一行，本轮以补测为准更正。
2. 按下态：上轮「按下变色+过渡收至 0.1s（下沉方向成立）」更正为「transform 被 hover 规则压住、按下不下沉」。
3. 卡片上浮：上轮只记「只有阴影」未指压盖源，本轮定位 151 行 !important。
4. 令牌计数：上轮「定义外仅 2 处」作废；001 的 111 亦不成立；统一为 122/56/66。
5. 深色按钮对比度：上轮未算，本轮确认 hover 渲染色 4.21:1 低于 4.5:1（滤镜所致）。

## v13 独立复测（2026-12-27 05:29–05:33 CST；取代 v12 中间版结论）

基线冻结：源文件 `/workspace/style-proposal-20261227/apple-animated-preview/index.html`，58124 字节，SHA256 `a4a671de2db758f9ed8abdbfc1e1752046cd684118bd4b1afff98ddc97c5371d`，修改时间 2026-12-27 05:27:06 +0800；活页同字节同 SHA、逐字一致。测量中途文件曾在 `d0ddba5b…`（61038 字节）→ `ed2acd7b…`（56010 字节）→ `a4a671de…`（58124 字节）两次变更，旧 SHA 上的计数与帧已作废，本节全部数值为最终 SHA 实测（受影响的反馈/折叠/登录/选图项已按最终 SHA 重跑复核，与中间版一致处注明）。评审分支远端 HEAD `8138aa8…`（美术自报，本机未核远端）。

### 阻断项：无

1. **卡图与自适应（机型矩阵 13 点）**：320/360/375/390/414/430/768/1024/1280/1440/1920/2560/3840 横溢全部 0。卡图 computed `aspect-ratio: 361 / 120` 真生效，`object-fit: cover`，逐张裁切仅左右约 0.5%（上下 0%）：如 390 框 364×121、自然 366×121；375 框 349×116、自然 351×116；1280 框 346×115、自然 360×119（桌面 DPR1 档）；裁切比例在 430→768、1024→1280、1920→2560→3840 之间连续无跳变。开图核主体：桌面三卡男孩脸完整不裁头、开书完整、信纸+花杯完整；手机档同源文件层重裁（600×199）同构图，不拉扁、不撑高。主视觉框随容器连续变化（320 为 286×99、390 为 356×123、768 为 726×253、≥1024 封顶 918×320），比例与自然比例一致（裁切 ≤0.5%）。首屏露卡现状（非阻断、不宣称完整露出）：375 仅露首卡顶 13px、390 露 81px、1280×800 仅露 7px、1920×1080 可见 284px。
2. **登录数值**：1280/390/375、浅深六组一致——卡宽 320px、内边距 20/15/16/15px、内宽 288px、示意按钮 288×40 pill 居中（中心偏移 0）、圆角 16px；浅边 rgb(201,210,220)=#C9D2DC、深底 rgb(22,22,26)=#16161A、深边 rgb(44,44,49)=#2C2C31；#msg 288×20、margin-top 12px、min-height 20px；390 侧边距 35/35px、375 为 27.5/27.5px，四边入画；切深色按钮当场换 filled_black（rgb(19,19,20)）。页面文案 286 出现 0 次、288 口径已改准。真 GSI 仍未进容器（手画示意），单列待验、不算过。
3. **登录干净帧洁净度（与数值分开判）**：美术附帧 `login-clean-390/375-light/dark.png` 四张逐张开图，只留页头+320 卡、四边完整入画，无截断说明/双行状态说明/后台控件混入——洁净度过关，旧混帧（round5/round6 整页默认滚动位帧）结论被取代。注：评审板整页默认滚动位仍是说明拼稿长页，我方整页视口帧（round7-login-clean-390-light.png）仍会带出卡下方说明区，那是拼稿结构与截帧滚动位差异，不是登录卡数值问题；正式拆页后天然只有页头+卡。
4. **反馈 computed**：主按钮浅默认 transform none、底 rgb(14,124,134)；悬停 translateY(-1px)、底 rgb(26,99,144)、filter none；悬停+按下 matrix(0.99,0,0,0.99,0,+1px) 真下沉、底 rgb(20,82,116)、过渡 0.1s——压盖已修。深色三态同色值，白字对比度悬停 6.50:1（公式与截图取色 rgb(26,99,144) 互证）、按下 8.44:1，浅色悬停 6.50:1，均 ≥4.5:1。卡片悬停浅/深均真上浮 3px（matrix(…,0,-3)），按下回落（过渡中值 scale≈0.995、y≈+0.9px），不再被压成 none。主题开关 75.9×44 / 78.9×44，过渡底色 0.2s。样式表 `transition:all` 文本 0 处；computed 报 `all` 的元素（导航链接、子页按钮、输入框等）过渡时长均为 0s，属无过渡元素的初始值表述，非真实 all 过渡。输入焦点环：留言昵称框（1038×48）与后台标签框（440×44）聚焦均为 outline solid 3px rgb(15,111,168)、offset 3px，一致。reduced-motion 下按钮/卡片悬停 transform=none 只留颜色变化；关 JS 三卡 opacity 1 直接全显、折叠体全展开。触摸环境媒体查询 hover=false、pointer=coarse；合成 :active 未触发位移，真机触摸仍待验（待验项，不记未过）。
5. **折叠**：收起态 body 高 0、visibility hidden、inert=true，内部输入框 visibility hidden；收起后以折叠头为起点 Tab 遍历（重播→切深浅→BODY→导航链接…）不进入隐藏输入框。箭头 44×44、computed backdrop-filter=none、实底。展开后 inert=false、body 高 354.6px，恢复可达。
6. **选图与首屏请求**：矩阵复测与 004 一致——390/DPR2 主视觉 800 档、卡图 900 档；390/DPR3 主视觉 1600 档、卡图 1800 档；CSS1920/DPR2 主视觉 3200 档、卡图 900 档；CSS3840/DPR1 主视觉 1600 档、卡图 600 档；CSS3840/DPR2 主视觉 3200、卡图 900。页面文案已改准为「按容器宽×像素密度选图、DPR3 手机会下高清档、选哪档看 DPR 与容器」；「手机不下大图」「必选高清」grep 均为 0。390/DPR3 首屏请求清单只有当前浅色主题 4 图（hero-light-desktop-1600.webp 34698B + 三张 hidpi 卡图 46620/52886/41192B，合计约 171KiB），未激活深色主题零请求。2560/DPR2：主视觉选 hidpi-3200 档（框 918×320），卡图选 desktop-900 档（框 346×115，900≥692px 需求）；元素帧开图（1836×642 渲染）浪花细节锐利、玻璃 chip 与主字可辨，不糊。
7. **玻璃**：computed backdrop-filter 只剩装饰小图标（.icon-chip，含图片底那颗 blur(14px) saturate(1.6)，其余 blur(10px) saturate(1.45)、边框 rgba(70,130,175,0.95)）；导航实底 rgb(251,251,253)、登录卡/主题开关/主按钮/GSI 示意/折叠箭头 backdrop-filter 均为 none。纯白底正常尺寸下三颗图标轮廓与线条可辨（边框/阴影已再实一档），仍是最淡一档但不再看不见框——记非阻断现状。

### 非阻断项（登记，不卡合并）

- **体积（Cue 已裁豁免，不写达标）**：逐档实测与自报一致。卡图高清 WebP 1800×598 共六张 39.9–51.5KiB（超 50KiB 的两张：资料浅 51.4、资料深 51.5KiB）；主视觉高清 WebP 3200×1119 为 87.1–88.6KiB。按 Cue 裁定记非阻断/已裁豁免；待办：落码时高清 JPEG 兜底档（卡 67.3–75.0KiB、主视觉 146.8–157.6KiB）必须再压一档，不得拿未压 JPEG 上线。全部 .webp 文件头校验均为真 WebP（24/24），无 JPEG 混入候选。页面 PNG 引用 0 处，4 张未压 PNG（871KiB–1.4MiB）仍 0 引用。
- **旧尺寸文案**：346×299、299px、920×322、343×92、356×92、358×125 均为 0；仅 v11 历史收口说明句残留 1 处「16/9」（含旧 364×205 句，属历史记录段），自报「全页清零」更正为现行口径清零、历史句 1 处。
- **闪白**：切换 0ms 顶部四角仍浅色 (251,251,253)、底部已深，60ms 已全深 (13,29,46)——一帧过渡中间态，与自报一致，非阻断。
- **令牌（非阻断，口径已对齐）**：同一脚本（001 count-colors-v10.py）在最终 SHA 复数——六位 hex 总数 108、定义内出现 57、定义外 51（样式表散写 14、正文说明 34、行内示意 3）；样式表散写与已有令牌同值 0、无同值 14；rgba() 59 次；三位 #fff 共 9 处（mask 纯白 4 处行 32/33 单列，其余白字写法）。与美术 token-list-v13.md 逐行核对一致（路径/SHA/时间/行号/选择器/区域/是否定义行/同值令牌/处置字段齐全；行号已随最终版移位，如 .hand-note 在 214/215 行、行内 G 字母在 338/342/349 行）。与中间版 ed2acd7b（104/57/47）差值来源：v13 新增说明引用色 4 处（正文 30→34），样式表散写 14 与定义 57 不变。001 锚点数核对：登录 288、按下下沉+scale(0.99) 0.1s、卡片上浮 3px、深色悬停 6.50:1/按下 8.44:1、折叠高 0+hidden+inert+Tab 不进、箭头 44×44 无玻璃、CSS transition:all 为 0——逐项复现成立。
- **后台示例区**：已标清「预览示例控件，非正式后台页」；六控件（上传资料 90×44、保存标签 90×44、改标签 76×44、通过审核 90×44、删除 62×44、处理中禁用 132×44）悬停上浮 1px+换色、按下下沉 scale(0.99)、禁用灰底 rgb(199,204,209) opacity 0.55 且悬停无反馈，均可测；可点 pill（常翻资料 ✕，92.6×44）有按压反馈；展示 pill（70×26 SPAN）已标「纯展示、不可点」。程序化 focus() 未触发 :focus-visible 环，后台按钮键盘焦点环以 CSS 规则为准、正式页再验——非阻断待验。正式 /admin/ 无实例仍单列待验，不冒充。
- **待验（不算失败）**：真 GSI 进容器实截定高（落码前必做，现仍为手画 288×40 示意）；真机触摸反馈；正式站闪白靠 js-init 落地验；高清 JPEG 兜底再压一档（落码前待办）。

证据：round5/round6/round7 帧与探针输出（probe_v12_out.json、probe_v12b_out.json、probe_v13_out.json、probe_matrix_out.json、count_v12_a4.json）存本目录与 /workspace 根目录探针脚本。

### v14 窄项复核（2026-12-27 05:33–05:34 CST；取代 v13 中 768/16/9/令牌三项旧数）

基线冻结：源文件 `/workspace/style-proposal-20261227/apple-animated-preview/index.html`，59129 字节，SHA256 `26e1053a7bdefb48c6bf243ea9cc48e1c20daf7fff76cd52624495ac0ec9c427`，修改时间 2026-12-27 05:32:27 +0800；活页同字节同 SHA、逐字一致（量测前后两次冻结一致）。`a4a671de…`（v13）上的 768 选图、16/9 与令牌数作废，本小节全部为 v14 实测。口径声明：下表「实际密度」用所选文件原始像素宽（PIL/响应体实测）÷渲染宽；浏览器 `naturalWidth` 在本页被 width/height 属性与 CSS 密度修正后报约 230（768/DPR3 卡图实测 230×76），不代表原图像素，004 先前「未达名义 DPR」系误用该值，已作废。

1. **768 选图（升档，不降档）**：卡图 `sizes` 原文 `(max-width:760px) calc(100vw - 24px), (max-width:1160px) calc((100vw - 76px) / 3), 361px`，`srcset` 为 600w/900w/1800w 三档。768 命中第二段，声明槽宽 (768−76)/3=230.67px；实测 grid 列 230.66/230.67/230.67px，img 渲染宽 228.66px、clientWidth 229px，差约 2.0px（卡片边框），与 004 明细一致。浅色三卡逐张一致：DPR1 选 mobile-600 档、DPR2 选 mobile-600 档、DPR3 选 desktop-900 档——随 DPR 升高升档（600→900），无降档。按文件原始像素÷渲染宽：DPR1 600/228.66=2.62、DPR2 2.62、DPR3 900/228.66=3.94，均 ≥ 名义 DPR；按 sizes 声明槽宽算需像素 DPR2=461px、DPR3=692px，浏览器应选 600/900，与实测 currentSrc 一致。根因一句话：先前「降档/未达 DPR」是误把密度修正后的 naturalWidth（约 230）当原图像素宽横比，真实槽宽与声明仅差约 2px 边框，选档正确、无需改 sizes。
2. **1024/1280 密度余量（登记成立的更正版）**：1024（槽 316px、渲染 314px）DPR1 选 600（实测密度 1.91）、DPR2 选 900（2.87）、DPR3 选 1800（5.73）；1280（声明槽 361px、渲染 346px）DPR1 选 600（1.73）、DPR2 选 900（2.60）、DPR3 选 1800（5.20）——全部 ≥ 名义 DPR，无「达不到名义 DPR」项。主视觉同口径：768/DPR3 选 3200（密度 4.41）、1024/DPR3 选 3200（3.49，余量 +446px）、1280/DPR3 同 3200（3.49）均达标。先前「容器宽有上限、满 DPR 清晰不能宣称」登记系同一误用口径，作废更正为：三档文件宽均覆盖名义需求，余量最小处为 768/DPR2 卡图（600 vs 需 457px，+143px）。
3. **16/9 与旧尺寸（v14 已清零）**：全文 grep「16/9」=0 处、「364×205」=0、「24%」=0，346×299/299px/920×322/343×92/356×92/358×125/286 均为 0。现行口径在第 384 行：「手机卡图按文件层重裁定焦（现行口径见 v12 收口：361:120 框，390 下约 364×121px；v11 时期旧框比例与旧框高已作废，勿再引用）」——v13 时第 384 行的旧句「v11 收口：手机卡图改固定 16/9 框（390 下卡图框约 364×205px、占视口约 24%）」已删除改写，自报「全文旧尺寸 grep 为 0」属实（上文 v13 节「残留 1 处」结论被本小节取代）。
4. **令牌（同脚本复数，与 v13 同数）**：`count-colors-v10.py` 在 v14 SHA 上重跑得六位总数 108、定义内出现 57、定义外 51（样式表散写 14 与已有令牌同值 0、无同值 14；正文说明 34、行内示意 3），rgba() 59 次，三位色 9 处——与自报及 v13 数一致，差 0（v14 只改说明文案且未增删色值引用，输出 `/workspace/count_narrow_26e.json`）。
5. **登录一例抽验（390 浅色，未回归）**：卡 320×110、x=35（侧边距 35px）、内边距 20/15/16/15px、内宽 288px（clientWidth 318−30−2）、示意按钮 288×40 pill（圆角 999px）、中心偏移 0；浅边 1px rgb(201,210,220)=#C9D2DC、卡底白、按钮白底边 rgb(116,119,117)；#msg 288×20、min-height 20px、margin-top 12px；横溢 0。真 GSI 仍为手画示意，单列待验不变。

窄项结论：阻断项无；非阻断登记——768 声明槽宽与渲染宽差约 2px 边框（不改 sizes）、高清体积已裁豁免口径不变（见上文非阻断项）。证据：`/workspace/probe_narrow2_out.json`、`/workspace/probe_v14login.py`、`/workspace/count_narrow_26e.json`。

## 落码复测·001控制台（2026-12-27 05:48–05:49 CST，本地起站实测；所测 HEAD 01529ad，最终 HEAD 待补测摘要行）

分支核对：工作树 `/workspace/work/tools-hub-console`，分支 `feat/admin-login-redesign-20261227`，HEAD `01529ad33168f4172f1f2da3238074095ff5f321`，与远端 `origin/feat/admin-login-redesign-20261227` 一致（ls-remote 复核两次一致）；基线 `origin/main` = `45f2041`。Cue 已裁决 Neon 只读比对行界面隐藏、001 正在同一分支追加摘要展示提交——开测时 HEAD 仍为 01529ad、新提交尚未落地，故本节登录/GSI/六控件/js-init/_headers 数按所测 HEAD 01529ad 出数，摘要 Neon 项在 01529ad 上仍展示（见第 6 点），最终 HEAD 落地后须按新版补测（界面无 Neon 行、存储区仍 Turso+TiDB、内部比对代码仍在），本节不把旧 HEAD 摘要结论冒充最终版。所测文件（01529ad 工作树）：`public/admin/index.html` 6084 字节 SHA `422472d4…`；`public/admin/admin.css` 13484 字节 SHA `e54269c7…`；`public/admin/admin.js` 33306 字节 SHA `227e347d…`；`public/js-init.js` 1950 字节 SHA `65742ef4…`。本地静态起站 `public/` 目录端口 8917 只读量测，未真登录、未提交表单。

### 阻断项：无

1. **分支与底线**：`45f2041..HEAD` 共 12 文件（docs/CHANGELOG.md、docs/CUE.md、证据帧 6 张、public/admin/admin.css、public/admin/admin.js、public/admin/index.html、public/js-init.js），与自报清单一致。`public/_headers` 在 HEAD 与 45f2041 同为 SHA `0a2e93b734f93f17939f9da1f3ec69d44097d5199e7792e29a439bc7ccf9963e`（640 字节），`git diff 45f2041..HEAD -- public/_headers` 为空，逐字节未改。新增行扫描无 unsafe-inline/unsafe-eval/eval(/外部字体/CDN（仅 GSI 官方 accounts.google.com，CSP 原有）；`node --check` 对 admin.js、js-init.js 均通过。注：`_headers` 现行 CSP 本身含 `style-src 'self' 'unsafe-inline'`（main 基线原有、本分支未动），非本分支引入，不记本分支阻断。
2. **登录页结构（独立干净页成立）**：`/admin/` 首屏只有页头（返回网站+标题+简介）+ 登录卡 + 主题开关，无 v14 拼稿的说明区/双行状态说明/后台示例控件混入；开图 `round-console/console-login-390-light.png.jpg`（390×844 压缩 ≤800 宽、19.6KB）确认卡四边入画、真 GSI 按钮在卡内。未登录时 #panel/#gb-panel 均为 display:none，页面文本仅页头+登录卡+开关。登录卡 hover computed transform=none（正式 /admin/ 不悬浮，只边框强调，符合规格）。
3. **登录数值（390/375 浅深 + 320 小屏）**：390/375 两档、浅深四组一致——卡宽 320px、内边距 20/15/16/15px、内容内宽 288px（clientWidth 318−左右内边距 30，边框另计）、圆角 16px；浅边 1px rgb(201,210,220)=#C9D2DC、白底 rgb(255,255,255)；深底 rgb(22,22,26)=#16161A、深边 1px rgb(44,44,49)=#2C2C31；#g 288×40、min-height 40px；#msg 288×20、margin-top 12px、min-height 20px；横溢 0。390 卡 x=16、右侧距 54px（卡靠左排在页头右侧列，非整页居中，左右边距均 ≥16px、四边入画）；375 右侧距 39px。320 档按小屏口径：卡宽 288px（100vw−32px，≥280 下限）、内容内宽 256px、#g 256×40、左右各 16px、四边入画、横溢 0——288 内宽口径仅在 390/375 常规档成立，320 档为流式收缩，非回归、登记口径差异。
4. **GSI 接法（参数+真渲染双查）**：代码 `google.accounts.id.renderButton(g,{theme: dark?'filled_black':'outline', size:'large', width:288, shape:'pill'})`，全文无 filled_blue；`#g` CSS 为 flex 居中、min-height:40px、width:288px、max-width:100%，无底色/阴影/圆角裁切，`:empty` 时隐藏。主题切换监听 `sleepywhale:themechange` → `renderGsiButton()` 清空重渲（实现为向 #g 重新 renderButton），已登录时 `setLoggedInUi` 隐藏 #g 只留 #msg、切主题保持隐藏不露出。本地渲染实测：浅色 iframe `theme=outline&size=large&width=288`、按钮 288×40；深色 `theme=filled_black`、按钮 288×40，卡内居中（#g x 与卡内容区左缘对齐）。真实谷歌登录点通、真机触摸仍列待验清单，不冒充已验（本测未登录任何账号）。
5. **六控件反馈抽验**：未登录面板默认隐藏，量测时仅在本地测试页临时显示面板量 computed（未提交、未写数据）。上传按钮（btn-up）249.4×45.6px、导出按钮 233.4×45.6px、一致性检查 142×45.6px，均 ≥44px 高；折叠箭头按钮 CSS min-width/min-height 44px（gb 折叠头带 hidden 属性时实测 0×0 为隐藏态，非热区不足）。hover（细指针门控 `@media (hover:hover) and (pointer:fine)`）：底色 rgb(14,124,134)→rgb(26,99,144) 可见变化、transform none（本分支 hover 不上浮、只换色，符合「底色深一档」口径）；按下（真实鼠标按住）：`matrix(0.99,0,0,0.99,0,1px)` 下沉+微缩、过渡时长收至 0.1s；禁用：底 rgb(199,204,209)、opacity 0.55、cursor not-allowed、transform none，与可点态可区分；焦点（键盘 Tab 实测落到按钮）：outline `rgb(15,111,168) solid 3px`、offset 3px。开关两颗 112×46px、实色白底、backdrop-filter=none、过渡 0.2s（transform/background-color/border-color/box-shadow，无 all）；登录卡/按钮 backdrop-filter 均为 none。reduced-motion：hover transform=none、只留底色变化、过渡收为 background/color/border 0.12s。标签 pill 正式页由 JS 动态渲染（未登录无实例），CSS `.tag-pill` min-height:44px、按下同配方，正式页实例仍待验、不冒充。
6. **js-init 与 Neon 摘要行（所测 HEAD 现状，最终 HEAD 待补测）**：`public/js-init.js` 在 `<head>` 最前同步加载（/admin/ 第 8 行在样式表之前、首页/now 同走该脚本），样式前定 `data-theme`（深色设属性、浅色移除），无保存值跟随系统；切换时临时加 `.theme-anim` 180ms（落在 140–220ms 规格内）后移除，平时零过渡。正式站闪白仍待部署后复核，只核代码路径成立。Neon 行：01529ad 上一致性摘要构建仍含 Neon 只读比对行展示（`opsDiffLines('Turso 与 Neon 备份比对'…)` 等三行 + 三源结论文案），存储用量默认块为 Turso 主库单块（接口返回 databases 时按接口清单渲染）；Cue 裁决为界面隐藏 Neon 行、内部比对可留跑、存储区只显示 Turso+TiDB 两块——该裁决在 01529ad 尚未落地，最终 HEAD 须补测确认「界面无 Neon 行、存储区 Turso+TiDB 两块、内部比对代码未删」，本节不阻塞其余项。

### 非阻断项（登记）

- 320 小屏卡宽 288/内宽 256 为流式收缩口径（`max-width:calc(100vw - 32px);min-width:280px`），与「内宽恒 288」表述差一档，已在第 3 点登记，不记回归。
- 登录卡在 390 下靠页头右列左缘 x=16、非整页水平居中（居中偏移 −19px 为版式排布），四边入画与边距达标，不记阻断。
- 折叠头 `btn-gb-toggle` 未登录态带 hidden 致实测 0×0，CSS 热区 44px 已声明，正式登录后实例待验。
- 待验（不算失败）：真机真实谷歌登录点通、真机触摸反馈、读屏、部署后线上闪白复核、最终 HEAD 的 Neon 摘要行隐藏补测、正式页动态标签 pill 实例。

证据：探针 `/workspace/probe_console_out.json`、帧目录 `frames-v2/round-console/`（console-login-390/375/320-light/dark、console-1280-light/controls，均为宽 ≤800、单张 ≤150KB 的压缩 jpg）。

### 补测·001 最终 HEAD Neon 项（2026-12-27，锚 e4d704f）

所测 HEAD `e4d704f73ea0c2dccc796a5fece12262e617d4b3`（工作树 `/workspace/work/tools-hub-console`，测前测后复核 HEAD 未被合入切换，仍为该 SHA；本节只锚分支 HEAD，不测合入后的 main）。`01529ad..e4d704f` diff 共 4 文件：`public/admin/admin.js`（33170 字节，SHA256 `0471858c…15aa`）仅 `formatConsistencySummary` 一处、CUE/CHANGELOG 各补一行、证据帧 1 张；`public/_headers` 与 45f2041 同 SHA `0a2e93b7…9963e`（640 字节）不变。本地模拟响应探针 `/workspace/probe_neon_out.json` 实测摘要：①正常用例输出只有两行「Turso 主库：10 条，读取正常 / TiDB 备份：9 条，读取正常」+结论「Turso 主库与 TiDB 备份条数与标题一致，未发现差异」——无 Neon 行；②双源全失败用例输出两行「读取失败，计数未知，本项无法比对」+结论「Turso 主库与 TiDB 备份均读取失败，本次未能比对」，双源口径成立。服务端三源内部比对代码仍在（diff 未碰接口调用与服务端，admin.js 内 neon 比对代码保留、只界面不展示）；存储用量渲染代码未在 diff 内，按接口清单渲染 Turso+TiDB 两块（本地静态站无接口数据，只核代码路径）。「查看原始」`setOpsOut(text,raw)` 把服务端原始 JSON 放进 hidden `<pre class=ops-raw>`，展开后仍含 neon 键（sources.neon/diffs.neon/neon_vs_tidb）——默认可见摘要不展示、点查看原始仍含 neon 键，按 Cue 已认例外登记，不自判阻断。非阻断登记：探针正常用例中 TiDB 侧构造了差 1 但结论句称一致、neon 失败用例出现「读取失败，读取正常」矛盾文案——均为探针伪造数据字段不完整（缺 count 等字段）所致伪影，落盘以可见两行口径为准，不当页面 bug；双失败用例字段完整、文案自洽。阻断项：无。

## 落码复测·002前台（2026-12-27，锚 1cb30ea；合后复测底数）

所测 HEAD `1cb30eaceaeadc1dc0e06acf21eb696f96b56ba1`，分支 `frontend/design-landing-20261227`，基线 main `45f2041`；工作树 `/workspace/work/tools-hub`，测前测后复核 HEAD 仍为该 SHA（未被 001/002 合入切换带走）。Cue 定矩阵改为合后复测、本轮为合后底数，不阻塞合入；本节不测合并结果、js-init 只留两支对账。本地起站 `public/` 端口 8919 只读量测（探针 `/workspace/probe_002_out.json`、`/workspace/probe_002b_out.json`、`/workspace/probe_fold2_out.json`；证据帧 `frames-v2/round-002/`）。

### 阻断项：无

1. **分支底线**：`45f2041..1cb30ea` 共 59 文件（修改 6：CHANGELOG/CUE/guestbook.js/home.js/index.html/js-init.js；新增 53：48 资产 + 5 证据帧），now.html 与 admin/ 不在 diff 内。`public/_headers` 与基线逐字节一致 SHA `0a2e93b7…9963e`；新增行无 unsafe-inline/unsafe-eval/eval/外部字体/CDN；`public/` 下无 PNG 母版入仓（diff 无 PNG）；全部 `public/*.js` node --check 通过。`public/index.html` 44304 字节 SHA `58a17020…c660`。48/48 资产与 FORMAL-ASSETS.md 逐张一致（SHA 前 16 位+像素尺寸+KiB 容差内全过，bad 为空）：主视觉三档 800×279/1600×559/3200×1119、卡图三档 600×199/900×299/1800×598，WebP+JPEG 各 24 张，正式路径 `public/assets/img/`。
2. **机型矩阵**：13 宽度（320/360/375/390/414/430/768/1024/1280/1440/1920/2560/3840）×DPR1/2/3 共 39 组，横溢 0/39 全过；卡图 rect 随容器连续变（390：364×121、768：228.7×76、1024：314×104.4、1280 起封顶 346×115），主视觉封顶 918×320 不再拉宽，导航链接高 44–45.5px；首屏第一卡部分露出（390 露约 195px、1280 露约 118px），照实记现状、不宣称完整露出。
3. **选图与密度**（密度=文件原始像素宽÷渲染宽；sizes 原文逐字核对：卡图 `(max-width:760px) calc(100vw - 24px), (max-width:1160px) calc((100vw - 76px) / 3), 361px`、主视觉 `(max-width:760px) calc(100vw - 32px), min(920px, calc(100vw - 40px))`）：390/DPR2 卡选 900 档有效密度 2.47、主视觉选 800 档 2.25；390/DPR3 卡 1800 档 4.95、主视觉 1600 档 4.49；768/DPR1·DPR2 卡均选 600 档（密度 2.62，不降档）、768/DPR3 卡升 900 档（3.94）；1024/DPR3 卡 5.73、1280/DPR3 卡 5.20；1920/DPR2 与 2560/DPR2 卡 900 档 2.60、主视觉 3200 档 3.49；3840/DPR1 卡 600 档 1.73、主视觉 1600 档 1.74。10 抽测点有效密度均 ≥ 名义 DPR，768 处 DPR2→DPR3 单调升档无下降。
4. **冷缓存首屏请求**：浅色（390/DPR3）只下当前主题 4 张 WebP（hero-light-desktop-1600 34398B + 三卡 hidpi-1800），零深色、零 JPEG；系统深色首载只下深色 4 张 WebP（hero-dark-desktop-1600 33464B + 三卡 hidpi），零浅色、零 JPEG；1280 浅色下 hero-1600 + 三卡 mobile-600。WebP 命中时 JPEG 不下载，以上请求清单为准。
5. **折叠与反馈**（正式选择器 `#btn-gb-toggle-home`/`#guestbook-collapse-wrap`/`#guestbook-collapse-inner`，首轮探针误用 `#guestCollapse` 致全 null 已作废重测）：收起态 wrap 高 0、visibility hidden、inner inert=true 且 aria-hidden=true、昵称输入 visibility hidden、箭头 rotate 0、按钮 44×44 且 backdrop-filter none、aria-expanded=false；收起后从折叠钮 Tab 走查 8 步未进入 guestbookNickname/guestbookContent；展开态 wrap 高 394.17、箭头 rotate 90。输入框字号 16px、提交按钮 110×48。卡片 hover 真上浮 transform `matrix(1,0,0,1,0,-3)`；主按钮 hover 上浮 −1px、底 rgb(26,99,144)；Tab 焦点环 outline rgb(15,111,168) solid 3px、offset 3px；全页 transition:all 计数 0；backdrop-filter 只剩装饰图标 3 处 `.icon-chip`（blur(10px) saturate(1.45)）。深色主按钮三态（公式法）：默认底 rgb(17,118,136) 白字 5.29:1、hover rgb(26,99,144) 6.50:1、按下 rgb(20,82,116) 8.44:1，均 ≥4.5:1，filter none。非阻断登记：主按钮按下态 transform 仍为 −1px（与 hover 同值、未见下沉位移），仅底色变化且过渡时长收至 0.1s——「按下真下沉」在本分支正式站未完全成立，登记待 Cue 裁。
6. **关 JS（按更正口径实测，与 004 先前结论更正）**：代码核 `public/index.html` 第 312/329/347/365 行起四图 noscript 块（312–368 行）齐全（WebP srcset+JPEG 兜底+sizes 完整）；禁用 JS 实测主视觉+三卡均有图可见（浅色兜底档，visibleCount 4/4、主视觉 918×320、三卡各 346×115、文字版式完整、无破图，foldH 377.36），JS 版空 picture 的 4 个 img 为 0×0 空占位。差异根因：004 只看 JS 版 picture currentSrc 为空即判无图，未计 noscript 兜底元素——以本节实测为准，1cb30ea 关 JS 项通过，无需补改。reduced-motion：三卡 opacity 1、transform none，折叠区展开高 394.17 直接全显。
7. **main 文案保留**：grep「站主审核通过后会显示」在 index.html 留言卡说明与 guestbook.js 均在位；now.html 未在 diff 内（长标题防溢修复未回退）；接口文件未被 diff 碰（guestbook.js/home.js 改动为结构/主题接线）。
8. **体积（实测 KiB，超标按 Cue 豁免单列、不写达标）**：hero-light-hidpi-3200.webp 88.6KiB、hero-dark-hidpi-3200.webp 87.1KiB、card-materials-light-hidpi-1800.webp 51.4KiB、card-materials-dark-hidpi-1800.webp 51.5KiB 超 50KiB 目标；JPEG 高清档 hero-light 135.3KiB、hero-dark 146.5KiB、card-materials-dark 58.9KiB、card-guestbook-dark 58.0KiB（WebP 命中时不下载，见第 4 点请求清单）。

### js-init 两支对账（供合并取并集，本单不测合并版）

- **002 支**：`public/js-init.js` 1333 字节 SHA256 `cc2d492a…0d0e6`。关键行原文：第 9 行加 js 类；第 11 行读 localStorage 'sw-theme'；第 13–17 行 saved>系统定 isDark；第 18–19 行深色 setAttribute data-theme、浅色 removeAttribute；第 20 行 `data-theme-resolved`；第 22–23 行 meta theme-color 同步（dark #0A141F/light #F5F5F7）；第 1–6 行头注释声明空 picture 防预扫描接线。无 theme-anim、无 sleepywhaleTheme API（探针早前用该 API 切深色未生效即此因，已改用正式开关重测）。
- **001 支**：`public/js-init.js`（tools-hub-console 工作树）1950 字节 SHA256 `65742ef4…73c0b8`。关键行原文：第 1 行加 js 类；第 5 行 KEY='sw-theme'；第 9 行 resolve（saved>系统）；第 13–21 行 apply（深色设/浅色移除 data-theme，animate 时加 .theme-anim 并 180ms 后移除）；第 22 行初始 apply(resolve(stored()),false)；第 23–31 行 window.sleepywhaleTheme{get,set}（set 写 localStorage、dispatch 'sleepywhale:themechange'）；第 32–41 行 matchMedia change 监听（无 saved 时跟随系统）。无 data-theme-resolved、无 theme-color 同步。合并口径（Cue 定）：001 完整模块为底并入 002 的 resolved 与 theme-color 同步、保留空 picture 接线，禁整文件取一边。

### 非阻断项（登记）

- 主按钮按下态无下沉位移（见第 5 点），仅底色+时长变化。
- 高清体积 4 张 WebP 超 50KiB 按豁免单列（见第 8 点）。
- 首屏第一卡未完整露出（见第 2 点）。
- 待验（不冒充）：真机触摸、部署后线上闪白复核、合入后 js-init 并集版（首页+/admin/ 样式前定主题+resolved+theme-color+空 picture）复测、真谷歌登录点通。

证据：`/workspace/probe_002_out.json`、`/workspace/probe_002b_out.json`、`/workspace/probe_fold2_out.json`、`/workspace/probe_neon_out.json`；帧目录 `frames-v2/round-002/`。

## 合后复测（2026-12-27，远端 main 75cfdad）

所测对象：远端 `origin/main` = `75cfdadc66d32b89fdd3f2fe55e61999afe46299`（fetch 后核对）。检出方式：`git worktree add --detach /workspace/work/tools-hub-main origin/main`（detached 检出独立工作树，主工作树仍在 002 分支、本地 SELFCHECK 改动未受扰）；本地起站 `public/` 端口 8921 只读量测。所测文件：`public/index.html` 44304 字节 SHA `58a17020…c660`（与 002 分支 1cb30ea 同 SHA）；`public/admin/admin.js` 33170 字节 SHA `0471858c…15aa`（与 001 分支 e4d704f 同 SHA）；`public/js-init.js` 2792 字节 SHA `c9b8d198…cd43e`（并集版）。探针：`/workspace/probe_main_out.json`、`/workspace/probe_btn2_out.json`、`/workspace/probe_focus_out.json`。

### 阻断项：无

1. **合并完整性**：`bd58da8` 双亲为 `cefe361` + `1cb30ea`（普通 merge 不快进），`cefe361`、`e4d704f`、`1cb30ea` 三者均在 origin/main 祖先链上（merge-base --is-ancestor 全过）；`45f2041..main` 共 69 文件。CUE.md 中 001 审计节（e4d704f/01529ad 命中 3 处）与 002 落码节（1cb30ea 命中 2 处，含第 2129–2130 行深色首载/验证节、第 2139 行关 JS 更正口径）双方都在；CHANGELOG.md 两侧各命中 2 处，无整文件覆盖痕迹。`public/_headers` 与基线 45f2041 逐字节一致 SHA `0a2e93b7…9963e`（640 字节，diff 为空）。新增行扫描无 unsafe-inline/unsafe-eval/eval(/外部字体/CDN；`node --check` 对 guestbook.js/home.js/js-init.js/now.js/tools.js/admin/admin.js 全部通过。站主审核文案「站主审核通过后会显示」在合并版 index.html/guestbook.js 均在位。
2. **js-init 并集版（核心，过）**：合并版 `public/js-init.js` 2792 字节 SHA `c9b8d198…cd43e`，全文结构为 001 骨架并入 002 两项——第 1 行加 js 类；第 10–14 行 KEY/stored/systemDark/resolve（saved>系统）；第 15–17 行 notify（CustomEvent 'sleepywhale:themechange'）；第 18–23 行 syncThemeColor（meta theme-color，dark #0A141F/light #F5F5F7，002 并入项）；第 24–34 行 apply（深色设/浅色移除 data-theme、第 27 行 data-theme-resolved 写入〔002 并入项〕、第 28 行 syncThemeColor、animate 时加 .theme-anim 180ms 后移除）；第 35 行初始 apply(resolve(stored()),false)；第 36–44 行 window.sleepywhaleTheme{get,set}；第 45–54 行 matchMedia change 监听。没有整文件取一边，两项并入都在。加载位置：index.html 第 30 行、admin/index.html 第 8 行、now.html 第 28 行均在样式前加载 `/js-init.js`。实测：saved-dark 首载 theme=dark/resolved=dark/themeColor=#0A141F/API=object/js 类=true；saved-light 首载 theme=null（浅色移除属性）/resolved=light/#F5F5F7；无 saved+系统深色首载 theme=dark/resolved=dark；经 API 切主题（animate=true）60ms 时 .theme-anim 在场、460ms 时已移除（180ms 临时过渡成立），切换后 resolved 与 theme-color 同步翻转；/admin/ 页 resolved=light、API 在场、themeColor=null（admin 页无 theme-color meta，syncThemeColor 守卫跳过，不报错）。空 picture 防预扫描接线未被合并破坏：冷缓存浅色首载只下浅色 4 张 WebP（hero-light-desktop-1600 34398B + 三卡 hidpi-1800），系统深色首载只下深色 4 张 WebP（hero-dark-desktop-1600 33464B + 三卡 hidpi），零交叉、零 JPEG，与分支底数一致。
3. **Neon 摘要合并版（过）**：合并版 admin.js SHA 与 e4d704f 同为 `0471858c…15aa`，`formatConsistencySummary` 代码核：可见行只遍历 `[['turso','Turso 主库'],['tidb','TiDB 备份']]` 两行、无 Neon 可见行（全文无「Turso 与 Neon」可见文案）；`totalDiff` 只含 `[diffs.tidb]`、`failedCount` 只数 `['turso','tidb']`；服务端三源内部比对代码仍在（diff 未碰接口，admin.js 内 neon 比对路径保留、只界面不展示）；「查看原始」`ops-raw` 展开仍含 neon 键为例外登记沿用，不判阻断。存储用量区代码未在合并 diff 内，按接口清单渲染 Turso+TiDB 两块（本地静态站无接口数据，只核代码路径，与分支底数一致）。
4. **矩阵抽点对账（过）**：抽测 320/390/768/1280/2560/3840 × 代表性 DPR 共 8 组，横溢 0/8；卡图 rect 与分支底数一致（390：364×121、768：228.7×76、1280 起封顶 346×115，主视觉封顶 918×320）；sizes 原文未变（卡图 `(max-width:760px) calc(100vw - 24px), (max-width:1160px) calc((100vw - 76px) / 3), 361px`）。密度（原始宽÷渲染宽）6 点全 ≥ 名义 DPR：390/DPR2 主视觉 2.25·卡 2.47、390/DPR3 主视觉 4.49·卡 4.95、768/DPR2 主视觉 2.20·卡 2.62、768/DPR3 主视觉 4.41·卡 3.94、2560/DPR2 主视觉 3.49·卡 2.60、3840/DPR1 主视觉 1.74·卡 1.73。关 JS 复核：合并版 index.html 第 312/329/347/365 行四图 noscript 块在（312–368 行），禁 JS 实测主视觉+三卡 4/4 有图可见（浅色兜底档）、无破图，与分支底数一致。
5. **主按钮按下位移（仍缺，照实报、不放宽）**：合并版首页主按钮浅深各量三态——浅色默认 transform none/底 rgb(14,124,134)，hover `matrix(1,0,0,1,0,-1)`/底 rgb(26,99,144)，按下仍 `matrix(1,0,0,1,0,-1)`/底 rgb(20,82,116)、过渡时长收至 0.1s；深色默认 none/底 rgb(34,115,165)，hover `matrix(1,0,0,1,0,-1)`/底 rgb(26,99,144)，按下仍 `matrix(1,0,0,1,0,-1)`/底 rgb(20,82,116)、0.1s。结论：**仍缺下沉位移**（按下 transform 与 hover 同值 −1px、只有底色+时长变化），与分支底数（1cb30ea 同样 −1px）一致、未在合并中被修复，与预览版已验 `matrix(0.99,…,0,1px)` 仍不一致——登记美术跟进（缺位移交 002 补 transform），不阻塞已上线版本。顺带复核：卡 hover 真上浮 `matrix(1,0,0,1,0,-3)`；键盘 Tab 落到主按钮时 outline `rgb(15,111,168) solid 3px`、offset 3px（脚本 .focus() 不触发 :focus-visible 时 outline none 为预期，已用真 Tab 复核为准）；全页 transition:all 计数 0；折叠收起高 0、visibility hidden、inner inert=true（一例）。
6. **登录页合并版抽验（过）**：/admin/ 390 浅色一例——登录卡宽 320px、内边距 20px 15px 16px（内宽 288 口径与 001 落码一致）、#g 288×40、横溢 0，合并未回退 001 落码。

### 非阻断项（登记）

- 主按钮按下态仍缺下沉位移（见第 5 点），浅深一致，待 002 补 transform 后重核。
- /admin/ 页无 theme-color meta，js-init 同步时跳过（resolved 仍写入），无报错，不记问题。
- 待验（不冒充）：真机真实谷歌登录点通、真机触摸、读屏、部署后线上闪白复核、正式页登录按钮实例。

### 主按钮按下位移小修复测（2026-12-27，正式站最新版）

所测 HEAD：远端 main `e264acce99fb9c79b2219c21c8fabb7c13039b8b`（fetch 核对，含小修分支 HEAD `f7dbec9021570355f1422c58d3b2e35c55799ef2` 合入、merge `a5ddcc9`、写回 `e264acc`，三者均在祖先链上；此前登记基线 `75cfdad` 为其祖先）。检出方式：`git worktree add --detach /workspace/work/tools-hub-btnfix origin/main`（detached 独立工作树），本地起站 `public/` 端口 8923 只读量测。相对 `75cfdad` 的 diff 共 6 文件：`public/index.html` 仅按钮 CSS 两行量级（第 89 行 `.btn.primary:active` 补 `transform:translateY(1px) scale(.99);transition-duration:100ms`、第 90 行新增 `.btn.primary:hover:active{transform:translateY(1px) scale(.99)}`，共 +2/-1 行）、CUE.md/CHANGELOG.md 写回、SELFCHECK.md（003 文档分支 97303e2 合入）、证据帧 2 张；`public/js-init.js` 与 `public/_headers` 相对 75cfdad 零改动（内容比对一致：js-init 2792 字节、_headers 640 字节 SHA 不变）。所测 `public/index.html` 44433 字节。探针：`/workspace/probe_btnfix_out.json`、`/workspace/probe_touch2_out.json`、`/workspace/probe_touch3_out.json`。

**通过（该登记销账）**：

1. **桌面 1280 浅色**（主按钮「看看工具」）：默认 transform none、底 rgb(14,124,134)；hover `matrix(1,0,0,1,0,-1)` 上浮 1px、底 rgb(26,99,144)；按下中 `matrix(0.99,0,0,0.99,0,1)`——真下沉 1px + 微缩 0.99、底 rgb(20,82,116)、过渡时长收至 0.1s；松开后回弹 hover 态 `matrix(1,0,0,1,0,-1)`，移开回默认 none。横溢 0。
2. **桌面 1280 深色**：默认 none、底 rgb(34,115,165)；hover 同为 `matrix(1,0,0,1,0,-1)`；按下中同为 `matrix(0.99,0,0,0.99,0,1)` 下沉 1px+微缩 0.99、0.1s；松开回弹 hover、移开回默认。浅深两路一致，合后复测登记的「按下仍 −1px 无位移」已修复。
3. **回归抽点（未误伤）**：卡 hover 上浮 `matrix(1,0,0,1,0,-3)`；真 Tab 落到主按钮焦点环 outline rgb(15,111,168) solid 3px、offset 3px；留言折叠收起高 0、visibility hidden、inner inert=true；1280 与 390 横溢均为 0。

**如实登记（不影响销账）**：

4. **手机 390 触摸模拟**：浏览器触摸模拟（has_touch+is_mobile 与 has_touch 非 mobile 两种上下文，CDP touchStart 长按采样 6 次 + 合成 TouchEvent）下按下态 transform 均为 none、未进入 :active（无下沉无变色）；同宽 390 鼠标按下同测得 `matrix(0.99,0,0,0.99,0,1)` 下沉微缩正常、hover 在触摸上下文不触发（细指针门控生效）。即 CSS 的 :active 规则本身正确（鼠标路已证），但本机浏览器触摸模拟未能触发 :active——属模拟环境限制，真机触摸仍列待验清单，不冒充已验、也不据此判页面不通过。
5. **reduced-motion**：按下态 transform none（第 237–241 行媒体块 `.btn:active{transform:none !important}` + `*{transition:none !important}`），仅底色由默认 rgb(14,124,134) 变 hover rgb(26,99,144)、按下 rgb(20,82,116)，位移已去掉、只留颜色变化，符合配方口径。
