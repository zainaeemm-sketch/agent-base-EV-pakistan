"""Run every policy scenario reported in the paper.

Usage:  python scripts/run_scenarios.py [--reps 50]
Writes: results/scenarios.csv  (long format: one row per scenario, year, metric)
        results/sensitivity.csv
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from evabm import Params, run_scenario  # noqa: E402

BASE = Params()


def summarise(group: str, label: str, overrides: dict, res: dict) -> list[dict]:
    rows = []
    for metric in ("fleet_share", "sales_share", "positive_share"):
        arr = res[metric]
        for j, y in enumerate(res["years"]):
            col = arr[:, j]
            rows.append(dict(
                group=group, label=label, year=int(y), metric=metric,
                mean=float(np.nanmean(col)),
                lo=float(np.nanpercentile(col, 2.5)),
                hi=float(np.nanpercentile(col, 97.5)),
                **{f"par_{k}": v for k, v in overrides.items()},
            ))
    return rows


def scenarios() -> list[tuple[str, str, dict]]:
    s: list[tuple[str, str, dict]] = [("baseline", "Baseline", {})]

    for v in [0, 250_000, 500_000, 750_000, 1_000_000, 1_500_000]:
        s.append(("subsidy", f"Rs {v/1e6:g}m", dict(ev_subsidy=v)))

    for v in [150, 120, 90, 64]:
        s.append(("public_price", f"Rs {v}/kWh", dict(public_charge_price=v)))
    for h in [0.3, 0.6, 0.9]:
        for e in [50, 40]:
            s.append(("home_access", f"h={h:g}, Rs {e}/kWh", dict(home_charging_share=h, home_elec_price=e)))

    for a in [0.2, 0.3, 0.4, 0.5, 0.6, 0.7]:
        s.append(("propaganda", f"a={a:g}", dict(init_positive=a)))

    for a in [0.4, 0.6]:
        for k in [4, 6, 8, 10, 20, 50, 100]:
            s.append(("social", f"a={a:g}, K={k}", dict(init_positive=a, k_neighbours=k)))

    for sub in [0, 250_000, 500_000, 750_000, 1_000_000, 1_500_000]:
        for pp in [150, 120, 90, 64]:
            s.append(("combined", f"sub={sub/1e6:g}m, pub={pp}", dict(ev_subsidy=sub, public_charge_price=pp)))

    for tol in [1.10, 1.20, 1.30, 1.40]:
        for th in [0.1, 0.3, 0.5, 0.6, 0.7, 0.9]:
            s.append(("threshold", f"tau={tol:g}, theta={th:g}", dict(tolerance=tol, theta=th)))

    for f in [253, 305, 350, 458]:
        s.append(("petrol", f"Rs {f}/L", dict(petrol_price=f)))

    for lv, name in [(-1.0, "Current CSL (1-3%)"), (0.05, "5%"), (0.10, "10%"), (0.15, "15%")]:
        s.append(("levy", name, dict(ice_levy=lv)))

    s.append(("package", "Baseline", {}))
    s.append(("package", "Economic package", dict(ev_subsidy=1_000_000, public_charge_price=64,
                                                  ice_levy=0.10)))
    s.append(("package", "Economic + charging access", dict(ev_subsidy=1_000_000, public_charge_price=64,
                                                            ice_levy=0.10, home_charging_share=0.9)))
    s.append(("package", "Full package (+ information)", dict(ev_subsidy=1_000_000, public_charge_price=64,
                                                              ice_levy=0.10, home_charging_share=0.9,
                                                              init_positive=0.7)))
    return s


SENSITIVITY = [
    # field, low, high, label
    ("discount_rate", 0.08, 0.16, "Discount rate (8%-16%)"),
    ("ev_price_decline", 0.02, 0.06, "EV price decline (2%-6%/yr)"),
    ("budget_median", 4.5e6, 6.5e6, "Median budget (Rs 4.5m-6.5m)"),
    ("beta_range", 1_000.0, 3_000.0, "WTP for range (Rs 1,000-3,000/km)"),
    ("quality_value", 0.60, 0.80, "Quality value lambda (0.6-0.8)"),
    ("gap_max", 1.20, 1.50, "Max consumption gap gamma (1.2-1.5)"),
    ("home_charging_share", 0.40, 0.80, "Home charging access (40%-80%)"),
    ("km_median", 9_000.0, 15_000.0, "Annual distance (9,000-15,000 km)"),
    ("no_home_penalty", 30_000.0, 90_000.0, "Charging time cost (Rs 30k-90k/yr)"),
    ("dep_ev", 0.09, 0.15, "EV depreciation (9%-15%/yr)"),
    ("logit_scale", 0.3e6, 0.8e6, "Logit scale (Rs 0.3m-0.8m)"),
    ("lifetime_mean", 6.0, 10.0, "Holding period (6-10 yr)"),
    ("owner_weight", 1.0, 3.0, "Weight of owners' opinions (1-3)"),
    ("ev_asc", 0.8 * BASE.ev_asc, 1.2 * BASE.ev_asc, "EV barrier xi (+/-20%)"),
    ("k_neighbours", 4, 10, "Network degree K (4-10)"),
    ("init_ev_share", 0.005, 0.02, "Initial EV owners (0.5%-2%)"),
]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=50)
    args = ap.parse_args()
    (ROOT / "results").mkdir(exist_ok=True)

    t0 = time.time()
    rows = []
    for group, label, ov in scenarios():
        res = run_scenario(BASE.with_(**ov), n_reps=args.reps)
        rows += summarise(group, label, ov, res)
    pd.DataFrame(rows).to_csv(ROOT / "results" / "scenarios.csv", index=False)
    print(f"scenarios done in {time.time() - t0:.0f}s")

    base = run_scenario(BASE, n_reps=args.reps)
    b30 = np.nanmean(base["sales_share"][:, 4])
    b40 = np.nanmean(base["fleet_share"][:, -1])
    srows = []
    for field, lo, hi, label in SENSITIVITY:
        out = dict(field=field, label=label, low=lo, high=hi, base_sales_2030=b30, base_fleet_2040=b40)
        for tag, val in (("low", lo), ("high", hi)):
            r = run_scenario(BASE.with_(**{field: type(getattr(BASE, field))(val)}), n_reps=args.reps)
            out[f"sales_2030_{tag}"] = float(np.nanmean(r["sales_share"][:, 4]))
            out[f"fleet_2040_{tag}"] = float(np.nanmean(r["fleet_share"][:, -1]))
        srows.append(out)
    pd.DataFrame(srows).to_csv(ROOT / "results" / "sensitivity.csv", index=False)
    print(f"all done in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
