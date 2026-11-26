#!/usr/bin/env python3
"""Initialize an isolated Layer 2 McmOps wartime contest workspace outside e:\\McmOps."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_DIR = REPO_ROOT / "templates" / "contest-mva"
SNIPPETS_DIR = REPO_ROOT / "vault" / "03_视觉与代码组件库" / "snippets"


def build_lock_md(name: str, mode: str, n_tasks: int) -> str:
    """Generate dynamic LOCK.md covering Q1..QN and contest mode stop-loss windows."""
    stops = (
        ["Day1 18:00", "Day2 09:00", "Day2 21:00", "Day3 09:00", "Day3 14:00", "Day3 18:00", "Day3 20:00", "Day3 22:00"]
        if mode == "cumcm"
        else ["Day1 22:00", "Day2 18:00", "Day3 10:00", "Day3 20:00", "Day4 08:00", "Day4 11:00", "Day4 14:00", "Day4 16:00"]
    )
    lines = [
        f"# 竞赛决策状态锁 (LOCK.md · {name})",
        "",
        f"> 赛制：`{mode.upper()}`（{'72h' if mode == 'cumcm' else '96h'}） | 小问数量：`{n_tasks}` | 由 Agent 自动维护",
        "",
        "## 1. 任务依赖图与交接接口契约（自由拓扑，禁止跨源码 import）",
    ]
    for i in range(1, n_tasks):
        lines.append(f"- **Q{i} -> Q{i+1}**：`results/q{i}/handoff_q{i}_to_q{i+1}.csv` -> [待填入交接字段与物理量纲]")
    lines.extend(["", "## 2. 分问进度状态机与止损闹钟（单问冻结 `[FROZEN]` 后仅允许 Append-Only）"])
    for i in range(1, n_tasks + 1):
        stop = stops[min(i - 1, len(stops) - 1)]
        lines.append(f"- **Q{i}**：`[PENDING | 止损截止：{stop}]` 路线待定（Plan B 降级方案：[待填]）")
    lines.extend(["", "## 3. 已明确驳回方案及原因 `[REJECTED]`（新会话严禁重提）", "- （暂无）", ""])
    return "\n".join(lines)


def copy_selected_snippets(target_dir: Path, spec: str) -> list[str]:
    """Copy requested plotting/solver templates into src/lib_snippets/."""
    all_scripts = {p.stem: p for p in SNIPPETS_DIR.rglob("*.py")}
    wanted = list(all_scripts.keys()) if spec.strip().lower() == "all" else [s.strip() for s in spec.split(",") if s.strip()]
    dest_dir = target_dir / "src" / "lib_snippets"
    dest_dir.mkdir(parents=True, exist_ok=True)
    copied: list[str] = []
    for stem in wanted:
        if stem not in all_scripts:
            raise FileNotFoundError(f"Snippet '{stem}' not found under {SNIPPETS_DIR}. Available: {sorted(all_scripts)}")
        shutil.copy2(all_scripts[stem], dest_dir / f"{stem}.py")
        copied.append(stem)
    return copied


def main() -> int:
    parser = argparse.ArgumentParser(description="Initialize an isolated McmOps wartime contest repository.")
    parser.add_argument("--name", required=True, help="Contest workspace name, e.g. 2026_Practice_A")
    parser.add_argument("--mode", choices=["mcm", "cumcm"], default="mcm", help="Contest mode (default: mcm)")
    parser.add_argument("--tasks", type=int, default=4, help="Number of sub-tasks 1..8 (default: 4)")
    parser.add_argument("--out", required=True, help="Target directory outside McmOps repository")
    parser.add_argument("--copy-snippets", default="", help="Comma-separated snippet stems or 'all'")
    parser.add_argument("--git-init", action="store_true", help="Initialize git repository inside target")
    parser.add_argument("--allow-inside-repo", action="store_true", help="Override guard against writing inside McmOps")
    args = parser.parse_args()

    if not (1 <= args.tasks <= 8):
        sys.stderr.write("ERROR: --tasks must be between 1 and 8.\n")
        return 1

    target = Path(args.out).resolve()
    try:
        target.relative_to(REPO_ROOT.resolve())
        inside_repo = True
    except ValueError:
        inside_repo = False

    if inside_repo and not args.allow_inside_repo:
        sys.stderr.write(f"ERROR: Refusing to initialize inside McmOps root ({REPO_ROOT}). Choose an external --out path.\n")
        return 1

    target.mkdir(parents=True, exist_ok=True)
    for fname in ["AGENTS.md", "RUNBOOK.md", ".gitignore"]:
        shutil.copy2(TEMPLATE_DIR / fname, target / fname)
    (target / "LOCK.md").write_text(build_lock_md(args.name, args.mode, args.tasks), encoding="utf-8")

    for sub in ["data/raw", "data/processed", "paper/figures"]:
        (target / sub).mkdir(parents=True, exist_ok=True)
        (target / sub / ".gitkeep").touch()

    shutil.copy2(TEMPLATE_DIR / "paper" / f"main_{args.mode}.tex", target / "paper" / "main.tex")
    (target / "src").mkdir(exist_ok=True)
    shutil.copy2(TEMPLATE_DIR / "src" / "mock_handoff_example.py", target / "src" / "mock_handoff_example.py")

    for i in range(1, args.tasks + 1):
        (target / "src" / f"q{i}").mkdir(parents=True, exist_ok=True)
        (target / "src" / f"q{i}" / ".gitkeep").touch()
        (target / "results" / f"q{i}").mkdir(parents=True, exist_ok=True)
        (target / "results" / f"q{i}" / ".gitkeep").touch()

    copied = copy_selected_snippets(target, args.copy_snippets) if args.copy_snippets else []
    if args.git_init:
        subprocess.run(["git", "init", str(target)], check=True)

    print(f"INIT_CONTEST_OK path={target} mode={args.mode} tasks={args.tasks} snippets={len(copied)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
