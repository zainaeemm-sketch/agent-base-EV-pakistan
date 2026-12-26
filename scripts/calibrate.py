"""Calibrate the EV-specific barrier xi (Params.ev_asc).

Target: EV (BEV + PHEV) share of new-car sales of about 2.5% in the first
simulated year (2026). Evidence: BYD expected the EV/PHEV market to grow
three to four times from about 1,000 units in 2024 (Reuters, July 2025), i.e.
3,000-4,000 units against 148,023 cars sold in FY2024-25 (PAMA), or 2.0-2.7%;
NEVs were estimated at under 3% of car sales in 2025 (APP).

Usage:  python scripts/calibrate.py
Writes: results/calibration.csv
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from evabm import Params, run_scenario  # noqa: E402

TARGET = 0.025
REPS = 100


def share_2026(xi: float) -> float:
    r = run_scenario(Params(ev_asc=xi), n_reps=REPS, seed0=12345)
    return float(r["sales_share"][:, 0].mean())


def main() -> None:
    lo, hi = 1.5e6, 3.5e6
    rows = []
    for _ in range(14):
        mid = 0.5 * (lo + hi)
        s = share_2026(mid)
        rows.append((mid, s))
        if s > TARGET:
            lo = mid
        else:
            hi = mid
    xi = round(0.5 * (lo + hi), -4)
    s = share_2026(xi)
    rows.append((xi, s))
    out = Path(__file__).resolve().parents[1] / "results" / "calibration.csv"
    with out.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["ev_asc_pkr", "sales_share_2026"])
        w.writerows(rows)
    print(f"calibrated xi = {xi:,.0f} PKR -> 2026 EV sales share {s:.4f} (target {TARGET})")


if __name__ == "__main__":
    main()
