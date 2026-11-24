#!/usr/bin/env python3
"""layer_audit.py 自测：每一种已知坏改动，都要被对应指标看见。

做法是往真仓库里注入一处改动，读指标差值，再复原。每次只注入一处。
不通过时非零退出，并保留原始文件内容以便人工复核。

用法  python3 tools/layer_audit_selftest.py
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CMD = [sys.executable, str(ROOT / "tools/layer_audit.py"), "--json"]
results: list[tuple[str, bool, str]] = []


def audit() -> dict:
    proc = subprocess.run(CMD, capture_output=True, text=True, cwd=ROOT)
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr or "layer_audit 非零退出")
    return json.loads(proc.stdout)


def value(snap: dict, mid: str):
    return next(m for m in snap["metrics"] if m["id"] == mid)["value"]


def detail(snap: dict, key: str):
    return snap["detail"][key]


def check(name: str, ok: bool, note: str) -> None:
    results.append((name, ok, note))


def with_patched(rel: str, patch, run) -> None:
    """临时改一个文本文件，跑 run(old, new)，复原。"""
    path = ROOT / rel
    old = path.read_text(encoding="utf-8")
    try:
        new = patch(old)
        path.write_text(new, encoding="utf-8")
        run(old, new)
    finally:
        path.write_text(old, encoding="utf-8")


def with_created(rel: str, content: str, run) -> None:
    path = ROOT / rel
    if path.exists():
        raise RuntimeError(f"自测文件已存在，拒绝覆盖：{rel}")
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        path.write_text(content, encoding="utf-8")
        run()
    finally:
        path.unlink(missing_ok=True)


def case_m1_m2() -> None:
    base = audit()
    b1, b2 = value(base, "M1"), value(base, "M2")

    def run(old: str, new: str) -> None:
        delta = len(new.encode("utf-8")) - len(old.encode("utf-8"))
        snap = audit()
        check("M1 会话固定开销随 AGENTS.md 等量增长",
              value(snap, "M1") == b1 + delta, f"{b1} -> {value(snap, 'M1')}（+{delta}）")
        check("M2 首枪总开销随 AGENTS.md 等量增长",
              value(snap, "M2") == b2 + delta, f"{b2} -> {value(snap, 'M2')}（+{delta}）")

    with_patched("AGENTS.md", lambda t: t + "\n" + "x" * 3000 + "\n", run)


def case_m3() -> None:
    base = audit()
    b_total = detail(base, "coverage")["total"]
    with_created(".agents/skills/web-injection/knowledge/zz-selftest-unindexed.md",
                 "# 自测未索引块\n\n内容\n",
                 lambda: check(
                     "M3 未索引块使总数 +1、覆盖下降",
                     detail(audit(), "coverage")["total"] == b_total + 1
                     and detail(audit(), "coverage")["pct"] < 100.0,
                     f"total {b_total} -> {detail(audit(), 'coverage')['total']}"))


def case_m4() -> None:
    base = audit()
    f0, n0 = detail(base, "fragments")["files"], detail(base, "fragments")["nested"]
    with_created(".agents/skills/web-injection/knowledge/zz-selftest-p1-r1.md",
                 "# 自测碎片\n",
                 lambda: check(
                     "M4 新增碎片 +1、两层嵌套 +1",
                     detail(audit(), "fragments")["files"] == f0 + 1
                     and detail(audit(), "fragments")["nested"] == n0 + 1,
                     f"files {f0} -> {detail(audit(), 'fragments')['files']}"))


def case_m5() -> None:
    base = audit()
    c0 = detail(base, "routing")["count"]
    src = ROOT / "docs/TRIGGER-MATRIX.md"
    with_created("docs/zz-selftest-routing.md", src.read_text(encoding="utf-8"),
                 lambda: check("M5 多一份路由表副本 +1",
                               detail(audit(), "routing")["count"] == c0 + 1,
                               f"{c0} -> {detail(audit(), 'routing')['count']}"))


def case_m6() -> None:
    base = audit()
    m0 = value(base, "M6")
    with_patched("rules/30-no-idle.md", lambda t: t + "\n- 必须自测一行，无 check。\n",
                 lambda old, new: check("M6 新增无 check 的必须 +1",
                                        value(audit(), "M6") == m0 + 1,
                                        f"{m0} -> {value(audit(), 'M6')}"))


def case_m7() -> None:
    hunt = ROOT / "hunts/zz-selftest-hunt"
    if hunt.exists():
        raise RuntimeError("自测目录已存在")
    try:
        hunt.mkdir(parents=True)
        snap = audit()
        s = detail(snap, "structure")
        check("M7 缺目录的任务使合规率 0",
              s["total"] == 1 and s["ok"] == 0, f"{s['ok']}/{s['total']}")
    finally:
        shutil.rmtree(hunt, ignore_errors=True)


def case_dead_link() -> None:
    base = audit()
    d0 = detail(base, "dead_links")["count"]
    with_patched("rules/30-no-idle.md",
                 lambda t: t + "\n真实死链样例 `zz-no-such/dir/file.md`\n",
                 lambda old, new: check(
                     "死链：带路径的真断链 +1，占位符不误报",
                     detail(audit(), "dead_links")["count"] == d0 + 1,
                     f"{d0} -> {detail(audit(), 'dead_links')['count']}"))


def main() -> int:
    for case in (case_m1_m2, case_m3, case_m4, case_m5, case_m6, case_m7, case_dead_link):
        try:
            case()
        except Exception as exc:  # noqa: BLE001
            check(case.__name__, False, f"异常：{exc}")
    width = max(len(n) for n, _, _ in results)
    for name, ok, note in results:
        print(f"{'PASS' if ok else 'FAIL'}  {name:<{width}}  {note}")
    bad = [r for r in results if not r[1]]
    print(f"\n{len(results) - len(bad)}/{len(results)} 通过")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
