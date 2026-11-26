#!/usr/bin/env python3
"""Standalone mechanical verifier for McmOps contest workspaces (LOCK, sandbox, metrics, LaTeX)."""

from __future__ import annotations

import argparse
import ast
import json
import math
import re
import sys
from pathlib import Path
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

KNOWN_STATES = ("FROZEN", "LOCKED", "ACTIVE", "OPEN", "PENDING")


def _has_nan_or_inf(obj: Any) -> bool:
    """Recursively detect NaN or Inf floats inside parsed JSON structures."""
    if isinstance(obj, float):
        return math.isnan(obj) or math.isinf(obj)
    if isinstance(obj, dict):
        return any(_has_nan_or_inf(v) for v in obj.values())
    if isinstance(obj, list):
        return any(_has_nan_or_inf(v) for v in obj)
    return False


def parse_lock_md(contest_dir: Path) -> dict[str, Any]:
    """Parse LOCK.md header, Q1..QN task statuses, and rejected items."""
    lock_path = contest_dir / "LOCK.md"
    info: dict[str, Any] = {
        "exists": lock_path.is_file(),
        "name": contest_dir.name,
        "mode": "unknown",
        "n_tasks": 0,
        "tasks": {},
        "rejected": [],
    }
    if not info["exists"]:
        return info

    text = lock_path.read_text(encoding="utf-8", errors="replace")
    m_name = re.search(r"#\s*竞赛决策状态锁\s*\(LOCK\.md\s*·\s*([^)]+)\)", text)
    if m_name:
        info["name"] = m_name.group(1).strip()
    m_mode = re.search(r"赛制：`([^`]+)`", text)
    if m_mode:
        info["mode"] = m_mode.group(1).strip().lower()
    m_nt = re.search(r"小问数量：`(\d+)`", text)
    if m_nt:
        info["n_tasks"] = int(m_nt.group(1))

    section = ""
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if line.startswith("## "):
            if "2." in line:
                section = "tasks"
            elif "3." in line:
                section = "rejected"
            else:
                section = "other"
            continue
        if section == "tasks":
            mt = re.match(r"-\s*\*\*([Qq]\d+)\*\*\s*[：:]\s*`\[([^\]]+)\]`(.*)$", line)
            if mt:
                tid = mt.group(1).lower()
                bracket = mt.group(2)
                upper = bracket.upper()
                state = next((s for s in KNOWN_STATES if s in upper), "PENDING")
                md = re.search(r"止损截止[：:]\s*([^|\]]+)", bracket)
                info["tasks"][tid] = {
                    "state": state,
                    "deadline": md.group(1).strip() if md else "",
                    "note": mt.group(3).strip(),
                    "raw_line": line,
                }
        elif section == "rejected" and line.startswith("- "):
            item = line[2:].strip()
            if item and "暂无" not in item:
                info["rejected"].append(item)

    if not info["n_tasks"]:
        info["n_tasks"] = len(info["tasks"])
    return info


def collect_status(contest_dir: Path) -> dict[str, Any]:
    """Combine LOCK.md states with live src/results/paper filesystem inspection."""
    lock = parse_lock_md(contest_dir)
    q_ids = set(lock["tasks"].keys())
    for sub_parent in ("src", "results"):
        p = contest_dir / sub_parent
        if p.is_dir():
            for d in p.iterdir():
                if d.is_dir() and re.fullmatch(r"q\d+", d.name, re.I):
                    q_ids.add(d.name.lower())

    tasks_out: dict[str, dict[str, Any]] = {}
    for qid in sorted(q_ids, key=lambda s: int(s[1:])):
        t_lock = lock["tasks"].get(qid, {"state": "PENDING", "deadline": "", "note": ""})
        src_dir = contest_dir / "src" / qid
        res_dir = contest_dir / "results" / qid
        py_files = sorted(src_dir.rglob("*.py")) if src_dir.is_dir() else []
        metrics_path = res_dir / "metrics.json"
        metrics_exists = metrics_path.is_file()
        metrics_valid = False
        is_mock = False
        has_nan_inf = False
        metrics_err = ""
        if metrics_exists:
            try:
                data = json.loads(metrics_path.read_text(encoding="utf-8"))
                metrics_valid = True
                if isinstance(data, dict):
                    is_mock = bool(data.get("is_mock", False))
                has_nan_inf = _has_nan_or_inf(data)
            except Exception as exc:
                metrics_err = str(exc)

        handoffs = sorted(res_dir.glob("handoff_*.csv")) if res_dir.is_dir() else []
        figs = (
            sorted([p for p in res_dir.iterdir() if p.is_file() and p.suffix.lower() in {".png", ".pdf"}])
            if res_dir.is_dir()
            else []
        )
        tasks_out[qid] = {
            "state": t_lock["state"],
            "deadline": t_lock["deadline"],
            "note": t_lock.get("note", ""),
            "py_count": len(py_files),
            "metrics_exists": metrics_exists,
            "metrics_valid": metrics_valid,
            "is_mock": is_mock,
            "has_nan_inf": has_nan_inf,
            "metrics_err": metrics_err,
            "handoff_count": len(handoffs),
            "fig_count": len(figs),
        }

    paper_figs_dir = contest_dir / "paper" / "figures"
    paper_fig_count = (
        len([p for p in paper_figs_dir.iterdir() if p.is_file() and not p.name.startswith(".")])
        if paper_figs_dir.is_dir()
        else 0
    )
    return {
        "dir": str(contest_dir),
        "lock_exists": lock["exists"],
        "name": lock["name"],
        "mode": lock["mode"],
        "n_tasks": len(tasks_out) or lock["n_tasks"],
        "tasks": tasks_out,
        "rejected": lock["rejected"],
        "paper_fig_count": paper_fig_count,
    }


