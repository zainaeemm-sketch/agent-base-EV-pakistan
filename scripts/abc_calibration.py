"""Approximate Bayesian computation (ABC) of the model's uncertain parameters.

Priors come from published studies (Section 3.6 of the paper; Supplementary Table S5).
The model is fitted jointly to two kinds of Pakistani data for 2026:

  * the EV share of new-car sales (about 2.5%, industry figures), and
  * the split of petrol-car sales across the Suzuki Alto, Honda (City, Civic) and
    Toyota (Corolla, Yaris) groups (PAMA, July 2025 - April 2026). The hatchback
    class is left out of the fit, because the model represents several hatchbacks
    priced Rs 4.1-4.9 million by one car; it is reported as an out-of-fit check.

Rejection ABC (Beaumont et al., 2002): parameter sets are drawn from the priors and
the model is run for 2026 with 20,000 households. scripts/abc_analysis.py keeps the
2% of draws whose simulated statistics lie closest to the observed ones.

Writes results/abc_samples.csv (all draws) and results/abc_posterior.csv (accepted).
Run:  python scripts/abc_calibration.py [--n 16000]
"""
from __future__ import annotations

import argparse
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import evabm.model as M  # noqa: E402
from evabm.params import Params, VEHICLES  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
N_AGENTS = 20_000
ACCEPT = 0.02
SEEDS = (11, 12, 13, 14)

# --------------------------------------------------------------------------- priors
# name, kind, low, high, source key (paper bibliography)
PRIORS = [
    ("ev_asc", "uniform", 1.0e6, 4.0e6, "Liao2017; broad"),
    ("logit_scale", "loguniform", 0.25e6, 2.0e6, "broad"),
    ("quality_value", "uniform", 0.50, 0.90, "broad"),
    ("budget_median", "uniform", 3.0e6, 7.0e6, "broad"),
    ("budget_sigma", "uniform", 0.30, 0.80, "broad"),
    ("band_low", "uniform", 0.40, 0.80, "broad"),
    ("beta_range", "loguniform", 1_000.0, 7_000.0, "Bansal2021"),
    ("home_charging_share", "uniform", 0.30, 0.90, "Vassileva2017; broad"),
    ("no_home_penalty", "uniform", 30_000.0, 90_000.0, "broad"),
    ("init_positive", "uniform", 0.45, 0.75, "LeeJ2021; PakWheels2022"),
    ("theta", "uniform", 0.40, 0.60, "Li2020"),
    ("owner_weight", "uniform", 1.0, 4.0, "assumption"),
    ("tolerance", "uniform", 1.10, 1.40, "assumption"),
    ("gap_max", "uniform", 1.20, 1.50, "ICCT2024"),
    ("k_neighbours", "uniform", 4.0, 12.0, "Li2020"),
    ("discount_rate", "uniform", 0.08, 0.16, "broad"),
    ("km_median", "uniform", 9_000.0, 15_000.0, "assumption"),
    ("ev_price_decline", "uniform", 0.02, 0.06, "IEA2025"),
]

# --------------------------------------------------------------------------- data
# PAMA, July 2025 - April 2026 (Daily Times, 2026): Alto 48,832; Swift 13,752 and
# Cultus 4,206 (the model's 'Cultus' stands for this hatchback class); Honda cars
# 19,870; Toyota Corolla and Yaris 30,496.
FIT_COUNTS = {"Suzuki Alto VXR": 48_832, "Suzuki Cultus VXR": 13_752 + 4_206,
              "Honda City 1.2 CVT": 19_870, "Toyota Corolla 1.6 MT": 30_496}
# Hold-out 1: July 2026 (PAMA via APP, 2026): Alto 7,217; Swift 2,018 + Cultus 392;
# Civic and City 2,529; Corolla, Yaris and Corolla Cross 4,283.
HOLD_JUL26 = {"Suzuki Alto VXR": 7_217, "Suzuki Cultus VXR": 2_018 + 392,
              "Honda City 1.2 CVT": 2_529, "Toyota Corolla 1.6 MT": 4_283}
