<!-- 来源仓: https://github.com/dickwu/apple-design-skill (references/hig/*.md, 上游 HEAD 1a49b2289d23e34be196334786c8d176827586a5) | 许可证边界见下 | 打包日期: 2026-12-27 -->
# HIG 参考的 Web 译写版（本站自写，非原文入仓）

本目录是对 dickwu/apple-design-skill 仓内 `references/hig/` 七份 Apple HIG 参考的学习笔记：**只学原理，用本站自己的话写成 Web 可执行规则**。原生/iOS 的好原则翻译成 Web 能用即可，不要求原文是 Web 写的。

## 许可证边界（先看这段）

- dickwu/apple-design-skill 仓本身是 MIT（Copyright (c) 2026 Peilin Wu，见仓内 `LICENSE`）。但上游 `NOTICE.md` 明确写了：`references/hig/` 里是转录的 Apple HIG 指南文本，**MIT 不覆盖该文本**；上游插件版甚至专门去掉了这些页面、改用转述。
- 因此本目录**不复制 Apple 原文一字**，只转述原则并落成本站译法；每份文件头注明 Apple HIG 原始出处 URL，供回查。
- 本目录文字为本站自写；引用上游仓时保留来源仓 URL、上游 commit 与 MIT 署名（Copyright (c) 2026 Peilin Wu）。
- 不整仓引入上游仓（约 1.5MB，含大量原生平台无关内容），只取了下表七份做评估与译写。

## 统一换算约定（全目录适用）

| 原生概念 | Web 译法 |
| --- | --- |
| pt（点） | CSS px（1pt ≈ 1px，按参考密度）；尺寸类规则用 px/rem 落地 |
| 44pt 最小触控区 | 44px（本站后台已有先例，如 `.collapse-toggle` 的 `min-width/min-height:44px`） |
| SF Pro / SF Compact / New York 系统字体 | 系统字体栈 `system-ui,-apple-system,"Segoe UI",sans-serif`（本站现行做法）；CSP 禁外部字体，不下载 SF |
| 语义色（label/separator 等动态系统色） | CSS 自定义属性 + 浅/深两套变量，不硬编码某一模式的色值 |
| 触觉反馈（haptics） | 视觉反馈：hover / active 按压态 / focus-visible 焦点环；不依赖振动 API |
| Dynamic Type（系统字号） | rem 相对单位 + 浏览器缩放/用户字号设置；按 200% 放大自测不破版 |
| Size classes（按可用空间分级） | 按容器/视口宽度的媒体查询断点，按「实际可用宽度」决策，不按设备型号 |
| 安全区（safe area） | `env(safe-area-inset-*)` |
| VoiceOver 标签 | 语义 HTML + ARIA 标签（与已入仓 `accessibility-engineering` skill 分工，见该份） |
| Reduce Motion | `@media (prefers-reduced-motion: reduce)`（本站硬底线，原样保留） |

## 逐份评估结论

| HIG 参考 | 上游文件大小 | 结论 | Web 译写文件 |
| --- | --- | --- | --- |
| Dark Mode | 7.9KB | 可译：语义色双套变量、双模式对比度、图片双模式检查 | `dark-mode-web.md` |
| Accessibility | 17.0KB | 核心可译（对比度、字号、键盘、焦点、动效克制）；Siri/Switch Control 等平台功能不译 | `accessibility-web.md` |
| Buttons | 13.2KB | 可译：44px 热区、按压态、主次层级、用样式不用尺寸区分主按钮 | `buttons-web.md` |
| Color | 26.5KB | 原则可译（语义一致、双模式变体、不只靠颜色传信息）；系统色值表、Liquid Glass 专属规则不译 | `color-web.md` |
| Typography | 30.5KB | 原则可译（默认/最小字号、少字体、层级靠字重字号颜色）；Dynamic Type 规格表、SF 下载与光学尺寸细节不译 | `typography-web.md` |
| Layout | 13.5KB | 可译：按可用空间适配、重要内容靠前、渐进披露、安全区；size class 术语译为断点 | `layout-web.md` |
| Gestures | 11.0KB | 部分可译：滑动/拖拽须有按钮兜底、即时反馈、标准手势不挪用；捏合、多指、系统边缘手势不译 | `gestures-web.md` |

## 硬底线复述（入仓裁剪沿用）

- CSP 不放宽：不引入外部字体、CDN、外部脚本/样式（`public/_headers` 未改）。
- 纯 vanilla 适配：所有译法只用原生 HTML/CSS/JS 语义与平台媒体查询，不引入框架示例写法。
- reduced-motion 与关 JS 成立两项检查保留在每份文件的自检清单里。
- 本目录只新增文档，未改任何站点代码；后续按译法改页面时逐项走现有审计流程。
