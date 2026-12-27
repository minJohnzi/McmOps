#!/usr/bin/env python3
"""PreToolUse hook: guard [FROZEN] src/qX/ directories and cross-task imports inside contest workspaces."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any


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


def _frozen_tasks(lock_path: Path) -> set[str]:
    frozen: set[str] = set()
    in_sec2 = False
    for raw_line in lock_path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw_line.strip()
        if line.startswith("## "):
            in_sec2 = "2." in line
            continue
        if in_sec2:
            mt = re.match(r"-\s*\*\*([Qq]\d+)\*\*\s*[：:]\s*`\[([^\]]+)\]`", line)
            if mt and "FROZEN" in mt.group(2).upper():
                frozen.add(mt.group(1).lower())
    return frozen


def _extract_args(payload: dict[str, Any]) -> dict[str, Any]:
    tc = payload.get("toolCall")
    if not isinstance(tc, dict):
        return {}
    args = tc.get("args", {})
    if isinstance(args, str):
        try:
            args = json.loads(args)
        except Exception:
            return {}
    return args if isinstance(args, dict) else {}


def _resolve_target(raw_path: str, cwd_str: str, contest_root: Path | None) -> Path:
    p = Path(raw_path)
    if p.is_absolute():
        return p.resolve()
    base = Path(cwd_str).resolve() if cwd_str else (contest_root or Path.cwd())
    return (base / p).resolve()


def main() -> int:
    contest_root = None
    try:
        raw = sys.stdin.read()
        payload = json.loads(raw) if raw.strip() else {}
        if not isinstance(payload, dict):
            print('{"decision": "allow"}')
            return 0

        contest_root = _find_contest_root(payload)
        args = _extract_args(payload)
        raw_path = next(
            (
                str(args[k])
                for k in (
                    "Path", "path", "filePath", "TargetFile", "targetFile",
                    "target_file", "file_path", "AbsolutePath", "absolutePath",
                )
                if args.get(k)
            ),
            "",
        )
        if not raw_path:
            print('{"decision": "allow"}')
            return 0

        target = _resolve_target(raw_path, str(payload.get("cwd", "")), contest_root)
        if contest_root is None or not target.is_relative_to(contest_root):
            contest_root = _find_contest_root({"cwd": str(target.parent)})
            if contest_root is None:
                print('{"decision": "allow"}')
                return 0
        try:
            rel = target.relative_to(contest_root).as_posix()
        except ValueError:
            print('{"decision": "allow"}')
            return 0

        mq = re.match(r"^src/(q\d+)(?:/|$)", rel, re.I)
        if not mq:
            print('{"decision": "allow"}')
            return 0

        qid = mq.group(1).lower()
        cur_num = int(qid[1:])

        if qid in _frozen_tasks(contest_root / "LOCK.md"):
            msg = (
                f"McmOps 护栏拦截：{qid.upper()} 在 LOCK.md 中已冻结 [FROZEN]，"
                f"禁止直接修改 {rel}！请先汇报用户并用 `mcmops.py lock {qid} --state ACTIVE` 解冻后再改。"
            )
            print(json.dumps({"decision": "deny", "reason": msg}, ensure_ascii=True))
            return 0

        if rel.lower().endswith(".py"):
            text_blob = "\n".join(
                str(args[k])
                for k in (
                    "Content", "Replacement", "ReplacementContent", "replacementContent",
                    "CodeContent", "codeContent", "content", "new_string", "newString", "replacement",
                )
                if isinstance(args.get(k), str)
            )
            for mm in re.finditer(r"(?m)^\s*(?:(?:from|import)\s+(?:src\.)?|from\s+src\s+import\s+)q(\d+)\b", text_blob, re.I):
                other_num = int(mm.group(1))
                if other_num != cur_num:
                    msg = (
                        f"McmOps 护栏拦截：禁止 {rel} 跨问导入 q{other_num}！"
                        f"违反分问沙盒铁律，请改用 results/q{other_num}/handoff_q{other_num}_to_{qid}.csv。"
                    )
                    print(json.dumps({"decision": "deny", "reason": msg}, ensure_ascii=True))
                    return 0

        print('{"decision": "allow"}')
    except Exception:
        if contest_root is not None:
            print('{"decision":"deny","reason":"Cannot verify contest write. Check LOCK.md and target path."}')
        else:
            print('{"decision": "allow"}')
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
