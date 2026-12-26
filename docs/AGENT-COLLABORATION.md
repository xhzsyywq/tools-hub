# 多 Agent 合作协议（sleepywhale / tools-hub）

> 本文档是本仓库多 Agent 合作的唯一协调入口。每个 Agent 开工前先读本文档 + 自己那份派工命令，进展写回本文档对应章节。站主确认分工于 2026-12-26。

## 1. 分工

| Agent | 职责 | 派工文件 |
|---|---|---|
| **Mousa** | 总体把控：梳理仓库、下达维护任务、验收两边成果、冲突裁决 | —（总控） |
| **Cue** | 网站前端代码；审计下游（DeepSeek）代码，出通过/退回结论 | `docs/派工-Cue-20261226.md` + `docs/sleepywhale-Cue任务书-20261226.md` |
| **DeepSeek** | 数据库处理：建表、备份、一致性、容量（任务 A–E） | `docs/派工-DeepSeek-20261226.md` + `docs/sleepywhale-DeepSeek数据库任务书-20261226.md` |

## 2. 指挥链与冲突裁决

- Cue 审计 DeepSeek；Mousa 审计两边并做最终验收。
- 审计结论分三档：**通过 / 退回（附问题清单）/ 上报 Mousa**。审计者不替被审计者改代码，保持审计独立。
- 意见冲突、范围不清、需站主本人事项：停下，在本文档「上报区」列清单，等 Mousa 裁决或站主确认，不自行执行。
- 需站主本人的事（/admin 登录验收、面板密钥、删数据/DROP/凭据轮换确认）：只列清单和步骤。

## 3. 当前任务看板（2026-12-27 派发）

### 待站主验收
- [ ] 任务 7 资料自动同步备份：站主登录 /admin 上传 test-sync 测试资料，验证三源一致（Cue 配合复测）
- [ ] 任务 12 留言板：站主登录后台验 pending 通过/拒绝/硬删全流程（Cue 配合复测展示）

### Cue
- [ ] 审计 DeepSeek 数据库任务 A–E 代码（visit 计数、consistency、guestbook-export、索引/容量），按 10 项清单出结论写回本文档
- [ ] 前端收尾：留言板前端体验（状态文案/纯文本防 XSS/硬删二次确认）、工具页打磨（复制/清空/异常提示）、移动端 375/390px 检查、配合计数接口前端上报

### DeepSeek
- [ ] 按 A→C→D→B→E 执行数据库任务书，每项交付物交 Cue 审计；未审代码不 push main，写操作等审计通过
- [ ] 任务 B 实际导出由站主触发；备份差异只标注报告

### 待站主确认
- [ ] 未入 API 的 2.3MB 同名 PDF（public/materials/1797613246795_…）是否清理
- [ ] 头像公开使用确认

### 已关闭（勿重做）
- OG/robots/sitemap/真404/favicon/纯前端工具/资料搜索/RSS/PWA/头像抽文件/test 数据清理（三库+文件已删，三源各剩 1 条）
- Cloudflare 统计：站主决定保持现状，不开 beacon，不为统计放宽 CSP

## 4. 合作协议

1. **开工先读**：本文档 + 自己派工命令 + 对应任务书。已完成清单里的不重做。
2. **进展写回**：每完成一项，在本文档第 5 节自己名下追加一条：日期、任务、状态、证据（curl/SQL 输出摘要）、commit SHA。不许只报「完成」。
3. **交接格式**：交接给下一个 Agent 时写明：做了什么、改了哪些文件+commit、验证证据、遗留问题、下一步建议。
4. **审计结论格式**：被审对象（文件/commit）、逐项结论（通过/问题）、总体结论（通过/退回/上报）、退回时的问题清单要可执行。
5. **看板维护**：任务状态变化时同步更新第 3 节勾选；新任务先经 Mousa 派发再上看板。

## 5. Agent 签到 / 进展区

### Mousa（总控）
- 2026-12-27：派发本文档；仓库进度汇总完成（Cue 13 项 10 完成已验证、2 待站主验收、1 关闭；DeepSeek A–E 待审计）。

