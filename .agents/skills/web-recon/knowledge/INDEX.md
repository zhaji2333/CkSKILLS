# web-recon 知识块索引（脚本生成，勿手改）

> 由 `python3 tools/gen_index.py` 生成。禁通读，按主题或关键词定位。
> 共 24 块，其中子目录 0 块。

| 文件 | 主题 | 摘要 | 大小 |
|---|---|---|---|
| `insecure-scm-test.md` | insecure-scm | 7. 已经进了 Git 产品网页（不是扫 /.git 的阶段）：RE… | 5.2KB |
| `js-reverse-guide.md` | JS 逆向配合接口挖掘指南 | 使用 js-reverse MCP 工具（浏览器已打开目标页面时）： | 5.3KB |
| `recon-js-analysis-01-一、资产测绘与信息收集.md` | 资产测绘与信息收集 | 端口服务：nmap / masscan / 云资产API | 349B |
| `recon-js-analysis-02-二、信息收集要-脏-历史与周边.md` | 信息收集要"脏"（历史与周边） | 必须尝试的信息源： | 849B |
| `recon-js-analysis-03-三、JS-分析方法论-必须吃透再动手.md` | JS 分析方法论（必须吃透再动手） | [JS分析报告] | 4.2KB |
| `recon-js-analysis-04-四、高价值入口点定位.md` | 高价值入口点定位 | — | 441B |
| `recon-js-analysis-05-五、冷门但高价值的漏洞点-攻击面速查.md` | 冷门但高价值的漏洞点（攻击面速查） | — | 1.0KB |
| `recon-js-analysis-06-六、输出与交接.md` | 输出与交接 | 完成本技能后，将提取的接口清单、参数结构、鉴权机制、隐藏功能整理为可… | 1.1KB |
| `recon-methodology-b.md` | recon-and-methodology（续） | 全量模板扫一遍不当进度。只在已知 CVE / 暴露面需要时收窄模板。 | 5.8KB |
| `recon-methodology.md` | recon-and-methodology | size：先小后翻；本种子结果可翻页，不是换种子 | 7.9KB |
| `subdomain-takeover-test.md` | subdomain-takeover | （历史文案里的 CORS bypass：仅作危害链理解；SRC 不单… | 9.6KB |
| `unauth-path-key-hunt-01-与其它技能分工.md` | 与其它技能分工 | 怀疑隐藏未授权 | 893B |
| `unauth-path-key-hunt-02-铁律.md` | 铁律 | 1. 发现阶段禁止把「已登录 Network」当路径出处。截图只作假… | 455B |
| `unauth-path-key-hunt-03-P0-零身份约束.md` | P0 零身份约束 | 口令：截图里的路径 = 假设；公开面复原 = 证据。 | 487B |
| `unauth-path-key-hunt-04-P1-入口地图.md` | P1 入口地图 | 分清四类 Host，标 DNS/IP，不要只盯主域： | 730B |
| `unauth-path-key-hunt-05-P2-响应指纹-禁止-L-跟着-302-再看-body.md` | P2 响应指纹（禁止 `-L` 跟着 302 再看 body | 记录四元组：状态码 / Content-Type / Server … | 1.2KB |
| `unauth-path-key-hunt-06-P3-路径发现五源-并行.md` | P3 路径发现五源（并行） | 优先级从「更像零身份攻击者」到「更脏」。webpack/脏收集操作见… | 1.1KB |
| `unauth-path-key-hunt-07-P4-密钥还原与鉴权证伪.md` | P4 密钥还原与鉴权证伪 | 目标不是解密，是判断密码学有没有替代鉴权。 | 1.3KB |
| `unauth-path-key-hunt-08-P5-字段对齐-空结果最易误判.md` | P5 字段对齐（空结果最易误判） | 1. GET 目标方法 → 吃 405，改 POST | 907B |
| `unauth-path-key-hunt-09-P6-迁域复查.md` | P6 迁域复查 | 旧站下线必须四问： | 461B |
| `unauth-path-key-hunt-10-P7-失败升级.md` | P7 失败升级 | 没到 L4 不准写「无此接口」： | 473B |
| `unauth-path-key-hunt-11-P8-危害落地与输出.md` | P8 危害落地与输出 | — | 702B |
| `unauth-path-key-hunt-12-通用决策句.md` | 通用决策句 | 1. 主站没有，去兄弟域和历史域。 | 690B |
| `unauth-path-key-hunt-13-修复-未授权接口.md` | 修复（未授权接口） | — | 494B |
