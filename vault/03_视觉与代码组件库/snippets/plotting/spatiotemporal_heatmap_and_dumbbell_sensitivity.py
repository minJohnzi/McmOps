"""Clean synthetic template: 365x24 seasonal peak-shaving heatmap + IAPI dumbbell/bar sensitivity."""

from __future__ import annotations

import argparse
import os
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def render_spatiotemporal_heatmap_and_dumbbell_sensitivity(out_dir: str) -> tuple[str, str]:
    """Generate a 365x16 seasonal control heatmap paired with dual-target sensitivity dumbbells."""
    os.makedirs(out_dir, exist_ok=True)
    plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False

    fig, (ax0, ax1, ax2) = plt.subplots(
        1, 3, figsize=(15.0, 5.4), dpi=220, gridspec_kw={"width_ratios": [1.35, 0.95, 0.65]}
    )
    fig.patch.set_facecolor("#FFFFFF")

    # --- Panel A: 365 x 16 Hourglass Seasonal Control Heatmap ---
    days = np.arange(1, 366)
    hours = np.arange(5, 21)  # 05:00 - 20:00
    dd, hh = np.meshgrid(days, hours)

    # Synthetic optimal shading fraction: high in summer midday (hourglass / inverted-U), open in winter
    summer_envelope = 0.5 * (1.0 - np.cos(2.0 * np.pi * (dd - 15.0) / 365.0))
    noon_bell = np.exp(-0.5 * ((hh - 12.5) / 3.1) ** 2)
    sf_matrix = np.clip(0.92 * summer_envelope * noon_bell + 0.06 * summer_envelope, 0.0, 1.0)

    im = ax0.imshow(sf_matrix, origin="lower", aspect="auto", cmap="YlGnBu_r", extent=[1, 365, 5, 20], vmin=0.0, vmax=1.0)
    ax0.contour(dd, hh, sf_matrix, levels=[0.50], colors=["#F97316"], linewidths=1.5, linestyles="--")
    cbar = fig.colorbar(im, ax=ax0, fraction=0.046, pad=0.03)
    cbar.set_label("Dynamic Control Ratio SF(d, h)", fontsize=8.8)

    ax0.set_title("(a) 365x16 Spatiotemporal Shading Schedule", fontsize=11.0, fontweight="bold", pad=10, color="#0F172A")
    ax0.set_xlabel("Day of Year (Jan 1 -> Dec 31)", fontsize=9.5)
    ax0.set_ylabel("Hour of Day", fontsize=9.5)
    ax0.set_xticks([1, 91, 182, 274, 365])
    ax0.set_xticklabels(["Jan", "Apr", "Jul", "Oct", "Dec"])

    # --- Panel B: Dual-Target Spearman Dumbbell Chart (IAPI vs Heating Sub-Metric) ---
    params = [
        "Envelope U-Value",
        "Air Change (ACH)",
        "Thermal Mass Cm",
        "Glazing SHGC",
        "Winter Retract Ratio",
        "Overhang Depth",
    ]
    # Sorted by |rho_overall| descending from top to bottom
    rho_iapi = np.array([-0.64, -0.59, 0.41, 0.34, 0.25, -0.12])
    rho_heat = np.array([-0.71, -0.63, 0.54, -0.18, 0.46, 0.29])
    y_pos = np.arange(len(params))[::-1]

    ax1.axvline(0.0, color="#64748B", lw=1.1, ls="--")
    for y, r1, r2 in zip(y_pos, rho_iapi, rho_heat):
        ax1.plot([r1, r2], [y, y], color="#CBD5E1", lw=2.6, zorder=2)

    ax1.scatter(rho_iapi, y_pos, color="#DC2626", s=68, zorder=4, label=r"Overall $\rho$ (IAPI)")
    ax1.scatter(rho_heat, y_pos, facecolor="#FFFFFF", edgecolor="#2563EB", lw=2.0, s=68, zorder=4, label=r"Heating $\rho$ (Sub-Metric)")

    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(params, fontsize=9.0, color="#1E293B")
    ax1.set_xlim(-0.85, 0.72)
    ax1.set_xlabel(r"Spearman Rank Correlation $\rho$", fontsize=9.5)
    ax1.set_title("(b) Objective Divergence Dumbbell", fontsize=11.0, fontweight="bold", pad=10, color="#0F172A")
    ax1.grid(True, axis="x", ls=":", alpha=0.5, color="#CBD5E1")
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(loc="lower right", frameon=True, facecolor="#FFFFFF", edgecolor="#E2E8F0", fontsize=7.8)

    # --- Panel C: Ranked |rho_IAPI| Bar Summary sharing Y-axis ---
    abs_rho = np.abs(rho_iapi)
    bar_colors = ["#DC2626" if r < 0 else "#0F766E" for r in rho_iapi]
    ax2.barh(y_pos, abs_rho, height=0.55, color=bar_colors, alpha=0.85, edgecolor="#0F172A", linewidth=0.5)
    for y, val in zip(y_pos, abs_rho):
        ax2.text(val + 0.02, y, f"{val:.2f}", va="center", ha="left", fontsize=8.3, color="#0F172A", fontweight="bold")

    ax2.set_yticks(y_pos)
    ax2.set_yticklabels([])
    ax2.set_xlim(0.0, 0.82)
    ax2.set_xlabel(r"$|\rho_{\mathrm{IAPI}}|$ Rank", fontsize=9.5)
    ax2.set_title("(c) Importance Rank", fontsize=11.0, fontweight="bold", pad=10, color="#0F172A")
    ax2.grid(True, axis="x", ls=":", alpha=0.5, color="#CBD5E1")
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    plt.tight_layout(pad=1.8)
    png_path = os.path.join(out_dir, "spatiotemporal_heatmap_and_dumbbell_sensitivity.png")
    pdf_path = os.path.join(out_dir, "spatiotemporal_heatmap_and_dumbbell_sensitivity.pdf")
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
    png_p, pdf_p = render_spatiotemporal_heatmap_and_dumbbell_sensitivity(args.out_dir)
    print(f"VERIFIED_PLOT png={png_p} ({os.path.getsize(png_p)}B) pdf={pdf_p} ({os.path.getsize(pdf_p)}B)")


if __name__ == "__main__":
    main()
