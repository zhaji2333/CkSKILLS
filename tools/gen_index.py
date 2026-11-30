#!/usr/bin/env python3
"""按目录生成每个技能包的知识块索引，SKILL.md 只留一行指针。

索引写到 `<skill>/knowledge/INDEX.md`，内容由文件名、H1 主题与真实体积生成。
SKILL.md 里 `## 知识库索引` 一节被替换成指针，手写体积列不再存在。

用法
  python3 tools/gen_index.py --check   # 索引过期/缺失/指针缺失 → 非零退出
  python3 tools/gen_index.py --apply   # 落盘
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX_HEAD = re.compile(r"^## .*知识库索引.*$", re.M)
SECTION_END = re.compile(r"^## ", re.M)
POINTER = "knowledge/INDEX.md"
NOTE = ("> 全量索引 `{path}`（脚本生成，{n} 块，含主题与体积）。按主题定位，禁通读。\n")


def topic_of(path: Path) -> str:
    body = path.read_text(encoding="utf-8", errors="replace")
    h1 = next((ln for ln in body.splitlines() if ln.startswith("# ")), "")
    title = re.sub(r"\[[^\]]*\]\([^)]*\)", "", h1[2:]).strip()
    title = re.sub(r"^[\d一二三四五六七八九十]+[、.．]\s*", "", title)
    title = title.replace("|", "／").strip()
    return title[:30] or path.stem


def summary_of(path: Path) -> str:
    """H1 之后第一条正文行，作为主题的补充；没有就给 -。"""
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    for ln in lines[1:]:
        t = ln.strip()
        if not t or t[0] in "#>|`" or t.startswith(("-", "*", "```", "|")):
            continue
        if re.search(r"\s{3,}", t) or len(re.findall(r"[A-Za-z0-9/\\]", t)) > len(t) * 0.6:
            continue  # 跳过示意图与命令行首行
        t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", t)
        t = re.sub(r"[*_`]", "", t).strip()
        if t:
            return (t[:34] + "…") if len(t) > 34 else t
    return "—"


def kb(n: int) -> str:
    return f"{n / 1024:.1f}KB" if n >= 1024 else f"{n}B"


def render(skill: Path) -> tuple[str, int]:
    kn = skill / "knowledge"
    top = sorted(p for p in kn.glob("*.md") if p.name != "INDEX.md")
    sub = sorted(p for p in kn.rglob("*.md") if p.parent != kn and p.name != "INDEX.md")
    rows = []
    for p in top + sub:
        rel = str(p.relative_to(kn))
        rows.append(f"| `{rel}` | {topic_of(p)} | {summary_of(p)} | {kb(p.stat().st_size)} |")
    name = skill.name
    head = (f"# {name} 知识块索引（脚本生成，勿手改）\n\n"
            f"> 由 `python3 tools/gen_index.py` 生成。禁通读，按主题或关键词定位。\n"
            f"> 共 {len(rows)} 块，其中子目录 {len(sub)} 块。\n\n"
            "| 文件 | 主题 | 摘要 | 大小 |\n|---|---|---|---|\n")
    return head + "\n".join(rows) + "\n", len(rows)


def desired_skill(skill: Path, n: int) -> str:
    body = skill.joinpath("SKILL.md").read_text(encoding="utf-8")
    m = INDEX_HEAD.search(body)
    section = f"## 知识库索引\n\n" + NOTE.format(path=POINTER, n=n)
    if m:
        end = SECTION_END.search(body, m.end())
        tail_start = end.start() if end else len(body)
        return body[:m.start()] + section + "\n" + body[tail_start:]
    marker = "## 相关"
    if marker in body:
        return body.replace(marker, section + "\n" + marker, 1)
    return body.rstrip("\n") + "\n\n" + section


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="生成知识块索引")
    ap.add_argument("--apply", action="store_true", help="落盘；默认只校验")
    ap.add_argument("--check", action="store_true",
                    help="校验索引是否过期（与默认行为等价，便于 CI 显式调用）")
    args = ap.parse_args(argv)
    if args.apply and args.check:
        ap.error("--apply 与 --check 不能同时使用")

    skills = [p for p in sorted((ROOT / ".agents/skills").iterdir())
              if p.is_dir() and (p / "knowledge").is_dir()]
    changed: list[str] = []
    for skill in skills:
        text, n = render(skill)
        want = desired_skill(skill, n)
        idx = skill / "knowledge/INDEX.md"
        sk = skill / "SKILL.md"
        if (not idx.exists() or idx.read_text(encoding="utf-8") != text
                or sk.read_text(encoding="utf-8") != want):
            changed.append(skill.name)
            if args.apply:
                idx.write_text(text, encoding="utf-8")
                sk.write_text(want, encoding="utf-8")

    if args.apply:
        print(f"已生成 {len(skills)} 个技能包索引，写入 {len(changed)} 处")
        return 0
    if changed:
        print("索引过期或缺失：" + "，".join(changed))
        print("跑 `python3 tools/gen_index.py --apply` 修复")
        return 1
    print(f"索引一致，{len(skills)} 个技能包，块数与磁盘一致")
    return 0


if __name__ == "__main__":
    sys.exit(main())
