# docs 索引

只留 4 份核心文档，开工先读第 1 份，再读自己那份：

1. [AGENT-COLLABORATION.md](AGENT-COLLABORATION.md) — 合作总入口：分工、指挥链、任务看板、写回协议
2. [CUE.md](CUE.md) — Cue：前端代码 + 审计下游（派工/任务书/上报合并）
3. [DEEPSEEK.md](DEEPSEEK.md) — DeepSeek：数据库处理（派工/任务书/索引/容量/schema 合并）
4. [CHANGELOG.md](CHANGELOG.md) — 改动文档：历次改动记录

旧文档在 [archive/](archive/)，只查不改。新内容写回对应核心文档，不新建 MD。

## 私有搜索凭证转发（控制台）

主站控制台通过服务端转发管理私有搜索凭证，老板已谷歌登录即可操作，无需再抄站长口令；服务器仍只存哈希，列表不显示 token 原文、不显示完整哈希，丢了就换发新密钥。

- 接口（均须已登录，未登录返回 403）：
  - `GET /api/private-search/credentials` — 凭证列表（脱敏：tail 尾号、备注、到期、状态）
  - `POST /api/private-search/credentials` — 签发新凭证（响应含新 token 明文，仅此一次）
  - `POST /api/private-search/credentials/{id}/revoke` — 吊销
  - `POST /api/private-search/credentials/{id}/renew` — 续期
  - `POST /api/private-search/credentials/{id}/rotate` — 换发新密钥（吊销旧的并签发新的，新 token 仅此一次）
- 服务端从环境变量 `PRIVATE_ADMIN_TOKEN` 取站长口令，注入 `X-Admin-Token` 头转发到上游 `https://deepsleep.go.altare.global/private-search/api/admin/...`；口令绝不下发前端、不入仓、不写日志。主站需在 Cloudflare 面板新增该环境变量（变量名 `PRIVATE_ADMIN_TOKEN`，值由老板/Mousa 自填，不要写进仓库）；代码里缺失时接口返回 503 提示未配置，上游不可达返回 502。
- 代码位置：`functions/api/private-search/_forward.js`（共用转发/登录校验/脱敏）、`functions/api/private-search/credentials/index.js`（列表/签发）、`functions/api/private-search/credentials/[id].js`（吊销/续期/换发）。`public/_headers` 未改动。
