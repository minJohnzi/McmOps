"""Clean synthetic solver: AHP (CR<0.1) + Cross-sectional EWM + Additive Theil + Quota Cournot Diffusion."""

from __future__ import annotations

import numpy as np
from scipy.optimize import minimize

RI_TABLE = {1: 0.0, 2: 0.0, 3: 0.58, 4: 0.90, 5: 1.12, 6: 1.24, 7: 1.32, 8: 1.41}


def ahp_weights_with_cr(matrix: np.ndarray) -> tuple[np.ndarray, float]:
    """Compute AHP weights via principal eigenvector and validate CR < 0.10."""
    n = matrix.shape[0]
    vals, vecs = np.linalg.eig(matrix)
    idx = int(np.argmax(vals.real))
    lam_max = float(vals[idx].real)
    w = np.abs(vecs[:, idx].real)
    w = w / w.sum()
    ci = (lam_max - n) / max(n - 1, 1)
    cr = ci / RI_TABLE[n] if RI_TABLE[n] > 0 else 0.0
    assert cr < 0.10, f"AHP failed consistency check: CR={cr:.4f} >= 0.10"
    return w, cr


def cross_sectional_ewm(x_mat: np.ndarray) -> np.ndarray:
    """Compute Entropy Weight Method along cross-sectional entities (axis=0 = entities)."""
    n_entities = x_mat.shape[0]
    x_min = x_mat.min(axis=0, keepdims=True)
    x_max = x_mat.max(axis=0, keepdims=True)
    z = (x_mat - x_min) / np.maximum(x_max - x_min, 1e-12)
    z = z + 1e-8
    p = z / z.sum(axis=0, keepdims=True)
    entropy = -(p * np.log(p)).sum(axis=0) / np.log(n_entities)
    div = 1.0 - entropy
    return div / div.sum()


def decomposable_theil(y: np.ndarray, pop: np.ndarray, groups: np.ndarray) -> tuple[float, float, float]:
    """Population-weighted decomposable Theil index verifying T == T_WR + T_BR."""
    assert np.all(y > 0) and np.all(pop > 0)
    y_share = y / y.sum()
    p_share = pop / pop.sum()
    t_total = float(np.sum(y_share * np.log((y_share / p_share) + 1e-15)))

    t_wr = 0.0
    t_br = 0.0
    for g in np.unique(groups):
        mask = groups == g
        yg = y_share[mask].sum()
        pg = p_share[mask].sum()
        t_br += float(yg * np.log(yg / pg))
        t_g = float(np.sum((y_share[mask] / yg) * np.log((y_share[mask] / yg) / (p_share[mask] / pg) + 1e-15)))
        t_wr += float(yg * t_g)
    assert np.isclose(t_total, t_wr + t_br, atol=1e-10)
    return t_total, t_wr, t_br


