"""Minimal 20-line Mock Handoff & SSOT metrics.json pattern (unblocks downstream tasks)."""

from __future__ import annotations

import csv
import json
from pathlib import Path


def write_mock_q1_handoff(out_dir: Path) -> None:
    """Emit schema-exact mock handoff CSV and structured metrics.json for Task 2 development."""
    out_dir.mkdir(parents=True, exist_ok=True)
    if any((out_dir / name).exists() for name in ("metrics.json", "handoff_q1_to_q2.csv")):
        raise SystemExit("Mock cancelled: Q1 outputs already exist.")
    rows = [("node_id", "baseline_score", "capacity_limit"), ("N1", 0.84, 120.0), ("N2", 0.67, 95.0)]
    with (out_dir / "handoff_q1_to_q2.csv").open("w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(rows)
    (out_dir / "metrics.json").write_text(
        json.dumps({"task": "q1", "is_mock": True, "mean_score": 0.755}, indent=2),
        encoding="utf-8",
    )


if __name__ == "__main__":
    write_mock_q1_handoff(Path(__file__).resolve().parents[1] / "results" / "q1")
