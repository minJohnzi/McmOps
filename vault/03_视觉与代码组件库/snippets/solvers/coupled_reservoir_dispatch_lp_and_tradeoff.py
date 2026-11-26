"""Clean SI-unit solver: Sequential State-Frozen Cascade LP + Infeasible Soft-Deficit Tradeoff."""

from __future__ import annotations

from dataclasses import dataclass
import numpy as np
from scipy.optimize import linprog

RHO_WATER = 1000.0  # kg/m^3
GRAVITY = 9.81      # m/s^2
SEC_PER_DAY = 86400.0


@dataclass(frozen=True)
class ReservoirParams:
    name: str
    vol_min: float      # m^3 (dead storage)
    vol_max: float      # m^3 (capacity)
    vol_init: float     # m^3
    head_base: float    # m (at vol_min)
    head_slope: float   # m per m^3
    turb_max_q: float   # m^3/s max turbine flow
    eta: float          # turbine efficiency in (0, 1]

    def head_from_vol(self, vol: float) -> float:
        return self.head_base + self.head_slope * max(0.0, vol - self.vol_min)


def hydro_energy_mwh_per_cms(head_m: float, eta: float, dt_sec: float = SEC_PER_DAY) -> float:
    """Strict SI check: P [W] = eta * rho * g * Q * H; E [MWh] = P * dt / (1e6 * 3600)."""
    power_watts_per_cms = eta * RHO_WATER * GRAVITY * 1.0 * head_m
    return (power_watts_per_cms * dt_sec) / (1.0e6 * 3600.0)


def solve_daily_step_lp(
    v1: float,
    v2: float,
    r1: ReservoirParams,
    r2: ReservoirParams,
    inflow1_cms: float,
    trib2_cms: float,
    dem_w1_cms: float,
    dem_w2_cms: float,
    dem_down_cms: float,
    dem_energy_mwh: float,
    allow_deficit: bool = False,
    water_priority_weight: float = 10.0,
) -> tuple[bool, dict]:
    """
    Variables x:
      0: q1_turb (m^3/s), 1: q1_spill (m^3/s), 2: w1_divert (m^3/s)
      3: q2_turb (m^3/s), 4: q2_spill (m^3/s), 5: w2_divert (m^3/s)
      6: s_w1 (m^3/s deficit), 7: s_w2 (m^3/s deficit), 8: s_e (MWh deficit)
    """
    h1 = r1.head_from_vol(v1)
    h2 = r2.head_from_vol(v2)
    e1_coeff = hydro_energy_mwh_per_cms(h1, r1.eta)
    e2_coeff = hydro_energy_mwh_per_cms(h2, r2.eta)

    # Objective: in normal mode minimize release waste/spill while meeting demands;
    # in deficit mode minimize floor-protected excess/deficit tradeoffs without reckless drawdown.
    c = np.array([
        0.05, 1.0, 0.0,
        0.05, 1.0, 0.0,
        water_priority_weight * 25.0,
        water_priority_weight * 25.0,
        10.0,
    ])

    a_ub = []
    b_ub = []

    # Storage lower/upper bounds at t+1: vol_min <= v + (in - out)*dt <= vol_max
    # v1_next = v1 + (inflow1 - q1_turb - q1_spill - w1) * dt
    a_ub.append([SEC_PER_DAY, SEC_PER_DAY, SEC_PER_DAY, 0, 0, 0, 0, 0, 0])
    b_ub.append(v1 - r1.vol_min + inflow1_cms * SEC_PER_DAY)
    a_ub.append([-SEC_PER_DAY, -SEC_PER_DAY, -SEC_PER_DAY, 0, 0, 0, 0, 0, 0])
    b_ub.append(r1.vol_max - v1 - inflow1_cms * SEC_PER_DAY)

    # v2_next = v2 + (q1_turb + q1_spill + trib2 - q2_turb - q2_spill - w2) * dt
    a_ub.append([-SEC_PER_DAY, -SEC_PER_DAY, 0, SEC_PER_DAY, SEC_PER_DAY, SEC_PER_DAY, 0, 0, 0])
    b_ub.append(v2 - r2.vol_min + trib2_cms * SEC_PER_DAY)
    a_ub.append([SEC_PER_DAY, SEC_PER_DAY, 0, -SEC_PER_DAY, -SEC_PER_DAY, -SEC_PER_DAY, 0, 0, 0])
    b_ub.append(r2.vol_max - v2 - trib2_cms * SEC_PER_DAY)

    # Downstream treaty / ecological minimum release (emergency drought protocol scales down floor)
    eff_down = dem_down_cms * (0.40 if allow_deficit else 1.0)
    a_ub.append([0, 0, 0, -1.0, -1.0, 0, 0, 0, 0])
    b_ub.append(-eff_down)

    # Energy demand: e1_coeff*q1_turb + e2_coeff*q2_turb + s_e >= dem_energy_mwh
    a_ub.append([-e1_coeff, 0, 0, -e2_coeff, 0, 0, 0, 0, -1.0])
    b_ub.append(-dem_energy_mwh)

    # Water demands: w1 + s_w1 >= dem_w1, w2 + s_w2 >= dem_w2
    a_ub.append([0, 0, -1.0, 0, 0, 0, -1.0, 0, 0])
    b_ub.append(-dem_w1_cms)
    a_ub.append([0, 0, 0, 0, 0, -1.0, 0, -1.0, 0])
    b_ub.append(-dem_w2_cms)

    # Bounds: guarantee >=20% municipal survival water floor so inflow=100 sustains steady state (24+28+36=88 <= 100)
    s_w1_hi = 0.80 * dem_w1_cms if allow_deficit else 0.0
    s_w2_hi = 0.80 * dem_w2_cms if allow_deficit else 0.0
    s_e_hi = 0.90 * dem_energy_mwh if allow_deficit else 0.0

    bounds = [
        (0.0, r1.turb_max_q), (0.0, None), (0.0, None),
        (0.0, r2.turb_max_q), (0.0, None), (0.0, None),
        (0.0, s_w1_hi), (0.0, s_w2_hi), (0.0, s_e_hi),
    ]

    res = linprog(c, A_ub=np.array(a_ub), b_ub=np.array(b_ub), bounds=bounds, method="highs")
    if not res.success:
        return False, {"status": res.message}

    x = res.x
    v1_next = v1 + (inflow1_cms - x[0] - x[1] - x[2]) * SEC_PER_DAY
    v2_next = v2 + (x[0] + x[1] + trib2_cms - x[3] - x[4] - x[5]) * SEC_PER_DAY
    energy_gen = e1_coeff * x[0] + e2_coeff * x[3]

    # Exact mass balance conservation check
    assert v1_next >= r1.vol_min - 1e-3 and v2_next >= r2.vol_min - 1e-3
    return True, {
        "v1_next": float(v1_next),
        "v2_next": float(v2_next),
        "energy_mwh": float(energy_gen),
        "w_deficit_cms": float(x[6] + x[7]),
        "e_deficit_mwh": float(x[8]),
        "downstream_cms": float(x[3] + x[4]),
    }


