---
name: web-deser-xxe
description: 反序列化/XXE/原型污染/JNDI/XSLT/EL/沙箱脚本注入专项。当出现 XML/SOAP/序列化对象/JSON 深合并/yaml.load/不可信反序列化入口时调用。
---

# web-deser-xxe — 反序列化/XXE/原型污染/JNDI/XSLT/EL/沙箱脚本注入专项

## 何时调用

- XML 导入/SOAP/Office/Excel 解析
- Java/PHP/Python/.NET 反序列化
- JSON 深合并/`__proto__`/原型污染
- JNDI/LDAP/EL/XSLT 表达式
- sandbox 脚本（Groovy/JS）

## 30 秒分诊

1. 确认数据格式与解析库（报错栈/响应头/JS 特征）
2. 先打 XXE（最简单）：外部实体读文件
3. 反序列化：找 gadget 链与白名单边界
4. 原型污染：找 merge/set 的可控路径

## 首枪顺序

- XXE：`<!ENTITY x SYSTEM "file:///etc/passwd">` → 回显字段
- XXE 被 WAF 拦 → UTF-16/BOM、参数实体、SVG/Office 包装
- Java 反序列化：ysoserial gadget / TemplatesImpl / SignedObject
- PHP：phar 反序列化 + 文件操作触发；Python：pickle `__reduce__`
- 原型污染：`__proto__`/`constructor.prototype` 污染配置/模板
- JNDI：`${jndi:ldap://...}` 打 log4j 类
- 表达式/模板：SpEL `T(java.lang.Runtime)`、EL `${...}`、XSLT 扩展函数
- 沙箱脚本（Groovy/JS）：逃逸后命令执行（见 ai-agent）

## 知识库索引

> 全量索引 `knowledge/INDEX.md`（脚本生成，12 块，含主题与体积）。按主题定位，禁通读。

## 相关

- `web-injection` / `ai-agent` / `source-audit`

