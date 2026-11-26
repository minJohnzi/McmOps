#!/usr/bin/env python3
"""Permanent regression verifier for McmOps vault integrity, links, statuses, and code snippets."""

from __future__ import annotations

import argparse
import glob
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
VAULT = REPO_ROOT / "vault"


def verify_structure_and_links(strict_promoted: bool = True) -> dict[str, int]:
    """Verify all image embeds, internal wikilinks, placeholders, Map cards, and collision reports."""
    md_files: list[Path] = [
        VAULT / "00_MOC_总览.md",
        VAULT / "01_概念翻译字典.md",
        VAULT / "02_算法路由与失效边界表.md",
        VAULT / "05_验证与写作弹药库.md",
    ]
    md_files.extend(sorted((VAULT / "03_视觉与代码组件库").glob("*.md")))
    md_files.extend(sorted((VAULT / "04_野路子破局点档案").glob("*.md")))

    embed_count = 0
    wiki_count = 0
    errors: list[str] = []

    for mf in md_files:
        txt = mf.read_text(encoding="utf-8")
        for bad in ["待首批", "完成首批"]:
            if bad in txt:
                errors.append(f"Placeholder '{bad}' in {mf.relative_to(REPO_ROOT)}")

        for m in re.finditer(r"!\[\[([^\]]+)\]\]", txt):
            embed_count += 1
            rel = m.group(1).split("|")[0].strip()
            t1 = mf.parent / rel.replace("/", os.sep)
            t2 = VAULT / rel.replace("/", os.sep)
            if not (t1.is_file() or t2.is_file()):
                errors.append(f"Missing embed '{rel}' in {mf.relative_to(REPO_ROOT)}")

        cleaned = re.sub(r"`[^`]+`", "", re.sub(r"!\[\[[^\]]+\]\]", "", txt))
        for m in re.finditer(r"\[\[([^\]]+)\]\]", cleaned):
            wiki_count += 1
            raw_link = m.group(1).split("|")[0].replace("\\", "").strip()
            c1 = VAULT / (raw_link.replace("/", os.sep) + ".md")
            c2 = VAULT / raw_link.replace("/", os.sep)
            if not (c1.is_file() or c2.is_file()):
                errors.append(f"Broken wikilink '[[{raw_link}]]' in {mf.relative_to(REPO_ROOT)}")

    reports = sorted((VAULT / "90_蒸馏档案" / "collisions").glob("*.md"))
    for rp in reports:
        rtxt = rp.read_text(encoding="utf-8")
        if strict_promoted:
            if "status: promoted" not in rtxt:
                errors.append(f"Report not status: promoted -> {rp.name}")
            if "Promote Checklist" in rtxt and "- [ ] " in rtxt.split("Promote Checklist", 1)[1]:
                errors.append(f"Unchecked Promote item in {rp.name}")

    cards = sorted((VAULT / "90_蒸馏档案" / "cards").rglob("*_card.md"))
    for cp in cards:
        ctxt = cp.read_text(encoding="utf-8")
        m = re.search(r"visual_verified_pages:\s*\[([^\]]+)\]", ctxt)
        pages = [int(x.strip()) for x in m.group(1).split(",") if x.strip()] if m else []
        if len(pages) < 12:
            errors.append(f"Card has <12 visually verified pages: {cp.relative_to(REPO_ROOT)}")
        if strict_promoted and "status: reduced" not in ctxt:
            errors.append(f"Card not status: reduced -> {cp.relative_to(REPO_ROOT)}")

    if errors:
        for err in errors:
            sys.stderr.write(f"ERROR: {err}\n")
        raise SystemExit(1)

    pngs = list((VAULT / "03_视觉与代码组件库" / "assets").glob("*.png"))
    vcards = list((VAULT / "03_视觉与代码组件库").glob("V_*.md"))
    ocards = list((VAULT / "04_野路子破局点档案").glob("O_*.md"))
    snippets = list((VAULT / "03_视觉与代码组件库" / "snippets").rglob("*.py"))

    return {
        "embeds": embed_count,
        "wikilinks": wiki_count,
        "reports": len(reports),
        "cards": len(cards),
        "pngs": len(pngs),
        "vcards": len(vcards),
        "ocards": len(ocards),
        "snippets": len(snippets),
    }


def run_all_snippets() -> int:
    """Execute every plotting and solver script in a clean temp output directory."""
    snippets = sorted((VAULT / "03_视觉与代码组件库" / "snippets").rglob("*.py"))
    with tempfile.TemporaryDirectory(prefix="mcmops_verify_") as tmp_dir:
        for sp in snippets:
            cmd = [sys.executable, str(sp)]
            if sp.parent.name == "plotting":
                cmd.extend(["--out-dir", tmp_dir])
            res = subprocess.run(cmd, capture_output=True, text=True, check=False)
            if res.returncode != 0:
                sys.stderr.write(f"SCRIPT_FAILED {sp.name}:\n{res.stderr}\n")
                raise SystemExit(1)
            print(f"SCRIPT_OK {sp.name} -> {res.stdout.strip()}")
    return len(snippets)


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify McmOps vault integrity and executable snippets.")
    parser.add_argument("--run-scripts", action="store_true", help="Execute all Python snippets in vault/03")
    parser.add_argument("--allow-pending", action="store_true", help="Allow unpromoted Stage 2 cards/collisions")
    args = parser.parse_args()

    stats = verify_structure_and_links(strict_promoted=not args.allow_pending)
    print(f"STRUCT_OK {stats}")
    if args.run_scripts:
        ran = run_all_snippets()
        print(f"SCRIPTS_ALL_OK count={ran}")
    print("VERIFY_VAULT_PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
