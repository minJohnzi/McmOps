#!/usr/bin/env python3
"""Standalone mechanical verifier for McmOps contest workspaces (LOCK, sandbox, metrics, LaTeX)."""

from __future__ import annotations

import argparse
import ast
import json
import hashlib
import zipfile
import xml.etree.ElementTree as ET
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


def _has_number(value: Any) -> bool:
    if isinstance(value, dict):
        return any(_has_number(v) for v in value.values())
    if isinstance(value, list):
        return any(_has_number(v) for v in value)
    return type(value) in (int, float)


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


def _tex_text(path: Path) -> str:
    if not path.is_file():
        return ""
    text = path.read_text(encoding="utf-8-sig", errors="replace")
    return re.sub(r"(?<!\\)%[^\n]*", "", text)


def _body_state(text: str) -> str:
    text = re.sub(r"\\(?:(?:sub)*section\*?|label|begin|end|input|include)\s*\{[^{}]*\}", "", text)
    if re.search(r"(?i)\b(?:TODO|TBD|FIXME|placeholder)\b|待(?:写|填写|补充|完善)|占位符", text):
        return "placeholder"
    return "draft" if re.search(r"\w", text) else "empty"


def _word_file(paper: Path) -> Path | None:
    files = [p for p in paper.glob("*.docx") if p.is_file() and not p.name.startswith("~$")]
    main = paper / "main.docx"
    return main if main in files else (files[0] if len(files) == 1 else None)


def _word_state(paper: Path) -> str:
    doc = _word_file(paper)
    if doc is None:
        return "word_missing"
    try:
        with zipfile.ZipFile(doc) as z:
            tree = ET.fromstring(z.read("word/document.xml"))
        text = " ".join(t.text or "" for t in tree.iter() if t.tag.rsplit("}", 1)[-1] == "t")
        state = _body_state(text)
        return "word" if state == "draft" else state
    except (OSError, KeyError, RuntimeError, zipfile.BadZipFile, ET.ParseError):
        return "word_invalid"


