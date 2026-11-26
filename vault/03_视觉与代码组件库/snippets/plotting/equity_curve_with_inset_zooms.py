#!/usr/bin/env python3
"""Reusable McmOps Plotting Template: Equity / Cumulative Performance with 3 Inset Zooms & Ablation Fill.

Synthesizes the best visual layout patterns from:
  - 2022_MCM_C paper_03 (p.16, p.18): Long-horizon trajectory with 3 inset zoom panels & trade action badges.
  - 2022_MCM_C paper_03 (p.19): Shaded ablation gain area (`Additional benefits`) between Base & Revised curves.

Uses clean synthetic backtest curves for standalone verification.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from mpl_toolkits.axes_grid1.inset_locator import inset_axes, mark_inset


def generate_synthetic_equity() -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Generate synthetic baseline vs revised cumulative wealth curves and action points."""
    rng = np.random.default_rng(42)
    days = np.arange(0, 1200)
    base_ret = 0.0020 + 0.012 * rng.standard_normal(len(days))
    # Revised strategy reduces drawdown & slightly lifts drift
    rev_ret = np.where(base_ret < -0.018, -0.006, base_ret + 0.00055)

    wealth_base = 1000.0 * np.cumprod(1.0 + base_ret)
    wealth_rev = 1000.0 * np.cumprod(1.0 + rev_ret)

    buy_idx = np.array([120, 155, 520, 565, 920, 965])
    sell_idx = np.array([140, 185, 545, 590, 945, 990])
    return days, wealth_base, wealth_rev, buy_idx, sell_idx


def plot_equity_with_insets(out_dir: Path) -> tuple[Path, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    days, w_base, w_rev, buy_idx, sell_idx = generate_synthetic_equity()

    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "grid.alpha": 0.25,
            "grid.linestyle": "--",
        }
    )

    fig, ax = plt.subplots(figsize=(11.0, 5.8), dpi=220)

    ax.plot(days, w_rev, color="#1F77B4", lw=2.0, label="Revised Strategy (Risk-Gated)")
    ax.plot(days, w_base, color="#2E8B57", lw=1.7, linestyle="--", label="Baseline Strategy")
    ax.fill_between(
        days,
        w_base,
        w_rev,
        where=(w_rev >= w_base),
        color="#A6CEE3",
        alpha=0.38,
        label="Additional Benefits (Model Revision)",
    )

    ax.set_xlim(0, 1200)
    ax.set_ylim(0, max(w_rev.max(), w_base.max()) * 1.38)
    ax.set_xlabel("Trading Day Index ($t$)", fontsize=10.5)
    ax.set_ylabel("Cumulative Portfolio Value (USD)", fontsize=10.5)
    ax.set_title("Long-Horizon Ablation Curve with Local Action Zoom Panels", fontsize=12, fontweight="bold")

    # Three evenly placed inset zoom windows across upper canvas
    windows = [
        ("Early Regime", (105, 198), (0.04, 0.56)),
        ("Mid Consolidation", (505, 602), (0.37, 0.56)),
        ("Late Acceleration", (905, 1002), (0.70, 0.56)),
    ]

    for title, (x0, x1), (bx, by) in windows:
        axins = inset_axes(
            ax,
            width="24%",
            height="28%",
            loc="lower left",
            bbox_to_anchor=(bx, by, 1, 1),
            bbox_transform=ax.transAxes,
        )
        mask = (days >= x0) & (days <= x1)
        axins.plot(days[mask], w_rev[mask], color="#1F77B4", lw=1.5)
        axins.plot(days[mask], w_base[mask], color="#2E8B57", lw=1.2, ls="--")

        b_in = buy_idx[(buy_idx >= x0) & (buy_idx <= x1)]
        s_in = sell_idx[(sell_idx >= x0) & (sell_idx <= x1)]
        axins.scatter(b_in, w_rev[b_in], color="#0284C7", marker="^", s=36, zorder=5, label="Buy")
        axins.scatter(s_in, w_rev[s_in], color="#DC2626", marker="v", s=36, zorder=5, label="Sell")
        for idx in b_in[:1]:
            axins.annotate(
                "Buy",
                xy=(idx, w_rev[idx]),
                xytext=(idx + 4, w_rev[idx] * 0.96),
                fontsize=7.5,
                bbox=dict(boxstyle="round,pad=0.2", fc="#E0F2FE", ec="#0284C7", lw=0.7),
            )
        axins.set_xlim(x0, x1)
        ymin = min(w_base[mask].min(), w_rev[mask].min()) * 0.92
        ymax = max(w_base[mask].max(), w_rev[mask].max()) * 1.08
        axins.set_ylim(ymin, ymax)
        axins.set_title(title, fontsize=8.5, pad=3)
        axins.tick_params(labelsize=7)
        mark_inset(ax, axins, loc1=3, loc2=4, fc="none", ec="#64748B", ls=":", lw=0.9)

    ax.legend(loc="lower right", frameon=True, framealpha=0.92, fontsize=9)
    fig.tight_layout()

    png_path = out_dir / "equity_curve_with_inset_zooms.png"
    pdf_path = out_dir / "equity_curve_with_inset_zooms.pdf"
    fig.savefig(png_path, dpi=220, bbox_inches="tight")
    fig.savefig(pdf_path, bbox_inches="tight")
    plt.close(fig)
    return png_path, pdf_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify equity curve with 3 inset zoom panels.")
    parser.add_argument(
        "--out-dir",
        default=r"e:\McmOps\distill\.tmp\snippet_verify",
        help="Directory to save generated PNG/PDF artifacts.",
    )
    args = parser.parse_args()
    png_path, pdf_path = plot_equity_with_insets(Path(args.out_dir))
    assert png_path.exists() and png_path.stat().st_size > 10_000
    assert pdf_path.exists() and pdf_path.stat().st_size > 5_000
    print(f"VERIFIED_PLOT: {png_path} ({png_path.stat().st_size} bytes)")
    print(f"VERIFIED_PLOT: {pdf_path} ({pdf_path.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
