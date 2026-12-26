# docs 索引（sleepywhale / tools-hub）

> 多 Agent 合作的文档入口。开工先读 AGENT-COLLABORATION，再读自己那份派工命令。

## 阅读顺序

1. **AGENT-COLLABORATION.md** — 唯一协调入口：分工、指挥链、任务看板、签到/进展区。进展写回这里。
2. **派工-Cue-20261226.md** — Cue（前端 + 审计下游）的命令。
3. **派工-DeepSeek-20261226.md** — DeepSeek（数据库）的命令。
4. 对应任务书（细节）：sleepywhale-Cue任务书-20261226.md / sleepywhale-DeepSeek数据库任务书-20261226.md。

## 现行文档

| 文件 | 用途 | 维护者 |
|---|---|---|
| AGENT-COLLABORATION.md | 合作协议 + 任务看板 + 进展写回 | Mousa 总控，三方写回 |
| 派工-Cue-20261226.md | Cue 派工命令 | Mousa |
| 派工-DeepSeek-20261226.md | DeepSeek 派工命令 | Mousa |
| sleepywhale-Cue任务书-20261226.md | Cue 任务细节与验收 | Mousa |
| sleepywhale-DeepSeek数据库任务书-20261226.md | 数据库建表任务 A–E 细节 | Mousa |
| db-indexes.md | 三库索引检查与补索引 SQL | DeepSeek |
| db-capacity.md | 容量预警线与 35 天复查 | DeepSeek |
| guestbook-schema.sql | 留言板表结构（Turso） | Cue |
| guestbook-archive-schema.sql | 留言归档表结构（TiDB） | DeepSeek |
| visit-counter-schema.sql | 访问计数表结构（Turso） | DeepSeek |
| cue-report-to-muse-20261227.md | Cue 上报：进度/问题/审计结论 | Cue |

## archive/（过期/重复，只读存档，勿按此执行）

| 文件 | 归档原因 |
|---|---|
| muse-handoff-20261226.md | Cue 早期交接，已被 AGENT-COLLABORATION + 派工命令取代 |
| db-index-capacity-20261226.md | 与 db-indexes.md + db-capacity.md 内容重复合并版 |

## 规则

- 新文档先想清楚是否与现行重复；重复就更新现行，不新建。
- 过期文档移 archive/ 并在本索引登记原因，不直接删除。
- 密钥、连接串、真实姓名永不进任何文档。