def _inspect_paper(root: Path, q_ids: set[str]) -> tuple[dict[str, str], list[str]]:
    """Detect missing manuscripts without requiring finished prose during modeling."""
    outline = root / "OUTLINE.md"
    paper = root / "paper"
    if outline.is_file() and re.search(r"(?im)^- 论文载体[：:][ \t]*Word[ \t]*$",
                                       outline.read_text(encoding="utf-8-sig")):
        return dict.fromkeys(q_ids, _word_state(paper)), []
    main = paper / "main.tex"
    source = _tex_text(main)
    if not source.strip() or _body_state(source) == "empty":
        return dict.fromkeys(q_ids, "main_missing"), []
    managed = "% McmOps task sections" in main.read_text(encoding="utf-8", errors="replace")
    body = source.partition(r"\begin{document}")[2] or source
    source = body.partition(r"\end{document}")[0]
    manual_state = _body_state(source)
    inputs = set(re.findall(r"\\(?:input|include)\s*\{(?:\./)?sections/(q\d+)(?:\.tex)?\}", source))
    sources = {"main.tex": source}
    issues = []
    states = {}
    for qid in sorted(q_ids):
        if qid not in inputs:
            states[qid] = "unlinked" if managed or inputs else ("manual" if manual_state == "draft" else manual_state)
            continue
        rel = f"sections/{qid}.tex"
        if not (paper / rel).is_file():
            issues.append(f"[P0] Missing section referenced by paper/main.tex: {rel}")
            states[qid] = "missing"
            continue
        content = sources[rel] = _tex_text(paper / rel)
        states[qid] = _body_state(content)
    for rel, cleaned in sources.items():
        for m in re.finditer(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", cleaned):
            raw = m.group(1).strip()
            base = paper / raw
            candidates = [base] if base.suffix else [base.with_suffix(ext) for ext in (".png", ".pdf", ".jpg", ".jpeg")]
            if raw and not any(c.is_file() for c in candidates):
                issues.append(f"[P0] Missing figure referenced by paper/{rel}: '{raw}'")
    return states, issues


REVIEWABLE = {"draft", "word", "manual"}


def upstream_tasks(root: Path, task: str) -> set[str]:
    """Follow declared Qx -> Qy edges including indirect inputs, allowing cycles."""
    path = root / "LOCK.md"
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    section = re.search(r"(?ms)^## 1\..*?(?=^## |\Z)", text)
    edges = re.findall(r"(?i)\b(q\d+)\s*(?:->|→)\s*(q\d+)\b", section[0].lower()) if section else []
    related = {task}
    while True:
        more = {a for a, b in edges if b in related} - related
        if not more:
            return related
        related.update(more)


def review_digest(root: Path, task: str, kind: str) -> str:
    """Bind a review to its actual manuscript and the inputs of this question."""
    paper = root / "paper"
    manuscript = {"word": _word_file(paper), "manual": paper / "main.tex",
                  "draft": paper / "sections" / f"{task}.tex"}[kind]
    paths = {manuscript}
    for q in upstream_tasks(root, task):
        result = root / "results" / q
        paths.update(p for p in result.rglob("*") if p.is_file() and p.name != ".gitkeep")
    if kind != "word":
        base = _tex_text(manuscript)
        for raw in re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", base):
            figure = paper / raw.strip()
            choices = [figure] if figure.suffix else [figure.with_suffix(x) for x in (".png", ".pdf", ".jpg", ".jpeg")]
            paths.update(p for p in choices if p.is_file() and p.resolve().is_relative_to(root.resolve()))
    digest = hashlib.sha256()
    for p in sorted(paths):
        digest.update(p.relative_to(root).as_posix().encode("utf-8"))
        digest.update(b"\0")
        file_digest = hashlib.sha256()
        with p.open("rb") as f:
            for block in iter(lambda: f.read(1024 * 1024), b""):
                file_digest.update(block)
        digest.update(file_digest.digest())
    return digest.hexdigest()


def progress_line(text: str, qid: str):
    section = re.search(rf"(?ims)^### {qid}\b.*?(?=^##+ |\Z)", text)
    if section:
        return re.compile(r"(?m)^- 写作进度[：:][ \t]*(.*)$").search(text, section.start(), section.end())
    return None


def review_state(root: Path, text: str, qid: str, kind: str) -> str:
    line = progress_line(text, qid)
    if not line:
        return "未登记"
    mark = re.match(r"已核对\s*<!-- review:([0-9a-f]{64}) -->", line[1])
    if mark and kind in REVIEWABLE:
        return "已核对" if mark[1] == review_digest(root, qid, kind) else "待复核"
    if mark or line[1].startswith(("已核对", "待复核")):
        return "待复核"
    return "待核对" if kind in REVIEWABLE else "待写"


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

    writing, paper_issues = _inspect_paper(contest_dir, q_ids)
    outline_path = contest_dir / "OUTLINE.md"
    outline = outline_path.read_text(encoding="utf-8-sig") if outline_path.is_file() else ""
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
                if not isinstance(data, dict) or not isinstance(data.get("is_mock", False), bool):
                    raise ValueError("expected an object with optional boolean is_mock")
                if str(data.get("task", "")).strip().lower() != qid:
                    raise ValueError(f"task must identify {qid}, got {data.get('task')!r}")
                is_mock = data.get("is_mock", False)
                if not _has_number({k: v for k, v in data.items() if k not in {"task", "is_mock"}}):
                    raise ValueError("expected at least one numeric result")
                metrics_valid = True
                has_nan_inf = _has_nan_or_inf(data)
            except Exception as exc:
                metrics_err = str(exc)

        handoffs = sorted(res_dir.glob("handoff_*.csv")) if res_dir.is_dir() else []
        figs = (
            sorted([p for p in res_dir.iterdir() if p.is_file() and p.suffix.lower() in {".png", ".pdf"}])
            if res_dir.is_dir()
            else []
        )
        review = review_state(contest_dir, outline, qid, writing[qid])
        if not metrics_exists:
            action = "补齐 metrics.json" if t_lock["state"] == "FROZEN" else (
                "确认主备路线并设为 ACTIVE" if t_lock["state"] in {"OPEN", "PENDING"} else "运行模型并写入 metrics.json")
        elif not metrics_valid or has_nan_inf:
            action = "修正 metrics.json 格式或数值"
        elif is_mock:
            action = "用真实计算结果替换 Mock"
        elif t_lock["state"] == "FROZEN":
            action = {
                "main_missing": "请补齐 paper/main.tex",
                "word_missing": "请在 paper/ 提供 Word 主稿，多份时使用 main.docx",
                "word_invalid": "请修复 Word 主稿",
                "placeholder": "请替换占位正文",
                "empty": "按 paper/WRITING.md 撰写本问正文",
                "draft": "已有正文内容，复核图数与结论并回填总纲",
                "missing": "补齐主稿引用的章节文件",
                "unlinked": "核对主稿是否引入本问章节",
                "word": "人工核对 Word 章节并回填总纲",
                "manual": "按原稿结构核对本问正文并回填总纲",
            }[writing[qid]]
            if review == "已核对":
                action = "本问已核对"
            elif review == "待复核" and writing[qid] in REVIEWABLE:
                action = "重核正文、下游结论与摘要，再登记 review"
        else:
            action = "核对结果和交接文件后申请冻结"
        tasks_out[qid] = {
            "next_action": action,
            "paper_state": writing[qid],
            "review": review,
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
        "declared_tasks": lock["n_tasks"],
        "lock_tasks": sorted(lock["tasks"]),
        "tasks": tasks_out,
        "rejected": lock["rejected"],
        "paper_fig_count": paper_fig_count,
        "paper_issues": paper_issues,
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
                elif isinstance(node, ast.ImportFrom):
                    if node.module == "src" or (node.level and not node.module):
                        mods = [alias.name for alias in node.names]
                    elif node.module:
                        mods = [node.module]
                for mod in mods:
                    mm = re.match(r"^(?:src\.)?q(\d+)(?:\.|$)", mod, re.I)
                    if mm and int(mm.group(1)) != cur_num:
                        p0.append(
                            f"[P0] Cross-task import in {rel}:{node.lineno} -> '{mod}' "
                            f"(use results/q{mm.group(1)}/handoff_q{mm.group(1)}_to_q{cur_num}.csv)"
                        )


def run_checks(contest_dir: Path, *, freeze: str | None = None, final: bool = False) -> dict[str, Any]:
    """Run all mechanical contest checks and return P0 issues, warnings, and live status."""
    status = collect_status(contest_dir)
    p0: list[str] = []
    warnings: list[str] = []

    if not status["lock_exists"]:
        p0.append("[P0] Missing LOCK.md at contest workspace root.")

    if freeze and freeze not in status["lock_tasks"]:
        p0.append(f"[P0] {freeze} missing from LOCK.md.")
    if final:
        if not any(t["paper_state"].startswith("word") for t in status["tasks"].values()):
            main = _tex_text(contest_dir / "paper/main.tex")
            if (_body_state(main) == "placeholder" or any(marker in main for marker in
                    ("XXXXXX", "Problem contradiction +", "Keyword 1", "参赛论文题目", "关键词1"))):
                p0.append("[P0] paper/main.tex still has template placeholders.")
        expected = {f"q{i}" for i in range(1, status["declared_tasks"] + 1)}
        if not expected or expected != set(status["lock_tasks"]) or expected != set(status["tasks"]):
            p0.append("[P0] Check task count and entries in LOCK.md against src/ and results/.")
    _check_cross_imports(contest_dir, p0)

    for qid, info in status["tasks"].items():
        qup = qid.upper()
        if info["metrics_exists"]:
            if not info["metrics_valid"]:
                p0.append(f"[P0] {qup} results/{qid}/metrics.json invalid metrics: {info['metrics_err']}")
            elif info["has_nan_inf"]:
                p0.append(f"[P0] {qup} results/{qid}/metrics.json contains NaN/Inf.")
        if final and info["state"] != "FROZEN":
            p0.append(f"[P0] {qup} is not frozen ({info['state']}).")
        if info["state"] == "FROZEN" or qid == freeze:
            if not info["metrics_exists"]:
                p0.append(f"[P0] {qup} freeze check: results/{qid}/metrics.json is missing.")
            elif info["is_mock"]:
                p0.append(f"[P0] {qup} freeze check: results/{qid}/metrics.json still has is_mock=true.")
            if info["py_count"] > 0 and info["fig_count"] == 0:
                warnings.append(f"[WARN] {qup} is [FROZEN] with scripts but 0 PNG/PDF figures in results/{qid}/.")
        else:
            if info["py_count"] > 0 and not info["metrics_exists"]:
                warnings.append(f"[WARN] {qup} has {info['py_count']} script(s) but no results/{qid}/metrics.json yet.")
            if info["is_mock"]:
                warnings.append(f"[WARN] {qup} metrics.json is placeholder Mock (is_mock=true).")

        if final and info["paper_state"] not in REVIEWABLE:
            p0.append(f"[P0] {qup} manuscript: {info['paper_state']}. {info['next_action']}")
        elif final and info["review"] != "已核对":
            p0.append(f"[P0] {qup} 正文{info['review']}，核实后运行 review {qid}。")
    p0.extend(status["paper_issues"])
    return {"p0": p0, "warnings": warnings, "status": status}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify McmOps contest workspace integrity.")
    parser.add_argument("--dir", default=".", help="Contest workspace root directory (default: .)")
    parser.add_argument("--final", action="store_true", help="Require frozen tasks, a manuscript and up-to-date section reviews")
    parser.add_argument("--strict", action="store_true", help="Treat warnings as failures")
    parser.add_argument("--json", action="store_true", help="Print JSON output")
    args = parser.parse_args(argv)

    res = run_checks(Path(args.dir).resolve(), final=args.final)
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