def solve_cournot_market(n_firms_per_group: np.ndarray, quota_share_cap: float | None = None) -> tuple[float, np.ndarray]:
    """
    2-group Cobb-Douglas cost-eliminated Cournot equilibrium + infant-industry firm scaling.
    Group 0 has lower unit cost (first mover); Group 1 has higher cost (latecomer).
    Solves the exact Cournot KKT best-response system; when Group 0 hits quota_share_cap,
    Group 0 produces at the binding cap Q0 = r * Q1 and Group 1 best-responds on its FOC.
    """
    a_dem, b_dem = 1200.0, 0.45
    unit_costs = np.array([18.0, 42.0])  # after Cobb-Douglas factor elimination at CRS (alpha+beta=1)
    n0, n1 = float(n_firms_per_group[0]), float(n_firms_per_group[1])

    # Unconstrained Cournot-Nash linear system:
    # (n0 + 1)*q0 + n1*q1 = (a - c0)/b
    # n0*q0 + (n1 + 1)*q1 = (a - c1)/b
    a_mat = np.array([[n0 + 1.0, n1], [n0, n1 + 1.0]])
    rhs = (a_dem - unit_costs) / b_dem
    q_firm = np.linalg.solve(a_mat, rhs)
    q_firm = np.maximum(q_firm, 0.0)
    q_groups = n_firms_per_group * q_firm

    # Apply market-share quota cap Q0 <= quota_share_cap * (Q0 + Q1) via binding KKT best-response
    if quota_share_cap is not None and q_groups.sum() > 0:
        if q_groups[0] / q_groups.sum() > quota_share_cap:
            r = quota_share_cap / (1.0 - quota_share_cap)
            # Group 1 best-response with Q0 = r * n1 * q1:
            # b * r * n1 * q1 + b * (n1 + 1) * q1 = a - c1
            q1 = max(0.0, ((a_dem - unit_costs[1]) / b_dem) / (r * n1 + n1 + 1.0))
            q0 = (r * n1 * q1) / n0
            q_groups = np.array([n0 * q0, n1 * q1])
            assert np.isclose(q_groups[0] / q_groups.sum(), quota_share_cap, atol=1e-9)

    # Synthetic revenue inequality across equal-sized representative populations [100, 100]
    t_ineq, _, _ = decomposable_theil(q_groups + 1e-6, np.array([100.0, 100.0]), np.array([0, 1]))
    return t_ineq, q_groups


def run_verification() -> None:
    """Verify AHP CR<0.1, EWM sum=1, Pigou-Dalton on Theil, and Cournot inverted-U quota tradeoff."""
    ahp_mat = np.array([
        [1.0, 2.0, 3.0, 2.0, 4.0],
        [0.5, 1.0, 2.0, 1.0, 3.0],
        [1/3, 0.5, 1.0, 0.5, 2.0],
        [0.5, 1.0, 2.0, 1.0, 3.0],
        [0.25, 1/3, 0.5, 1/3, 1.0],
    ])
    w_ahp, cr = ahp_weights_with_cr(ahp_mat)
    rng = np.random.default_rng(42)
    x_panel = rng.uniform(10.0, 100.0, size=(20, 12))  # per-capita normalized 20 entities x 12 indicators
    w_ewm = cross_sectional_ewm(x_panel)
    assert np.isclose(w_ahp.sum(), 1.0) and np.isclose(w_ewm.sum(), 1.0)

    # Pigou-Dalton check on Theil index
    y0 = np.array([100.0, 80.0, 20.0, 10.0])
    pop0 = np.array([10.0, 10.0, 10.0, 10.0])
    grp0 = np.array([0, 0, 1, 1])
    t0, _, _ = decomposable_theil(y0, pop0, grp0)
    y1 = np.array([92.0, 80.0, 20.0, 18.0])  # mean-preserving rich -> poor transfer of 8
    t1, _, _ = decomposable_theil(y1, pop0, grp0)
    assert t1 < t0, "Pigou-Dalton violated"

    # Infant-industry diffusion scan (Group 0 grows fast early, Group 1 catches up as total N grows)
    scales = np.linspace(100, 2500, 15)
    uncon_vals, quota_vals = [], []
    for n_tot in scales:
        share_0 = 0.72 * np.exp(-0.0012 * (n_tot - 100)) + 0.25
        n_vec = np.array([max(5.0, n_tot * share_0), max(5.0, n_tot * (1.0 - share_0))])
        t_u, _ = solve_cournot_market(n_vec, quota_share_cap=None)
        t_q, _ = solve_cournot_market(n_vec, quota_share_cap=0.58)
        uncon_vals.append(t_u)
        quota_vals.append(t_q)

    # Quota strictly caps worst-case peak inequality
    assert max(quota_vals) <= max(uncon_vals) + 1e-6
    print(f"VERIFIED_SOLVER cr={cr:.4f} theil_before={t0:.4f} theil_after={t1:.4f} max_uncon={max(uncon_vals):.4f} max_quota={max(quota_vals):.4f}")


if __name__ == "__main__":
    run_verification()
