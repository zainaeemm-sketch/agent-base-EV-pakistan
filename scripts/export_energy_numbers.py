"""LaTeX macros for the energy, sensitivity, robustness and validation results.

Writes paper/generated/numbers_energy.tex. Run after energy_outcomes.py,
global_sensitivity.py and robustness.py.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
GEN = ROOT / "paper" / "generated"

NAMES = {"Baseline": "Base", "Subsidy Rs 0.5m": "SubHalf", "Subsidy Rs 1m": "SubOne",
         "Subsidy Rs 1.5m": "SubOneHalf", "Petrol Rs 458/L": "PetrolPeak", "Levy 15%": "LevyFifteen",
         "Home charging 90%": "HomeNinety", "Economic package": "PkgEcon",
         "Economic + charging access": "PkgCharge", "Full package": "PkgFull"}


def num(v, d=0):
    s = f"{v:,.{d}f}"
    return s.replace(",", "{,}")


def pct(v):
    v = 100 * v
    return f"{v:.1f}\\%" if abs(v) < 10 else f"{v:.0f}\\%"


def main() -> None:
    M = {}
    e = pd.read_csv(RES / "energy_outcomes.csv").set_index("scenario")
    c = pd.read_csv(RES / "energy_constants.csv", index_col=0)["value"]
    M["ScaleCars"] = num(c["scale_cars_per_agent"])
    M["CarsRepresented"] = num(c["cars_represented"] / 1e6, 1) + "~million"
    M["ImportUSDperL"] = f"{c['import_usd_per_l']:.2f}"
    M["PetrolTaxPerL"] = f"{c['petrol_tax_pkr_per_l']:.0f}"
    for sc, k in NAMES.items():
        r = e.loc[sc]
        M[f"{k}GWhThirty"] = num(r.gwh_2030)
        M[f"{k}GWhForty"] = num(r.gwh_2040)
        M[f"{k}GenShareForty"] = f"{100 * r.gen_share_2040:.1f}\\%"
        M[f"{k}ExtraEVs"] = num(r.extra_evs_k) + "{,}000" if r.extra_evs_k >= 1 else "0"
        M[f"{k}EVsCum"] = num(r.ev_sales_cum_k) + "{,}000"
        M[f"{k}PetrolSavedCum"] = f"{r.petrol_saved_cum_bl:.1f}"
        M[f"{k}ImportSavedCum"] = f"{r.import_saved_cum_busd:.1f}"
        M[f"{k}COtwoCum"] = f"{r.co2_avoided_cum_mt:.1f}"
        M[f"{k}COtwoCumLowGrid"] = f"{r.co2_avoided_cum_mt_lowgrid:.1f}"
        M[f"{k}COtwoCumMargin"] = f"{r.co2_avoided_cum_mt_margin:.1f}"
        if pd.notna(r.breakeven_grid_g_per_kwh):
            M[f"{k}BreakEvenGrid"] = num(r.breakeven_grid_g_per_kwh)
        if pd.notna(r.net_cost_per_tco2_margin_pkr):
            M[f"{k}NetPerTonneMargin"] = num(r.net_cost_per_tco2_margin_pkr / 1e3) + "{,}000"
        M[f"{k}COtwoForty"] = num(r.co2_avoided_2040_kt)
        M[f"{k}SubsidyCum"] = num(r.subsidy_cum_bn_pkr)
        M[f"{k}TaxLostCum"] = num(r.tax_lost_cum_bn_pkr)
        M[f"{k}LevyCum"] = num(r.levy_cum_bn_pkr)
        M[f"{k}NetCostCum"] = num(r.net_fiscal_cost_cum_bn_pkr)
        M[f"{k}NetCostCumAbs"] = num(abs(r.net_fiscal_cost_cum_bn_pkr))
        M[f"{k}CapRecovered"] = num(r.capacity_recovered_cum_bn_pkr)
        if pd.notna(r.subsidy_per_extra_ev_pkr):
            M[f"{k}SubPerExtraEV"] = f"{r.subsidy_per_extra_ev_pkr / 1e6:.2f}"
        if pd.notna(r.net_cost_per_extra_ev_pkr):
            M[f"{k}NetPerExtraEV"] = f"{r.net_cost_per_extra_ev_pkr / 1e6:.2f}"
        if pd.notna(r.net_cost_per_tco2_pkr):
            M[f"{k}NetPerTonne"] = num(r.net_cost_per_tco2_pkr / 1e3) + "{,}000"
        if r.subsidy_cum_bn_pkr > 0:
            M[f"{k}AdditionalShare"] = pct(r.extra_evs_k / r.ev_sales_cum_k)
    M["BaseGWhFortyRaw"] = num(e.loc["Baseline"].gwh_2040)

    s = pd.read_csv(RES / "sobol_indices.csv")
    for out, k in [("sales_share_2030", "SalesThirty"), ("fleet_share_2040", "FleetForty")]:
        d = s[s.output == out].set_index("factor")
        for f, fk in [("init_positive", "A"), ("theta", "Theta"), ("ev_asc", "Xi"),
                      ("ev_price_decline", "G"), ("logit_scale", "Mu"), ("quality_value", "Lambda"),
                      ("home_charging_share", "H"), ("tolerance", "Tau"), ("discount_rate", "Rho"),
                      ("owner_weight", "W"), ("k_neighbours", "K")]:
            M[f"Sobol{k}ST{fk}"] = f"{d.loc[f, 'ST']:.2f}"
            M[f"Sobol{k}SOne{fk}"] = f"{max(d.loc[f, 'S1'], 0):.2f}"
        sm = d.loc["_summary"]
        M[f"Sobol{k}Mean"] = pct(sm.S1)
        M[f"Sobol{k}PFive"] = pct(sm.S1_conf)
        M[f"Sobol{k}PNinetyFive"] = pct(sm.ST)
        M[f"Sobol{k}ShareTarget"] = pct(sm.ST_conf)
        M[f"Sobol{k}SumSOne"] = f"{d.drop('_summary').S1.clip(lower=0).sum():.2f}"
    M["SobolSamples"] = num(len(__import__('numpy').load(RES / "sobol_samples.npy")))

    r = pd.read_csv(RES / "robustness_opinion.csv")
    for m, mk in [("threshold", "Thr"), ("continuous", "Cont")]:
        d = r[r.opinion_model == m].set_index("scenario")
        M[f"Rob{mk}BaseSalesThirty"] = pct(d.loc["Baseline", "sales_2030"])
        M[f"Rob{mk}SubOneSalesThirty"] = pct(d.loc["Subsidy Rs 1m", "sales_2030"])
        M[f"Rob{mk}SubOneHalfSalesThirty"] = pct(d.loc["Subsidy Rs 1.5m", "sales_2030"])
        M[f"Rob{mk}PetrolSalesThirty"] = pct(d.loc["Petrol Rs 458/L", "sales_2030"])
        M[f"Rob{mk}PkgSalesThirty"] = pct(d.loc["Full package", "sales_2030"])
        M[f"Rob{mk}AThreeFleetForty"] = pct(d.loc["a = 0.3", "fleet_2040"])
        M[f"Rob{mk}ASevenFleetForty"] = pct(d.loc["a = 0.7", "fleet_2040"])
        M[f"Rob{mk}AFourFleetForty"] = pct(d.loc["a = 0.4", "fleet_2040"])
        M[f"Rob{mk}AFiveFleetForty"] = pct(d.loc["a = 0.5", "fleet_2040"])
    xi = pd.read_csv(RES / "robustness_xi.csv", index_col=0)["value"]
    M["XiContinuous"] = f"{xi['xi_continuous'] / 1e6:.2f}"
    z = pd.read_csv(RES / "robustness_size.csv").set_index("n_agents")
    M["SizeTenKSalesThirty"] = pct(z.loc[10000, "sales_2030"])
    M["SizeOneKSalesThirty"] = pct(z.loc[1000, "sales_2030"])
    M["SizeTenKFleetForty"] = pct(z.loc[10000, "fleet_2040"])
    M["SizeOneKFleetForty"] = pct(z.loc[1000, "fleet_2040"])

    v = pd.read_csv(RES / "validation_models.csv").set_index("model")
    for mdl, k in [("Suzuki Alto VXR", "Alto"), ("Suzuki Cultus VXR", "Cultus"),
                   ("Honda City 1.2 CVT", "City"), ("Toyota Corolla 1.6 MT", "Corolla")]:
        M[f"Val{k}Sim"] = pct(v.loc[mdl, "simulated_share"])
        M[f"Val{k}Obs"] = pct(v.loc[mdl, "observed_share"])
        M[f"Val{k}ObsSeg"] = pct(v.loc[mdl, "observed_share_segment"])

    lines = ["% Generated by scripts/export_energy_numbers.py -- do not edit by hand."]
    lines += [f"\\newcommand{{\\{k}}}{{{val}}}" for k, val in M.items()]
    (GEN / "numbers_energy.tex").write_text("\n".join(lines) + "\n")
    pd.Series(M).to_csv(RES / "key_numbers_energy.csv", header=["value"])
    print(len(M), "macros")


if __name__ == "__main__":
    main()
