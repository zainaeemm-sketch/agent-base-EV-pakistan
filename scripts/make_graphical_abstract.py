"""Graphical abstract for Case Studies on Transport Policy (13 x 5 cm)."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
d = pd.read_csv(ROOT / "results" / "scenarios.csv")
d = d[(d.metric == "sales_share") & (d.year == 2030)]
rows = [("Current conditions", "baseline", "Baseline"),
        ("15% levy on petrol cars", "levy", "15%"),
        ("Petrol Rs 458/L (2026 peak)", "petrol", "Rs 458/L"),
        ("Rs 1 million EV subsidy", "subsidy", "Rs 1m"),
        ("Policy package*", "package", "Full package (+ information)")]
vals = []
for name, g, lab in rows:
    x = d[(d.group == g) & (d.label == lab)].iloc[0]
    vals.append((name, 100 * x["mean"], 100 * x["lo"], 100 * x["hi"]))

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 6.5})
fig = plt.figure(figsize=(13 / 2.54, 5.2 / 2.54))
# left: model summary
ax0 = fig.add_axes([0.0, 0.0, 0.31, 1.0]); ax0.axis("off")
ax0.text(0.06, 0.93, "Agent-based model, Pakistan", weight="bold", fontsize=7.2, va="top")
lines = ["1,000 car-buying households on\na small-world social network",
         "Total cost of ownership of 10\nreal models on sale in late 2026",
         "Attitudes from friends and from\nowners' real-world energy use",
         "Bayesian calibration to\nPakistani sales data, to 2040"]
for i, t in enumerate(lines):
    y = 0.76 - i * 0.2
    ax0.add_patch(plt.Rectangle((0.05, y - 0.15), 0.9, 0.165, color="#eef3fb", lw=0))
    ax0.text(0.09, y - 0.067, t, va="center", fontsize=6.1, linespacing=1.15)
# right: 2030 EV share of new-car sales
ax = fig.add_axes([0.575, 0.34, 0.36, 0.53])
ys = list(range(len(vals)))[::-1]
for y, (name, m, lo, hi) in zip(ys, vals):
    c = "#f47230" if name.startswith("Policy") else "#257de0"
    ax.barh(y, m, height=0.62, color=c)
    ax.plot([lo, hi], [y, y], color="#333333", lw=0.7)
    ax.text(56, y, f"{m:.0f}%", va="center", ha="right", fontsize=6.3, weight="bold")
ax.axvline(30, color="#333333", ls="--", lw=0.8)
ax.text(30, len(vals) - 0.35, "30% target", ha="center", va="bottom", fontsize=6.1)
ax.set_yticks(ys); ax.set_yticklabels([v[0] for v in vals], fontsize=6.1)
ax.set_xlim(0, 56); ax.set_xticks([0, 10, 20, 30, 40, 50])
ax.set_xlabel("EV share of new-car sales in 2030 (%)", fontsize=6.3)
for s in ("top", "right"): ax.spines[s].set_visible(False)
ax.tick_params(length=2, width=0.5); [ax.spines[s].set_linewidth(0.5) for s in ("left", "bottom")]
fig.text(0.335, 0.025, "*Rs 1m subsidy, public charging price cap, 10% levy, wider home charging, information.\n"
         "Bars: mean of 100 runs; lines: 95% range.", fontsize=4.9, color="#444444", va="bottom", linespacing=1.2)
out = ROOT / "submission"
out.mkdir(parents=True, exist_ok=True)
fig.savefig(out / "graphical_abstract.pdf")
fig.savefig(out / "graphical_abstract.png", dpi=320)
print("saved")
