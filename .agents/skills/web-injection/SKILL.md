---
name: web-injection
description: SQL/NoSQL/命令/SSTI/表达式注入与参数 fuzz 专项。当参数拼接查询、排序筛选、JSON 查询可控、模板渲染、命令执行点、搜索/导出/自动补全接口出现时调用。
---

# web-injection — SQL/NoSQL/命令/SSTI/表达式注入与参数 fuzz 专项

## 何时调用

- 搜索/筛选/排序/分页/导出条件
- JSON 查询条件可控
- 命令拼接（ping/curl/文件名）
- 模板渲染（Jinja2/Twig/Freemarker）
- 表达式（SpEL/OGNL/EL/MVEL）

## 30 秒分诊

1. 先看回包是否随输入变化（错误/长度/时间/total）
2. 构造合法基线 → 单引号/布尔假 → 布尔真（恒真只打一枪）
3. 确认注入类型：报错/布尔/时间/UNION/堆叠
4. WAF 拦截 → 切 web-waf-bypass 的 Level 1–7

## 首枪顺序

- SQLi：`'` 报错 → `AND 1=2/1=1` 布尔 → `SLEEP()` 时间 → UNION 列数对齐
- 登录页恒 500 时优先时间盲注（SLEEP 对比）
- 列表 OR+total：假条件应空，恒真看 total 是否海量且首条是他人数据
- NoSQL：`{"$gt":0}`/`{"$ne":null}`/数组绕过
- 命令注入：`;`被拦换 `$(...)`/反引号/`%0a`/`&`/`||`
- SSTI：`{{7*7}}`→49 后打 `config.__class__.__init__.__globals__`
- 参数名未知：候选 key 一次性塞同一 JSON body / 逐 key 二分
- 固定格式参数：JSON 深合并/类型混淆/数组多值

## 知识库索引

> 全量索引 `knowledge/INDEX.md`（脚本生成，8 块，含主题与体积）。按主题定位，禁通读。

## 相关

- `web-waf-bypass` / `web-deser-xxe` / `web-api-protocol`