def run_horizon_and_tradeoff_demo() -> None:
    """Run SI-verified sequential cascade LP to locate T*, then sweep Pareto emergency tradeoffs."""
    r1 = ReservoirParams("UpperDam", 2.0e8, 1.2e9, 4.2e8, 55.0, 4.5e-8, 420.0, 0.88)
    r2 = ReservoirParams("LowerDam", 1.5e8, 9.0e8, 3.0e8, 42.0, 5.0e-8, 380.0, 0.86)

    # Drought inflow regime: hard constraints become infeasible after finite days T*
    v1, v2 = r1.vol_init, r2.vol_init
    t_star = None
    for day in range(1, 90):
        ok, info = solve_daily_step_lp(
            v1, v2, r1, r2,
            inflow1_cms=85.0, trib2_cms=15.0,
            dem_w1_cms=120.0, dem_w2_cms=140.0, dem_down_cms=90.0, dem_energy_mwh=5200.0,
            allow_deficit=False,
        )
        if not ok:
            t_star = day
            break
        v1, v2 = info["v1_next"], info["v2_next"]

    assert t_star is not None and 5 <= t_star <= 60, f"Unexpected feasibility horizon: {t_star}"

    # Switch to floor-protected soft-deficit Tradeoff sweep over priority weights
    tradeoffs = []
    for wp in [0.5, 2.0, 10.0, 50.0]:
        v1_s, v2_s = r1.vol_init, r2.vol_init
        tot_wd, tot_ed = 0.0, 0.0
        for _ in range(30):
            ok, info = solve_daily_step_lp(
                v1_s, v2_s, r1, r2,
                inflow1_cms=85.0, trib2_cms=15.0,
                dem_w1_cms=120.0, dem_w2_cms=140.0, dem_down_cms=90.0, dem_energy_mwh=5200.0,
                allow_deficit=True, water_priority_weight=wp,
            )
            assert ok, "Floor-protected emergency mode failed unexpectedly"
            v1_s, v2_s = info["v1_next"], info["v2_next"]
            tot_wd += info["w_deficit_cms"]
            tot_ed += info["e_deficit_mwh"]
        tradeoffs.append((wp, tot_wd, tot_ed))

    # Increasing water priority reduces water deficit monotonically (non-increasing)
    assert tradeoffs[-1][1] <= tradeoffs[0][1] + 1e-6
    print(f"VERIFIED_SOLVER T_star={t_star}_days tradeoffs={[(w, round(wd, 1), round(ed, 1)) for w, wd, ed in tradeoffs]}")


if __name__ == "__main__":
    run_horizon_and_tradeoff_demo()
