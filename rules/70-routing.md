# rules/70 — 题型路由（触发 → 技能包）

> 唯一真源，其它文档不再复制本表。
> 选包前先写「本目标自己给出的 3 条异常」。表用来查覆盖率，不当全集。
> 跨域加辅包不设硬上限，但每加一个写一句跨域假设。只有功能名、零接口路径时先以 `web-recon` 为主包拿接口，再切业务包。

## 一、触发路由表

| 触发信号 | 主包 | 辅包 |
|---|---|---|
| 参数拼 SQL / 排序筛选 / JSON 查询 / 命令执行点 / 模板渲染 | `web-injection` | `web-waf-bypass` |
| 登录/注册/找回密码/验证码/OAuth/JWT/2FA/角色参数/IDOR/前端权限 | `web-auth-access` | `web-recon` |
| 上传/下载/导出/导入/预览/压缩包/路径穿越/任意读写 | `web-file-path` | `web-injection` |
| URL 抓取/代理/回调/图片预览/网页截图/PDF 渲染/云元数据 | `web-ssrf-render` | `cloud-infra` |
| 评论/富文本/搜索回显/Markdown 渲染/跳转页/postMessage/CORS/CSRF | `web-xss-frontend` | `web-api-protocol` |
| REST/GraphQL/gRPC/WebSocket/Swagger/网关/HTTP 走私/缓存/Header | `web-api-protocol` | `web-recon` |
| 支付/订单/退款/优惠券/积分/库存/审批/并发重放/状态机 | `web-logic-race` | `web-auth-access` |
| XML/SOAP/序列化数据/yaml/JSON 深合并/JNDI/表达式/原型污染 | `web-deser-xxe` | `web-injection` |
| 新目标/找接口/JS 分析/子域名/未授权路径/密钥还原 | `web-recon` | `web-auth-access` |
| payload 被拦/403/WAF/过滤器/检测规避 | `web-waf-bypass` | 当前题型包 |
| 云资产/对象存储/K8s/运维面板/中间件/CI-CD/供应链 | `cloud-infra` | `web-ssrf-render` |
| 内网/域/AD/Kerberos/委派/ACL/ADCS/横向/隧道/后渗透 | `internal-network` | `web-auth-access` |
| 查 CVE/影响版本/PoC、取字典、取 payload | `kb-security-data` | 当前题型包 |
| LLM/Chatbot/RAG/AI 助手/Agent/代码解释器/沙箱逃逸/工具执行 | `ai-agent` | `web-auth-access` |
| PE/ELF/固件/SO/驱动/二进制漏洞/逆向/内存破坏 | `binary-re` | `source-audit` |
| 桌面客户端/安装目录/自定义协议/本地回环端口/内嵌浏览器（CEF/Electron/WPF/QT/Tauri） | `binary-re` | `web-xss-frontend` |
| APK/Android/预装应用/小程序/移动端逆向 | `mobile-app` | `binary-re` |
| 有源码/反编译产物/代码审计/白盒 | `source-audit` | 对应业务包 |

## 二、路由不命中

30 秒分诊见 `.agents/skills/ck-router/knowledge/进站决策.md`；仍不命中 → 按目标形态就近选包，并在线索板记「路由未命中，按 X 包处理」。
