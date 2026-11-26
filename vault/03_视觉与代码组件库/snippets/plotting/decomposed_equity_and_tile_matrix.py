"""Clean synthetic template: Decomposed Theil baseline/post curves + 7x5 policy tile matrix."""

from __future__ import annotations

import argparse
import os
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
import numpy as np


def render_decomposed_equity_and_tile_matrix(out_dir: str) -> tuple[str, str]:
    """Generate decomposed inequality comparison curves and a 7x5 zero-sum transfer tile matrix."""
    os.makedirs(out_dir, exist_ok=True)
    plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False

    fig, axes = plt.subplots(1, 2, figsize=(14.2, 5.8), dpi=220, gridspec_kw={"width_ratios": [1.05, 1.25]})
    fig.patch.set_facecolor("#FFFFFF")

    # --- Panel A: Decomposed Theil T = T_BR + T_WR (Baseline vs Policy Intervention) ---
    ax0 = axes[0]
    years = np.arange(0, 26)
    t_br_base = 0.24 * np.exp(-0.012 * years) + 0.04
    t_wr_base = 0.14 * np.exp(-0.008 * years) + 0.03
    t_tot_base = t_br_base + t_wr_base

    # Intervention accelerates convergence after year 6
    policy_eff = np.where(years >= 5, 1.0 - 0.55 * (1.0 - np.exp(-0.14 * (years - 5))), 1.0)
    t_br_pol = t_br_base * policy_eff
    t_wr_pol = t_wr_base * (0.95 + 0.05 * policy_eff)
    t_tot_pol = t_br_pol + t_wr_pol

    assert np.allclose(t_tot_base, t_br_base + t_wr_base)
    assert np.allclose(t_tot_pol, t_br_pol + t_wr_pol)

    ax0.plot(years, t_tot_base, color="#1E293B", lw=2.3, alpha=0.85, label="Baseline Total $T$")
    ax0.plot(years, t_tot_pol, color="#1D4ED8", lw=2.3, ls="--", label="Policy Total $T'$")
    ax0.plot(years, t_br_base, color="#DC2626", lw=1.8, alpha=0.65, label=r"Baseline Between-Group $T_{BR}$")
    ax0.plot(years, t_br_pol, color="#DC2626", lw=2.0, ls="-.", label=r"Policy Between-Group $T'_{BR}$")
    ax0.plot(years, t_wr_base, color="#059669", lw=1.6, alpha=0.65, label=r"Baseline Within-Group $T_{WR}$")
    ax0.plot(years, t_wr_pol, color="#059669", lw=1.8, ls=":", label=r"Policy Within-Group $T'_{WR}$")

    ax0.fill_between(years, t_tot_pol, t_tot_base, color="#BFDBFE", alpha=0.35, label="Net Inequality Reduction")
    ax0.axvline(5, color="#64748B", lw=1.1, ls="--")
    ax0.text(5.4, 0.435, "Intervention\nStart (t=5)", fontsize=8.2, color="#475569", va="top")

    ax0.set_title("(a) Additive Theil Decomposition ($T = T_{BR} + T_{WR}$)", fontsize=11.5, fontweight="bold", pad=10, color="#0F172A")
    ax0.set_xlabel("Simulation Horizon (Years)", fontsize=10, color="#1E293B")
    ax0.set_ylabel("Theil Inequality Index", fontsize=10, color="#1E293B")
    ax0.set_xlim(0, 25)
    ax0.set_ylim(0.05, 0.46)
    ax0.grid(True, linestyle=":", alpha=0.5, color="#CBD5E1")
    ax0.spines["top"].set_visible(False)
    ax0.spines["right"].set_visible(False)
    ax0.legend(loc="upper right", ncol=2, frameon=True, facecolor="#FFFFFF", edgecolor="#E2E8F0", fontsize=7.6)

    # --- Panel B: 7x5 Zero-Sum Bipolar Transfer Tile Matrix (35 Entities) ---
    ax1 = axes[1]
    rng = np.random.default_rng(2022)
    raw_scores = np.linspace(0.95, 0.12, 35) + rng.normal(0.0, 0.03, 35)
    sdi = np.sort(raw_scores)[::-1]
    threshold = float(np.median(sdi))

    # Dual-end range-normalized zero-sum weights: negative = tax contributor, positive = aid recipient
    weights = np.zeros_like(sdi)
    tax_mask = sdi > threshold
    aid_mask = sdi < threshold
    weights[tax_mask] = -(sdi[tax_mask] - sdi[tax_mask].min())
    weights[tax_mask] = weights[tax_mask] / np.abs(weights[tax_mask]).sum()
    weights[aid_mask] = sdi[aid_mask].max() - sdi[aid_mask]
    weights[aid_mask] = weights[aid_mask] / weights[aid_mask].sum()
    assert abs(weights.sum()) < 1e-10, f"Zero-sum violated: {weights.sum()}"

    grid = (weights * 100.0).reshape(5, 7)
    labels = [f"E{i+1:02d}" for i in range(35)]

    cmap = LinearSegmentedColormap.from_list("bipolar_policy", ["#1D4ED8", "#93C5FD", "#F8FAFC", "#FCA5A5", "#B91C1C"])
    vlim = float(np.max(np.abs(grid))) * 1.05
    norm = TwoSlopeNorm(vmin=-vlim, vcenter=0.0, vmax=vlim)

    im = ax1.imshow(grid, cmap=cmap, norm=norm, aspect="auto")
    for r in range(5):
        for c in range(7):
            idx = r * 7 + c
            val = grid[r, c]
            txt_color = "#FFFFFF" if abs(val) > 0.55 * vlim else "#0F172A"
            sign = "+" if val > 0.005 else ""
            ax1.text(c, r, f"{labels[idx]}\n{sign}{val:.2f}%", ha="center", va="center", color=txt_color, fontsize=7.6, fontweight="bold")

    ax1.set_xticks([])
    ax1.set_yticks([])
    for edge in range(8):
        ax1.axvline(edge - 0.5, color="#FFFFFF", lw=1.6)
    for edge in range(6):
        ax1.axhline(edge - 0.5, color="#FFFFFF", lw=1.6)

    cbar = fig.colorbar(im, ax=ax1, fraction=0.042, pad=0.03)
    cbar.set_label("Net Transfer Share (% Pool): Tax (-) / Aid (+)", fontsize=8.8, color="#1E293B")
    cbar.ax.tick_params(labelsize=8)
    ax1.set_title("(b) 35-Entity Zero-Sum Transfer Policy Tile Matrix (7x5)", fontsize=11.5, fontweight="bold", pad=10, color="#0F172A")

    plt.tight_layout(pad=2.0)
    png_path = os.path.join(out_dir, "decomposed_equity_and_tile_matrix.png")
    pdf_path = os.path.join(out_dir, "decomposed_equity_and_tile_matrix.pdf")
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
    png_path, pdf_path = render_decomposed_equity_and_tile_matrix(args.out_dir)
    print(f"VERIFIED_PLOT png={png_path} ({os.path.getsize(png_path)}B) pdf={pdf_path} ({os.path.getsize(pdf_path)}B)")


if __name__ == "__main__":
    main()
