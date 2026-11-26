"""Clean synthetic solver: Positive spatial field + bipartite slot matching + Softplus + cliff gate."""

from __future__ import annotations

import numpy as np
from scipy.optimize import linear_sum_assignment


def solve_positive_spatial_bipartite_matching() -> tuple[float, int]:
    """
    Fix negative z-score potential bug via positive mapping w_i = exp(z_i),
    compute non-zero-sum joint reach R_ij, and solve capacitated bipartite assignment.
    """
    coords = np.array([[0.0, 0.0], [1.8, -1.2], [-4.5, 3.8], [5.8, 4.2], [-5.0, -5.2], [7.5, -7.0]])
    z_scores = np.array([1.45, 0.90, 0.40, -1.05, 0.15, -0.35])  # note negative z-scores present!
    weights = np.exp(z_scores)  # strictly positive!
    assert np.all(weights > 0.0)

    # Discretized market grid
    gx, gy = np.meshgrid(np.linspace(-8, 8, 25), np.linspace(-8, 8, 25))
    pts = np.column_stack([gx.ravel(), gy.ravel()])
    market_density = np.exp(-0.02 * (pts[:, 0] ** 2 + pts[:, 1] ** 2))

    # Field intensities & attention shares a_i(p)
    dists = np.linalg.norm(pts[:, None, :] - coords[None, :, :], axis=2)
    g_mat = weights[None, :] / (np.power(dists, 1.5) + 0.5)
    a_mat = g_mat / g_mat.sum(axis=1, keepdims=True)
    assert np.allclose(a_mat.sum(axis=1), 1.0)

    # Candidate pairs (matchups) involving nodes 0..5 -> 8 top matchups
    pairs = [(0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (1, 3), (2, 4), (3, 5)]
    reach_vec = np.zeros(len(pairs))
    for k, (i, j) in enumerate(pairs):
        p_joint = 1.0 - (1.0 - a_mat[:, i]) * (1.0 - a_mat[:, j])
        assert np.all((p_joint >= 0.0) & (p_joint <= 1.0))
        reach_vec[k] = float(np.sum(market_density * p_joint))

    # Capacitated windows: Prime (mult=1.5, cap=2), National (mult=1.2, cap=3), Streaming (mult=1.0, cap=3)
    slot_multipliers = np.array([1.5, 1.5, 1.2, 1.2, 1.2, 1.0, 1.0, 1.0])
    value_matrix = reach_vec[:, None] * slot_multipliers[None, :]
    row_ind, col_ind = linear_sum_assignment(-value_matrix)
    opt_reach = float(value_matrix[row_ind, col_ind].sum())
    assert len(row_ind) == len(pairs)
    return opt_reach, len(pairs)


def softplus_expected_downtime(logits_z: np.ndarray, mean_repair_duration: np.ndarray) -> np.ndarray:
    """Exact bridge from binary Logistic risk Pr = 1/(1+e^-Z) to Poisson arrival rate lambda = ln(1+e^Z)."""
    pr_failure = 1.0 / (1.0 + np.exp(-logits_z))
    lam_poisson = np.log1p(np.exp(logits_z))
    # Exact algebraic identity check: 1 - exp(-lambda) == Pr(failure)
    assert np.allclose(1.0 - np.exp(-lam_poisson), pr_failure, atol=1e-12)
    return lam_poisson * mean_repair_duration


def progressive_tax_cost(scale: float, brackets: list[tuple[float, float]]) -> float:
    """Convex piecewise-linear progressive penalty."""
    return scale + sum(max(0.0, scale - t_k) * r_k for t_k, r_k in brackets)


def cliff_gate_and_retrenchment_check() -> tuple[float, bool]:
    """Verify convex tax retrenchment advantage & full-cost asymmetric cliff risk gate."""
    brackets = [(185.0, 1.50), (205.0, 2.25), (225.0, 3.50)]
    # Pre-shock scale = 232 (deep inside 3.50x bracket); compare Reinforce (+10, +8 revenue) vs Retrench (-30, -14 revenue)
    c_base = progressive_tax_cost(232.0, brackets)
    c_reinf = progressive_tax_cost(242.0, brackets)
    c_retrench = progressive_tax_cost(202.0, brackets)

    net_reinf_gain = 8.0 - (c_reinf - c_base)
    net_retrench_gain = -14.0 - (c_retrench - c_base)
    assert net_retrench_gain > net_reinf_gain + 100.0, "High-bracket retrenchment must strictly dominate"

    # Relegation / cliff risk gate including FULL multi-period cost + upside rank reward
    lr_cliff = 100.0  # £100M calibrated from multi-year revenue drop
    sigma_pts = 4.5
    safe_line = 38.0
    from math import erf, sqrt

    def norm_cdf(x: float) -> float:
        return 0.5 * (1.0 + erf(x / sqrt(2.0)))

    # At high-risk pts=37.5, +4.0 pts action drops cliff prob substantially vs at safe pts=50.0
    dp_high_risk = norm_cdf((safe_line - 37.5) / sigma_pts) - norm_cdf((safe_line - 41.5) / sigma_pts)
    dp_safe_zone = norm_cdf((safe_line - 50.0) / sigma_pts) - norm_cdf((safe_line - 54.0) / sigma_pts)
    full_cost = 6.5  # transfer fee + full multi-year contract - upside bonus
    trigger_high = (lr_cliff * dp_high_risk) >= full_cost
    trigger_safe = (lr_cliff * dp_safe_zone) >= full_cost
    assert trigger_high and not trigger_safe
    return net_retrench_gain - net_reinf_gain, trigger_high


def main() -> None:
    opt_reach, n_pairs = solve_positive_spatial_bipartite_matching()
    exp_missed = softplus_expected_downtime(np.array([-1.5, 0.2, 1.1]), np.array([4.0, 6.0, 8.0]))
    swing, cliff_ok = cliff_gate_and_retrenchment_check()
    print(f"VERIFIED_SOLVER bipartite_reach={opt_reach:.2f} pairs={n_pairs} downtime={np.round(exp_missed, 2).tolist()} retrench_swing={swing:.2f} cliff_gate={cliff_ok}")


if __name__ == "__main__":
    main()
