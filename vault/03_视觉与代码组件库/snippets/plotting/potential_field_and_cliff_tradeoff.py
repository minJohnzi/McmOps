"""Clean synthetic template: Spatial potential-field overlap contour + progressive cliff tradeoff."""

from __future__ import annotations

import argparse
import os
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def render_potential_field_and_cliff_tradeoff(out_dir: str) -> tuple[str, str]:
    """Generate a dual-panel figure: spatial potential field w/ rings and tax/cliff scissor plot."""
    os.makedirs(out_dir, exist_ok=True)
    plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False

    fig, axes = plt.subplots(1, 2, figsize=(14.0, 5.8), dpi=220)
    fig.patch.set_facecolor("#FFFFFF")

    # --- Panel A: Strictly Positive Spatial Potential Field + Concentric Influence Rings ---
    ax0 = axes[0]
    gx = np.linspace(-10.0, 10.0, 220)
    gy = np.linspace(-10.0, 10.0, 220)
    xx, yy = np.meshgrid(gx, gy)

    # 5 incumbent nodes with strictly positive weights w_i = exp(z_i) > 0
    incumbents = np.array([
        [0.0, 0.0, 1.35],    # Focal primary node
        [-5.2, 4.0, 0.85],
        [6.0, 4.5, 0.95],
        [-4.5, -5.5, 0.70],
        [5.5, -4.8, 0.80],
    ])
    alpha_decay = 1.5
    eps = 0.35

    fields = []
    for xi, yi, zi in incumbents:
        wi = float(np.exp(zi))
        dist = np.hypot(xx - xi, yy - yi)
        fields.append(wi / (np.power(dist, alpha_decay) + eps))
    fields_arr = np.stack(fields, axis=0)
    assert np.all(fields_arr > 0)

    total_field = fields_arr.sum(axis=0)
    focal_share = fields_arr[0] / total_field  # strictly in (0, 1)

    cf = ax0.contourf(xx, yy, total_field, levels=22, cmap="viridis")
    # Plot concentric focal influence contours (25% and 50% share)
    cs = ax0.contour(xx, yy, focal_share, levels=[0.25, 0.50], colors=["#FACC15", "#FFFFFF"], linestyles=["--", "-"], linewidths=1.8)
    ax0.clabel(cs, fmt={0.25: "25% Share", 0.50: "50% Core"}, fontsize=8.5, colors="#FFFFFF")

    ax0.scatter(incumbents[1:, 0], incumbents[1:, 1], c="#E2E8F0", edgecolor="#0F172A", s=70, zorder=5, label="Incumbent Rivals")
    ax0.scatter([0.0], [0.0], c="#FACC15", edgecolor="#0F172A", marker="*", s=220, zorder=6, label="Focal Node")

    # Candidate entrants inside vs outside core ring
    ax0.scatter([1.9, 7.6], [-1.4, -7.2], c=["#F97316", "#38BDF8"], edgecolor="#FFFFFF", marker="^", s=110, zorder=6)
    ax0.annotate("Entrant A\n(Overlap 25-50%)", xy=(1.9, -1.4), xytext=(2.8, -3.5), color="#FFFFFF", fontsize=8.3,
                 arrowprops={"arrowstyle": "->", "color": "#FACC15", "lw": 1.1})
    ax0.annotate("Entrant B\n(Peripheral)", xy=(7.6, -7.2), xytext=(3.8, -8.8), color="#FFFFFF", fontsize=8.3,
                 arrowprops={"arrowstyle": "->", "color": "#38BDF8", "lw": 1.1})

    cbar = fig.colorbar(cf, ax=ax0, fraction=0.045, pad=0.03)
    cbar.set_label("Cumulative Positive Potential Intensity", fontsize=8.8)
    ax0.set_title("(a) Positive Spatial Potential Field & Overlap Contours", fontsize=11.3, fontweight="bold", pad=10, color="#0F172A")
    ax0.set_xlabel("Spatial Coordinate X", fontsize=9.5)
    ax0.set_ylabel("Spatial Coordinate Y", fontsize=9.5)
    ax0.legend(loc="upper left", frameon=True, facecolor="#0F172A", edgecolor="#334155", labelcolor="#FFFFFF", fontsize=8.0)

    # --- Panel B: Progressive Piecewise Penalty Scissor & Retrenchment Reversal ---
    ax1 = axes[1]
    scale = np.linspace(160.0, 255.0, 200)
    thresholds = [(185.0, 1.50), (205.0, 2.25), (225.0, 3.50)]

    # Convex piecewise-linear progressive compliance cost: C(S) = S + sum max(0, S - T_k)*r_k
    penalty_only = np.zeros_like(scale)
    for t_k, r_k in thresholds:
        penalty_only += np.maximum(0.0, scale - t_k) * r_k

    # Marginal diminishing revenue vs convex compliance cost above baseline S0 = 175
    s0 = 175.0
    rev_gain = 190.0 * (1.0 - np.exp(-0.022 * np.maximum(0.0, scale - 150.0)))
    net_surplus = rev_gain - (scale - 150.0) - penalty_only
    best_idx = int(np.argmax(net_surplus))

    ax1.plot(scale, rev_gain, color="#2563EB", lw=2.3, label="Diminishing Output Revenue Gain")
    ax1.plot(scale, (scale - 150.0) + penalty_only, color="#DC2626", lw=2.3, label="Total Cost (Base + Progressive Penalty)")
    ax1.plot(scale, net_surplus, color="#0F766E", lw=2.1, ls="--", label="Net Operating Surplus")

    for idx_t, (t_k, r_k) in enumerate(thresholds):
        ax1.axvline(t_k, color="#94A3B8", lw=1.0, ls=":")
        ax1.text(t_k + 0.8, 345 - idx_t * 25, f"T{idx_t+1}={t_k:.0f}\n(r={r_k:.2f}x)", fontsize=7.6, color="#475569")

    # Shade net-loss scissor regime beyond optimal inflection
    mask_scissor = scale >= scale[best_idx]
    ax1.fill_between(scale[mask_scissor], rev_gain[mask_scissor], ((scale - 150.0) + penalty_only)[mask_scissor],
                     where=((scale - 150.0) + penalty_only)[mask_scissor] >= rev_gain[mask_scissor],
                     color="#FECACA", alpha=0.45, label="Penalty Scissor Zone (Retrench)")
    ax1.scatter([scale[best_idx]], [net_surplus[best_idx]], color="#0F766E", s=70, zorder=6)
    ax1.annotate(f"Optimal Retrenchment\nS*={scale[best_idx]:.1f}", xy=(scale[best_idx], net_surplus[best_idx]),
                 xytext=(scale[best_idx] - 26, net_surplus[best_idx] + 45),
                 fontsize=8.3, fontweight="bold", color="#0F766E",
                 arrowprops={"arrowstyle": "->", "color": "#0F766E", "lw": 1.1})

    ax1.set_title("(b) Convex Piecewise Penalty Scissor & Optimal Retrenchment", fontsize=11.3, fontweight="bold", pad=10, color="#0F172A")
    ax1.set_xlabel("Allocated Commitment Scale S", fontsize=9.5)
    ax1.set_ylabel("Monetary Value / Cost Units", fontsize=9.5)
    ax1.set_xlim(160, 255)
    ax1.set_ylim(-60, 380)
    ax1.grid(True, ls=":", alpha=0.5, color="#CBD5E1")
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(loc="upper left", frameon=True, facecolor="#FFFFFF", edgecolor="#E2E8F0", fontsize=7.8)

    plt.tight_layout(pad=2.0)
    png_path = os.path.join(out_dir, "potential_field_and_cliff_tradeoff.png")
    pdf_path = os.path.join(out_dir, "potential_field_and_cliff_tradeoff.pdf")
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
    png_p, pdf_p = render_potential_field_and_cliff_tradeoff(args.out_dir)
    print(f"VERIFIED_PLOT png={png_p} ({os.path.getsize(png_p)}B) pdf={pdf_p} ({os.path.getsize(pdf_p)}B)")


if __name__ == "__main__":
    main()
