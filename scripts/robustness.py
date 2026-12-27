"""Robustness and validation checks.

1. Alternative opinion model: continuous attitudes with DeGroot-type averaging
   (DeGroot 1974) instead of the threshold rule. The EV barrier xi is
   recalibrated to the same 2026 target; key scenarios are rerun.
2. Population size: baseline with 10,000 instead of 1,000 households.
3. Pattern validation: simulated 2026 purchase shares of the four petrol
   nameplates against PAMA sales for July-April FY2024-25.

Writes results/robustness_opinion.csv, results/robustness_opinion_ts.csv,
results/robustness_size.csv and results/validation_models.csv.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from evabm.params import Params, VEHICLES  # noqa: E402
from evabm.model import run_scenario  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
TARGET = 0.025
REPS = 100

# PAMA sales July-April FY2024-25 (Daily Times, 2025): Alto 33,560; Cultus 2,130;
# Honda Civic & City 13,034; Toyota Corolla & Yaris 18,496
PAMA = {"Suzuki Alto VXR": 33_560, "Suzuki Cultus VXR": 2_130,
        "Honda City 1.2 CVT": 13_034, "Toyota Corolla 1.6 MT": 18_496}
# the model's Cultus stands for the whole 1.0-1.2 L hatchback class priced
# between the Alto and the City; Swift (6,562) and WagonR (1,789) sold in it
PAMA_SEGMENT = dict(PAMA, **{"Suzuki Cultus VXR": 2_130 + 6_562 + 1_789})


def calibrate(base: Params) -> float:
    lo, hi = 1.0e6, 4.0e6
    for _ in range(13):
        mid = 0.5 * (lo + hi)
        s = float(run_scenario(base.with_(ev_asc=mid), n_reps=REPS)["sales_share"][:, 0].mean())
        lo, hi = (mid, hi) if s > TARGET else (lo, mid)
    return round(0.5 * (lo + hi), -4)


def summary(res: dict) -> dict:
    y = res["years"]
    return dict(sales_2030=np.nanmean(res["sales_share"][:, y == 2030]),
                sales_2040=np.nanmean(res["sales_share"][:, y == 2040]),
                fleet_2040=np.nanmean(res["fleet_share"][:, y == 2040]),
                positive_2040=np.nanmean(res["positive_share"][:, y == 2040]))


def main() -> None:
    out = ROOT / "results"

    # 1. opinion model -----------------------------------------------------------
    cont = Params(opinion_model="continuous")
    xi_c = calibrate(cont)
    cont = cont.with_(ev_asc=xi_c)
    scen = [("Baseline", {}), ("Subsidy Rs 1m", dict(ev_subsidy=1_000_000)),
            ("Subsidy Rs 1.5m", dict(ev_subsidy=1_500_000)),
            ("Petrol Rs 458/L", dict(petrol_price=458.0)),
            ("Full package", dict(ev_subsidy=1_000_000, public_charge_price=64, ice_levy=0.10,
                                  home_charging_share=0.9, init_positive=0.7))]
    scen += [(f"a = {a:.1f}", dict(init_positive=a)) for a in (0.3, 0.4, 0.5, 0.6, 0.7)]
    rows, ts = [], []
    for model_name, base in [("threshold", Params()), ("continuous", cont)]:
        for name, ov in scen:
            r = run_scenario(base.with_(**ov), n_reps=REPS)
            rows.append(dict(opinion_model=model_name, scenario=name, **summary(r)))
            for t, y in enumerate(r["years"]):
                ts.append(dict(opinion_model=model_name, scenario=name, year=int(y),
                               sales=np.nanmean(r["sales_share"][:, t]),
                               positive=np.nanmean(r["positive_share"][:, t])))
    df = pd.DataFrame(rows)
    df.attrs["xi_continuous"] = xi_c
    df.to_csv(out / "robustness_opinion.csv", index=False)
    pd.DataFrame(ts).to_csv(out / "robustness_opinion_ts.csv", index=False)
    pd.Series({"xi_threshold": Params().ev_asc, "xi_continuous": xi_c}).to_csv(
        out / "robustness_xi.csv", header=["value"])

    # 2. population size ---------------------------------------------------------
    size_rows = []
    for n, reps in [(1000, 100), (10_000, 20)]:
        r = run_scenario(Params(n_agents=n), n_reps=reps)
        s = summary(r)
        s.update(n_agents=n, reps=reps,
                 sales_2030_sd=float(np.nanstd(r["sales_share"][:, r["years"] == 2030])))
        size_rows.append(s)
    pd.DataFrame(size_rows).to_csv(out / "robustness_size.csv", index=False)

    # 3. pattern validation ------------------------------------------------------
    r = run_scenario(Params(), n_reps=REPS)
    counts = r["model_counts"][:, 0, :].sum(0)          # 2026 purchases by model
    names = [v["name"] for v in VEHICLES]
    sim = {nm: counts[names.index(nm)] for nm in PAMA}
    tot_sim, tot_obs = sum(sim.values()), sum(PAMA.values())
    tot_seg = sum(PAMA_SEGMENT.values())
    val = pd.DataFrame([dict(model=nm, simulated_share=sim[nm] / tot_sim, observed_share=PAMA[nm] / tot_obs,
                             observed_share_segment=PAMA_SEGMENT[nm] / tot_seg)
                        for nm in PAMA])
    val.to_csv(out / "validation_models.csv", index=False)

    print(df.round(3).to_string()); print("xi_continuous", xi_c)
    print(pd.DataFrame(size_rows).round(4).to_string()); print(val.round(3).to_string())


if __name__ == "__main__":
    main()
