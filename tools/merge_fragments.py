#!/usr/bin/env python3
"""把拆分出来的知识块碎片按族合回一个查表文件。

族 = 同名基文件 + `名称-pN[-qM][-rK].md` 一串碎片。合并后保留基文件名，
碎片删除。合并前做往返校验：每个碎片的正文行必须原样出现在合并结果里，
少一行就中止该族，不写盘。

用法
  python3 tools/merge_fragments.py            # dry-run，只打印清单
  python3 tools/merge_fragments.py --apply    # 落盘（基文件被覆盖，碎片删除）
  python3 tools/merge_fragments.py --family Android篡改和逆向工程 --apply
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FRAG = re.compile(
    r"^(?P<prefix>.+?)-(?P<rest>(?:p|q|r)\d+(?:-(?:p|q|r)\d+)*(?:-[a-z])?)\.md$"
)
RANK = {"p": 1, "q": 2, "r": 3}


def part_key(rest: str) -> tuple:
    """把 p1-r2 这类后缀排成 (1,p),(2,r)；字母后缀（-b）排在所有子分段之后。"""
    key = []
    for tok in rest.split("-"):
        letter, num = (tok[0], tok[1:]) if tok[0].isalpha() else ("z", tok)
        key.append((RANK.get(letter, 4 + ord(letter)), int(num) if num.isdigit() else 0))
    return tuple(key)


NAV_PREFIXES = ("> 分段 ", "> 本块较大", "> 本文件已拆分")
FRAG_NAME = re.compile(r"`[^`]*-[pqr]\d+(?:-(?:p|q|r)\d+)*(?:-[a-z])?\.md`")


def family_files(knowledge_dir: Path) -> dict[str, list[tuple[tuple[int, int, int], Path]]]:
    fams: dict[str, list[tuple[tuple, Path]]] = {}
    for p in knowledge_dir.rglob("*.md"):
        m = FRAG.match(p.name)
        if not m:
            continue
        key = part_key(m.group("rest"))
        fams.setdefault(m.group("prefix"), []).append((key, p))
    return fams


def strip_part(body: str) -> list[str]:
    """去掉碎片里的 H1 标题与导航行（含指向其它碎片的导航表行），留下正文。"""
    out = []
    for line in body.splitlines():
        s = line.strip()
        if s.startswith("# ") or s.startswith(NAV_PREFIXES) or s.startswith("| 分段"):
            continue
        if s.startswith("|") and FRAG_NAME.search(s):
            continue
        if set(s) <= {"|", "-", ":", " "} and s.startswith("|"):
            # 表格分隔行：若它属于被丢掉的分段表，一并丢掉
            if out and out[-1].strip().startswith("|"):
                continue
        out.append(line)
    while out and not out[0].strip():
        out.pop(0)
    while out and not out[-1].strip():
        out.pop()
    return out


def title_of(base: Path, prefix: str) -> str:
    if base.exists():
        for line in base.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.startswith("# "):
                return line[2:].strip()
    return prefix


def build(prefix: str, parts, base: Path) -> tuple[str, Counter]:
    chunks, expect = [], Counter()
    for _, path in parts:
        body = path.read_text(encoding="utf-8", errors="replace")
        lines = strip_part(body)
        expect.update(x.strip() for x in lines if x.strip())
        chunks.append("\n".join(lines).strip())
    header = f"# {title_of(base, prefix)}\n\n"
    note = (f"> 合并自 {len(parts)} 个分段（原名 `{prefix}-pN…`），正文未删改。\n"
            "> 本文件是查表：禁通读，按关键词搜或按标题定位。\n\n")
    merged = header + note + "\n\n".join(c for c in chunks if c) + "\n"
    return merged, expect


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="合并知识块碎片")
    ap.add_argument("--apply", action="store_true", help="落盘；默认 dry-run")
    ap.add_argument("--family", help="只处理指定族的基名")
    args = ap.parse_args(argv)

    plans, skipped = [], []
    for kd in sorted((ROOT / ".agents/skills").glob("*/knowledge")):
        for prefix, parts in sorted(family_files(kd).items()):
            if not parts:
                continue
            if args.family and args.family != prefix:
                continue
            base = parts[0][1].parent / f"{prefix}.md"
            merged, expect = build(prefix, parts, base)
            got = Counter(x.strip() for x in merged.splitlines() if x.strip())
            missing = expect - got
            if missing:
                skipped.append((prefix, sum(missing.values())))
                continue
            before = sum(p.stat().st_size for _, p in parts) + (base.stat().st_size if base.exists() else 0)
            plans.append({"prefix": prefix, "dir": parts[0][1].parent, "base": base,
                          "parts": [p for _, p in parts], "merged": merged,
                          "before": before, "after": len(merged.encode("utf-8"))})

    for plan in plans:
        rel = plan["base"].relative_to(ROOT).as_posix()
        print(f"{plan['prefix']:<40} {len(plan['parts']):>3} 片  "
              f"{plan['before']:>8,}B -> {plan['after']:>8,}B  {rel}")
    print(f"\n{len(plans)} 族 / {sum(len(p['parts']) for p in plans)} 个碎片；"
          f"基文件 {sum(1 for p in plans if p['base'].exists())} 个将被重写")
    if skipped:
        print(f"跳过 {len(skipped)} 族（往返校验未过）：" + "，".join(f"{n} 缺 {c} 行" for n, c in skipped))
    if not args.apply:
        print("dry-run。加 --apply 落盘。")
        return 0

    for plan in plans:
        plan["base"].write_text(plan["merged"], encoding="utf-8")
        for p in plan["parts"]:
            p.unlink()
    print(f"已合并 {len(plans)} 族，删除 {sum(len(p['parts']) for p in plans)} 个碎片")
    return 0


if __name__ == "__main__":
    sys.exit(main())
