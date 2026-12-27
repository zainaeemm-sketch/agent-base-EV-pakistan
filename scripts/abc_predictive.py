"""Posterior and prior predictive projections, and the calibration figure.

Each of the 800 posterior parameter sets (results/abc_posterior.csv) is run under the
baseline, a Rs 1 million subsidy and the full package (1,000 households, 3 runs each).
For comparison, 800 parameter sets drawn from the priors alone are run under the
baseline. Writes results/abc_predictive.csv and figures/fig17_calibration.{pdf,png}.
"""
from __future__ import annotations

import sys
from multiprocessing import Pool
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_figures import INK, INK2, CAT, TARGET_COL  # noqa: E402  (sets rcParams)
from scripts.abc_calibration import PRIORS, to_params  # noqa: E402
from evabm.model import run_scenario  # noqa: E402
from evabm.params import Params  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RES, FIG = ROOT / "results", ROOT / "figures"
REPS = 3
SCEN = {"Baseline": {},
        "Subsidy Rs 1m": dict(ev_subsidy=1_000_000),
        "Full package": dict(ev_subsidy=1_000_000, public_charge_price=64, ice_levy=0.10,
                             home_charging_share=0.9, init_positive=0.7)}


def run_one(args):
    i, row, scen, source = args
    r = run_scenario(to_params(row, **SCEN[scen]), n_reps=REPS, seed0=1000 + 7 * i)
    y = r["years"]
    return dict(source=source, draw=i, scenario=scen,
                sales_2030=float(np.nanmean(r["sales_share"][:, y == 2030])),
                sales_2040=float(np.nanmean(r["sales_share"][:, y == 2040])),
                fleet_2040=float(np.nanmean(r["fleet_share"][:, y == 2040])))


def main() -> None:
    names = [p[0] for p in PRIORS]
    post = pd.read_csv(RES / "abc_posterior.csv")[names].to_dict("records")
    prior = pd.read_csv(RES / "abc_samples.csv")[names].sample(len(post), random_state=1).to_dict("records")
    jobs = [(i, row, s, "posterior") for s in SCEN for i, row in enumerate(post)]
    jobs += [(i, row, "Baseline", "prior") for i, row in enumerate(prior)]
    with Pool(2) as pool:
        res = pd.DataFrame(pool.map(run_one, jobs, chunksize=20))
    res.to_csv(RES / "abc_predictive.csv", index=False)
    g = res.groupby(["source", "scenario"])
    summ = g.sales_2030.describe(percentiles=[0.05, 0.5, 0.95])
    summ["p_reach_30"] = g.sales_2030.apply(lambda x: (x >= 0.30).mean())
    print(summ.round(3).to_string())
    figure(res)


def figure(res: pd.DataFrame) -> None:
    summ = pd.read_csv(RES / "abc_posterior_summary.csv").set_index("parameter")
    show = [("ev_asc", r"EV barrier $\xi$"), ("logit_scale", r"Logit scale $\mu$"),
            ("budget_median", "Median budget"), ("budget_sigma", r"Budget spread $\sigma_B$"),
            ("band_low", "Consideration band"), ("quality_value", r"Quality value $\lambda$"),
            ("beta_range", "Value of range"), ("home_charging_share", "Home charging $h$"),
            ("init_positive", "Initial attitudes $a$"), ("theta", r"Threshold $\theta$")]
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(7.0, 3.3), gridspec_kw=dict(width_ratios=[1.15, 1]))

    def unit(name, v):
        r = summ.loc[name]
        if r.prior_kind == "loguniform":
            return (np.log(v) - np.log(r.prior_low)) / (np.log(r.prior_high) - np.log(r.prior_low))
        return (v - r.prior_low) / (r.prior_high - r.prior_low)

    for k, (name, label) in enumerate(show):
        yk = len(show) - 1 - k
        r = summ.loc[name]
        ax.plot([0, 1], [yk, yk], color="#d9d9d9", lw=6, solid_capstyle="round", zorder=1)
        ax.plot([unit(name, r.post_p05), unit(name, r.post_p95)], [yk, yk], color=CAT[0], lw=3,
                solid_capstyle="round", zorder=2)
        ax.plot(unit(name, r.post_median), yk, "o", color=CAT[0], ms=5, zorder=3,
                markeredgecolor="white", markeredgewidth=0.8)
        ax.plot(unit(name, getattr(Params(), name)), yk, "|", color=INK, ms=11, mew=1.6, zorder=4)
        ax.text(1.04, yk, f"{100 * max(r.contraction, 0):.0f}%", va="center", fontsize=7, color=INK2)
    ax.set_yticks(range(len(show)))
    ax.set_yticklabels([l for _, l in show][::-1], fontsize=7.5)
    ax.set_xlim(-0.02, 1.14)
    ax.set_xticks([0, 0.5, 1])
    ax.set_xticklabels(["prior\nlow", "", "prior\nhigh"], fontsize=7)
    ax.text(1.04, len(show) - 0.45, "var.\ncut", fontsize=6.5, color=INK2, va="bottom", linespacing=0.9)
    ax.set_title("(a) Prior and posterior", fontsize=8.5, loc="left")
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.plot([], [], color="#d9d9d9", lw=6, label="Prior range")
    ax.plot([], [], color=CAT[0], lw=3, marker="o", ms=4, label="Posterior (median, 90%)")
    ax.plot([], [], "|", color=INK, ms=9, mew=1.6, label="Value used")
    ax.legend(loc="lower center", bbox_to_anchor=(0.45, -0.34), ncol=3, fontsize=6.5, frameon=False,
              handlelength=1.4, columnspacing=0.9)

    groups = [("prior", "Baseline", "Baseline,\nprior only", "#9e9e9e"),
              ("posterior", "Baseline", "Baseline", CAT[0]),
              ("posterior", "Subsidy Rs 1m", "Rs 1m\nsubsidy", CAT[1]),
              ("posterior", "Full package", "Full\npackage", CAT[2])]
    for k, (src, sc, label, c) in enumerate(groups):
        v = 100 * res[(res.source == src) & (res.scenario == sc)].sales_2030.values
        parts = bx.violinplot(v, positions=[k], widths=0.75, showextrema=False)
        for b in parts["bodies"]:
            b.set_facecolor(c); b.set_alpha(0.35); b.set_edgecolor("none")
        q = np.percentile(v, [5, 50, 95])
        bx.plot([k, k], [q[0], q[2]], color=c, lw=1.6)
        bx.plot(k, q[1], "o", color=c, ms=5, markeredgecolor="white", markeredgewidth=0.8)
    bx.axhline(30, color=TARGET_COL, lw=1, ls="--")
    bx.text(-0.55, 31.2, "2030 target", ha="left", fontsize=7, color=TARGET_COL)
    bx.set_xticks(range(len(groups)))
    bx.set_xticklabels([g[2] for g in groups], fontsize=7)
    bx.set_ylabel("EV share of new-car sales, 2030 (%)", fontsize=7.5)
    bx.set_title("(b) EV sales share in 2030", fontsize=8.5, loc="left")
    bx.grid(axis="x", visible=False)
    bx.set_ylim(bottom=0)
    bx.set_xlim(-0.6, 3.6)
    for s in ("top", "right"):
        bx.spines[s].set_visible(False)
    fig.tight_layout()
    fig.savefig(FIG / "fig17_calibration.pdf", bbox_inches="tight")
    fig.savefig(FIG / "fig17_calibration.png", bbox_inches="tight", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--figure-only":
        figure(pd.read_csv(RES / "abc_predictive.csv"))
    else:
        main()