# Hold-out 2: July-April FY2024-25 (Daily Times, 2025), the earlier year.
HOLD_FY25 = {"Suzuki Alto VXR": 33_560, "Suzuki Cultus VXR": 2_130 + 6_562 + 1_789,
             "Honda City 1.2 CVT": 13_034, "Toyota Corolla 1.6 MT": 18_496}
EV_SHARE_TARGET, EV_SHARE_SCALE = 0.025, 0.005
SEG_SCALE = 0.02
NAMES = [v["name"] for v in VEHICLES]
SEG = list(FIT_COUNTS)
SEG_IDX = [NAMES.index(s) for s in SEG]


def shares(d: dict) -> np.ndarray:
    v = np.array([d[s] for s in SEG], float)
    return v / v.sum()


OBS = shares(FIT_COUNTS)

# --------------------------------------------------------------------------- model
_net_cache: dict = {}
_orig_build = M.build_network


def _cached_build(n, k, p, rng):
    key = (n, max(2, int(k) - int(k) % 2), p, int(rng.integers(0, 2**31 - 1)))
    if key not in _net_cache:
        _net_cache[key] = _orig_build(n, key[1], p, np.random.default_rng(key[3]))
    return _net_cache[key]


M.build_network = _cached_build


def draw_priors(n: int, rng: np.random.Generator) -> pd.DataFrame:
    cols = {}
    for name, kind, lo, hi, _ in PRIORS:
        u = rng.random(n)
        cols[name] = lo + u * (hi - lo) if kind == "uniform" else np.exp(np.log(lo) + u * (np.log(hi) - np.log(lo)))
    df = pd.DataFrame(cols)
    df["k_neighbours"] = np.round(df["k_neighbours"]).astype(int)
    return df


def to_params(row: dict, **extra) -> Params:
    kw = {k: (int(v) if k == "k_neighbours" else float(v)) for k, v in row.items() if k in Params.__dataclass_fields__}
    kw.update(extra)
    return Params().with_(**kw)


def simulate_2026(args) -> dict:
    i, row = args
    p = to_params(row, n_agents=N_AGENTS, end_year=2026)
    r = M.EVAdoptionModel(p, seed=SEEDS[i % len(SEEDS)]).run()
    counts = r.model_counts[0]
    seg = counts[SEG_IDX] / max(counts[SEG_IDX].sum(), 1)
    out = dict(ev_share=float(r.sales_share[0]))
    out.update({f"seg_{j}": float(seg[j]) for j in range(4)})
    return out


def distance(df: pd.DataFrame) -> np.ndarray:
    d = ((df["ev_share"] - EV_SHARE_TARGET) / EV_SHARE_SCALE) ** 2
    for j in range(4):
        d += ((df[f"seg_{j}"] - OBS[j]) / SEG_SCALE) ** 2
    return np.sqrt(d.values)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=16_000)
    args = ap.parse_args()
    theta = draw_priors(args.n, np.random.default_rng(20261227))
    with Pool(2) as pool:
        stats = pool.map(simulate_2026, list(enumerate(theta.to_dict("records"))), chunksize=50)
    df = pd.concat([theta, pd.DataFrame(stats)], axis=1)
    df["distance"] = distance(df)
    out = ROOT / "results"
    df.to_csv(out / "abc_samples.csv", index=False)
    post = df.nsmallest(int(ACCEPT * len(df)), "distance")
    post.to_csv(out / "abc_posterior.csv", index=False)
    print("accepted", len(post), "max distance", round(post.distance.max(), 2))
    print(post[[p[0] for p in PRIORS]].describe(percentiles=[0.05, 0.5, 0.95]).T.round(3).to_string())
    print("observed segment shares", OBS.round(3))
    print(post[["ev_share", "seg_0", "seg_1", "seg_2", "seg_3"]].describe().round(3).to_string())


if __name__ == "__main__":
    main()
