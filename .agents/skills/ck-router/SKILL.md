---
name: ck-router
description: 安全测试/漏洞挖掘总入口与路由技能。凡涉及授权渗透测试、SRC、红队评估、漏洞挖掘、代码审计、二进制/移动/云/AI/内网安全评估任务，或需要战法索引、首枪选择、失败换层、线索板、报告规范时先调用本技能。
---

# ck-router — 安全任务总入口（分诊 + 战法索引 + 线索板）

> 第一站：先写异常，再按 `../../../rules/70-routing.md` 选包（唯一路由真源，本技能不重复表），读首枪索引，卡住换层，结果写线索板。

## 开局动作

1. 先写「本目标自己给出的 3 条异常」：回包、路径、参数、业务规则里不对劲的地方；
2. 读线索板（有目标时）或 `knowledge/进站决策.md`（新目标）；没有任务根先按 `../../../rules/65-task-dir.md` 建；
3. 按 `../../../rules/70-routing.md` 选 1 个主包；跨域加辅包不设硬上限，每个辅包写一句跨域假设；
4. 按 `knowledge/INDEX.md` 选战法索引，读它表格的前 3 行数据当首枪。表只用来查覆盖率，不当全集；
5. 同层无果按 `knowledge/失败升级.md` 换层（不设固定次数，L8 允许自造）；
6. 结果写线索板（`../../../rules/60-scope-iteration.md`，模板 `../../../templates/CLUEBOARD.template.md`）；
7. 写 CVE/版本/PoC、取字典或 payload → 先查 `kb/` 的 INDEX（`../../../rules/55-kb-usage.md`）。

## 能力缺口 → 读哪块

先打哪/类型扫全/参数不漏 → `knowledge/挖什么矩阵.md`；范围与迭代 → `knowledge/范围与迭代-种子闭环.md`；索引维护 → `knowledge/线索表与迭代落盘.md`；嗅觉与心法（摘要 `../../../rules/15-hunting-mindset.md`）→ `knowledge/挖掘心法详解.md`。

## 知识库索引

> 全量索引 `knowledge/INDEX.md`（脚本生成，15 块，含主题与体积）。按主题定位，禁通读。

## 相关

同目录另有 `internal-network`（内网/域）与 `cloud-infra`（云/容器）两个包，跨域题按 rules/70 加为辅包。
