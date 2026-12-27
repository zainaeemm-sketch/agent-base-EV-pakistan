"""Figures for the energy, robustness and global-sensitivity results.

fig13_energy        EV electricity demand and CO2 avoided over time
fig14_costeffect    cumulative CO2 avoided vs net fiscal cost by scenario
fig15_sobol         Sobol first- and total-order indices
fig16_robustness    threshold vs continuous opinion model
Style and colours follow scripts/make_figures.py.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_figures import INK, INK2, CAT, RAMP, TARGET_COL  # noqa: E402,F401  (sets rcParams)

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
FIG = ROOT / "figures"


def save(fig, name):
    fig.savefig(FIG / f"{name}.pdf")
    fig.savefig(FIG / f"{name}.png")
    plt.close(fig)


def fig_energy():
    ts = pd.read_csv(RES / "energy_timeseries.csv")
    sel = [("Baseline", CAT[0]), ("Subsidy Rs 1m", CAT[1]), ("Full package", CAT[2])]
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.8))
    for name, c in sel:
        d = ts[ts.scenario == name]
        axes[0].fill_between(d.year, d.gwh_lo, d.gwh_hi, color=c, alpha=0.15, lw=0)
        axes[0].plot(d.year, d.gwh, color=c)
        axes[0].text(2040.3, d.gwh.iloc[-1], name, color=INK, fontsize=7, va="center")
        if name != "Baseline":
            axes[1].plot(d.year, d.co2_avoided_kt, color=c)
            axes[1].text(2040.3, d.co2_avoided_kt.iloc[-1], name, color=INK, fontsize=7, va="center")
    axes[0].set_title("(a) EV electricity demand")
    axes[0].set_ylabel("GWh per year")
    axes[1].set_title("(b) Net CO$_2$ avoided vs baseline")
    axes[1].set_ylabel("kt CO$_2$ per year")
    for ax in axes:
        ax.set_xlim(2026, 2040)
        ax.set_xticks([2026, 2030, 2035, 2040])
        ax.set_ylim(bottom=0)
    fig.tight_layout(w_pad=4.5)
    save(fig, "fig13_energy")


def fig_costeffect():
    e = pd.read_csv(RES / "energy_outcomes.csv")
    e = e[e.scenario != "Baseline"]
    fig, ax = plt.subplots(figsize=(4.8, 3.2))
    ax.axhline(0, color=INK2, lw=0.8)
    for _, r in e.iterrows():
        pkg = r.scenario in ("Economic package", "Economic + charging access", "Full package")
        c = CAT[2] if pkg else (CAT[1] if "Subsidy" in r.scenario else CAT[0])
        ax.scatter(r.co2_avoided_cum_mt, r.net_fiscal_cost_cum_bn_pkr, s=34, color=c,
                   edgecolor="white", linewidth=1.5, zorder=3)
        dx, dy, ha = 0.12, 0, "left"
        if r.scenario == "Full package":
            dx, ha = -0.12, "right"
        if r.scenario == "Economic package":
            dx, dy, ha = 0.0, -55, "center"
        if r.scenario == "Economic + charging access":
            dx, dy, ha = 0.0, 55, "center"
        ax.text(r.co2_avoided_cum_mt + dx, r.net_fiscal_cost_cum_bn_pkr + dy, r.scenario,
                fontsize=6.5, color=INK, va="center", ha=ha)
    ax.set_xlabel("Cumulative net CO$_2$ avoided, 2026–2040 (Mt)")
    ax.set_ylabel("Net fiscal cost, 2026–2040 (Rs bn)")
    ax.set_xlim(0, max(e.co2_avoided_cum_mt) * 1.25)
    fig.tight_layout()
    save(fig, "fig14_costeffect")


def fig_sobol():
    s = pd.read_csv(RES / "sobol_indices.csv")
    s = s[s.factor != "_summary"]
    outs = [("sales_share_2030", "(a) EV share of sales, 2030"),
            ("fleet_share_2040", "(b) EV share of households' cars, 2040")]
    order = (s[s.output == "fleet_share_2040"].sort_values("ST").factor.tolist())
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 3.6), sharey=True)
    y = np.arange(len(order))
    for ax, (out, title) in zip(axes, outs):
        d = s[s.output == out].set_index("factor").loc[order]
        ax.barh(y + 0.19, d.ST.clip(lower=0), height=0.36, color=CAT[0], label="Total order $S_T$")
        ax.barh(y - 0.19, d.S1.clip(lower=0), height=0.36, color="#84b9f3", label="First order $S_1$")
        ax.errorbar(d.ST.clip(lower=0), y + 0.19, xerr=d.ST_conf, fmt="none", ecolor=INK2, lw=0.6)
        ax.set_title(title)
        ax.set_xlim(0, 0.45)
        ax.set_xlabel("Sobol index")
    axes[0].set_yticks(y)
    labels = [l.replace("\\%", "%") for l in
              s.drop_duplicates("factor").set_index("factor").loc[order].label.tolist()]
    axes[0].set_yticklabels(labels, fontsize=7)
    axes[1].legend(loc="lower right")
    fig.tight_layout(w_pad=2)
    save(fig, "fig15_sobol")


def fig_robustness():
    r = pd.read_csv(RES / "robustness_opinion.csv")
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.8))
    scen = ["Baseline", "Subsidy Rs 1m", "Subsidy Rs 1.5m", "Petrol Rs 458/L", "Full package"]
    x = np.arange(len(scen))
    for i, (m, c, lab) in enumerate([("threshold", CAT[0], "Threshold rule"),
                                     ("continuous", CAT[1], "Continuous attitudes")]):
        d = r[r.opinion_model == m].set_index("scenario").loc[scen]
        axes[0].bar(x + (i - 0.5) * 0.38, d.sales_2030 * 100, width=0.36, color=c, label=lab)
        a = r[(r.opinion_model == m) & r.scenario.str.startswith("a = ")].copy()
        a["a"] = a.scenario.str[4:].astype(float)
        axes[1].plot(a.a, a.fleet_2040 * 100, color=c, marker="o", ms=4, label=lab)
    axes[0].axhline(30, color=TARGET_COL, ls="--", lw=0.9)
    axes[0].text(-0.45, 30.8, "2030 target", ha="left", fontsize=6.5, color=INK2)
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(["Baseline", "Rs 1m", "Rs 1.5m", "Petrol\nRs 458", "Full\npackage"], fontsize=7)
    axes[0].set_ylabel("EV share of sales, 2030 (%)")
    axes[0].set_title("(a) Key scenarios")
    axes[0].legend(loc="upper left")
    axes[1].legend(loc="upper left")
    axes[1].set_xlabel("Initial share of positive attitudes $a$")
    axes[1].set_ylabel("EV share of cars, 2040 (%)")
    axes[1].set_title("(b) Opinion climate")
    fig.tight_layout(w_pad=3)
    save(fig, "fig16_robustness")


if __name__ == "__main__":
    import sys as _s
    which = _s.argv[1:] or ["energy", "costeffect", "sobol", "robustness"]
    for w in which:
        {"energy": fig_energy, "costeffect": fig_costeffect,
         "sobol": fig_sobol, "robustness": fig_robustness}[w]()