def _check_cross_imports(contest_dir: Path, p0: list[str]) -> None:
    """AST-scan src/q<k>/**/*.py for cross-task imports or syntax errors."""
    src_dir = contest_dir / "src"
    if not src_dir.is_dir():
        return
    for q_dir in sorted(src_dir.iterdir()):
        m_q = re.fullmatch(r"q(\d+)", q_dir.name, re.I)
        if not (q_dir.is_dir() and m_q):
            continue
        cur_num = int(m_q.group(1))
        for py in sorted(q_dir.rglob("*.py")):
            rel = py.relative_to(contest_dir).as_posix()
            try:
                tree = ast.parse(py.read_text(encoding="utf-8", errors="replace"), filename=rel)
            except SyntaxError as exc:
                p0.append(f"[P0] SyntaxError in {rel}: {exc.msg} (line {exc.lineno})")
                continue
            for node in ast.walk(tree):
                mods: list[str] = []
                if isinstance(node, ast.Import):
                    mods = [alias.name for alias in node.names]
                elif isinstance(node, ast.ImportFrom) and node.module:
                    mods = [node.module]
                for mod in mods:
                    mm = re.match(r"^(?:src\.)?q(\d+)(?:\.|$)", mod, re.I)
                    if mm and int(mm.group(1)) != cur_num:
                        p0.append(
                            f"[P0] Cross-task import in {rel}:{node.lineno} -> '{mod}' "
                            f"(use results/q{mm.group(1)}/handoff_q{mm.group(1)}_to_q{cur_num}.csv)"
                        )


def _check_latex_figures(contest_dir: Path, p0: list[str]) -> None:
    """Verify \\includegraphics targets in paper/main.tex resolve on disk."""
    tex_path = contest_dir / "paper" / "main.tex"
    if not tex_path.is_file():
        return
    lines = []
    for line in tex_path.read_text(encoding="utf-8", errors="replace").splitlines():
        lines.append(re.sub(r"(?<!\\)%.*$", "", line))
    cleaned = "\n".join(lines)
    for m in re.finditer(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", cleaned):
        raw = m.group(1).strip()
        if not raw:
            continue
        base = (tex_path.parent / raw).resolve()
        candidates = [base] if base.suffix else [base, base.with_suffix(".png"), base.with_suffix(".pdf")]
        if not any(c.is_file() for c in candidates):
            p0.append(f"[P0] Missing figure referenced by paper/main.tex: '{raw}'")


def run_checks(contest_dir: Path) -> dict[str, Any]:
    """Run all mechanical contest checks and return P0 issues, warnings, and live status."""
    status = collect_status(contest_dir)
    p0: list[str] = []
    warnings: list[str] = []

    if not status["lock_exists"]:
        p0.append("[P0] Missing LOCK.md at contest workspace root.")

    _check_cross_imports(contest_dir, p0)

    for qid, info in status["tasks"].items():
        qup = qid.upper()
        if info["metrics_exists"]:
            if not info["metrics_valid"]:
                p0.append(f"[P0] {qup} results/{qid}/metrics.json invalid JSON: {info['metrics_err']}")
            elif info["has_nan_inf"]:
                p0.append(f"[P0] {qup} results/{qid}/metrics.json contains NaN/Inf.")
        if info["state"] == "FROZEN":
            if not info["metrics_exists"]:
                p0.append(f"[P0] {qup} is [FROZEN] but results/{qid}/metrics.json is missing.")
            elif info["is_mock"]:
                p0.append(f"[P0] {qup} is [FROZEN] but results/{qid}/metrics.json still has is_mock=true.")
            if info["py_count"] > 0 and info["fig_count"] == 0:
                warnings.append(f"[WARN] {qup} is [FROZEN] with scripts but 0 PNG/PDF figures in results/{qid}/.")
        else:
            if info["py_count"] > 0 and not info["metrics_exists"]:
                warnings.append(f"[WARN] {qup} has {info['py_count']} script(s) but no results/{qid}/metrics.json yet.")
            if info["is_mock"]:
                warnings.append(f"[WARN] {qup} metrics.json is placeholder Mock (is_mock=true).")

    _check_latex_figures(contest_dir, p0)
    return {"p0": p0, "warnings": warnings, "status": status}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify McmOps contest workspace integrity.")
    parser.add_argument("--dir", default=".", help="Contest workspace root directory (default: .)")
    parser.add_argument("--strict", action="store_true", help="Treat warnings as failures")
    parser.add_argument("--json", action="store_true", help="Print JSON output")
    args = parser.parse_args(argv)

    res = run_checks(Path(args.dir).resolve())
    failed = bool(res["p0"]) or (args.strict and bool(res["warnings"]))

    if args.json:
        print(json.dumps({"passed": not failed, **res}, ensure_ascii=False, indent=2))
    else:
        for msg in res["p0"]:
            print(msg)
        for msg in res["warnings"]:
            print(msg)
        print("CHECK_CONTEST_FAILED" if failed else f"CHECK_CONTEST_PASSED (p0=0, warnings={len(res['warnings'])})")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
