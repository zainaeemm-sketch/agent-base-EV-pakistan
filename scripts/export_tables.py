"""Export the parameter and vehicle tables and the key numbers used in the paper.

Usage:  python scripts/export_tables.py
Writes: data/parameters.csv, data/vehicles.csv,
        paper/generated/params_table.tex, paper/generated/vehicles_table.tex,
        paper/generated/numbers.tex   (LaTeX macros for every result quoted in the text)
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from evabm import Params, VEHICLES, PARAM_DOCS  # noqa: E402

GEN = ROOT / "paper" / "generated"
GEN.mkdir(parents=True, exist_ok=True)
(ROOT / "data").mkdir(exist_ok=True)
P = Params()

CITE = {  # source key in params.py -> BibTeX key(s) in references.bib
    "assumption": None, "calibrated": None,
    "Watts1998": "Watts1998", "Li2020": "Li2020", "LeeJ2021": "LeeJ2021",
    "Granovetter1978": "Granovetter1978", "ICCT2024": "ICCT2024", "BloomAtto2": "BloomAtto2",
    "BYDReuters2025": "Reuters2025BYD", "APP2025": "APP2025", "SBP2026": "SBP2026",
    "Dimitropoulos2013": "Dimitropoulos2013", "BYD2026": "BYD2026", "OGRA2026": "OGRA2026",
    "NEPRA2025b": "NEPRA2025b", "PSA2026": "PSA2026", "NEPRA2025a": "NEPRA2025a", "IEA2025": "IEA2025",
}


def fmt_value(v) -> str:
    if isinstance(v, float) and v >= 1000:
        return f"{v:,.0f}"
    if isinstance(v, float):
        return f"{v:g}"
    return f"{v:,}" if isinstance(v, int) and v >= 1000 else str(v)


def latex_source(src: str) -> str:
    parts = [s.strip() for s in src.replace("(scaled)", "").split(";")]
    keys, words = [], []
    for s in parts:
        if s in ("assumption", "calibrated"):
            words.append(s.capitalize())
        elif s.startswith("calibrated to"):
            words.append("Calibrated")
            keys.append(CITE.get(s.split()[-1], s.split()[-1]))
        elif s in CITE and CITE[s]:
            keys.append(CITE[s])
    out = []
    if keys:
        out.append("\\citet{" + ",".join(keys) + "}")
    out += words
    if "(scaled)" in src:
        out[-1] += " (scaled)"
    return "; ".join(out)


def params_tables() -> None:
    rows = []
    for field, sym, desc, unit, src in PARAM_DOCS:
        rows.append(dict(parameter=field, symbol=sym, description=desc,
                         value=getattr(P, field), unit=unit, source=src))
    pd.DataFrame(rows).to_csv(ROOT / "data" / "parameters.csv", index=False)

    lines = []
    for r in rows:
        lines.append(f"{r['symbol']} & {r['description']} & {fmt_value(r['value'])} & "
                     f"{r['unit']} & {latex_source(r['source'])} \\\\")
    head = ("\\begin{tabularx}{\\linewidth}{@{}l>{\\raggedright\\arraybackslash}Xr"
            ">{\\raggedright\\arraybackslash}p{1.4cm}>{\\raggedright\\arraybackslash}p{3.0cm}@{}}\n"
            "\\toprule\nSymbol & Description & Value & Unit & Source \\\\\n\\midrule\n")
    tail = "\\bottomrule\n\\end{tabularx}\n"
    (GEN / "params_table.tex").write_text(head + "\n".join(lines) + "\n" + tail)

    vrows = []
    vlines = []
    for v in VEHICLES:
        energy = f"{v['eff']:.1f} kWh/100 km" if v["ev"] else f"{v['eff']:.0f} km/L"
        vrows.append(dict(model=v["name"], powertrain="BEV" if v["ev"] else "Petrol",
                          price_pkr=v["price"], rated_range_km=v["range_km"] if v["ev"] else "",
                          energy=energy, levy_in_price=v["levy"], source=v["src"]))
        vlines.append(f"{v['name']} & {'BEV' if v['ev'] else 'Petrol'} & {v['price']:,} & "
                      f"{v['range_km'] if v['ev'] else '--'} & {energy} \\\\")
    pd.DataFrame(vrows).to_csv(ROOT / "data" / "vehicles.csv", index=False)
    head = ("\\begin{tabular}{@{}llrrl@{}}\n\\toprule\n"
            "Model & Type & Price (Rs) & Range (km) & Rated energy use \\\\\n\\midrule\n")
    tail = "\\bottomrule\n\\end{tabular}\n"
    (GEN / "vehicles_table.tex").write_text(head + "\n".join(vlines) + "\n" + tail)


def numbers() -> None:
    d = pd.read_csv(ROOT / "results" / "scenarios.csv")
    s = pd.read_csv(ROOT / "results" / "sensitivity.csv")

    def val(group, label, metric, year, stat="mean"):
        x = d[(d.group == group) & (d.label == label) & (d.metric == metric) & (d.year == year)]
        assert len(x) == 1, (group, label, metric, year)
        return float(x[stat].iloc[0])

    def p(v):  # percentage, one decimal below 10%, else integer
        return f"{v*100:.1f}\\%" if v < 0.10 else f"{v*100:.0f}\\%"

    M = {}
    B = ("baseline", "Baseline")
    M["BaseSalesTwentySix"] = p(val(*B, "sales_share", 2026))
    M["BaseSalesThirty"] = p(val(*B, "sales_share", 2030))
    M["BaseSalesThirtyLo"] = p(val(*B, "sales_share", 2030, "lo"))
    M["BaseSalesThirtyHi"] = p(val(*B, "sales_share", 2030, "hi"))
    M["BaseSalesThirtyFive"] = p(val(*B, "sales_share", 2035))
    M["BaseSalesForty"] = p(val(*B, "sales_share", 2040))
    M["BaseFleetThirty"] = p(val(*B, "fleet_share", 2030))
    M["BaseFleetForty"] = p(val(*B, "fleet_share", 2040))
    M["BaseFleetFortyLo"] = p(val(*B, "fleet_share", 2040, "lo"))
    M["BaseFleetFortyHi"] = p(val(*B, "fleet_share", 2040, "hi"))
    M["BasePosTwentySix"] = p(val(*B, "positive_share", 2026))
    M["BasePosThirty"] = p(val(*B, "positive_share", 2030))
    M["BasePosForty"] = p(val(*B, "positive_share", 2040))

    for lab, key in [("Rs 0.5m", "Half"), ("Rs 1m", "One"), ("Rs 1.5m", "OneHalf")]:
        M[f"Sub{key}SalesThirty"] = p(val("subsidy", lab, "sales_share", 2030))
        M[f"Sub{key}SalesForty"] = p(val("subsidy", lab, "sales_share", 2040))
        M[f"Sub{key}PosForty"] = p(val("subsidy", lab, "positive_share", 2040))
    peak = d[(d.group == "subsidy") & (d.label == "Rs 1.5m") & (d.metric == "sales_share")]
    M["SubOneHalfPeak"] = p(peak["mean"].max())
    M["SubOneHalfPeakYear"] = str(int(peak.loc[peak["mean"].idxmax(), "year"]))

    for lab, key in [("Rs 150/kWh", "OneFifty"), ("Rs 64/kWh", "SixtyFour")]:
        M[f"Pub{key}SalesForty"] = p(val("public_price", lab, "sales_share", 2040))
        M[f"Pub{key}SalesThirty"] = p(val("public_price", lab, "sales_share", 2030))
    for h, key in [(0.3, "Low"), (0.9, "High")]:
        M[f"Home{key}SalesForty"] = p(val("home_access", f"h={h:g}, Rs 50/kWh", "sales_share", 2040))
    M["HomeHighCheapSalesForty"] = p(val("home_access", "h=0.9, Rs 40/kWh", "sales_share", 2040))

    for a, key in [(0.2, "Two"), (0.3, "Three"), (0.4, "Four"), (0.5, "Five"), (0.7, "Seven")]:
        M[f"Prop{key}SalesForty"] = p(val("propaganda", f"a={a:g}", "sales_share", 2040))
        M[f"Prop{key}PosForty"] = p(val("propaganda", f"a={a:g}", "positive_share", 2040))

    for a, ak in [(0.6, "Pos"), (0.4, "Neg")]:
        for k in (4, 100):
            M[f"Soc{ak}K{'Four' if k == 4 else 'Hundred'}"] = p(
                val("social", f"a={a:g}, K={k}", "fleet_share", 2040))

    for th, tk in [(0.3, "Three"), (0.5, "Five"), (0.6, "Six"), (0.7, "Seven")]:
        M[f"Thr{tk}"] = p(val("threshold", f"tau=1.2, theta={th:g}", "fleet_share", 2040))
    M["ThrFiveTauLow"] = p(val("threshold", "tau=1.1, theta=0.5", "fleet_share", 2040))
    M["ThrFiveTauHigh"] = p(val("threshold", "tau=1.4, theta=0.5", "fleet_share", 2040))

    for f, key in [(253, "Low"), (350, "Mid"), (458, "Peak")]:
        M[f"Petrol{key}SalesThirty"] = p(val("petrol", f"Rs {f}/L", "sales_share", 2030))
        M[f"Petrol{key}SalesForty"] = p(val("petrol", f"Rs {f}/L", "sales_share", 2040))
    for lab, key in [("5%", "Five"), ("10%", "Ten"), ("15%", "Fifteen")]:
        M[f"Levy{key}SalesThirty"] = p(val("levy", lab, "sales_share", 2030))
        M[f"Levy{key}SalesForty"] = p(val("levy", lab, "sales_share", 2040))

    for lab, key in [("Economic package", "Eco"), ("Economic + charging access", "EcoHome"),
                     ("Full package (+ information)", "Full")]:
        M[f"Pkg{key}SalesThirty"] = p(val("package", lab, "sales_share", 2030))
        M[f"Pkg{key}SalesThirtyLo"] = p(val("package", lab, "sales_share", 2030, "lo"))
        M[f"Pkg{key}SalesForty"] = p(val("package", lab, "sales_share", 2040))
        M[f"Pkg{key}FleetForty"] = p(val("package", lab, "fleet_share", 2040))
    full = d[(d.group == "package") & (d.label == "Full package (+ information)") & (d.metric == "sales_share")]
    M["PkgFullPeak"] = p(full["mean"].max())

    for sub, sk in [(0, "Zero"), (1_000_000, "One")]:
        for pp, pk in [(150, "OneFifty"), (64, "SixtyFour")]:
            M[f"Comb{sk}{pk}"] = p(val("combined", f"sub={sub/1e6:g}m, pub={pp}", "sales_share", 2030))

    M["CombOneHalfSixtyFour"] = p(val("combined", "sub=1.5m, pub=64", "sales_share", 2030))
    s = s.assign(span=(s.fleet_2040_high - s.fleet_2040_low).abs()).sort_values("span", ascending=False)
    top = s.iloc[0]
    M["SensTopLow"] = p(top.fleet_2040_low)
    M["SensTopHigh"] = p(top.fleet_2040_high)
    asc = s[s.field == "ev_asc"].iloc[0]
    M["SensAscLow"] = p(asc.fleet_2040_high)   # +20% barrier -> lower adoption
    M["SensAscHigh"] = p(asc.fleet_2040_low)
    disc = s[s.field == "discount_rate"].iloc[0]
    M["SensDiscLow"] = p(min(disc.fleet_2040_low, disc.fleet_2040_high))
    M["SensDiscHigh"] = p(max(disc.fleet_2040_low, disc.fleet_2040_high))

    M["CalibXi"] = f"{P.ev_asc/1e6:.2f}"
    M["NReps"] = str(P.n_reps)

    lines = ["% Generated by scripts/export_tables.py -- do not edit by hand."]
    lines += [f"\\newcommand{{\\{k}}}{{{v}}}" for k, v in M.items()]
    (GEN / "numbers.tex").write_text("\n".join(lines) + "\n")
    pd.Series(M).to_csv(ROOT / "results" / "key_numbers.csv", header=["value"])


if __name__ == "__main__":
    params_tables()
    numbers()
    print("tables and numbers written")
