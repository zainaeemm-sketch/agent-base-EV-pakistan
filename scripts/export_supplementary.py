"""Supplementary tables: Sobol ranges (Table S2) and energy outcomes (Table S3)."""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from global_sensitivity import FACTORS  # noqa: E402

GEN = ROOT / "paper" / "generated"


def fmt(v):
    if abs(v) >= 1000:
        return f"{v:,.0f}".replace(",", "{,}")
    return f"{v:g}"


def main() -> None:
    rows = [r"\begin{tabular}{@{}lrr@{}}", r"\toprule", r"Parameter & Low & High \\", r"\midrule"]
    for name, lo, hi, label in FACTORS:
        rows.append(f"{label} & {fmt(lo)} & {fmt(hi)} \\\\")
    rows += [r"\bottomrule", r"\end{tabular}"]
    (GEN / "sobol_ranges.tex").write_text("\n".join(rows) + "\n")

    e = pd.read_csv(ROOT / "results" / "energy_outcomes.csv")
    cols = [("ev_sales_cum_k", "EVs", 0), ("extra_evs_k", "Extra", 0),
            ("gwh_2040", "GWh", 0), ("petrol_saved_cum_bl", "Petrol", 2),
            ("import_saved_cum_busd", "Imports", 2), ("co2_avoided_cum_mt", "CO$_2$", 2),
            ("subsidy_cum_bn_pkr", "Subsidy", 0), ("tax_lost_cum_bn_pkr", "Tax lost", 0),
            ("levy_cum_bn_pkr", "Levy", 0), ("net_fiscal_cost_cum_bn_pkr", "Net cost", 0),
            ("net_cost_per_tco2_pkr", "Per tonne", 0)]
    units = ["", "(k)", "(k)", "(2040)", "(bn L)", "(US\\$ bn)", "(Mt)", "", "", "", "", "(Rs k)"]
    head = " & ".join(["Scenario"] + [c[1] for c in cols]) + r" \\" + "\n" + " & ".join(units)
    rows = [r"\begin{tabular}{@{}l" + "r" * len(cols) + "@{}}", r"\toprule", head + r" \\", r"\midrule"]
    for _, r in e.iterrows():
        vals = []
        for c, _, d in cols:
            v = r[c]
            if c == "net_cost_per_tco2_pkr":
                v = v / 1e3
            if pd.notna(v) and abs(v) < 0.5 * 10 ** (-d):
                v = 0.0
            vals.append("--" if pd.isna(v) else f"{v:,.{d}f}".replace(",", "{,}"))
        rows.append(" & ".join([r["scenario"].replace("%", "\\%")] + vals) + r" \\")
    rows += [r"\bottomrule", r"\end{tabular}"]
    (GEN / "energy_table.tex").write_text("\n".join(rows) + "\n")
    print("supplementary tables written")


if __name__ == "__main__":
    main()
