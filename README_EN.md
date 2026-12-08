# CK-Skills

> An Agent prompt-engineering and skill knowledge system for SRC vulnerability hunting — built on general-purpose Agent frameworks (Claude Code / DeepSeek Harness / OMP / Pi), combining a system-level prompt (AGENTS.md) with 18 specialized skill packages to turn general Agents into domain experts in vertical security.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Skills](https://img.shields.io/badge/Skills-18-green.svg)](.agents/skills)
[![v2.2](https://img.shields.io/badge/v2.2-blue.svg)](https://github.com/zhaji2333/CkSKILLS/releases/tag/v2.2)

**Language:** [中文](README.md) · **English**

## 📌 Introduction

CK-Skills tackles three common failure modes of general-purpose Agents in vertical security work:

- Scattered methodology, incomplete coverage
- Shallow execution that ignores expert workflows
- Experience-driven vulnerabilities (business logic / access control / WAF bypass) that resist automation

## 🚀 Quick Start

Copy the whole prompt below and paste it to your Agent (each framework adapts its own skill-loading rules). The Agent will handle **download → install → load → self-check**:

```
I will use you for SRC vulnerability hunting. Do the following immediately:

1. Download and install this SKILLS repo: https://github.com/zhaji2333/CkSKILLS.git
2. Load: confirm AGENTS.md is active as the system prompt and the skill routing table is available
3. Self-check: list all installed skill packages and confirm their trigger descriptions are recognized
4. Report: output "SKILLS installed and loaded" + the skill list, then wait for my target

After that I will give you a domain / APK / source code, and you route to the right skill package via AGENTS.md and dig deep.
```

Manual install: `git clone` this repo, put `AGENTS.md` and `.agents/` into your working directory, and restart the Agent — everything loads automatically.

## 🏗 Architecture

```
┌─────────────────────────────────────────────────────┐
│  Agent runtime   Claude Code / DeepSeek Harness / OMP / Pi     │
├─────────────────────────────────────────────────────┤
│  Resident layer  AGENTS.md (4.4KB)                          │
│                  identity / iron rules / opening move — every turn │
├─────────────────────────────────────────────────────┤
│  Discipline layer rules/ (12 docs, on demand)                │
│                  routing / minimal harm / evidence / multi-agent sync │
├─────────────────────────────────────────────────────┤
│  Skill layer     .agents/skills/ (18 packages)               │
│                  short SKILL.md entry + knowledge/ blocks on demand │
├─────────────────────────────────────────────────────┤
│  Data layer      kb/ (sliced on demand)                      │
│                  664 CVEs / 237 dicts / 69 payloads — INDEX first │
├─────────────────────────────────────────────────────┤
│  State layer     hunts/<target>/CLUEBOARD.md                 │
│                  per-target clue board, cross-turn working memory │
└─────────────────────────────────────────────────────┘
  tools/ mechanical gates: layer_audit (layer check) · gen_index (index)
                 clueboard_sync_check (multi-agent board sync)
```

- **Thin resident layer**: only iron rules enter every turn; details load on demand. The v2.2 theme is **subtraction** — remove the opening decision tree and duplicate routing, replace prose-enforced rules with script-checkable gates, so fixed menus don't cap the model's judgment.
- **Routing**: `rules/70-routing.md` is the single source of truth (task type → skill package); when unsure, start with `ck-router`.
- **Multi-Agent**: the clue board is written only by the Lead; teammates hand back a `dig/<role>/SYNC.md` block, and a script mechanically merges boards.

## 📚 Skills (v2.2 · 18 packages)

| Package | Coverage |
|---|---|
| `ck-router` | Entry point: triage, tactic index, clue board, failover |
| `web-recon` | Asset / JS / endpoint discovery, unauthenticated paths, secret recovery |
| `web-auth-access` | Auth / session / JWT / captcha / IDOR / frontend authorization bypass |
| `web-injection` | SQL / NoSQL / command / SSTI / expression injection, parameter fuzzing |
| `web-file-path` | File upload / download / import-export / preview / path traversal / arbitrary read-write |
| `web-ssrf-render` | SSRF / intranet / cloud metadata / server-side headless rendering |
| `web-xss-frontend` | XSS / CSRF / Clickjacking / Markdown rendering |
| `web-api-protocol` | REST / GraphQL / gRPC / WebSocket / gateways / HTTP smuggling / caching |
| `web-logic-race` | Business logic & concurrency races |
| `web-deser-xxe` | Deserialization / XXE / prototype pollution / JNDI / XSLT / EL / sandbox script injection |
| `web-waf-bypass` | WAF / filter / detection bypass & escalation on failure |
| `cloud-infra` | Cloud / containers / middleware / ops panels / supply chain |
| `ai-agent` | AI / LLM / Agent / Chatbot / RAG / sandboxes / code execution |
| `binary-re` | Binary / firmware / ELF / PE / memory-corruption RE / desktop clients (install dirs, protocols, loopback ports, CDP) |
| `mobile-app` | Android / APK / mini-programs / mobile RE & component security |
| `internal-network` | AD & intranet: domain recon, Kerberos, delegation/ACL/ADCS, NTLM relay, lateral movement, multi-hop tunneling, post-exploitation, persistence |
| `kb-security-data` | Structured data lookup: CVEs / affected versions / PoCs, dicts, payloads (data in `kb/`, INDEX first) |
| `source-audit` | White-box code audit & decompiled-artifact audit |

## 🤝 Contributing

Issues and PRs welcome. To add or change a skill:

1. Write a short `SKILL.md` entry + `knowledge/` blocks; explanatory blocks ≤12KB, lookup tables are grep-only (never read whole)
2. Register the trigger route in `rules/70-routing.md`
3. After adding/removing files, run `python3 tools/gen_index.py --apply` to rebuild indexes
4. Before submitting, `python3 tools/layer_audit.py --gate` must pass

## ⚠️ Disclaimer

This project is for **authorized security testing, security research, and education** only. Users must comply with applicable laws and regulations and obtain explicit written authorization from the target owner before any testing. Any illegal use is strictly prohibited. Users bear full legal responsibility for misuse.

## 📄 License

[MIT](LICENSE)
