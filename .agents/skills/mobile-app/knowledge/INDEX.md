# mobile-app 知识块索引（脚本生成，勿手改）

> 由 `python3 tools/gen_index.py` 生成。禁通读，按主题或关键词定位。
> 共 52 块，其中子目录 11 块。

| 文件 | 主题 | 摘要 | 大小 |
|---|---|---|---|
| `android-security-audit-01-⚠️-核心原则.md` | ⚠️ 核心原则 | — | 1.8KB |
| `android-security-audit-02-快速导航.md` | 快速导航 | — | 776B |
| `android-security-audit-03-📚-参考资源.md` | 📚 参考资源 | 在进行特定模块审计前，必须优先阅读对应的参考指南（resources… | 1.3KB |
| `android-security-audit-04-快速开始-5-分钟产出第一个漏洞.md` | 快速开始（5 分钟产出第一个漏洞） | 反编译产物中优先提取并向用户上报以下内容——这些可能是 APP 后台… | 3.1KB |
| `android-security-audit-05-🔴-一、密钥追踪-→-未授权接口专项-最高优先级.md` | 🔴 一、密钥追踪 → 未授权接口专项（最高优先级） | → 数据泄露/越权，中高危。 | 7.9KB |
| `android-security-audit-06-二、静态分析.md` | 静态分析 | 检查项： | 19.9KB |
| `android-security-audit-07-三、Native-内存安全深挖-IDA-9-5-无头-+-MCP.md` | Native/内存安全深挖（IDA 9.5 无头 + MCP | 再进 IDA 无头枚举导出，把 Java 方法与 native 函数… | 8.0KB |
| `android-security-audit-08-四、动态验证.md` | 动态验证 | 针对导出的 Activity（配置了 Scheme/Host）或 W… | 1.7KB |
| `android-security-audit-09-五、PoC-开发规范.md` | PoC 开发规范 | ├── app/ | 3.3KB |
| `android-security-audit-10-六、忽略清单与分流规则.md` | 忽略清单与分流规则 | 1. ✅ 远程可达的漏洞（无需安装 PoC App） | 2.6KB |
| `android-security-audit-11-七、验证要点.md` | 验证要点 | — | 1.7KB |
| `apk-reversing-01-标准产物-交付标准.md` | 标准产物（交付标准） | — | 967B |
| `apk-reversing-02-一、APK-获取.md` | APK 获取 | — | 511B |
| `apk-reversing-03-二、壳识别-先识别再脱壳.md` | 壳识别（先识别再脱壳） | — | 1.2KB |
| `apk-reversing-04-三、脱壳-核心.md` | 脱壳（核心） | — | 1.1KB |
| `apk-reversing-05-四、反编译与产物还原.md` | 反编译与产物还原 | — | 976B |
| `apk-reversing-06-五、IDA-9-5-无头-+-MCP-环境准备-AI-分析-so-的启动路径.md` | IDA 9.5 无头 + MCP 环境准备（AI 分析 so | 三条全过再开工。任一条失败先修环境，不要降级换工具。 | 5.0KB |
| `apk-reversing-07-六、质量检查-保证-拿全部.md` | 质量检查（保证"拿全部"） | — | 705B |
| `apk-reversing-08-七、验证要点.md` | 验证要点 | — | 348B |
| `apk-reversing-09-八、注意与边界.md` | 注意与边界 | — | 544B |
| `apk-reversing-10-联动.md` | 联动 | — | 672B |
| `asc-fast-hunt-01-出处声明-必须保留.md` | 出处声明（必须保留） | — | 1.1KB |
| `asc-fast-hunt-02-一、环境安装与自检.md` | 环境安装与自检 | — | 1.6KB |
| `asc-fast-hunt-03-二、工具速查.md` | 工具速查 | $ASC/asc findrefs <apk> method <方法… | 8.2KB |
| `asc-fast-hunt-04-三、标准工作流-快筛循环.md` | 标准工作流（快筛循环） | 产出：导出 Activity/Service/Receiver/Pr… | 5.5KB |
| `asc-fast-hunt-05-四、分工矩阵-什么时候用哪个.md` | 分工矩阵（什么时候用哪个） | — | 3.5KB |
| `asc-fast-hunt-06-五、边界与坑-实测记录.md` | 边界与坑（实测记录） | 1. Python ≥ 3.10：3.9 会在原子分组处直接挂。3.… | 3.1KB |
| `asc-fast-hunt-07-六、证据纪律-防幻觉-强制.md` | 证据纪律（防幻觉，强制） | — | 1.6KB |
| `asc-fast-hunt-08-七、验证要点.md` | 验证要点 | — | 813B |
| `asc-fast-hunt-09-联动.md` | 联动 | — | 1013B |
| `miniprogram-security-01-快速开始-5-分钟出第一个接口-凭证.md` | 快速开始（5 分钟出第一个接口/凭证） | grep -rn "wx.request|wx.cloud.call… | 483B |
| `miniprogram-security-02-一、包获取与反编译.md` | 包获取与反编译 | — | 1.3KB |
| `miniprogram-security-03-二、静态审计重点-代码层面.md` | 静态审计重点（代码层面） | — | 1.3KB |
| `miniprogram-security-04-三、场景表-漏洞全景.md` | 场景表（漏洞全景） | — | 1.4KB |
| `miniprogram-security-05-四、微信登录链专项-最经典-先测.md` | 微信登录链专项（最经典，先测） | 1. openid 参数可控（最常出洞）：后端把 openid 当请… | 1.2KB |
| `miniprogram-security-06-五、支付逻辑专项.md` | 支付逻辑专项 | — | 642B |
| `miniprogram-security-07-六、云开发-云函数专项.md` | 云开发/云函数专项 | — | 666B |
| `miniprogram-security-08-七、前端渲染-XSS-专项-web-view-rich-text.md` | 前端渲染 XSS 专项（web-view / rich-te | — | 893B |
| `miniprogram-security-09-八、分享-跳转专项.md` | 分享/跳转专项 | — | 395B |
| `miniprogram-security-10-九、验证要点.md` | 验证要点 | — | 721B |
| `miniprogram-security-11-联动.md` | 联动 | — | 441B |
| `references/IDA95-native-audit.md` | IDA 9.5 无头模式 Native 安全审计手册 | if f: | 24.8KB |
| `resources/Android代码质量和构建设置.md` | Android 代码质量和构建设置 | 学到更多： | 33.3KB |
| `resources/Android加密API.md` | Android 加密 API | 在“移动应用密码学”一章中，我们介绍了一般的密码学最佳实践，并描述了… | 32.9KB |
| `resources/Android反逆向防御.md` | Android 反逆向防御 | } | 85.2KB |
| `resources/Android基础安全测试.md` | Android基础安全测试 | 请注意，Root是有风险的，在继续之前需要弄清三个主要后果。Root… | 80.7KB |
| `resources/Android平台API.md` | Android 平台 API | 如果意图过滤器列出了具有不同子域的多个主机，则每个域上都必须有一个有… | 132.8KB |
| `resources/Android平台概览.md` | Android平台概览 | Android 应用程序由多个高级组件组成。主要组成部分是： | 62.0KB |
| `resources/Android数据存储.md` | Android数据存储 | 加密应该使用经过验证的 SDK 函数来实现。下面描述了在源代码中查找… | 110.0KB |
| `resources/Android本地认证.md` | Android本地认证 | 如果CryptoObject未用作身份验证方法的一部分，则可以使用 … | 21.2KB |
| `resources/Android篡改和逆向工程.md` | Android篡改和逆向工程 | ] | 163.3KB |
| `resources/Android网络通讯.md` | Android网络通讯 | 以 Android 7.0（API 级别 24）或更高版本为目标的应… | 38.9KB |
