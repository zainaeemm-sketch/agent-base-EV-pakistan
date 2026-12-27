"""Energy, emissions and fiscal outcomes of the policy scenarios.

The model's 1,000 households are scaled to Pakistan's new-car market: the scale
factor is chosen so that simulated new-car purchases in 2026 equal the 148,023
passenger cars sold in FY2024-25 (PAMA). The scale is held fixed to 2040, so the
results describe today's car-buying segment, not market growth.

Outputs (results/energy_outcomes.csv, results/energy_timeseries.csv):
  * EV electricity demand (GWh) and its share of national generation
  * petrol saved relative to the baseline, and the import bill it avoids
  * net CO2 avoided (tailpipe petrol minus grid electricity)
  * fiscal effects: EV subsidy outlay, petrol tax revenue lost, extra levy revenue
  * cost-effectiveness: net fiscal cost per additional EV and per tonne of CO2
All money in real late-2026 rupees, undiscounted, cumulative over 2026-2040.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from evabm.params import Params, VEHICLES  # noqa: E402
from evabm.model import run_scenario, EVAdoptionModel  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]

# --- conversion factors (sources in paper Table 4 / references.bib) -------------
NATIONAL_SALES_2026 = 148_023      # passenger cars sold FY2024-25 (PAMA2025)
PETROL_CO2 = 2.3                   # kg CO2 per litre burnt (NRCan2014)
GRID_CO2 = 0.346                   # kg CO2 per kWh, Pakistan 2024 (LowCarbonPower2026, from Ember/EIA/IEA)
GRID_CO2_LOW = 0.245               # kg CO2 per kWh, Pakistan 2025 (same source; sensitivity)
GRID_CO2_MARGIN = 0.453            # kg CO2 per kWh, combined-margin factor for Pakistan (IFI2019; sensitivity)
IMPORT_USD_PER_L = (82.70 + 29.87) / 158.987   # petrol benchmark + premium, Dec 2026 (BR2026import)
PETROL_TAX_PKR_PER_L = 80 + 5 + 20.56          # petroleum levy + climate levy + customs duty (BR2026import)
CAPACITY_CHARGE_PKR_PER_KWH = 14.3             # average capacity charge FY2025 (NEPRA2026PER)
NATIONAL_GENERATION_GWH = 126_705              # FY2024-25 full-year generation (PES2026, Table 14.2)

SCENARIOS = [
    ("Baseline", {}),
    ("Subsidy Rs 0.5m", dict(ev_subsidy=500_000)),
    ("Subsidy Rs 1m", dict(ev_subsidy=1_000_000)),
    ("Subsidy Rs 1.5m", dict(ev_subsidy=1_500_000)),
    ("Petrol Rs 458/L", dict(petrol_price=458.0)),
    ("Levy 15%", dict(ice_levy=0.15)),
    ("Home charging 90%", dict(home_charging_share=0.9)),
    ("Economic package", dict(ev_subsidy=1_000_000, public_charge_price=64, ice_levy=0.10)),
    ("Economic + charging access", dict(ev_subsidy=1_000_000, public_charge_price=64,
                                        ice_levy=0.10, home_charging_share=0.9)),
    ("Full package", dict(ev_subsidy=1_000_000, public_charge_price=64, ice_levy=0.10,
                          home_charging_share=0.9, init_positive=0.7)),
]


def levy_revenue(params: Params, res: dict) -> np.ndarray:
    """Extra levy revenue (PKR per agent-run per year) relative to the current 1-3% CSL."""
    if params.ice_levy < 0:
        return np.zeros_like(res["n_bought"])
    m = EVAdoptionModel(params, seed=0)
    years = res["years"]
    out = np.zeros_like(res["n_bought"])
    ice = ~m.is_ev
    base = m.base_price / (1 + m.current_levy)            # price before any levy
    extra = base * (params.ice_levy - m.current_levy)     # extra levy per car
    for t, _ in enumerate(years):
        out[:, t] = (res["model_counts"][:, t, :][:, ice] * extra[ice]).sum(axis=1)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=100)
    args = ap.parse_args()

    base_p = Params()
    runs = {name: (base_p.with_(**ov), run_scenario(base_p.with_(**ov), n_reps=args.reps))
            for name, ov in SCENARIOS}
    years = runs["Baseline"][1]["years"]
    scale = NATIONAL_SALES_2026 / runs["Baseline"][1]["n_bought"][:, 0].mean()

    b = runs["Baseline"][1]
    ts_rows, rows = [], []
    for name, (p, r) in runs.items():
        ev_sales = r["n_ev_bought"] * scale                       # (reps, years)
        gwh = r["ev_kwh"] * scale / 1e6
        petrol_saved = (b["petrol_l"].mean(0) - r["petrol_l"]) * scale   # litres vs baseline
        extra_kwh = (r["ev_kwh"] - b["ev_kwh"].mean(0)) * scale
        co2_avoided = (petrol_saved * PETROL_CO2 - extra_kwh * GRID_CO2) / 1e3      # tonnes
        co2_avoided_lo = (petrol_saved * PETROL_CO2 - extra_kwh * GRID_CO2_LOW) / 1e3
        co2_avoided_mg = (petrol_saved * PETROL_CO2 - extra_kwh * GRID_CO2_MARGIN) / 1e3
        subsidy = p.ev_subsidy * ev_sales                          # PKR
        tax_lost = petrol_saved * PETROL_TAX_PKR_PER_L
        levy = levy_revenue(p, r) * scale
        net_cost = subsidy + tax_lost - levy
        extra_evs = ev_sales.sum(1) - (b["n_ev_bought"] * scale).sum(1).mean()

        for t, y in enumerate(years):
            ts_rows.append(dict(scenario=name, year=int(y),
                                ev_sales=ev_sales[:, t].mean(), gwh=gwh[:, t].mean(),
                                gwh_lo=np.percentile(gwh[:, t], 2.5), gwh_hi=np.percentile(gwh[:, t], 97.5),
                                petrol_saved_ml=petrol_saved[:, t].mean() / 1e6,
                                co2_avoided_kt=co2_avoided[:, t].mean() / 1e3,
                                petrol_total_ml=(r["petrol_l"][:, t] * scale).mean() / 1e6))

        def m(x):
            return float(np.mean(x))

        cum_co2 = co2_avoided.sum(1)
        row = dict(
            scenario=name,
            ev_sales_cum_k=m(ev_sales.sum(1)) / 1e3,
            extra_evs_k=m(extra_evs) / 1e3,
            gwh_2030=m(gwh[:, years == 2030]), gwh_2040=m(gwh[:, years == 2040]),
            gen_share_2040=m(gwh[:, years == 2040]) / NATIONAL_GENERATION_GWH,
            petrol_saved_2040_ml=m(petrol_saved[:, years == 2040]) / 1e6,
            petrol_saved_cum_bl=m(petrol_saved.sum(1)) / 1e9,
            import_saved_cum_busd=m(petrol_saved.sum(1)) * IMPORT_USD_PER_L / 1e9,
            co2_avoided_cum_mt=m(cum_co2) / 1e6,
            co2_avoided_cum_mt_lowgrid=m(co2_avoided_lo.sum(1)) / 1e6,
            co2_avoided_cum_mt_margin=m(co2_avoided_mg.sum(1)) / 1e6,
            breakeven_grid_g_per_kwh=(1e3 * PETROL_CO2 * m(petrol_saved.sum(1)) / m(extra_kwh.sum(1))
                                      if m(extra_kwh.sum(1)) > 1e6 else np.nan),
            co2_avoided_2040_kt=m(co2_avoided[:, years == 2040]) / 1e3,
            subsidy_cum_bn_pkr=m(subsidy.sum(1)) / 1e9,
            tax_lost_cum_bn_pkr=m(tax_lost.sum(1)) / 1e9,
            levy_cum_bn_pkr=m(levy.sum(1)) / 1e9,
            net_fiscal_cost_cum_bn_pkr=m(net_cost.sum(1)) / 1e9,
            capacity_recovered_cum_bn_pkr=m((r["ev_kwh"] * scale).sum(1)) * CAPACITY_CHARGE_PKR_PER_KWH / 1e9,
        )
        row["net_cost_per_extra_ev_pkr"] = (row["net_fiscal_cost_cum_bn_pkr"] * 1e9 / (row["extra_evs_k"] * 1e3)
                                            if row["extra_evs_k"] > 0.5 else np.nan)
        row["subsidy_per_extra_ev_pkr"] = (row["subsidy_cum_bn_pkr"] * 1e9 / (row["extra_evs_k"] * 1e3)
                                           if row["extra_evs_k"] > 0.5 and row["subsidy_cum_bn_pkr"] > 0 else np.nan)
        row["net_cost_per_tco2_pkr"] = (row["net_fiscal_cost_cum_bn_pkr"] * 1e9 / (row["co2_avoided_cum_mt"] * 1e6)
                                        if row["co2_avoided_cum_mt"] > 0.01 else np.nan)
        row["net_cost_per_tco2_margin_pkr"] = (row["net_fiscal_cost_cum_bn_pkr"] * 1e9 / (row["co2_avoided_cum_mt_margin"] * 1e6)
                                               if row["co2_avoided_cum_mt_margin"] > 0.01 else np.nan)
        rows.append(row)

    out = ROOT / "results"
    pd.DataFrame(rows).to_csv(out / "energy_outcomes.csv", index=False)
    pd.DataFrame(ts_rows).to_csv(out / "energy_timeseries.csv", index=False)
    pd.Series(dict(scale_cars_per_agent=scale,
                   cars_represented=scale * base_p.n_agents,
                   import_usd_per_l=IMPORT_USD_PER_L,
                   petrol_tax_pkr_per_l=PETROL_TAX_PKR_PER_L)).to_csv(out / "energy_constants.csv", header=["value"])
    print(pd.DataFrame(rows).round(2).T.to_string())


if __name__ == "__main__":
    main()
