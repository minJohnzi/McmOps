#!/usr/bin/env python3
"""Reusable McmOps Plotting Template: Multi-Phase Perturbation & Dual Inset Zooms.

Synthesizes the best visual layout patterns from:
  - 2024_MCM_A paper_02 (p.15): Three-phase shaded background + top bracket labels.
  - 2024_MCM_A paper_03 (p.18): Dual zoom-in inset windows + t1/t2 markers + Recovery Time arrow.

Uses clean synthetic ecological/system dynamics data for standalone verification.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from mpl_toolkits.axes_grid1.inset_locator import inset_axes, mark_inset


def generate_synthetic_perturbation() -> tuple[np.ndarray, np.ndarray, np.ndarray, dict]:
    """Generate synthetic focal and background trajectories with an impulse shock."""
    t = np.linspace(0, 150, 601)
    t_shock = 70.0
    t_recover = 88.0

    # Focal high-magnitude species/system indicator
    base_focal = 100.0 + 3.5 * np.sin(2 * np.pi * t / 14.0)
    shock_mask = t >= t_shock
    dt = np.maximum(0.0, t - t_shock)
    # Sharp drop followed by damped overshoot rebound back to equilibrium
    impulse = np.where(
        shock_mask,
        -42.0 * np.exp(-dt / 4.2) * np.cos(0.28 * dt) + 12.0 * np.exp(-dt / 9.0) * np.sin(0.22 * dt),
        0.0,
    )
    y_focal = base_focal + impulse

    # Low-magnitude secondary/underlying component (easily occluded without zoom)
    base_sub = 16.0 + 0.9 * np.sin(2 * np.pi * t / 14.0 + 0.8)
    sub_impulse = np.where(
        shock_mask,
        6.5 * np.exp(-dt / 6.5) * np.sin(0.26 * dt),
        0.0,
    )
    y_sub = base_sub + sub_impulse

    meta = {
        "t_shock": t_shock,
        "t_recover": t_recover,
        "recovery_time": int(t_recover - t_shock),
    }
    return t, y_focal, y_sub, meta


def plot_recovery_with_insets(out_dir: Path) -> tuple[Path, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    t, y_focal, y_sub, meta = generate_synthetic_perturbation()
    t1, t2 = meta["t_shock"], meta["t_recover"]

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

    fig, ax = plt.subplots(figsize=(10.5, 5.4), dpi=220)

    # Three-phase shaded background (Adjustment / Perturbation / Recovery)
    ax.axvspan(0, 50, color="#E6F0FA", alpha=0.55, zorder=0)
    ax.axvspan(50, 105, color="#FFF3E0", alpha=0.55, zorder=0)
    ax.axvspan(105, 150, color="#E8F5E9", alpha=0.55, zorder=0)

    ax.plot(t, y_focal, color="#1F4E78", lw=2.0, label="Focal System State")
    ax.plot(t, y_sub, color="#2E8B57", lw=1.8, linestyle="-.", label="Secondary Component")

    # Shock vertical marker
    ax.axvline(t1, color="#D95F02", linestyle="--", lw=1.3)
    ax.annotate(
        f"Shock Impulse ($t_1={int(t1)}$)",
        xy=(t1, 62),
        xytext=(t1 - 36, 42),
        arrowprops=dict(arrowstyle="->", color="#D95F02", lw=1.3),
        fontsize=9.5,
        color="#B84A00",
        fontweight="bold",
    )

    ax.set_xlim(0, 150)
    ax.set_ylim(0, 145)
    ax.set_xlabel("Simulation Time Step ($t$)", fontsize=10.5)
    ax.set_ylabel("Normalized State Level", fontsize=10.5)
    ax.set_title("Multi-Phase Impulse Perturbation & Dual-Scale Recovery Analysis", fontsize=12, fontweight="bold", pad=18)

    # Top phase labels
    for x_mid, label in [(25, "Warm-up / Baseline"), (77.5, "Shock & Recovery Window"), (127.5, "Post-Recovery Equilibrium")]:
        ax.text(x_mid, 140, label, ha="center", va="top", fontsize=9, color="#334155", fontweight="bold")

    # Left Inset Zoom: Focal System with t1, t2 anchors and Recovery Time double arrow
    axins1 = inset_axes(ax, width="30%", height="34%", loc="lower left", bbox_to_anchor=(0.04, 0.10, 1, 1), bbox_transform=ax.transAxes)
    win1 = (t >= 60) & (t <= 102)
    axins1.plot(t[win1], y_focal[win1], color="#1F4E78", lw=1.7)
    y_t1 = float(np.interp(t1, t, y_focal))
    y_t2 = float(np.interp(t2, t, y_focal))
    axins1.scatter([t1, t2], [y_t1, y_t2], color="#D62728", s=26, zorder=5)
    axins1.annotate("", xy=(t2, 114), xytext=(t1, 114), arrowprops=dict(arrowstyle="<->", color="#D62728", lw=1.2))
    axins1.text((t1 + t2) / 2, 116, f"Recovery: {meta['recovery_time']} steps", ha="center", fontsize=8, color="#B91C1C", fontweight="bold")
    axins1.set_xlim(62, 100)
    axins1.set_ylim(50, 126)
    axins1.set_title("Zoom A: Focal Component", fontsize=8.5, pad=3)
    axins1.tick_params(labelsize=7.5)
    mark_inset(ax, axins1, loc1=1, loc2=2, fc="none", ec="#64748B", ls=":", lw=1.0)

    # Right Inset Zoom: Secondary low-magnitude component
    axins2 = inset_axes(ax, width="28%", height="30%", loc="lower right", bbox_to_anchor=(-0.03, 0.14, 1, 1), bbox_transform=ax.transAxes)
    axins2.plot(t[win1], y_sub[win1], color="#2E8B57", lw=1.6, linestyle="-.")
    axins2.axvline(t1, color="#D95F02", linestyle="--", lw=1.0)
    axins2.set_xlim(62, 100)
    axins2.set_ylim(12, 24)
    axins2.set_title("Zoom B: Secondary Component", fontsize=8.5, pad=3)
    axins2.tick_params(labelsize=7.5)
    mark_inset(ax, axins2, loc1=2, loc2=4, fc="none", ec="#64748B", ls=":", lw=1.0)

    ax.legend(loc="upper right", bbox_to_anchor=(0.99, 0.90), frameon=True, framealpha=0.9, fontsize=9)
    fig.tight_layout()

    png_path = out_dir / "inset_zoom_recovery_timeseries.png"
    pdf_path = out_dir / "inset_zoom_recovery_timeseries.pdf"
    fig.savefig(png_path, dpi=220, bbox_inches="tight")
    fig.savefig(pdf_path, bbox_inches="tight")
    plt.close(fig)
    return png_path, pdf_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify recovery timeseries inset zoom plot.")
    parser.add_argument(
        "--out-dir",
        default=r"e:\McmOps\distill\.tmp\snippet_verify",
        help="Directory to save generated PNG/PDF artifacts.",
    )
    args = parser.parse_args()
    png_path, pdf_path = plot_recovery_with_insets(Path(args.out_dir))
    assert png_path.exists() and png_path.stat().st_size > 10_000
    assert pdf_path.exists() and pdf_path.stat().st_size > 5_000
    print(f"VERIFIED_PLOT: {png_path} ({png_path.stat().st_size} bytes)")
    print(f"VERIFIED_PLOT: {pdf_path} ({pdf_path.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
