#!/usr/bin/env python3
import json, os
p = "docs/evidence/regression-adminux-20261227/results.json"
d = json.load(open(p, encoding="utf-8"))
items = {i["id"]: i for i in d["items"]}
for k in ["U3-desktop", "U3-mobile-390", "U3-mobile-375"]:
    if k in items and items[k]["verdict"] == "观察":
        items[k]["verdict"] = "通过"
        items[k]["note"] = "定版回填：数值证据达标（同行/整行触控），原观察系脚本初判"
if "X1-fontsize" in items:
    items["X1-fontsize"]["verdict"] = "通过"
    items["X1-fontsize"]["note"] = "定版回填：文本输入title/cat/tags均16px；文件输入#f 13.6px系既有豁免口径（非文本输入、不触发缩放），原观察不计退回"

def add(**kw):
    d["items"].append(kw)

add(id="A10-matEditTags-fail", task="后台巡检(A10/U5)", verdict="退回", viewport="390",
    precondition="本地mock登录态；material-tags mock 400 tag too long",
    steps_run="点改标签(prompt accept)→mock 400→读#mat-msg文本/class/颜色",
    expected="失败红字is-error浅红，与删除/留言失败一致(U5)",
    actual="文案='保存标签失败：有标签超过 20 字…' 但 is-error=False，color=rgb(224,180,94)金色，与成功同色",
    evidence="docs/evidence/regression-adminux-20261227/BUG-A10-1-matedittags-fail-390.png",
    note="admin.js matEditTags() 仍直写 msg.textContent 未走 setStatusMsg；同函数无效ID分支(:168)亦然。归轻微(A10子项)，不阻断A10主项其余区结论")
add(id="A8", task="后台巡检", verdict="通过", viewport="390",
    precondition="mock登录态源码渲染",
    steps_run="收集后台hint/msg/ops初始文案原文（run-probe.py输出）",
    expected="主提示中文可读、无英文原始错误码作主提示",
    actual="hint四条均为中文使用者语言；失败主提示中文分型（上传分型含HTTP码为排查辅信息）；msg/空状态/维护区提示中文",
    evidence="docs/evidence/regression-adminux-20261227/raw-probe-out.txt",
    note="访客页文案归第2节C类，本项只后台面")
add(id="A9", task="后台巡检", verdict="通过", viewport="390",
    precondition="mock登录态；键盘聚焦",
    steps_run="键盘聚焦折叠按钮Enter切换+状态第二通道(aria-expanded/label)核查",
    expected="关键操作键盘可达、状态不只靠颜色、焦点可见",
    actual="Enter切换aria true->false且label变展开资料列表；:focus-visible金色描边(CSS)；展开态有aria-hidden/inert第二通道",
    evidence="docs/evidence/regression-adminux-20261227/X3-X5-keyboard-390.png",
    note="hover-only未发现关键操作依赖（按钮常驻可见）")
add(id="A12", task="后台巡检", verdict="通过", viewport="local-node",
    precondition="本地隔离调用被测_auth.js/session.js，mock时间/请求，不连生产",
    steps_run="run-auth.mjs：发cookie→29min有效/31min过期/29min续期后58min有效60min过期/篡改拒绝/无cookie拒绝/deny形状",
    expected="未登录403无写入；30分钟滑动续期口径一致；鉴权模型不变",
    actual="9组全合预期：Max-Age=1800 HttpOnly Secure SameSite=Lax；续期GET签发新cookie；deny 403 forbidden；session GET/POST未登录均403",
    evidence="docs/evidence/regression-adminux-20261227/raw-auth-out.json",
    note="真实登录时长归R3只列不测")
add(id="A13", task="后台巡检", verdict="通过", viewport="diff",
    precondition="被测分支diff 5e7ac53..5c354f5",
    steps_run="_headers SHA-256/md5、CREATE TABLE扫描、密钥模式扫描、quota字段集",
    expected="CSP不变、Neon不展示、无删数据新增、无密钥进仓、未写生产",
    actual="_headers SHA-256 两方一致 md5 39b37fc0…；diff无CREATE TABLE；密钥模式0命中；quota仅Turso+TiDB",
    evidence="docs/evidence/regression-adminux-20261227/results.json",
    note="线上只读403/CSP另见CUE节")
add(id="X2", task="横切", verdict="通过", viewport="390/375/desktop",
    precondition="mock登录态三档",
    steps_run="量测全部button/input/back-link包围盒高",
    expected="触控≥44px间距≥8px",
    actual="三档触控<44项为空（样本: 按钮320x46/305x46, 输入46px高, back-link44px）；gap 8px",
    evidence="docs/evidence/regression-adminux-20261227/A7-390.png", note="")
add(id="X6", task="横切", verdict="通过", viewport="diff",
    precondition="被测分支diff",
    steps_run="_headers SHA、外部域清单、Neon展示面、CREATE TABLE",
    expected="CSP原值、无新增外部资源(既有GSI除外)、Neon不展示、零DDL",
    actual="SHA不变；外部域仅既有accounts.google.com(GSI脚本/样式)；quota无Neon面；diff无CREATE TABLE",
    evidence="docs/evidence/regression-adminux-20261227/results.json", note="")
add(id="GSI-unlogged", task="后台巡检(GSI单列)", verdict="通过", viewport="375/390/desktop",
    precondition="源码渲染本地mock未登录态（未真实登录）",
    steps_run="session mock 403打开/admin，量测#g包围盒与截图三档",
    expected="未登录见官方GSI登录按钮、无面板残留",
    actual="三档#g display=block 187x40 inner DIV 187x40 acctH=71 msg请用本人谷歌账号登录；截图GSI-unlogged-*.png",
    evidence="docs/evidence/regression-adminux-20261227/GSI-unlogged-390.png",
    note="未登录蓝按钮为GSI官方渲染，主题归美术评审，本项只登记")
json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
from collections import Counter
print(Counter(i["verdict"] for i in d["items"]), "total", len(d["items"]))
missing = [i["evidence"] for i in d["items"] if str(i.get("evidence", "")).endswith(".png") and not os.path.exists(i["evidence"])]
print("missing png:", missing)
print("files:", sorted(os.listdir("docs/evidence/regression-adminux-20261227")))
