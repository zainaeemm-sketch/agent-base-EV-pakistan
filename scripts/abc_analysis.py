"""Posterior analysis of the ABC draws in results/abc_samples.csv (rejection ABC).

Distance: the EV share of 2026 sales is scaled by 0.4 percentage points (half the
2-3% range plus simulation noise); the shares of the Alto, Honda and Toyota groups
within those three groups are scaled by 2 points (sampling noise plus model
discrepancy). The closest 2% of draws form the posterior sample.
Contraction = 1 - posterior variance / prior variance (0: the data are uninformative).

Writes results/abc_posterior.csv, results/abc_posterior_summary.csv, results/abc_fit.csv.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.abc_calibration import (PRIORS, FIT_COUNTS, HOLD_JUL26, HOLD_FY25,  # noqa: E402
                                     EV_SHARE_TARGET)

ROOT = Path(__file__).resolve().parents[1]
EV_SCALE, GRP_SCALE, ACCEPT = 0.004, 0.02, 0.02
GROUPS = ["Suzuki Alto VXR", "Honda City 1.2 CVT", "Toyota Corolla 1.6 MT"]
SEG_COLS = {"Suzuki Alto VXR": "seg_0", "Suzuki Cultus VXR": "seg_1",
            "Honda City 1.2 CVT": "seg_2", "Toyota Corolla 1.6 MT": "seg_3"}


def grp_shares(d: dict) -> np.ndarray:
    v = np.array([d[g] for g in GROUPS], float)
    return v / v.sum()


def four_shares(d: dict) -> np.ndarray:
    v = np.array([d[g] for g in SEG_COLS], float)
    return v / v.sum()


def main() -> None:
    df = pd.read_csv(ROOT / "results" / "abc_samples.csv")
    sim = df[[SEG_COLS[g] for g in GROUPS]].values
    sim = sim / sim.sum(1, keepdims=True)
    obs = grp_shares(FIT_COUNTS)
    d = np.sqrt(((df.ev_share.values - EV_SHARE_TARGET) / EV_SCALE) ** 2
                + (((sim - obs) / GRP_SCALE) ** 2).sum(1))
    keep = np.argsort(d)[: int(ACCEPT * len(df))]
    post = df.iloc[keep].reset_index(drop=True)
    for j, g in enumerate(GROUPS):
        post[f"grp_{j}"] = sim[keep, j]
    post["distance"] = d[keep]
    out = ROOT / "results"
    post.to_csv(out / "abc_posterior.csv", index=False)

    from evabm.params import Params
    rows = []
    for name, kind, lo, hi, src in PRIORS:
        prior_var = (np.var(df[name]))
        q = np.quantile(post[name], [0.05, 0.5, 0.95])
        rows.append(dict(parameter=name, prior_kind=kind, prior_low=lo, prior_high=hi, source=src,
                         assumed=getattr(Params(), name), post_p05=q[0], post_median=q[1], post_p95=q[2],
                         contraction=1 - np.var(post[name]) / prior_var))
    summ = pd.DataFrame(rows)
    summ["assumed_in_90"] = (summ.assumed >= summ.post_p05) & (summ.assumed <= summ.post_p95)
    summ.to_csv(out / "abc_posterior_summary.csv", index=False)

    # fit and hold-out checks (shares within the three groups; hatchback class out of fit)
    rows = []
    sims3 = post[[f"grp_{j}" for j in range(3)]].values
    four = post[list(SEG_COLS.values())].values
    for j, g in enumerate(GROUPS):
        rows.append(dict(statistic=g, kind="fitted", observed=obs[j], hold_jul26=grp_shares(HOLD_JUL26)[j],
                         hold_fy25=grp_shares(HOLD_FY25)[j], post_mean=sims3[:, j].mean(),
                         post_p05=np.quantile(sims3[:, j], .05), post_p95=np.quantile(sims3[:, j], .95)))
    rows.append(dict(statistic="Hatchback class (share of four groups)", kind="out of fit",
                     observed=four_shares(FIT_COUNTS)[1], hold_jul26=four_shares(HOLD_JUL26)[1],
                     hold_fy25=four_shares(HOLD_FY25)[1], post_mean=four[:, 1].mean(),
                     post_p05=np.quantile(four[:, 1], .05), post_p95=np.quantile(four[:, 1], .95)))
    rows.append(dict(statistic="EV share of 2026 sales", kind="fitted", observed=EV_SHARE_TARGET,
                     post_mean=post.ev_share.mean(), post_p05=post.ev_share.quantile(.05),
                     post_p95=post.ev_share.quantile(.95)))
    fit = pd.DataFrame(rows)
    fit.to_csv(out / "abc_fit.csv", index=False)
    pd.set_option("display.width", 220)
    print(summ.round(3).to_string()); print(fit.round(3).to_string())
    print("accepted", len(post), "max distance", round(d[keep].max(), 2))


if __name__ == "__main__":
    main()