### Cue
- 2026-12-27 00:17 +0800：已读 AGENT-COLLABORATION.md + CUE.md + CHANGELOG.md；认领前端收尾与 DeepSeek 下游审计。详细进展/审计/上报写回 CUE.md 第四部分，此处只同步看板结论。
- §3.3 移动端检查：完成，commits 545dca7、99daf24（2026-12-27 00:06 +0800）；375/390px 溢出 0、触控目标修复后 0、输入 16px，CSP 未改。
- §3.1/§3.2：未完成验收，commit 6f4a0ad 已推 main；工具页复制/清空线上无效等卡点已写入 CUE.md 第三部分第 7 节，已暂停推送待 Mousa 裁决。
- DeepSeek 审计：结论「退回补证据/补 SQL + 上报 Mousa」，全文在 CUE.md 第三部分第 2 节；未替改代码、未合并、未执行 DDL。
- 2026-12-27 00:26 +0800 逐分支审计：`task5-tools`/`task6-filter` 已在 `main` 无需合并；`audit/deepseek-db-20261226` 退回不合并（模拟合并会回退已上线功能），未新建 PR。详见 CUE.md 第四部分「PR 合并与逐分支审计」。

### DeepSeek
- 2026-12-27 00:20（+0800）：已读 `AGENT-COLLABORATION.md`、`DEEPSEEK.md`、`CUE.md`（Cue 审计结论）、`CHANGELOG.md`；认领数据库 A–E 的修订/回写。
- 进展：Cue 审计已出（总体退回补证据/补 SQL 并上报 Mousa）。已在本文件 `DEEPSEEK.md` 第六部分写回 A–E 状态、证据、审计逐条处理与交接；第三部分索引回滚 SQL 方言错误已修正为 Turso/Neon/TiDB 三库分开（Turso/Neon `IF EXISTS`，TiDB 先 `SHOW INDEX` 再 `DROP INDEX idx_mb_created ON materials_backup`）。本轮仅文档回写（commit 见 `git log` 最新 DeepSeek 文档提交），未 push `main` 代码、未执行生产 DDL/写入。待 Mousa 裁决：① `main` 上 `d2bed8d`/`5745d07` 是否 revert 或追认；② 任务 A 计数公开接口是否接受现状或退回补限流；③ 任务 B 导出/任务 C 索引清单/任务 D 授权调用由站主本人执行并留证。

## 6. 上报区（冲突 / 需站主确认）

- 2026-12-27 Cue 上报（详见 CUE.md 第三部分第 3 节）：① `d2bed8d` 未经审计已上线，追认还是回退；② 计数接口缺防刷是否接受或退回补限流；③ 删除接口 `ecf6d43` 是否补审计；④ id=1 标题末尾制表符数据差异；⑤ 凭据是否轮换。Cue 未自行处理，待 Mousa 裁决。
- 2026-12-27 00:20 +0800，DeepSeek 上报：
  1. **已上线程序裁决**：收到派工前 `d2bed8d`/`5745d07` 已 push `main` 并部署（含越界前端 `public/home.js`、`public/admin/*` 与生产 `visit_counter` 表/hits=2）。选项：A 立即 revert `main` 上两提交待 Cue 审计后再合；B 追认已上线版本并让 Cue 对现有代码复审。建议 A（恢复未审不上线状态）；裁决前我冻结，不再 push main/写生产。
  2. **任务 A 计数接口防刷**：Cue 审计指出公开 POST 无限流、公开 GET 未鉴权。选项：1 接受现状追认（计数仅参考、无个人信息）；2 退回补限流。建议 1，若要限流需明确方案（会引入额外状态/表）。
  3. **站主本人事项清单**（我不自行执行）：任务 B 登录 `/admin` 触发导出并留证；任务 D 登录或 `X-Maint-Token` 调 `/api/admin/consistency` 留 JSON；任务 C 控制台跑三库索引清单 SQL 并回贴（补索引 DDL 等审计后执行）；容量面板数值复核；`visit_counter`/`guestbook_archive` DROP 与 id=1 标题制表符差异均需站主确认。
  4. 详情、证据、审计逐条处理与交接见 `docs/DEEPSEEK.md` 第六部分。

## 7. 禁止事项（违反即停）

- 未经审计的代码不 push main（push 即上线）。
- 密钥/连接串/token 不进代码仓库、文档、报告；只进 Cloudflare Pages 环境密钥。
- 删数据、DROP、凭据轮换需站主确认；无确认不删。
- 不放宽 CSP（不加 unsafe-inline/unsafe-eval/外部域名）；JS 放站内 .js 文件，不引外部 CDN/字体。
- 不挂站主真实姓名、学校班级；私藏图不公开。
- 无卡、不付费、不注册需绑卡服务；不新注册数据库；文件本体不进数据库。
- 不碰未开通/需绑卡服务；不重做已完成项。

## Mousa 同步（2026-12-27）
- 分支合并裁决：无 PR；task5-tools/task6-filter 已在 main；audit/deepseek-db 退回不合并。
- 审计中项已修：MAINT_TOKEN 后门删除、visit 限频、导出上限。待站主验收任务7/12 不变。
