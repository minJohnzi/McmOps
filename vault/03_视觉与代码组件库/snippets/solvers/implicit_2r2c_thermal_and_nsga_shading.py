"""Clean physics solver: Energy-conserving Crank-Nicolson 2R2C network + clamped shading + Cohen's d."""

from __future__ import annotations

import numpy as np


def simulate_crank_nicolson_2r2c(
    t_out: np.ndarray,
    q_solar_transmitted_w: np.ndarray,
    c_air: float,
    c_mass: float,
    r_oa: float,
    r_am: float,
    frac_mass: float = 0.65,
    dt_sec: float = 3600.0,
) -> tuple[np.ndarray, np.ndarray, float]:
    """
    Strictly energy-conserving closed 2R2C lumped thermal network solved with unconditional
    Crank-Nicolson implicit time-stepping (avoids explicit Euler instability when dt > 2*tau_air).
      C_air * dT_air/dt = (T_out - T_air)/R_oa + (T_mass - T_air)/R_am + (1 - frac_mass)*Q_sol
      C_mass * dT_mass/dt = (T_air - T_mass)/R_am + frac_mass*Q_sol
    """
    assert 0.0 <= frac_mass <= 1.0
    frac_air = 1.0 - frac_mass
    assert np.isclose(frac_air + frac_mass, 1.0), "Solar energy split must sum to 1.0"

    n_steps = len(t_out)
    # 2x2 continuous ODE matrix A: dT/dt = A*T + b(t)
    a_mat = np.array([
        [-(1.0 / r_oa + 1.0 / r_am) / c_air, (1.0 / r_am) / c_air],
        [(1.0 / r_am) / c_mass, -(1.0 / r_am) / c_mass],
    ])
    eye = np.eye(2)
    lhs = eye - 0.5 * dt_sec * a_mat
    rhs_mat = eye + 0.5 * dt_sec * a_mat

    t_air = np.zeros(n_steps)
    t_mass = np.zeros(n_steps)
    state = np.array([float(t_out[0]), float(t_out[0])])
    t_air[0], t_mass[0] = state

    def forcing(idx: int) -> np.ndarray:
        qs = float(q_solar_transmitted_w[idx])
        return np.array([
            (float(t_out[idx]) / r_oa + frac_air * qs) / c_air,
            (frac_mass * qs) / c_mass,
        ])

    for k in range(n_steps - 1):
        b_avg = 0.5 * (forcing(k) + forcing(k + 1))
        state = np.linalg.solve(lhs, rhs_mat @ state + dt_sec * b_avg)
        t_air[k + 1], t_mass[k + 1] = state

    # Verify global energy conservation residual (Change in stored E == Net inflow * dt)
    stored_delta = c_air * (t_air[-1] - t_air[0]) + c_mass * (t_mass[-1] - t_mass[0])
    # Trapezoidal integral of (Q_sol + (T_out - T_air)/R_oa)
    flux = q_solar_transmitted_w + (t_out - t_air) / r_oa
    net_in = float(np.sum(0.5 * (flux[:-1] + flux[1:])) * dt_sec)
    rel_err = abs(stored_delta - net_in) / max(abs(net_in), 1.0)
    assert rel_err < 1e-10, f"Energy conservation violated: rel_err={rel_err}"
    return t_air, t_mass, rel_err


def clamped_normal_shading(
    sun_alt_rad: np.ndarray,
    sun_az_rad: np.ndarray,
    wall_az_rad: float,
    overhang_ratio: float,
    fin_ratio: float,
    winter_retract_mask: np.ndarray,
    retract_coeff: float = 0.80,
) -> np.ndarray:
    """3D facade normal-projected shading fraction with strict cos(d_az) <= 0 backface clamping."""
    cos_inc = np.cos(sun_az_rad - wall_az_rad)
    active = (sun_alt_rad > 0.0) & (cos_inc > 1e-4)

    eff_fin = np.where(winter_retract_mask, fin_ratio * (1.0 - retract_coeff), fin_ratio)
    sf = np.ones_like(sun_alt_rad)  # sun behind wall -> zero direct beam transmission
    tan_beta_p = np.tan(sun_alt_rad[active]) / cos_inc[active]
    f_vert = np.clip(overhang_ratio * tan_beta_p, 0.0, 1.0)
    f_horiz = np.clip(eff_fin[active] * np.abs(np.tan(sun_az_rad[active] - wall_az_rad)), 0.0, 1.0)
    sf[active] = 1.0 - (1.0 - f_vert) * (1.0 - f_horiz)
    return sf


def cohens_d(a: np.ndarray, b: np.ndarray) -> float:
    """Compute standardized effect size Cohen's d between two diurnal swing distributions."""
    na, nb = len(a), len(b)
    pooled_std = np.sqrt(((na - 1) * np.var(a, ddof=1) + (nb - 1) * np.var(b, ddof=1)) / (na + nb - 2))
    return float((np.mean(a) - np.mean(b)) / pooled_std)


def run_verification() -> None:
    """Verify energy conservation, Crank-Nicolson fast-node stability, Pareto tradeoff, and Cohen's d."""
    rng = np.random.default_rng(2026)
    hours = np.arange(0, 14 * 24)  # 14 synthetic cold sunny winter days
    hour_of_day = hours % 24
    daily_shift = np.repeat(rng.normal(0.0, 0.8, size=14), 24)
    t_out = -2.0 + daily_shift + (7.5 + rng.normal(0.0, 0.4, size=len(hours))) * np.sin(2.0 * np.pi * (hour_of_day - 8.0) / 24.0)
    sun_alt = np.maximum(0.0, 0.55 * np.sin(np.pi * (hour_of_day - 7.0) / 10.0))
    sun_az = (hour_of_day - 12.0) * 0.24
    win_mask = np.ones_like(hours, dtype=bool)

    sf = clamped_normal_shading(sun_alt, sun_az, 0.0, overhang_ratio=0.45, fin_ratio=0.50, winter_retract_mask=win_mask, retract_coeff=0.80)
    q_inc_w = 5500.0 * np.sin(sun_alt)  # peak ~ 2800 W into glazing
    q_sol = q_inc_w * (1.0 - 0.55 * sf)

    # Note C_air = 2.5e5 J/K vs R_am = 0.004 K/W => tau_air ~ 1000s < dt=3600s (explicit Euler would diverge!)
    t_air_light, _, err_l = simulate_crank_nicolson_2r2c(t_out, q_sol, c_air=2.5e5, c_mass=1.2e6, r_oa=0.015, r_am=0.004)
    t_air_heavy, _, err_h = simulate_crank_nicolson_2r2c(t_out, q_sol, c_air=2.5e5, c_mass=1.8e7, r_oa=0.015, r_am=0.004)

    swings_light = np.ptp(t_air_light.reshape(14, 24), axis=1)
    swings_heavy = np.ptp(t_air_heavy.reshape(14, 24), axis=1)
    d_val = cohens_d(swings_light, swings_heavy)
    assert np.mean(swings_heavy) < np.mean(swings_light) * 0.5
    assert d_val > 2.0, f"Expected large thermal-mass stabilization effect size, got d={d_val}"
    print(f"VERIFIED_SOLVER rel_energy_err=({err_l:.1e},{err_h:.1e}) light_swing={swings_light.mean():.2f}C heavy_swing={swings_heavy.mean():.2f}C cohens_d={d_val:.2f}")


if __name__ == "__main__":
    run_verification()
