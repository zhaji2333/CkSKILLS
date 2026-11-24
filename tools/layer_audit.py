#!/usr/bin/env python3
"""层体检：把 docs/优化方案-v3.md 的七个数变成一条命令。

用法
  python3 tools/layer_audit.py            报告模式，退出码恒 0
  python3 tools/layer_audit.py --gate     只对已入闸指标判失败（GATED）
  python3 tools/layer_audit.py --gate-all 全部指标判失败（P7 终态，也用于自测）
  python3 tools/layer_audit.py --json     机器可读

入闸规则：某指标达标后，把它的编号写进 GATED。之后它退步，--gate 就非零退出。
今天只有 P0 落地，GATED 为空，所以 --gate 恒绿；这是故意的，验收项见方案 P0。
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------- 入闸清单
# 达标一个加一个。顺序与 docs/优化方案-v3.md §0 一致。
GATED: set[str] = {"M1", "M2", "M3", "M4", "M5", "M6"}

# ---------------------------------------------------------------- 指标定义
M1_TARGET, M1_FAIL = 11000, 12000      # 会话固定开销
M2_TARGET, M2_FAIL = 17500, 18500      # 首枪总开销
M3_TARGET = 100.0                      # 顶层索引覆盖 %
M4_TARGET, M4_FAIL = 0, 40             # 导航碎片文件数
M5_TARGET = 1                          # 路由表副本数
M6_TARGET = 0                          # 无 check: 的「必须」
M7_TARGET = 1.0                        # 目录结构合规率

CN_IMPERATIVE = re.compile("必须|禁止|不许|不得|一律")
# 这些文件整篇是判断层，逐条配 check 不现实；豁免理由必须写清，M6 打印出来
ALLOW_FILES = {
    "10-anti-refusal.md": "反误拒是策略层，机器只能判输出是否误拒，不能逐条机检",
    "20-min-harm.md": "破坏性动作的现场判断，需人审授权语境",
    "40-evidence-report.md": "证据与定级是判断闸，脚本判不了（方案 §3 明确不动）",
}
FRAGMENT = re.compile(r"-(?:p|q|r)\d+(?:-(?:p|q|r)\d+)*(?:-[a-z])?\.md$")
ROUTE_ROW = re.compile(
    r"^\|[^|\n]*\|[^|\n]*`(?:web-[a-z-]+|binary-re|mobile-app|cloud-infra|ai-agent"
    r"|internal-network|source-audit|kb-security-data)`",
    re.M,
)
EMBEDDED_MAP = re.compile(r"^\s*-\s+[^\n]+→\s*`(?:web-[a-z-]+|binary-re|mobile-app|cloud-infra"
                          r"|ai-agent|internal-network|source-audit|kb-security-data)`", re.M)
DEAD_LINK = re.compile(r"`([^`\n]+?\.md)`")
HUNT_ITEMS = ["README.md", "资产", "js", "报告", "dig", "CLUEBOARD.md", "raw"]


def size(rel: str) -> int:
    p = ROOT / rel
    return p.stat().st_size if p.is_file() else 0


def text(rel: str) -> str:
    p = ROOT / rel
    try:
        return p.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def md_files(*subdirs: str, skip=(".git", "hunts", "kb", "node_modules")):
    out = []
    for sub in subdirs:
        base = ROOT / sub
        if not base.is_dir():
            continue
        for p in base.rglob("*.md"):
            rel = p.relative_to(ROOT).as_posix()
            if any(rel.startswith(s + "/") for s in skip):
                continue
            out.append(rel)
    return sorted(set(out))


# ---------------------------------------------------------------- M1 / M2
FIXED = [
    "AGENTS.md",
    "rules/70-routing.md",
    ".agents/skills/ck-router/SKILL.md",
    ".agents/skills/ck-router/knowledge/进站决策.md",
]
# M2 用固定参考路径，保证跨版本可比：web 包里体量居中、索引 03 是全库中位。
M2_REF = [
    ".agents/skills/web-injection/SKILL.md",
    ".agents/skills/ck-router/knowledge/战法索引-03-注入与协议.md",
]


def m1() -> tuple[int, list[tuple[str, int]]]:
    parts = [(p, size(p)) for p in FIXED]
    return sum(s for _, s in parts), parts


def m2(m1_value: int) -> tuple[int, list[tuple[str, int]]]:
    parts = [(p, size(p)) for p in M2_REF]
    return m1_value + sum(s for _, s in parts), parts


# ---------------------------------------------------------------- M3 覆盖
def m3() -> dict:
    rows, total, indexed, subdir_files = [], 0, 0, 0
    for sk in sorted((ROOT / ".agents/skills").glob("*/SKILL.md")):
        kn = sk.parent / "knowledge"
        if not kn.is_dir():
            continue
        blocks = sorted(p.name for p in kn.glob("*.md") if p.name != "INDEX.md")
        body = sk.read_text(encoding="utf-8", errors="replace")
        idx = kn / "INDEX.md"
        idx_body = idx.read_text(encoding="utf-8", errors="replace") if idx.exists() else ""
        hit = [b for b in blocks if b in body or (idx_body and b in idx_body)]
        subdir_files += sum(1 for _ in kn.rglob("*.md")) - len(blocks) - (1 if idx.exists() else 0)
        total += len(blocks)
        indexed += len(hit)
        rows.append({
            "skill": sk.parent.name,
            "blocks": len(blocks),
            "indexed": len(hit),
            "missing": [b for b in blocks if b not in hit][:5],
        })
    pct = round(100.0 * indexed / total, 1) if total else 0.0
    return {"pct": pct, "total": total, "indexed": indexed,
            "subdir_files": subdir_files, "rows": rows}


# ---------------------------------------------------------------- M4 碎片
def m4() -> dict:
    frags = []
    for d in (ROOT / ".agents/skills").glob("*/knowledge"):
        for p in d.rglob("*.md"):
            if FRAGMENT.search(p.name):
                frags.append((p, p.stat().st_size))
    families = {}
    for p, s in frags:
        fam = (p.parent, FRAGMENT.sub("", p.name))
        families[fam] = families.get(fam, 0) + 1
    nested = [p.name for p, _ in frags if re.search(r"-r\d+\.md$", p.name)]
    return {
        "files": len(frags),
        "families": len(families),
        "nested": len(nested),
        "under_1k": sum(1 for _, s in frags if s < 1024),
        "bytes": sum(s for _, s in frags),
        "top": sorted(((c, k[1]) for k, c in families.items()), reverse=True)[:5],
    }


# ---------------------------------------------------------------- M5 路由副本
def m5() -> dict:
    copies, embedded = [], []
    for rel in md_files(".", "docs", "rules", ".agents"):
        body = text(rel)
        rows = len(ROUTE_ROW.findall(body))
        if rows >= 6:
            copies.append({"file": rel, "rows": rows, "bytes": size(rel)})
        if len(EMBEDDED_MAP.findall(body)) >= 3:
            embedded.append({"file": rel, "lines": len(EMBEDDED_MAP.findall(body))})
    return {"copies": copies, "count": len(copies), "embedded": embedded}


# ---------------------------------------------------------------- M6 不可验的必须
def m6() -> dict:
    rows, total = [], 0
    skipped = []
    for rel in sorted((ROOT / "rules").glob("*.md")):
        if rel.name in ALLOW_FILES:
            skipped.append({"file": rel.name, "reason": ALLOW_FILES[rel.name]})
            continue
        lines = rel.read_text(encoding="utf-8", errors="replace").splitlines()
        count, misses = 0, []
        for ln, line in enumerate(lines, 1):
            if line.lstrip().startswith("#"):
                continue
            nxt = lines[ln].strip() if ln < len(lines) else ""
            if line.lstrip().startswith("|") and re.fullmatch(r"\|[\s:|-]+\|", nxt):
                continue  # 表格表头
            hits = len(CN_IMPERATIVE.findall(line))
            if not hits or "check:" in line or "allow-unverifiable" in line:
                continue
            count += hits
            misses.append(ln)
        if count:
            rows.append({"file": rel.name, "count": count, "lines": misses[:5]})
        total += count
    return {"count": total, "rows": rows, "exempt_files": skipped}


# ---------------------------------------------------------------- M7 结构合规
def m7() -> dict:
    hunts = ROOT / "hunts"
    dirs = sorted(p for p in hunts.glob("*") if p.is_dir()) if hunts.is_dir() else []
    rows = []
    for d in dirs:
        missing = [x for x in HUNT_ITEMS if not (d / x).exists()]
        stray = [str(p.relative_to(d)) for p in (d / "资产").rglob("*.js")] if (d / "资产").is_dir() else []
        rows.append({"hunt": d.name, "missing": missing, "stray_js": stray[:3],
                     "ok": not missing and not stray})
    ok = sum(1 for r in rows if r["ok"])
    return {"total": len(rows), "ok": ok,
            "rate": round(ok / len(rows), 2) if rows else None, "rows": rows}


# ---------------------------------------------------------------- 死链（仅信息）
def dead_links() -> dict:
    bad = []
    # 历史记录与方案文档里提到的已删文件不算断链
    skip = {"docs/CHANGELOG.md", "docs/优化方案-v3.md"}
    for rel in md_files(".", "docs", "rules", ".agents", "templates"):
        if rel in skip:
            continue
        base = (ROOT / rel).parent
        for ref in set(DEAD_LINK.findall(text(rel))):
            if not ref or ref.startswith(("http", "mailto", "@")):
                continue
            if "<" in ref or "*" in ref or "/" not in ref or "YYYYMMDD" in ref:
                # 树状图/占位符：<目标>、dig/<角色>/SYNC.md、裸文件名
                continue
            cands = [
                (base / ref).resolve(),
                (ROOT / ".agents/skills" / ref).resolve(),
                (ROOT / ref).resolve(),
            ]
            if not any(c.exists() for c in cands):
                bad.append({"file": rel, "ref": ref})
    return {"count": len(bad), "sample": bad[:5]}


# ---------------------------------------------------------------- 输出
def fmt(n: int) -> str:
    return f"{n:,}"


def status(ok: bool, gated: bool, inconclusive: bool = False) -> str:
    if inconclusive:
        return "不可判定"
    if ok:
        return "OK"
    return "入闸失败" if gated else "仅报告"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="层体检（七指标 + 死链信息）")
    ap.add_argument("--gate", action="store_true", help="只对已入闸指标判失败")
    ap.add_argument("--gate-all", action="store_true", help="全部指标判失败")
    ap.add_argument("--json", action="store_true", help="机器可读输出")
    args = ap.parse_args(argv)

    m1v, m1parts = m1()
    m2v, m2parts = m2(m1v)
    c = m3()
    f = m4()
    r = m5()
    im = m6()
    s = m7()
    dl = dead_links()

    metrics = [
        {"id": "M1", "name": "会话固定开销", "value": m1v, "unit": "B",
         "target": M1_TARGET, "fail": M1_FAIL, "ok": m1v <= M1_TARGET,
         "note": f"失败线 {fmt(M1_FAIL)}"},
        {"id": "M2", "name": "首枪总开销", "value": m2v, "unit": "B",
         "target": M2_TARGET, "fail": M2_FAIL, "ok": m2v <= M2_TARGET,
         "note": "参考路径 web-injection + 战法索引-03"},
        {"id": "M3", "name": "顶层索引覆盖", "value": c["pct"], "unit": "%",
         "target": M3_TARGET, "fail": 95.0, "ok": c["pct"] >= M3_TARGET,
         "note": f"{c['indexed']}/{c['total']} 块可发现（SKILL.md 或 knowledge/INDEX.md）；子目录另 {c['subdir_files']} 块"},
        {"id": "M4", "name": "导航碎片", "value": f["files"], "unit": "文件",
         "target": M4_TARGET, "fail": M4_FAIL, "ok": f["files"] <= M4_TARGET,
         "note": f"{f['families']} 族，{f['nested']} 个两层嵌套，{f['under_1k']} 个 <1KB"},
        {"id": "M5", "name": "路由表副本", "value": r["count"], "unit": "处",
         "target": M5_TARGET, "fail": 1, "ok": r["count"] <= M5_TARGET,
         "note": f"内嵌列表映射 {len(r['embedded'])} 处"},
        {"id": "M6", "name": "无 check 的必须", "value": im["count"], "unit": "处",
         "target": M6_TARGET, "fail": 0, "ok": im["count"] <= M6_TARGET,
         "note": "rules/*.md 内含必须/禁止但同行无 check: 的数量"},
        {"id": "M7", "name": "目录结构合规", "value": s["rate"], "unit": "率",
         "target": "100%", "fail": 0.99, "ok": s["rate"] is None or s["rate"] >= M7_TARGET,
         "inconclusive": s["total"] == 0,
         "note": "无任务时不可判定" if s["total"] == 0 else f"{s['ok']}/{s['total']} 任务合规（含 资产/ 无 .js）"},
    ]

    for m in metrics:
        m["gated"] = args.gate_all or (args.gate and m["id"] in GATED)
        m["status"] = status(m["ok"], m["gated"], m.get("inconclusive", False))

    if args.json:
        print(json.dumps({
            "root": str(ROOT),
            "gated": sorted(GATED),
            "gate_all": args.gate_all,
            "metrics": metrics,
            "detail": {"m1_parts": m1parts, "m2_parts": m2parts, "coverage": c,
                       "fragments": f, "routing": r, "imperatives": im,
                       "structure": s, "dead_links": dl},
        }, ensure_ascii=False, indent=1))
    else:
        w = 30
        print(f"层体检  {ROOT}")
        print(f"{'编号':<4}{'指标':<12}{'实测':>10}  {'目标':<12}{'状态':<10}备注")
        print("-" * 96)
        for m in metrics:
            val = "—" if m["value"] is None else f"{m['value']}{m['unit']}"
            tgt = f"≤{m['target']}" if isinstance(m["target"], (int, float)) else str(m["target"])
            if m["unit"] == "%":
                tgt = f"≥{m['target']}%"
            print(f"{m['id']:<4}{m['name']:<12}{val:>10}  {tgt:<12}{m['status']:<10}{m['note']}")
        print("-" * 96)
        print(f"入闸：{', '.join(sorted(GATED)) or '（空，只报告）'}"
              f"    死链：{dl['count']} 条（占位符已豁免，仅供参考）")
        if dl["sample"]:
            for x in dl["sample"]:
                print(f"  死链样例  {x['file']} -> {x['ref']}")
        fails = [m for m in metrics if m["gated"] and not m["ok"] and not m.get("inconclusive")]
        if fails:
            print("失败：" + "，".join(m["id"] for m in fails))

    fails = [m for m in metrics if m["gated"] and not m["ok"] and not m.get("inconclusive")]
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
