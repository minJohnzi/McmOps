"""Clean synthetic template: Nested Donut allocation + discrete step-sensitivity chart."""

from __future__ import annotations

import argparse
import os
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def render_nested_donut_and_step_sensitivity(out_dir: str) -> tuple[str, str]:
    """Generate a dual-panel figure: nested quota donut and discrete horizon step plot."""
    os.makedirs(out_dir, exist_ok=True)
    plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False

    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.8), dpi=220)
    fig.patch.set_facecolor("#FFFFFF")

    # --- Panel A: Nested Donut (Region inner + Sector outer) ---
    ax0 = axes[0]
    regions = ["Region A", "Region B", "Region C", "Region D"]
    # Synthetic allocation shares [Municipal, Industrial, Agricultural]
    sector_matrix = np.array([
        [12.0, 14.0, 10.0],  # Region A = 36%
        [8.0, 11.0, 9.0],    # Region B = 28%
        [6.0, 7.0, 9.0],     # Region C = 22%
        [4.0, 5.0, 5.0],     # Region D = 14%
    ])
    region_totals = sector_matrix.sum(axis=1)
    assert np.isclose(region_totals.sum(), 100.0)

    inner_colors = ["#1D4ED8", "#0284C7", "#D97706", "#059669"]
    outer_colors = [
        "#1E40AF", "#3B82F6", "#93C5FD",
        "#0369A1", "#0EA5E9", "#7DD3FC",
        "#B45309", "#F59E0B", "#FDE68A",
        "#047857", "#10B981", "#6EE7B7",
    ]

    wedges_out, _ = ax0.pie(
        sector_matrix.flatten(),
        radius=1.05,
        colors=outer_colors,
        startangle=90,
        counterclock=False,
        wedgeprops={"width": 0.32, "edgecolor": "white", "linewidth": 1.6},
    )
    wedges_in, _ = ax0.pie(
        region_totals,
        radius=0.71,
        colors=inner_colors,
        startangle=90,
        counterclock=False,
        wedgeprops={"width": 0.34, "edgecolor": "white", "linewidth": 1.8},
    )

    # Label inner ring cleanly
    for w, name, val in zip(wedges_in, regions, region_totals):
        ang = 0.5 * (w.theta1 + w.theta2)
        rad = np.deg2rad(ang)
        x, y = 0.54 * np.cos(rad), 0.54 * np.sin(rad)
        ax0.text(x, y, f"{name}\n{val:.0f}%", ha="center", va="center", color="white", fontsize=8.5, fontweight="bold")

    # Label major outer sectors with thin leader lines
    sector_names = ["Mun", "Ind", "Agr"] * 4
    for idx, (w, sname, sval) in enumerate(zip(wedges_out, sector_names, sector_matrix.flatten())):
        ang = 0.5 * (w.theta1 + w.theta2)
        rad = np.deg2rad(ang)
        x0, y0 = 1.05 * np.cos(rad), 1.05 * np.sin(rad)
        x1, y1 = 1.24 * np.cos(rad), 1.24 * np.sin(rad)
        ha = "left" if np.cos(rad) >= 0 else "right"
        ax0.annotate(
            f"{sname} {sval:.0f}%",
            xy=(x0, y0),
            xytext=(x1, y1),
            ha=ha,
            va="center",
            fontsize=7.8,
            color="#334155",
            arrowprops={"arrowstyle": "-", "color": "#94A3B8", "lw": 0.8},
        )

    ax0.text(0, 0, "Total\n100%", ha="center", va="center", fontsize=11, fontweight="bold", color="#0F172A")
    ax0.set_title("(a) Hierarchical Two-Tier Quota Structure", fontsize=11.5, fontweight="bold", pad=12, color="#0F172A")

    # --- Panel B: Discrete Feasibility Horizon Step Sensitivity ---
    ax1 = axes[1]
    supply_ratio = np.linspace(0.65, 1.20, 56)
    # Synthetic discrete integer days until LP turns infeasible (secondary power vs total water)
    t_water = np.clip(np.floor(10 + 18 * np.power(np.maximum(supply_ratio - 0.60, 0.01), 0.72)), 10, 26)
    t_power = np.clip(t_water - np.where(supply_ratio < 0.98, 3, 2), 8, 24)
    assert np.all(t_power <= t_water)

    ax1.axvspan(0.65, 0.85, color="#FEE2E2", alpha=0.45, label="Severe Drought Regime")
    ax1.axvline(1.00, color="#475569", linestyle="--", linewidth=1.2, label="Nominal Baseline (1.00x)")

    ax1.step(supply_ratio, t_water, where="post", color="#1D4ED8", linewidth=2.3, label=r"Water Feasibility Horizon $T^*$")
    ax1.step(supply_ratio, t_power, where="post", color="#D97706", linewidth=2.1, linestyle="-.", label=r"Hydropower Cutoff $t_1 < T^*$")

    ax1.fill_between(supply_ratio, t_power, t_water, step="post", color="#FDE68A", alpha=0.32, label=r"Async Warning Lead ($\Delta t = T^* - t_1$)")

    ax1.set_xlabel("Relative Inflow / Supply Multiplier", fontsize=10, color="#1E293B")
    ax1.set_ylabel("Discrete Endurance Horizon (Days)", fontsize=10, color="#1E293B")
    ax1.set_title("(b) Stepwise Depletion & Async Failure Sensitivity", fontsize=11.5, fontweight="bold", pad=12, color="#0F172A")
    ax1.set_xlim(0.65, 1.20)
    ax1.set_ylim(6, 28)
    ax1.grid(True, linestyle=":", alpha=0.5, color="#CBD5E1")
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(loc="lower right", frameon=True, facecolor="#FFFFFF", edgecolor="#E2E8F0", fontsize=8.3)

    plt.tight_layout(pad=2.0)
    png_path = os.path.join(out_dir, "nested_donut_and_step_sensitivity.png")
    pdf_path = os.path.join(out_dir, "nested_donut_and_step_sensitivity.pdf")
    fig.savefig(png_path, dpi=220, bbox_inches="tight")
    fig.savefig(pdf_path, bbox_inches="tight")
    plt.close(fig)

    assert os.path.getsize(png_path) > 5000
    assert os.path.getsize(pdf_path) > 5000
    return png_path, pdf_path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", default=r"e:\McmOps\distill\.tmp\snippet_verify")
    args = parser.parse_args()
    png_path, pdf_path = render_nested_donut_and_step_sensitivity(args.out_dir)
    print(f"VERIFIED_PLOT png={png_path} ({os.path.getsize(png_path)}B) pdf={pdf_path} ({os.path.getsize(pdf_path)}B)")


if __name__ == "__main__":
    main()
