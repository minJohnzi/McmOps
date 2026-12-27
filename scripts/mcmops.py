#!/usr/bin/env python3
"""Unified zero-dependency McmOps CLI for Layer 2 contest init, vault search, LOCK control, and checks."""

from __future__ import annotations

import argparse
import ast
import importlib.util
import json
import re
import shutil
import tempfile
import subprocess
import sys
from pathlib import Path
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

REPO_ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_DIR = REPO_ROOT / "templates" / "contest-mva"
VAULT_DIR = REPO_ROOT / "vault"
SNIPPETS_DIR = VAULT_DIR / "03_视觉与代码组件库" / "snippets"


def _load_checker(contest_dir: Path | None = None):
    """Load standalone check_contest.py (preferring contest workspace copy if present)."""
    candidates = []
    if contest_dir is not None:
        candidates.append(contest_dir / "src" / "check_contest.py")
    candidates.append(TEMPLATE_DIR / "src" / "check_contest.py")
    for path in candidates:
        if path.is_file():
            spec = importlib.util.spec_from_file_location("mcmops_check_contest", path)
            if spec and spec.loader:
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                return mod
    raise FileNotFoundError(f"check_contest.py not found in {candidates}")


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


def _snippet_map() -> dict[str, Path]:
    return {p.stem: p for p in sorted(SNIPPETS_DIR.rglob("*.py"))}


