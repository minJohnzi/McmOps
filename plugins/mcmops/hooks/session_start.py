#!/usr/bin/env python3
"""SessionStart hook: inject compact LOCK.md + metrics.json status when inside a contest workspace."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

KNOWN_STATES = ("FROZEN", "LOCKED", "ACTIVE", "OPEN", "PENDING")


def _find_contest_root(payload: dict[str, Any]) -> Path | None:
    candidates: list[str] = []
    if isinstance(payload.get("cwd"), str) and payload["cwd"]:
        candidates.append(payload["cwd"])
    ws = payload.get("workspacePaths")
    if isinstance(ws, list):
        candidates.extend(str(p) for p in ws if p)

    for raw in candidates:
        cur = Path(raw).resolve()
        for base in [cur, *cur.parents]:
            lock_path = base / "LOCK.md"
            if lock_path.is_file() and not (base / "vault" / "00_MOC_总览.md").is_file():
                head = lock_path.read_text(encoding="utf-8", errors="replace")[:300]
                if "LOCK.md" in head or "竞赛决策状态锁" in head:
                    return base
    return None


def _summarize(contest_dir: Path) -> str:
    text = (contest_dir / "LOCK.md").read_text(encoding="utf-8", errors="replace")
    m_name = re.search(r"#\s*竞赛决策状态锁\s*\(LOCK\.md\s*·\s*([^)]+)\)", text)
    name = m_name.group(1).strip() if m_name else contest_dir.name
    m_mode = re.search(r"赛制：`([^`]+)`", text)
    mode = m_mode.group(1).strip().upper() if m_mode else "MCM"

    tasks: list[tuple[str, str, str, str]] = []
    rejected: list[str] = []
    section = ""
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if line.startswith("## "):
            section = "tasks" if "2." in line else ("rejected" if "3." in line else "other")
            continue
        if section == "tasks":
            mt = re.match(r"-\s*\*\*([Qq]\d+)\*\*\s*[：:]\s*`\[([^\]]+)\]`(.*)$", line)
            if mt:
                qid = mt.group(1).lower()
                bracket = mt.group(2)
                state = next((s for s in KNOWN_STATES if s in bracket.upper()), "PENDING")
                md = re.search(r"止损截止[：:]\s*([^|\]]+)", bracket)
                dl = md.group(1).strip() if md else "-"
                res_dir = contest_dir / "results" / qid
                mpath = res_dir / "metrics.json"
                m_tag = "no-metrics"
                if mpath.is_file():
                    try:
                        mdata = json.loads(mpath.read_text(encoding="utf-8"))
                        if not isinstance(mdata, dict) or str(mdata.get("task", "")).strip().lower() != qid:
                            m_tag = "task-mismatch"
                        else:
                            m_tag = "mock" if mdata.get("is_mock") else "metrics-present"
                    except Exception:
                        m_tag = "metrics-bad"
                figs = len([p for p in res_dir.iterdir() if p.suffix.lower() in {".png", ".pdf"}]) if res_dir.is_dir() else 0
                tasks.append((qid.upper(), state, dl, f"{m_tag}, figs={figs}"))
        elif section == "rejected" and line.startswith("- "):
            item = line[2:].strip()
            if item and "暂无" not in item:
                rejected.append(item)

    sys_lines = [
        f"[McmOps SessionBrief] Contest: {name} ({mode}) at {contest_dir}",
        ("- Read WORKFLOW.md and OUTLINE.md before resuming. Run status to check stale reviews."
         if all((contest_dir / p).is_file() for p in ("WORKFLOW.md", "OUTLINE.md"))
         else "- For analysis or continuation, add missing guides with mcmops.py outline --init. Do not reinitialize."),
        *[f"- {q}: [{s}] deadline={dl} ({extra})" for q, s, dl, extra in tasks],
        f"- Rejected entries ({len(rejected)}): " + (" ; ".join(rejected[:5]) if rejected else "none"),
        "- Rule reminder: Do NOT modify [FROZEN] src/qX/ files, never cross-import src/qX/, and never re-propose [REJECTED] ideas.",
    ]
    return "\n".join(sys_lines)


def main() -> int:
    try:
        raw = sys.stdin.read()
        payload = json.loads(raw) if raw.strip() else {}
        contest_dir = _find_contest_root(payload if isinstance(payload, dict) else {})
        if contest_dir is None:
            print("{}")
            return 0
        sys_msg = _summarize(contest_dir)
        out = {
            "injectSteps": [
                {
                    "systemMessage": {
                        "systemMessage": sys_msg,
                    }
                }
            ]
        }
        print(json.dumps(out, ensure_ascii=True))
    except Exception:
        print("{}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
