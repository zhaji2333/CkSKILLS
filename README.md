# CK-Skills

> 面向 SRC 漏洞挖掘的 Agent 提示词工程与技能知识体系——以 Claude Code / DeepSeek Harness / OMP / Pi 等通用 Agent 框架为运行时，通过系统级提示词（AGENTS.md）+ 18 个专项技能知识库（Skills），让通用 Agent 在垂直安全领域达到专家级表现。

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Skills](https://img.shields.io/badge/Skills-18-green.svg)](.agents/skills)
[![v2.2](https://img.shields.io/badge/v2.2-blue.svg)](https://github.com/zhaji2333/CkSKILLS/releases/tag/v2.2)

**语言：** **中文** · [English](README_EN.md)

## 📌 项目简介

🎉**使用本项目SKILL的渗透智能体平台[Flotilla](https://github.com/zhaji2333/Flotilla)，在火山智能体安全攻防挑战赛红队赛道初赛获奖**🎉<br>
**使用本项目SKILL的渗透智能体平台Fxxk_AnFu_Agent，在TsecBench v1测评中也取得一定成绩**
<br>[![TSecBench 智能体评测结果](https://tsecbench.zc.tencent.com/api/v1/public-results/agent/1842/live-7a1cb4e3b386fd0532063bd9/badge.svg)](https://tsecbench.zc.tencent.com/verify/agent/1842/live-7a1cb4e3b386fd0532063bd9)<br>
针对通用 Agent 在垂直安全领域的三大痛点：

- 方法论散、覆盖不全
- 浅尝辄止、不按专家流程执行
- 业务逻辑 / 越权 / WAF 绕过等经验型漏洞难以自动化

## 🚀 快速使用

把下面这段提示词整段复制，粘贴给你的 Agent（不同框架会自动适配各自的技能加载规范），Agent 会替你完成**下载 → 安装 → 加载 → 自检**：

```
我将用你进行 SRC 漏洞挖掘。请立即按以下步骤执行：

1. 下载并安装这个SKILLS https://github.com/zhaji2333/CkSKILLS.git
2. 加载：确认 AGENTS.md 已作为系统提示词生效、技能路由表可用
3. 自检：列出已安装的全部专项技能清单，确认各自的触发描述可被识别
4. 报告：输出「技能库已安装并加载」+ 技能清单，然后等待我提供测试目标

之后我会直接给出目标域名 / APK / 源码，你按 AGENTS.md 路由表自动调用对应技能深度挖掘。
```

手动安装：`git clone` 本仓库，把 `AGENTS.md` 与 `.agents/` 放入工作目录，重启 Agent 即自动加载。

## 🏗 架构设计

```
┌─────────────────────────────────────────────────────┐
│  Agent 运行时   Claude Code / DeepSeek Harness / OMP / Pi     │
├─────────────────────────────────────────────────────┤
│  常驻层         AGENTS.md（4.4KB）                          │
│                 身份 / 铁律 / 开局动作，每轮必进上下文        │
├─────────────────────────────────────────────────────┤
│  纪律层         rules/（12 篇，按需读）                      │
│                 路由 / 最小伤害 / 证据交付 / 多 Agent 回灌    │
├─────────────────────────────────────────────────────┤
│  技能层         .agents/skills/（18 个技能包）               │
│                 SKILL.md 短入口 + knowledge/ 小块按需加载    │
├─────────────────────────────────────────────────────┤
│  数据层         kb/（按需切片）                              │
│                 664 CVE / 237 字典 / 69 载荷，先查 INDEX     │
├─────────────────────────────────────────────────────┤
│  状态层         hunts/<目标>/CLUEBOARD.md                    │
│                 单目标线索板，跨轮工作记忆                    │
└─────────────────────────────────────────────────────┘
  tools/ 机械闸：layer_audit（层体检）· gen_index（索引）
                 clueboard_sync_check（多 Agent 合板）
```

- **薄常驻层**：每轮只进铁律，细节按需加载。v2.2 的主题是**做减法**——拆掉开场决策树与重复路由，把能脚本查的约束交给脚本，避免用固定流程限制模型的判断力。
- **路由**：`rules/70-routing.md` 是唯一触发表（题型 → 技能包），不确定时先走 `ck-router`。
- **多 Agent**：线索板只由 Lead 写，子代理收工交 `dig/<角色>/SYNC.md` 回灌块，脚本机械合板。

## 📚 Skills 列表（v2.2 · 18 个）

| 技能包 | 覆盖范围 |
|---|---|
| `ck-router` | 总入口：分诊、战法索引、线索板、失败换层 |
| `web-recon` | 资产 / JS / 接口发现、未授权路径、密钥还原 |
| `web-auth-access` | 认证 / 会话 / JWT / 验证码 / 越权（IDOR）/ 前端权限绕过 |
| `web-injection` | SQL / NoSQL / 命令 / SSTI / 表达式注入与参数 fuzz |
| `web-file-path` | 文件上传 / 下载 / 导入导出 / 预览 / 路径穿越 / 任意读写 |
| `web-ssrf-render` | SSRF / 内网 / 云元数据 / 服务端无头浏览器渲染 |
| `web-xss-frontend` | XSS / CSRF / Clickjacking / Markdown 渲染 |
| `web-api-protocol` | REST / GraphQL / gRPC / WebSocket / 网关 / HTTP 走私 / 缓存 |
| `web-logic-race` | 业务逻辑与并发竞态 |
| `web-deser-xxe` | 反序列化 / XXE / 原型污染 / JNDI / XSLT / EL / 沙箱脚本注入 |
| `web-waf-bypass` | WAF / 过滤 / 检测绕过与失败升级 |
| `cloud-infra` | 云 / 容器 / 中间件 / 运维面板 / 供应链 |
| `ai-agent` | AI / LLM / Agent / Chatbot / RAG / 沙箱 / 代码执行 |
| `binary-re` | 二进制 / 固件 / ELF / PE / 内存破坏逆向 / 桌面客户端（安装目录、协议、回环端口、CDP） |
| `mobile-app` | Android / APK / 小程序 / 移动端逆向与组件安全 |
| `internal-network` | 内网/域：域侦察、Kerberos、委派/ACL/ADCS、NTLM 中继、横向移动、隧道多跳、后渗透、持久化 |
| `kb-security-data` | 结构化数据检索：CVE / 影响版本 / PoC、字典、载荷（数据在 `kb/`，先查 INDEX） |
| `source-audit` | 白盒代码审计与反编译产物审计 |

## 🤝 贡献

欢迎 Issue / PR。新增或修改技能：

1. 按「短 `SKILL.md` 入口 + `knowledge/` 小块」编写；解释类单块 ≤12KB，查表类禁通读
2. 在 `rules/70-routing.md` 注册触发路由
3. 文件增删后跑 `python3 tools/gen_index.py --apply` 重建索引
4. 提交前 `python3 tools/layer_audit.py --gate` 全绿

## ⚠️ 免责声明

本项目仅用于**授权安全测试、安全研究与教学**。使用者需遵守所在国家/地区的法律法规，在获得目标所有者明确书面授权的前提下使用。禁止用于任何非法用途。使用者自行承担因不当使用产生的一切法律责任。

## 📄 License

[MIT](LICENSE)