def _copy_new(src: Path, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    with src.open("rb") as source, dest.open("xb") as output:
        shutil.copyfileobj(source, output)


def _check_destinations(target: Path, paths) -> None:
    for dest in paths:
        if not dest.resolve().is_relative_to(target):
            raise ValueError(f"Destination outside contest: {dest}")
        if dest.exists() or dest.is_symlink():
            raise FileExistsError(f"Existing file preserved: {dest}")
        if any(parent.exists() and not parent.is_dir() for parent in dest.parents):
            raise NotADirectoryError(f"Invalid destination: {dest}")


def _snippet_plan(target: Path, spec: str, task_id: str | None = None) -> dict[Path, Path]:
    scripts = _snippet_map()
    wanted = list(scripts) if spec.strip().lower() == "all" else [
        item.strip().removesuffix(".py") for item in spec.split(",") if item.strip()
    ]
    dest = target / "src" / "lib_snippets"
    if task_id:
        task = task_id.strip().lower()
        if not re.fullmatch(r"q[1-8]", task):
            raise ValueError(f"Invalid task: {task}")
        state = _load_checker().parse_lock_md(target)["tasks"].get(task)
        if not state:
            raise ValueError(f"{task} missing from LOCK.md")
        if state["state"] == "FROZEN":
            raise PermissionError(f"{task} is FROZEN. Unlock before editing.")
        dest = target / "src" / task
    plan = {}
    style = target / "src/plot_style.py"
    for stem in wanted:
        if stem == "plot_style":
            plan[style] = TEMPLATE_DIR / "src/plot_style.py"
        elif stem in scripts:
            plan[dest / scripts[stem].name] = scripts[stem]
        else:
            raise ValueError(f"Unknown snippet: {stem}")
    if task_id and not style.exists() and any(src.parent.name == "plotting" for src in plan.values()):
        plan[style] = TEMPLATE_DIR / "src/plot_style.py"
    return plan


def copy_selected_snippets(target_dir: Path, spec: str, task_id: str | None = None) -> list[str]:
    plan = _snippet_plan(target_dir, spec, task_id)
    if not plan:
        raise ValueError("No snippets selected")
    _check_destinations(target_dir, plan)
    for dest, src in plan.items():
        _copy_new(src, dest)
    return [dest.stem for dest in plan]


def create_guides(target: Path, name: str, tasks: list[str]) -> None:
    """Expand the task block once per actual LOCK entry, preserving existing notes."""
    template = (TEMPLATE_DIR / "OUTLINE.md").read_text(encoding="utf-8")
    before, tail = template.split("<!-- BEGIN TASK -->")
    block, after = tail.split("<!-- END TASK -->")
    sections = [block.strip().replace("{{n}}", q[1:]) for q in tasks]
    outline = before.replace("{{name}}", name) + "\n\n".join(sections) + after
    (target / "paper").mkdir(exist_ok=True)
    for filename, content in (
        ("paper/WRITING.md", (TEMPLATE_DIR / "paper/WRITING.md").read_text(encoding="utf-8")),
        ("WORKFLOW.md", (TEMPLATE_DIR / "WORKFLOW.md").read_text(encoding="utf-8")),
        ("OUTLINE.md", outline),
    ):
        try:
            with (target / filename).open("x", encoding="utf-8") as f:
                f.write(content)
        except FileExistsError:
            continue


def cmd_outline(args: argparse.Namespace) -> int:
    contest = Path(args.dir).resolve()
    path = contest / "OUTLINE.md"
    if args.init:
        lock = _load_checker().parse_lock_md(contest)
        if not lock["tasks"] or len(lock["tasks"]) != lock["n_tasks"]:
            print("ERROR: Check LOCK.md and its task count before creating an outline.", file=sys.stderr)
            return 1
        create_guides(contest, lock["name"], list(lock["tasks"]))
    if not path.is_file():
        print("ERROR: Missing OUTLINE.md. Use outline --init in the contest directory.", file=sys.stderr)
        return 1
    print(path.read_text(encoding="utf-8-sig"))
    return 0


def outline_summary(contest: Path) -> dict[str, str]:
    path = contest / "OUTLINE.md"
    if not path.is_file():
        return {}
    text = path.read_text(encoding="utf-8-sig")
    return dict(re.findall(r"^- (当前目标|下一步|阻塞)[：:][ \t]*(.*)$", text, re.M))


def cmd_init(args: argparse.Namespace) -> int:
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
        sys.stderr.write(
            f"ERROR: Refusing to initialize inside McmOps root ({REPO_ROOT}). Choose an external --out path.\n"
        )
        return 1

    root_files = ["AGENTS.md", "RUNBOOK.md", ".gitignore"]
    src_files = ["mock_handoff_example.py", "plot_style.py", "check_contest.py"]
    try:
        plan = _snippet_plan(target, args.copy_snippets)
        # plot_style is always installed as a core file.
        plan.pop(target / "src/plot_style.py", None)
        reserved = root_files + ["LOCK.md", "WORKFLOW.md", "OUTLINE.md", "paper/main.tex",
                                 "paper/sections", "paper/WRITING.md"]
        _check_destinations(target, [*(target / f for f in reserved),
                                     *(target / "src" / f for f in src_files), *plan])
    except (OSError, ValueError) as exc:
        print(f"INIT_REJECTED: {exc}", file=sys.stderr)
        return 1
    target.mkdir(parents=True, exist_ok=True)
    for fname in root_files:
        _copy_new(TEMPLATE_DIR / fname, target / fname)
    with (target / "LOCK.md").open("x", encoding="utf-8") as lock:
        lock.write(build_lock_md(args.name, args.mode, args.tasks))
    create_guides(target, args.name, [f"q{i}" for i in range(1, args.tasks + 1)])

    for sub in ["data/raw", "data/processed", "paper/figures"]:
        (target / sub).mkdir(parents=True, exist_ok=True)
        (target / sub / ".gitkeep").touch()

    paper = target / "paper"
    (paper / "sections").mkdir(exist_ok=True)
    main = (TEMPLATE_DIR / "paper" / f"main_{args.mode}.tex").read_text(encoding="utf-8")
    inputs = []
    for i in range(1, args.tasks + 1):
        inputs.append(rf"\input{{sections/q{i}}}")
        title = f"Task {i}" if args.mode == "mcm" else f"问题 {i}"
        with (paper / "sections" / f"q{i}.tex").open("x", encoding="utf-8") as section:
            section.write(
                f"% See paper/WRITING.md and OUTLINE.md (Q{i}). Replace these prompts with prose.\n"
                rf"% \subsection{{{title}}}\label{{sec:q{i}}}" "\n"
                "% Question and scope -> assumptions -> formulation -> solution method\n"
                "% Answer and comparison -> validation and limits -> downstream use\n"
                f"% Evidence: results/q{i}/metrics.json keys, figures and tests\n"
            )
    marker = "% McmOps task sections"
    with (paper / "main.tex").open("x", encoding="utf-8") as output:
        output.write(main.replace(marker, marker + "\n" + "\n".join(inputs)))
    (target / "src").mkdir(exist_ok=True)
    for src_file in src_files:
        _copy_new(TEMPLATE_DIR / "src" / src_file, target / "src" / src_file)

    for i in range(1, args.tasks + 1):
        (target / "src" / f"q{i}").mkdir(parents=True, exist_ok=True)
        (target / "src" / f"q{i}" / ".gitkeep").touch()
        (target / "results" / f"q{i}").mkdir(parents=True, exist_ok=True)
        (target / "results" / f"q{i}" / ".gitkeep").touch()

    for dest, source in plan.items():
        _copy_new(source, dest)
    if args.git_init:
        subprocess.run(["git", "init", str(target)], check=True)

    print(f"INIT_CONTEST_OK path={target} mode={args.mode} tasks={args.tasks} snippets={len(plan)}")
    print("先读 WORKFLOW.md。独立破题结束后，依据原题填写 OUTLINE.md，再按总纲推进。")
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    contest_dir = Path(args.dir).resolve()
    checker = _load_checker()
    st = checker.collect_status(contest_dir)
    st["outline"] = outline_summary(contest_dir)
    if args.format == "json":
        print(json.dumps(st, ensure_ascii=False, indent=2))
        return 0 if st["lock_exists"] else 1

    if not st["lock_exists"]:
        sys.stderr.write(f"ERROR: LOCK.md not found in {contest_dir}\n")
        return 1

    print(f"McmOps Contest: {st['name']} | mode={st['mode'].upper()} | tasks={st['n_tasks']} | rejected={len(st['rejected'])}")
    if st["outline"]:
        print("OUTLINE.md（执行前核对下方实际状态）")
        for key, value in st["outline"].items():
            print(f"  {key}：{value}")
    elif not (contest_dir / "OUTLINE.md").is_file():
        print("缺少总纲，可在赛题目录运行 outline --init 补建。")
    else:
        print("请查阅 OUTLINE.md 并补充接续位置。")
    for qid, info in st["tasks"].items():
        m_tag = "mock" if info["is_mock"] else ("ok" if info["metrics_valid"] and not info["has_nan_inf"] else ("bad" if info["metrics_exists"] else "-"))
        dl = info["deadline"] or "-"
        print(
            f"  {qid.upper():<3} [{info['state']:<7}] stop={dl:<10} | "
            f"正文={info['review']} | py={info['py_count']} metrics={m_tag:<4} handoff={info['handoff_count']} fig={info['fig_count']} {info.get('next_action', '')}"
        )
    if st["tasks"] and all(t["state"] == "FROZEN" for t in st["tasks"].values()):
        if all(t["review"] == "已核对" for t in st["tasks"].values()):
            print("下一步：执行 check --final --strict，随后人工核对论文、附件和最终 PDF。")
        else:
            print("计算已冻结，按 paper/WRITING.md 补齐正文并逐问核对后登记 review。")
    if st["rejected"]:
        print(f"Rejected ({len(st['rejected'])}): " + " ; ".join(st["rejected"][:3]))
    return 0


def _collect_search_files(scope: str) -> list[tuple[str, Path, str | None]]:
    """Return list of (scope_label, file_path, section_filter) triples."""
    items: list[tuple[str, Path, str | None]] = []
    if scope in ("all", "concepts"):
        items.append(("concepts", VAULT_DIR / "01_概念翻译字典.md", None))
    if scope in ("all", "routes"):
        items.append(("routes", VAULT_DIR / "02_算法路由与失效边界表.md", None))
    if scope in ("all", "visuals"):
        vdir = VAULT_DIR / "03_视觉与代码组件库"
        items.append(("visuals", vdir / "_INDEX.md", None))
        items.extend(("visuals", p, None) for p in sorted(vdir.glob("V_*.md")))
    if scope in ("all", "outliers"):
        odir = VAULT_DIR / "04_野路子破局点档案"
        items.append(("outliers", odir / "_INDEX.md", "before_sec2"))
        items.extend(("outliers", p, None) for p in sorted(odir.glob("O_*.md")))
    if scope in ("all", "blacklist"):
        items.append(("blacklist", VAULT_DIR / "04_野路子破局点档案" / "_INDEX.md", "only_sec2"))
    if scope in ("all", "writing"):
        items.append(("writing", VAULT_DIR / "05_验证与写作弹药库.md", None))
    if scope in ("all", "snippets"):
        items.extend(("snippets", p, None) for p in sorted(SNIPPETS_DIR.rglob("*.py")))
    return items


def _tokenize_query(query: str) -> tuple[str, list[str], list[str]]:
    q_low = query.strip().lower()
    raw_tokens = [t for t in re.split(r"[\s,，、/|+]+", q_low) if t]
    cjk_bigrams: list[str] = []
    for run in re.findall(r"[\u4e00-\u9fff]{3,}", q_low):
        for i in range(len(run) - 1):
            bg = run[i : i + 2]
            if bg not in cjk_bigrams:
                cjk_bigrams.append(bg)
    return q_low, raw_tokens, cjk_bigrams


def _score_line(text_low: str, q_low: str, tokens: list[str], bigrams: list[str], use_bigrams: bool) -> float:
    score = 0.0
    if q_low and q_low in text_low:
        score += 8.0
    for tok in tokens:
        if tok in text_low:
            score += 3.0
    if use_bigrams and bigrams:
        bg_hits = sum(1 for bg in bigrams if bg in text_low)
        if bg_hits > 0:
            score += 1.5 * bg_hits
    return score


def cmd_search(args: argparse.Namespace) -> int:
    q_low, tokens, bigrams = _tokenize_query(args.query)
    if not q_low:
        sys.stderr.write("ERROR: Empty search query.\n")
        return 1

    entries: list[tuple[str, Path, int, str, str]] = []
    for sc, fpath, sec_filter in _collect_search_files(args.scope):
        if not fpath.is_file():
            continue
        heading = fpath.stem
        lines = fpath.read_text(encoding="utf-8", errors="replace").splitlines()
        in_sec2 = False
        for idx, line in enumerate(lines, start=1):
            stripped = line.strip()
            if stripped.startswith("## 2."):
                in_sec2 = True
            elif stripped.startswith("## ") and in_sec2 and not stripped.startswith("## 2."):
                in_sec2 = False
            if sec_filter == "before_sec2" and in_sec2:
                continue
            if sec_filter == "only_sec2" and not in_sec2:
                continue
            if stripped.startswith("#"):
                heading = stripped.lstrip("# ").strip()
            if not stripped or re.fullmatch(r"[\|\s:\-]+", stripped):
                continue
            entries.append((sc, fpath, idx, heading, stripped))

    def _run_pass(use_bigrams: bool) -> list[tuple[float, str, Path, int, str, str]]:
        hits = []
        for sc, fpath, idx, heading, stripped in entries:
            haystack = f"{fpath.stem} {heading} {stripped}".lower()
            s = _score_line(haystack, q_low, tokens, bigrams, use_bigrams=use_bigrams)
            if s > 0:
                hits.append((s, sc, fpath, idx, heading, stripped))
        hits.sort(key=lambda r: (-r[0], str(r[2]), r[3]))
        return hits

    results = _run_pass(use_bigrams=False)
    if len(results) < 3 and bigrams:
        results = _run_pass(use_bigrams=True)

    top_hits = results[: args.top]
    if not top_hits:
        print(f"No vault matches for query: {args.query}")
        return 0

    for score, sc, fpath, idx, heading, snippet in top_hits:
        rel = fpath.relative_to(REPO_ROOT).as_posix()
        clean_snip = re.sub(r"\s+", " ", snippet)
        if len(clean_snip) > 170:
            clean_snip = clean_snip[:167] + "..."
        print(f"[{sc}] {rel}:{idx} (score={score:.1f}) | {heading}\n  {clean_snip}")
    return 0


def cmd_list_snippets(_args: argparse.Namespace) -> int:
    scripts = sorted(SNIPPETS_DIR.rglob("*.py"))
    print(f"Available vault/03 snippets ({len(scripts)}):")
    for sp in scripts:
        cat = sp.parent.name
        summary = ""
        try:
            doc = ast.get_docstring(ast.parse(sp.read_text(encoding="utf-8", errors="replace")))
            if doc:
                summary = doc.strip().splitlines()[0]
        except Exception:
            summary = ""
        print(f"  [{cat:<8}] {sp.stem:<44} | {summary}")
    return 0


def cmd_pull(args: argparse.Namespace) -> int:
    target = Path(args.to).resolve()
    if not target.is_dir():
        sys.stderr.write(f"ERROR: Target contest dir does not exist: {target}\n")
        return 1
    try:
        copied = copy_selected_snippets(target, args.stems, task_id=args.task)
    except (OSError, ValueError) as exc:
        sys.stderr.write(f"ERROR: {exc}\n")
        return 1
    dest_hint = f"src/{args.task.lower()}/" if args.task else "src/lib_snippets/"
    print(f"PULL_OK copied={','.join(copied)} -> {target / dest_hint}")
    return 0


def _record_review(root: Path, checker, qid: str, digest: str | None = None) -> None:
    """Only replace the progress token; keep the rest of the outline intact."""
    path = root / "OUTLINE.md"
    if not path.is_file():
        if digest:
            raise ValueError("Missing OUTLINE.md. Run outline --init first.")
        return
    original = path.read_bytes()
    text = original.decode("utf-8")
    tasks = [qid] if digest else list(checker.parse_lock_md(root)["tasks"])
    for task in tasks:
        if not digest and qid not in checker.upstream_tasks(root, task):
            continue
        line = checker.progress_line(text, task)
        if not line:
            if digest:
                raise ValueError(f"Add '- 写作进度：待写' under '### {task.upper()}' in OUTLINE.md.")
            continue
        old = line[1]
        if not digest and not old.startswith(("已核对", "初稿", "待并入")):
            continue
        tail = re.sub(r"^(?:已核对|待写|初稿|待复核|待并入|待核对)(?:[ \t]*<!-- review:[0-9a-f]+ -->)?", "", old)
        token = f"已核对 <!-- review:{digest} -->" if digest else "待复核"
        text = text[:line.start(1)] + token + tail + text[line.end(1):]
    if text.encode("utf-8") == original:
        return
    with tempfile.NamedTemporaryFile(dir=root, delete=False) as f:
        tmp = Path(f.name)
        f.write(text.encode("utf-8"))
    try:
        if path.read_bytes() != original:
            raise ValueError("OUTLINE.md changed during update. Reload and retry.")
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


def cmd_review(args: argparse.Namespace) -> int:
    root = Path(args.dir).resolve()
    checker = _load_checker()
    qid = args.task.lower()
    st = checker.collect_status(root)
    info = st["tasks"].get(qid)
    if not info or info["state"] != "FROZEN":
        print(f"REVIEW_REJECTED: {qid} must be frozen.", file=sys.stderr)
        return 1
    if (not info["metrics_valid"] or info["has_nan_inf"] or info["is_mock"]
            or info["paper_state"] not in checker.REVIEWABLE or st["paper_issues"]):
        print(f"REVIEW_REJECTED: {info['next_action']} {st['paper_issues']}", file=sys.stderr)
        return 1
    digest = checker.review_digest(root, qid, info["paper_state"])
    _record_review(root, checker, qid, digest)
    print(f"REVIEW_RECORDED {qid.upper()} in OUTLINE.md")
    return 0


def cmd_lock(args: argparse.Namespace) -> int:
    contest_dir = Path(args.dir).resolve()
    lock_path = contest_dir / "LOCK.md"
    if not lock_path.is_file():
        sys.stderr.write(f"ERROR: LOCK.md not found in {contest_dir}\n")
        return 1

    mt = re.fullmatch(r"q([1-8])", args.task.strip(), re.I)
    if not mt:
        sys.stderr.write(f"ERROR: Invalid task '{args.task}'. Expected q1..q8.\n")
        return 1
    q_label = f"Q{mt.group(1)}"
    new_state = args.state.upper()
    if new_state == "FROZEN":
        # Evaluate the proposed state before touching LOCK.md, even for older workspaces.
        result = _load_checker().run_checks(contest_dir, freeze=q_label.lower())
        for issue in result["p0"] + result["warnings"]:
            print(issue, file=sys.stderr)
        if result["p0"]:
            print("FREEZE_REJECTED: LOCK.md unchanged", file=sys.stderr)
            return 1

    lines = lock_path.read_text(encoding="utf-8", errors="replace").splitlines()
    updated = False
    out_lines: list[str] = []
    pat = re.compile(rf"^(-\s*\*\*{q_label}\*\*\s*[：:]\s*)`\[([^\]]+)\]`(.*)$")
    for line in lines:
        m = pat.match(line.strip())
        if m:
            prefix, bracket, old_tail = m.group(1), m.group(2), m.group(3)
            md = re.search(r"止损截止[：:]\s*([^|\]]+)", bracket)
            new_bracket = f"{new_state} | 止损截止：{md.group(1).strip()}" if md else new_state
            tail = f" {args.note.strip()}" if args.note is not None else old_tail
            out_lines.append(f"{prefix}`[{new_bracket}]`{tail}")
            updated = True
        else:
            out_lines.append(line)

    if not updated:
        sys.stderr.write(f"ERROR: Task {q_label} entry not found in {lock_path}\n")
        return 1

    if new_state != "FROZEN" and "FROZEN" in bracket.upper():
        _record_review(contest_dir, _load_checker(), q_label.lower())
    lock_path.write_text("\n".join(out_lines) + "\n", encoding="utf-8")
    print(f"LOCK_OK {q_label} -> [{new_state}] in {lock_path}")
    if new_state == "FROZEN":
        print(f"{q_label} 计算冻结。按 paper/WRITING.md 撰写或复核本问正文，回填 OUTLINE.md。")
    elif "FROZEN" in bracket.upper():
        print(f"{q_label} 已解冻。请在 OUTLINE.md 标记本问正文、受影响的下游及摘要待复核。")
    return 0


def cmd_reject(args: argparse.Namespace) -> int:
    contest_dir = Path(args.dir).resolve()
    lock_path = contest_dir / "LOCK.md"
    if not lock_path.is_file():
        sys.stderr.write(f"ERROR: LOCK.md not found in {contest_dir}\n")
        return 1

    note = args.note.strip()
    if not note:
        sys.stderr.write("ERROR: --note cannot be empty.\n")
        return 1

    lines = lock_path.read_text(encoding="utf-8", errors="replace").splitlines()
    sec3_idx = next((i for i, ln in enumerate(lines) if ln.strip().startswith("## 3.")), None)
    if sec3_idx is None:
        lines.extend(["", "## 3. 已明确驳回方案及原因 `[REJECTED]`（新会话严禁重提）", f"- {note}"])
    else:
        insert_at = len(lines)
        for j in range(sec3_idx + 1, len(lines)):
            if lines[j].strip().startswith("## "):
                insert_at = j
                break
        head = lines[: sec3_idx + 1]
        body = [ln for ln in lines[sec3_idx + 1 : insert_at] if ln.strip() != "- （暂无）" and ln.strip() != ""]
        tail = lines[insert_at:]
        body.append(f"- {note}")
        lines = head + body + ([""] + tail if tail else [])

    lock_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"REJECT_OK added to {lock_path}")
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    contest_dir = Path(args.dir).resolve()
    checker = _load_checker()
    argv = ["--dir", str(contest_dir)]
    if args.final:
        argv.append("--final")
    if args.strict:
        argv.append("--strict")
    if args.json:
        argv.append("--json")
    return int(checker.main(argv))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="mcmops", description="McmOps Unified Wartime & Vault CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Initialize an external Layer 2 contest workspace")
    p_init.add_argument("--name", required=True)
    p_init.add_argument("--mode", choices=["mcm", "cumcm"], default="mcm")
    p_init.add_argument("--tasks", type=int, default=4)
    p_init.add_argument("--out", required=True)
    p_init.add_argument("--copy-snippets", default="")
    p_init.add_argument("--git-init", action="store_true")
    p_init.add_argument("--allow-inside-repo", action="store_true")
    p_init.set_defaults(func=cmd_init)

    p_outline = sub.add_parser("outline", help="Read the contest outline or add missing guidance files")
    p_outline.add_argument("--dir", default=".")
    p_outline.add_argument("--init", action="store_true", help="Add missing outline, workflow and writing guide")
    p_outline.set_defaults(func=cmd_outline)

    p_status = sub.add_parser("status", help="Inspect LOCK.md and live metrics/figures status")
    p_status.add_argument("--dir", default=".")
    p_status.add_argument("--format", choices=["text", "json"], default="text")
    p_status.set_defaults(func=cmd_status)

    p_search = sub.add_parser("search", help="Search McmOps vault knowledge, rules, blacklist, and snippets")
    p_search.add_argument("query")
    p_search.add_argument(
        "--scope",
        choices=["all", "concepts", "routes", "visuals", "outliers", "blacklist", "writing", "snippets"],
        default="all",
    )
    p_search.add_argument("--top", type=int, default=8)
    p_search.set_defaults(func=cmd_search)

    p_list = sub.add_parser("list-snippets", help="List all verified plotting and solver snippets in vault/03")
    p_list.set_defaults(func=cmd_list_snippets)

    p_pull = sub.add_parser("pull", help="Copy vault/03 snippets or plot_style.py into a contest workspace")
    p_pull.add_argument("stems", help="Comma-separated snippet stems, 'all', or 'plot_style'")
    p_pull.add_argument("--to", required=True, help="Target contest workspace directory")
    p_pull.add_argument("--task", default=None, help="Optional qX subdirectory (enforces LOCK.md [FROZEN] guard)")
    p_pull.add_argument("--force", action="store_true", help="Legacy flag, never overwrites files or overrides a frozen task")
    p_pull.set_defaults(func=cmd_pull)

    p_review = sub.add_parser("review", help="Record an actual section review against current evidence")
    p_review.add_argument("task", help="Reviewed task ID, e.g. q1")
    p_review.add_argument("--dir", default=".")
    p_review.set_defaults(func=cmd_review)

    p_lock = sub.add_parser("lock", help="Update a task state in LOCK.md while preserving its deadline")
    p_lock.add_argument("task", help="Task ID such as q1..q8")
    p_lock.add_argument("--state", required=True, choices=["PENDING", "OPEN", "ACTIVE", "FROZEN", "LOCKED"])
    p_lock.add_argument("--note", default=None)
    p_lock.add_argument("--dir", default=".")
    p_lock.set_defaults(func=cmd_lock)

    p_rej = sub.add_parser("reject", help="Append a rejected approach under LOCK.md Section 3")
    p_rej.add_argument("--note", required=True)
    p_rej.add_argument("--dir", default=".")
    p_rej.set_defaults(func=cmd_reject)

    p_chk = sub.add_parser("check", help="Run mechanical P0/WARN checks on a contest workspace")
    p_chk.add_argument("--dir", default=".")
    p_chk.add_argument("--final", action="store_true", help="Require frozen tasks, a manuscript and up-to-date section reviews")
    p_chk.add_argument("--strict", action="store_true")
    p_chk.add_argument("--json", action="store_true")
    p_chk.set_defaults(func=cmd_check)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
