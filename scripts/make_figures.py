"""Make every results figure from results/*.csv.

Usage:  python scripts/make_figures.py
Writes: figures/*.pdf and figures/*.png (300 dpi)

Colour use (validated with the dataviz skill's palette validator):
* ordered policy levels use one blue hue, light -> dark (ordinal ramp);
* unordered named series use the categorical slots blue, orange, aqua, yellow,
  always with direct labels because three of them sit below 3:1 contrast.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
FIG = ROOT / "figures"
FIG.mkdir(exist_ok=True)

INK = "#191919"
INK2 = "#666666"
GRID = "#e7e7e7"
AXIS = "#c2c2c2"
CAT = ["#257de0", "#f47230", "#00b894", "#f2a600"]
RAMP = {
    4: ["#84b9f3", "#338ced", "#1b64be", "#0e3d7e"],
    5: ["#84b9f3", "#519ced", "#257de0", "#1b64be", "#0e3d7e"],
    6: ["#84b9f3", "#519ced", "#257de0", "#1b64be", "#0f4a96", "#0a2a5a"],
}
TARGET_COL = "#666666"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 8,
    "axes.edgecolor": AXIS,
    "axes.labelcolor": INK2,
    "axes.titlesize": 8.5,
    "axes.titleweight": "bold",
    "axes.titlecolor": INK,
    "axes.titlelocation": "left",
    "xtick.color": INK2,
    "ytick.color": INK2,
    "axes.grid": True,
    "grid.color": GRID,
    "grid.linewidth": 0.6,
    "axes.axisbelow": True,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "legend.frameon": False,
    "legend.fontsize": 7,
    "lines.linewidth": 1.6,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
})

df = pd.read_csv(RES / "scenarios.csv")


def series(group: str, metric: str, label: str | None = None) -> pd.DataFrame:
    d = df[(df.group == group) & (df.metric == metric)]
    if label is not None:
        d = d[d.label == label]
    return d


def pct(ax, axis="y"):
    fmt = matplotlib.ticker.PercentFormatter(1.0, decimals=0)
    (ax.yaxis if axis == "y" else ax.xaxis).set_major_formatter(fmt)


def save(fig, name: str) -> None:
    fig.savefig(FIG / f"{name}.pdf")
    fig.savefig(FIG / f"{name}.png")
    plt.close(fig)


def lines_panel(ax, group, metric, labels, names, title, ylabel, colors, band_first=False,
                target=False, step=0.05):
    for lab, name, col in zip(labels, names, colors):
        d = series(group, metric, lab).sort_values("year")
        ax.plot(d.year, d["mean"], color=col, solid_capstyle="round", label=name)
        if band_first and lab == labels[0]:
            ax.fill_between(d.year, d.lo, d.hi, color=col, alpha=0.12, lw=0)
    if target:
        add_target(ax)
    ax.set_xlim(2026, 2040)
    ax.set_xticks([2026, 2030, 2035, 2040])
    ax.set_title(title)
    ax.set_ylabel(ylabel)
    ax.yaxis.set_major_locator(matplotlib.ticker.MultipleLocator(step))
    pct(ax)
    ax.set_ylim(bottom=0)


def shared_legend(fig, ax, title=None, ncol=6):
    h, l = ax.get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", ncol=ncol, bbox_to_anchor=(0.5, -0.02),
               title=title, title_fontsize=7, handlelength=1.8, columnspacing=1.4)


def add_target(ax, label="NEV Policy target (30% of sales by 2030)"):
    ax.plot([2030], [0.30], marker="D", ms=5, color=TARGET_COL, zorder=5, clip_on=False,
            ls="none", label=label)


# ---------------------------------------------------------------- Fig: baseline
def fig_baseline():
    fig, axs = plt.subplots(1, 2, figsize=(7.0, 2.6), gridspec_kw=dict(wspace=0.3))
    for ax, metric, title, col in [
        (axs[0], "sales_share", "(a) EV share of new-car sales", CAT[0]),
        (axs[1], "fleet_share", "(b) EV share of households' cars", CAT[1]),
    ]:
        d = series("baseline", metric).sort_values("year")
        ax.fill_between(d.year, d.lo, d.hi, color=col, alpha=0.15, lw=0, label="95% of runs")
        ax.plot(d.year, d["mean"], color=col, label="Mean of 100 runs")
        ax.set_xlim(2026, 2040)
        ax.set_xticks([2026, 2030, 2035, 2040])
        ax.set_title(title)
        pct(ax)
        ax.set_ylim(0, 0.45)
        if metric == "sales_share":
            add_target(ax)
            ax.legend(loc="upper left")
        last = d.iloc[-1]
        ax.annotate(f"{last['mean']:.0%}", xy=(2040, last["mean"]), xytext=(2040.3, last["mean"]),
                    fontsize=6.8, color=INK, va="center")
    save(fig, "fig03_baseline")


# ----------------------------------------------------------------- Fig: subsidy
def fig_subsidy():
    labs = ["Rs 0m", "Rs 0.25m", "Rs 0.5m", "Rs 0.75m", "Rs 1m", "Rs 1.5m"]
    names = ["No subsidy", "Rs 0.25m", "Rs 0.5m", "Rs 0.75m", "Rs 1.0m", "Rs 1.5m"]
    fig, axs = plt.subplots(1, 2, figsize=(7.0, 2.6), gridspec_kw=dict(wspace=0.3))
    lines_panel(axs[0], "subsidy", "sales_share", labs, names, "(a) EV share of new-car sales", "",
                RAMP[6], target=True)
    lines_panel(axs[1], "subsidy", "positive_share", labs, names,
                "(b) Households with a positive attitude", "", RAMP[6], step=0.2)
    axs[0].set_ylim(0, 0.40)
    axs[1].set_ylim(0, 1)
    shared_legend(fig, axs[0], "EV purchase subsidy", ncol=4)
    save(fig, "fig04_subsidy")


# ---------------------------------------------------------------- Fig: charging
def fig_charging():
    fig, axs = plt.subplots(1, 2, figsize=(7.0, 2.6), gridspec_kw=dict(wspace=0.3))
    labs = ["Rs 150/kWh", "Rs 120/kWh", "Rs 90/kWh", "Rs 64/kWh"]
    lines_panel(axs[0], "public_price", "sales_share", labs,
                ["Rs 150/kWh", "Rs 120/kWh (baseline)", "Rs 90/kWh", "Rs 64/kWh (capped)"],
                "(a) Public charging price: EV share of sales", "", RAMP[4])
    axs[0].set_ylim(0, 0.25)
    axs[0].legend(loc="upper left", title="Public charging price", title_fontsize=7)
    # (b) home charging access: grouped bars, 2030 and 2040
    ax = axs[1]
    hs = [0.3, 0.6, 0.9]
    width = 0.36
    for j, (e, col) in enumerate([(50, RAMP[4][1]), (40, RAMP[4][3])]):
        vals = []
        for h in hs:
            d = series("home_access", "sales_share", f"h={h:g}, Rs {e}/kWh")
            vals.append(float(d[d.year == 2040]["mean"].iloc[0]))
        x = np.arange(len(hs)) + (j - 0.5) * (width + 0.03)
        bars = ax.bar(x, vals, width=width, color=col, label=f"Home electricity Rs {e}/kWh",
                      edgecolor="white", linewidth=1.0)
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v + 0.005, f"{v:.0%}", ha="center",
                    va="bottom", fontsize=6.5, color=INK)
    ax.set_xticks(range(len(hs)), [f"{h:.0%}" for h in hs])
    ax.set_xlabel("Households able to charge at home")
    ax.set_title("(b) Home charging: EV share of sales, 2040")
    pct(ax)
    ax.set_ylim(0, 0.30)
    ax.grid(axis="x", visible=False)
    ax.legend(loc="upper left")
    save(fig, "fig05_charging")


# ---------------------------------------------------------- Fig: information
def fig_propaganda():
    labs = [f"a={a:g}" for a in [0.2, 0.3, 0.4, 0.5, 0.6, 0.7]]
    names = [f"a = {a:.1f}" for a in [0.2, 0.3, 0.4, 0.5, 0.6, 0.7]]
    fig, axs = plt.subplots(1, 2, figsize=(7.0, 2.6), gridspec_kw=dict(wspace=0.3))
    lines_panel(axs[0], "propaganda", "sales_share", labs, names, "(a) EV share of new-car sales", "",
                RAMP[6])
    lines_panel(axs[1], "propaganda", "positive_share", labs, names,
                "(b) Households with a positive attitude", "", RAMP[6], step=0.2)
    axs[0].set_ylim(0, 0.25)
    axs[1].set_ylim(0, 1)
    shared_legend(fig, axs[0], "Initial share of positive attitudes, a")
    save(fig, "fig06_information")


# ---------------------------------------------------------- Fig: social network
def fig_social():
    fig, ax = plt.subplots(figsize=(3.6, 2.6))
    ks = [4, 6, 8, 10, 20, 50, 100]
    for a, col, name in [(0.6, CAT[0], "Positive climate (a = 0.6)"),
                         (0.4, CAT[1], "Negative climate (a = 0.4)")]:
        vals = []
        for k in ks:
            d = series("social", "fleet_share", f"a={a:g}, K={k}")
            vals.append(float(d[d.year == 2040]["mean"].iloc[0]))
        ax.plot(ks, vals, color=col, marker="o", ms=4, markeredgecolor="white", markeredgewidth=0.8)
        ax.annotate(name, xy=(ks[-1], vals[-1]), xytext=(5, 0), textcoords="offset points",
                    fontsize=6.8, color=INK, va="center")
    ax.set_xscale("log")
    ax.set_xticks(ks, [str(k) for k in ks])
    ax.minorticks_off()
    ax.set_xlabel("Network neighbours per household, K (log scale)")
    ax.set_title("EV share of households' cars in 2040")
    ax.yaxis.set_major_locator(matplotlib.ticker.MultipleLocator(0.05))
    pct(ax)
    ax.set_ylim(0, 0.22)
    ax.set_xlim(3.5, 110)
    save(fig, "fig07_social")


# ------------------------------------------------------- Fig: combined heatmap
def fig_combined():
    subs = [0, 250_000, 500_000, 750_000, 1_000_000, 1_500_000]
    pubs = [150, 120, 90, 64]
    fig, axs = plt.subplots(1, 2, figsize=(7.0, 2.7), gridspec_kw=dict(wspace=0.12))
    cmap = matplotlib.colors.LinearSegmentedColormap.from_list(
        "blue", ["#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"])
    for ax, year, title in [(axs[0], 2030, "(a) EV share of sales, 2030"),
                            (axs[1], 2040, "(b) EV share of households' cars, 2040")]:
        metric = "sales_share" if year == 2030 else "fleet_share"
        m = np.zeros((len(pubs), len(subs)))
        for i, pp in enumerate(pubs):
            for j, s in enumerate(subs):
                d = series("combined", metric, f"sub={s/1e6:g}m, pub={pp}")
                m[i, j] = float(d[d.year == year]["mean"].iloc[0])
        im = ax.imshow(m, cmap=cmap, vmin=0, vmax=0.45, aspect="auto")
        for i in range(len(pubs)):
            for j in range(len(subs)):
                ax.text(j, i, f"{m[i, j]:.0%}", ha="center", va="center", fontsize=6.8,
                        color="#ffffff" if m[i, j] > 0.22 else INK)
        ax.set_xticks(range(len(subs)), ["0", "0.25", "0.5", "0.75", "1.0", "1.5"])
        ax.set_yticks(range(len(pubs)), [f"Rs {p}" for p in pubs])
        ax.set_xlabel("EV purchase subsidy (Rs million)")
        if ax is axs[0]:
            ax.set_ylabel("Public charging price per kWh")
        else:
            ax.set_yticklabels([])
        ax.set_title(title)
        ax.grid(False)
        for s in ax.spines.values():
            s.set_visible(False)
        ax.set_xticks(np.arange(-0.5, len(subs)), minor=True)
        ax.set_yticks(np.arange(-0.5, len(pubs)), minor=True)
        ax.grid(which="minor", color="white", linewidth=2)
        ax.tick_params(which="minor", length=0)
    save(fig, "fig08_combined")


# ------------------------------------------------------ Fig: threshold sensitivity
def fig_threshold():
    fig, ax = plt.subplots(figsize=(3.6, 2.6))
    ths = [0.1, 0.3, 0.5, 0.6, 0.7, 0.9]
    items = []
    for tol, col in zip([1.1, 1.2, 1.3, 1.4], RAMP[4]):
        vals = []
        for th in ths:
            d = series("threshold", "fleet_share", f"tau={tol:g}, theta={th:g}")
            vals.append(float(d[d.year == 2040]["mean"].iloc[0]))
        ax.plot(ths, vals, color=col, marker="o", ms=4, markeredgecolor="white", markeredgewidth=0.8)
        items.append((vals[0], f"\u03c4 = {tol:.1f}", col))
    ax.axvline(0.5, color=AXIS, lw=0.8, ls=(0, (3, 2)))
    ax.text(0.51, 0.02, "baseline \u03b8", fontsize=6.5, color=INK2)
    ax.set_xlabel("Attitude-change threshold \u03b8 (higher = more risk-averse)")
    ax.set_title("EV share of households' cars in 2040")
    pct(ax)
    ax.set_ylim(0, 0.24)
    ax.set_xlim(0.05, 0.95)
    # legend for tau (ordered lines); lines too close for end labels
    handles = [matplotlib.lines.Line2D([], [], color=c, marker="o", ms=4, markeredgecolor="white")
               for c in RAMP[4]]
    ax.legend(handles, [f"Tolerated gap \u03c4 = {t:.1f}" for t in [1.1, 1.2, 1.3, 1.4]],
              loc="upper right")
    save(fig, "fig09_threshold")


# ------------------------------------------------------ Fig: petrol and levy
def fig_prices():
    fig, axs = plt.subplots(1, 2, figsize=(7.0, 2.6), gridspec_kw=dict(wspace=0.3))
    lines_panel(axs[0], "petrol", "sales_share", ["Rs 253/L", "Rs 305/L", "Rs 350/L", "Rs 458/L"],
                ["Rs 253/L (Jan 2026)", "Rs 305/L (baseline)", "Rs 350/L", "Rs 458/L (Apr 2026 peak)"],
                "(a) Petrol price: EV share of sales", "", RAMP[4])
    lines_panel(axs[1], "levy", "sales_share", ["Current CSL (1-3%)", "5%", "10%", "15%"],
                ["Current 1\u20133% levy", "5% levy", "10% levy", "15% levy"],
                "(b) Levy on new petrol cars: EV share of sales", "", RAMP[4])
    for ax in axs:
        ax.set_ylim(0, 0.40)
        ax.legend(loc="upper left")
    save(fig, "fig10_prices")


# ---------------------------------------------------------- Fig: packages
def fig_packages():
    fig, ax = plt.subplots(figsize=(7.0, 2.9))
    labs = ["Baseline", "Economic package", "Economic + charging access", "Full package (+ information)"]
    names = ["Baseline", "Economic package", "+ home-charging access", "+ information (full package)"]
    for lab, name, col in zip(labs, names, CAT):
        d = series("package", "sales_share", lab).sort_values("year")
        ax.fill_between(d.year, d.lo, d.hi, color=col, alpha=0.10, lw=0)
        ax.plot(d.year, d["mean"], color=col, label=name)
    add_target(ax)
    ax.plot([2040], [0.90], marker="D", ms=5, color=TARGET_COL, clip_on=False, ls="none")
    # one legend entry covers both target markers
    ax.lines[-2].set_label("NEV Policy targets (30% by 2030, 90% by 2040)")
    ax.set_xlim(2026, 2040)
    ax.set_xticks([2026, 2028, 2030, 2032, 2034, 2036, 2038, 2040])
    ax.set_ylim(0, 0.95)
    pct(ax)
    ax.set_title("EV share of new-car sales under policy packages (bands: 95% of runs)")
    ax.legend(loc="upper left")
    save(fig, "fig11_packages")


# ---------------------------------------------------------- Fig: tornado
def fig_tornado():
    s = pd.read_csv(RES / "sensitivity.csv")
    base = float(s.base_fleet_2040.iloc[0])
    s["lo_d"] = s.fleet_2040_low - base
    s["hi_d"] = s.fleet_2040_high - base
    s["span"] = (s.lo_d - s.hi_d).abs()
    s = s.sort_values("span")
    fig, ax = plt.subplots(figsize=(7.0, 3.6))
    y = np.arange(len(s))
    ax.barh(y, s.lo_d, color=RAMP[4][1], height=0.62, label="Low value",
            edgecolor="white", linewidth=1.0)
    ax.barh(y, s.hi_d, color=RAMP[4][3], height=0.62, label="High value",
            edgecolor="white", linewidth=1.0)
    ax.axvline(0, color=AXIS, lw=0.8)
    ax.set_yticks(y, s.label)
    ax.grid(axis="y", visible=False)
    ax.xaxis.set_major_locator(matplotlib.ticker.MultipleLocator(0.02))
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v*100:+.0f} pp"))
    ax.set_xlabel(f"Change in EV share of households' cars in 2040 (baseline {base:.1%})")
    ax.set_title("Sensitivity of the 2040 result to one-at-a-time parameter changes")
    ax.legend(loc="lower right")
    save(fig, "fig12_sensitivity")


if __name__ == "__main__":
    fig_baseline()
    fig_subsidy()
    fig_charging()
    fig_propaganda()
    fig_social()
    fig_combined()
    fig_threshold()
    fig_prices()
    fig_packages()
    fig_tornado()
    print("figures written to", FIG)
