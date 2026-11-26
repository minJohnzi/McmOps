#!/usr/bin/env python3
"""Backward-compatible wrapper delegating `init_contest.py` invocations to `mcmops.py init`."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mcmops  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    raw = sys.argv[1:] if argv is None else argv
    return mcmops.main(["init", *raw])


if __name__ == "__main__":
    raise SystemExit(main())
