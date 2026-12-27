"""Variance-based (Sobol) global sensitivity analysis.

Saltelli sampling over the uncertain behavioural, economic and technology
parameters; each sample is averaged over `--reps` replications to damp
stochastic noise. Outputs: EV share of new-car sales in 2030 and EV share of
households' cars in 2040. First-order (S1) and total-order (ST) indices with
bootstrap confidence intervals go to results/sobol_indices.csv.
"""
from __future__ import annotations

import argparse
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd
from SALib.analyze import sobol
from SALib.sample import sobol as sobol_sample

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from evabm.params import Params  # noqa: E402
from evabm.model import EVAdoptionModel  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]

# name, low, high, label
FACTORS = [
    ("init_positive", 0.45, 0.75, "Initial positive share $a$"),
    ("theta", 0.40, 0.60, r"Attitude threshold $\theta$"),
    ("owner_weight", 1.0, 4.0, "Owner opinion weight $w$"),
    ("tolerance", 1.10, 1.40, r"Gap tolerance $\tau$"),
    ("gap_max", 1.20, 1.50, r"Max. consumption gap $\gamma$"),
    ("k_neighbours", 4.0, 12.0, "Network neighbours $K$"),
    ("ev_asc", 2.056e6, 3.084e6, r"EV barrier $\xi$ ($\pm$20\%)"),
    ("ev_price_decline", 0.02, 0.06, "EV price decline $g$"),
    ("logit_scale", 0.25e6, 1.0e6, r"Logit scale $\mu$"),
    ("quality_value", 0.50, 0.90, r"Quality value $\lambda$"),
    ("km_median", 9_000, 15_000, "Annual distance"),
    ("home_charging_share", 0.30, 0.90, "Home charging access $h$"),
    ("discount_rate", 0.08, 0.16, r"Discount rate $\rho$"),
    ("no_home_penalty", 30_000, 90_000, r"Charging time cost $\kappa$"),
]
INTEGER = {"k_neighbours"}


def evaluate(args):
    x, reps, seed0 = args
    kw = {}
    for (name, *_), v in zip(FACTORS, x):
        kw[name] = int(round(v / 2) * 2) if name in INTEGER else float(v)
    p = Params().with_(**kw)
    s30, f40 = [], []
    for r in range(reps):
        res = EVAdoptionModel(p, seed=seed0 + r).run()
        s30.append(res.sales_share[res.years == 2030][0])
        f40.append(res.fleet_share[res.years == 2040][0])
    return np.nanmean(s30), np.nanmean(f40)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=512, help="Saltelli base sample size (power of 2)")
    ap.add_argument("--reps", type=int, default=8)
    ap.add_argument("--procs", type=int, default=2)
    args = ap.parse_args()

    problem = dict(num_vars=len(FACTORS), names=[f[0] for f in FACTORS],
                   bounds=[[f[1], f[2]] for f in FACTORS])
    X = sobol_sample.sample(problem, args.n, calc_second_order=False, seed=2026)
    jobs = [(x, args.reps, 50_000 + 97 * i) for i, x in enumerate(X)]
    with Pool(args.procs) as pool:
        Y = np.array(pool.map(evaluate, jobs, chunksize=64))
    np.save(ROOT / "results" / "sobol_samples.npy", np.column_stack([X, Y]))

    rows = []
    for j, out in enumerate(["sales_share_2030", "fleet_share_2040"]):
        Si = sobol.analyze(problem, Y[:, j], calc_second_order=False, seed=2026)
        for k, (name, _, _, label) in enumerate(FACTORS):
            rows.append(dict(output=out, factor=name, label=label,
                             S1=Si["S1"][k], S1_conf=Si["S1_conf"][k],
                             ST=Si["ST"][k], ST_conf=Si["ST_conf"][k]))
        rows.append(dict(output=out, factor="_summary", label="",
                         S1=float(np.mean(Y[:, j])), S1_conf=float(np.percentile(Y[:, j], 5)),
                         ST=float(np.percentile(Y[:, j], 95)), ST_conf=float(np.mean(Y[:, j] >= 0.30))))
    df = pd.DataFrame(rows)
    df.to_csv(ROOT / "results" / "sobol_indices.csv", index=False)
    print(df.round(3).to_string())


if __name__ == "__main__":
    main()
