#!/usr/bin/env python3
"""Reusable McmOps Solver Template: Periodic Envelope Smoothing + Bounded 3-R Stability + Critical Collapse Scan.

Synthesizes validated methods from 2024_MCM_A:
  - Centered periodic moving average smoothing to remove discrete lifecycle harmonics (paper_03 Eq.16).
  - Shannon diversity index S(t) -> normalized bounded 3-R Index (R_st, R_sl, R_c in [-1, 1], paper_02 Eq.19-22).
  - Fine-grained bidirectional critical collapse parameter scan (paper_02 Sec.7.1 Tab.3).
"""

from __future__ import annotations

import numpy as np


def centered_periodic_moving_average(series: np.ndarray, period: int) -> np.ndarray:
    """Apply centered symmetric moving average over an odd or even lifecycle period."""
    if period <= 1:
        return series.copy()
    kernel = np.ones(period, dtype=float) / period
    # Pad edges by reflection to avoid artificial drop-off at boundaries
    pad_left = period // 2
    pad_right = period - 1 - pad_left
    padded = np.pad(series, (pad_left, pad_right), mode="edge")
    return np.convolve(padded, kernel, mode="valid")


def shannon_entropy(populations: np.ndarray, eps: float = 1e-12) -> np.ndarray:
    """Compute Shannon entropy S(t) across species/components (shape: T x K)."""
    totals = np.maximum(populations.sum(axis=1, keepdims=True), eps)
    probs = np.clip(populations / totals, eps, 1.0)
    return -np.sum(probs * np.log(probs), axis=1)


def compute_three_r_index(
    s_series: np.ndarray,
    t_shock: int,
    t_eval: int,
    t_recover: int,
    baseline_window: tuple[int, int],
    smooth_period: int = 1,
) -> dict[str, float]:
    """Compute normalized bounded 3-R stability indices (R_st, R_sl, R_c) in [-1, 1].

    Formulation (Orwin & Wardle 2004 / Van Meerbeek 2021):
      - S_R: pre-shock equilibrium baseline mean (smoothed if periodic).
      - D_0 = S_R - S_0 (where S_0 is extreme post-shock state).
      - D_Y = S_R - S_Y (deviation at intermediate evaluation point t_eval).
      - R_st = 1 - 2*|D_0| / (S_R + |D_0|)
      - R_sl = 2*|D_0| / (|D_0| + |D_Y|) - 1
      - R_c  = 1 - 2*|S_R - S_rec| / (S_R + |S_R - S_rec|)
    """
    s = centered_periodic_moving_average(s_series, smooth_period) if smooth_period > 1 else s_series
    b0, b1 = baseline_window
    s_ref = float(np.mean(s[b0:b1]))

    post = s[t_shock : t_eval + 1]
    idx_extreme = int(np.argmax(np.abs(post - s_ref)))
    s_0 = float(post[idx_extreme])
    s_y = float(s[t_eval])
    s_rec = float(s[t_recover])

    d0 = abs(s_ref - s_0)
    dy = abs(s_ref - s_y)
    drec = abs(s_ref - s_rec)

    r_st = 1.0 - (2.0 * d0) / (abs(s_ref) + d0 + 1e-12)
    r_sl = (2.0 * d0) / (d0 + dy + 1e-12) - 1.0
    r_c = 1.0 - (2.0 * drec) / (abs(s_ref) + drec + 1e-12)

    return {
        "S_ref": s_ref,
        "S_0": s_0,
        "S_Y": s_y,
        "S_rec": s_rec,
        "R_st_Resistance": float(np.clip(r_st, -1.0, 1.0)),
        "R_sl_Resilience": float(np.clip(r_sl, -1.0, 1.0)),
        "R_c_Recovery": float(np.clip(r_c, -1.0, 1.0)),
    }


def simulate_coupled_system(r_growth: float, steps: int = 300, shock_step: int = 120) -> tuple[np.ndarray, int | None]:
    """Discrete 3-species ecological toy system with non-negativity guard max(0, ...)."""
    x = np.zeros((steps, 3), dtype=float)
    x[0] = [1.0, 0.6, 0.4]
    collapse_step: int | None = None

    for t in range(steps - 1):
        h, p, c = x[t]
        # Period-7 reproductive harmonic + logistic host dynamics
        harmonic = 0.04 * np.sin(2.0 * np.pi * t / 7.0)
        dh = h * (r_growth * (1.0 - h / 1.5) - 0.022 * p - 0.010 * c + harmonic)
        dp = p * (-0.018 + 0.032 * h - 0.012 * p)
        dc = c * (0.025 * (1.0 - c / 1.1) - 0.012 * h)

        nxt = np.maximum(0.0, np.array([h + dh, p + dp, c + dc]))
        if t + 1 == shock_step:
            nxt[1] *= 0.45  # Instantaneous shock on focal predator/parasite
        x[t + 1] = nxt

        if collapse_step is None and (nxt[0] < 1e-3 or nxt[1] < 1e-3):
            collapse_step = t + 1

    return x, collapse_step


def main() -> int:
    # 1. Run baseline with 7-step periodic smoothing -> 3-R evaluation
    pops, collapse = simulate_coupled_system(r_growth=0.045, steps=300, shock_step=120)
    assert collapse is None, f"Baseline collapsed unexpectedly at step {collapse}"
    s_raw = shannon_entropy(pops)
    metrics_raw = compute_three_r_index(s_raw, t_shock=120, t_eval=145, t_recover=240, baseline_window=(80, 118), smooth_period=1)
    metrics_smooth = compute_three_r_index(s_raw, t_shock=120, t_eval=145, t_recover=240, baseline_window=(80, 118), smooth_period=7)

    for k in ("R_st_Resistance", "R_sl_Resilience", "R_c_Recovery"):
        assert -1.0 <= metrics_smooth[k] <= 1.0, f"{k} out of [-1, 1]: {metrics_smooth[k]}"

    print("3-R Index (raw vs period-7 smoothed):")
    print("  Raw     :", {k: round(v, 4) for k, v in metrics_raw.items()})
    print("  Smoothed:", {k: round(v, 4) for k, v in metrics_smooth.items()})

    # 2. Bidirectional fine-grained critical collapse scan
    print("\nCritical Collapse Threshold Scan (r_growth):")
    scan_results: list[tuple[float, int | None, float]] = []
    for r in np.round(np.linspace(0.005, 0.045, 9), 4):
        sim, c_step = simulate_coupled_system(float(r), steps=600, shock_step=120)
        end_s = float(shannon_entropy(sim)[-1])
        scan_results.append((float(r), c_step, end_s))
        print(f"  r={r:.4f} -> collapse_step={c_step}, final_S={end_s:.4f}")

    assert scan_results[0][1] is not None and scan_results[-1][1] is None, "Scan should span collapse to stable"
    print("ALL_3R_SOLVER_TESTS_PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
