"""Draw the model framework (Fig. 1) and the yearly schedule (Fig. 2).

Usage:  python scripts/make_diagrams.py
Writes: figures/fig01_framework.{pdf,png}, figures/fig02_flowchart.{pdf,png}

Both diagrams are drawn at the width of a journal text block (7 in) with
9.5 pt text, so they are not shrunk when the paper places them at full width.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Polygon  # noqa: E402

FIG = Path(__file__).resolve().parents[1] / "figures"
FIG.mkdir(exist_ok=True)

INK, INK2 = "#191919", "#666666"
EDGE, CLUSTER = "#9a9a9a", "#d0d0d0"
BLUE_FILL, BLUE_EDGE = "#dcebfd", "#5a9be6"
GREY_FILL = "#efefef"
FS = 9.5

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": FS})


def canvas(w, h):
    fig = plt.figure(figsize=(w, h))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.axis("off")
    return fig, ax


def box(ax, cx, cy, w, h, text, fill="#ffffff", edge=EDGE, bold_first=False, fs=FS):
    ax.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h,
                                boxstyle="round,pad=0,rounding_size=0.08",
                                fc=fill, ec=edge, lw=1.1, zorder=2))
    if bold_first and "\n" in text:
        first, rest = text.split("\n", 1)
        n_rest = rest.count("\n") + 1
        lh = fs / 72 * 1.25
        top = cy + (n_rest * lh) / 2
        ax.text(cx, top, first, ha="center", va="center", fontsize=fs, color=INK,
                fontweight="bold", zorder=3)
        ax.text(cx, top - lh / 2 - (n_rest * lh) / 2, rest, ha="center", va="center",
                fontsize=fs, color=INK, linespacing=1.25, zorder=3)
    else:
        ax.text(cx, cy, text, ha="center", va="center", fontsize=fs, color=INK,
                linespacing=1.25, zorder=3)
    return dict(l=cx - w / 2, r=cx + w / 2, t=cy + h / 2, b=cy - h / 2, cx=cx, cy=cy)


def diamond(ax, cx, cy, w, h, text):
    ax.add_patch(Polygon([(cx, cy + h / 2), (cx + w / 2, cy), (cx, cy - h / 2), (cx - w / 2, cy)],
                         closed=True, fc="#ffffff", ec=EDGE, lw=1.1, zorder=2))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=FS, color=INK, linespacing=1.2, zorder=3)
    return dict(l=cx - w / 2, r=cx + w / 2, t=cy + h / 2, b=cy - h / 2, cx=cx, cy=cy)


def cluster(ax, x0, y0, x1, y1, title):
    ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0,
                                boxstyle="round,pad=0,rounding_size=0.12",
                                fc="none", ec=CLUSTER, lw=1.1, zorder=1))
    ax.text(x0 + 0.12, y1 - 0.08, title, ha="left", va="top", fontsize=FS, color=INK2,
            fontweight="bold", zorder=3)


def arrow(ax, p0, p1, dashed=False, rad=0.0):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=11, lw=1.1,
                                 color=INK2, linestyle=(0, (4, 3)) if dashed else "-",
                                 connectionstyle=f"arc3,rad={rad}", shrinkA=0, shrinkB=0,
                                 zorder=1.5))


def label(ax, x, y, text, ha="center", va="center"):
    ax.text(x, y, text, ha=ha, va=va, fontsize=FS - 1, color=INK2, style="italic",
            linespacing=1.2, zorder=4,
            bbox=dict(fc="white", ec="none", pad=0.6))


def save(fig, name):
    fig.savefig(FIG / f"{name}.pdf")
    fig.savefig(FIG / f"{name}.png", dpi=300)
    plt.close(fig)


# ---------------------------------------------------------------- Figure 1
def framework():
    fig, ax = canvas(7.0, 3.9)
    # left column: inputs and policy levers
    cluster(ax, 0.05, 2.05, 2.15, 3.85, "Inputs (Pakistan, 2026)")
    veh = box(ax, 1.10, 3.27, 1.85, 0.42, "Car models on sale\n5 EVs, 5 petrol cars")
    hh = box(ax, 1.10, 2.78, 1.85, 0.42, "Households: budget,\ndistance, home charging")
    pr = box(ax, 1.10, 2.32, 1.85, 0.34, "Petrol and electricity prices")
    cluster(ax, 0.05, 0.05, 2.15, 1.90, "Policy levers")
    eco = box(ax, 1.10, 1.24, 1.85, 0.78,
              "Economic\nsubsidy, petrol-car levy,\ncharging price,\nhome-charging access",
              fill=BLUE_FILL, edge=BLUE_EDGE, bold_first=True)
    inf = box(ax, 1.10, 0.42, 1.85, 0.62, "Information\ncampaigns (a),\nsocial discussion (K)",
              fill=BLUE_FILL, edge=BLUE_EDGE, bold_first=True)

    # middle column
    tco = box(ax, 3.25, 2.80, 1.55, 0.70, "Net utility of\neach car model\nV = W \u2212 TCO")
    att = box(ax, 3.25, 0.95, 1.55, 0.62, "Attitude\ntowards EVs\n(positive / negative)")

    # right column
    ch = box(ax, 5.00, 1.90, 1.55, 0.70, "Bounded-rational\nchoice: price band\n+ logit")
    out = box(ax, 6.42, 1.90, 1.08, 0.70, "EV share of\nsales and\nfleet", fill=GREY_FILL)
    net = box(ax, 5.55, 0.45, 2.05, 0.62, "Social network\nfriends' attitudes,\nowners' experience")

    # arrows
    for b in (veh, hh, pr):
        arrow(ax, (b["r"], b["cy"]), (tco["l"], tco["cy"] + (b["cy"] - tco["cy"]) * 0.45))
    arrow(ax, (eco["r"], eco["cy"] + 0.12), (tco["l"] + 0.15, tco["b"]))
    arrow(ax, (inf["r"], inf["cy"] + 0.08), (att["l"], att["cy"] - 0.12))
    arrow(ax, (net["l"], net["cy"] + 0.08), (att["r"], att["cy"] - 0.12))
    arrow(ax, (tco["r"], tco["cy"] - 0.12), (ch["l"] + 0.25, ch["t"]))
    arrow(ax, (att["r"], att["cy"] + 0.12), (ch["l"] + 0.25, ch["b"]))
    label(ax, 4.72, 1.22, "EVs only\nif positive")
    arrow(ax, (ch["r"], ch["cy"]), (out["l"], out["cy"]))
    arrow(ax, (out["cx"], out["b"]), (out["cx"], net["t"]), dashed=True)
    label(ax, 6.42, 1.22, "owners report\nreal energy use")
    save(fig, "fig01_framework")


# ---------------------------------------------------------------- Figure 2
def path_arrow(ax, pts, dashed=False):
    """Polyline whose last segment carries the arrowhead."""
    ls = (0, (4, 3)) if dashed else "-"
    xs, ys = zip(*pts[:-1])
    ax.plot(list(xs) + [pts[-2][0]], list(ys) + [pts[-2][1]], color=INK2, lw=1.1, ls=ls, zorder=1.5,
            solid_capstyle="butt")
    arrow(ax, pts[-2], pts[-1], dashed=dashed)


def flowchart():
    fig, ax = canvas(7.0, 5.6)
    init = box(ax, 3.7, 5.30, 3.6, 0.46,
               "Initialise: build network, draw households,\nseed 1% EV owners, set attitudes (a)",
               fill=GREY_FILL)
    year = box(ax, 3.7, 4.66, 2.3, 0.36, "Year t = 2026, \u2026, 2040", fill=GREY_FILL)
    arrow(ax, (init["cx"], init["b"]), (year["cx"], year["t"]))

    # step 1: attitudes (x 0.40-3.45)
    cluster(ax, 0.40, 1.42, 3.45, 4.30, "Step 1. Update attitudes")
    own = box(ax, 1.92, 3.66, 2.75, 0.48, "EV owners: is real / rated\nenergy use \u2264 tolerance \u03c4 ?")
    pos = box(ax, 1.22, 3.00, 1.05, 0.34, "positive")
    neg = box(ax, 2.62, 3.00, 1.05, 0.34, "negative")
    non = box(ax, 1.92, 2.40, 2.85, 0.48, "Non-owners: weighted share P of\npositive friends (owners count w)")
    tp = box(ax, 1.18, 1.80, 1.35, 0.56, "negative and\nP \u2265 \u03b8: turns\npositive")
    tn = box(ax, 2.67, 1.80, 1.35, 0.56, "positive and\n1 \u2212 P \u2265 \u03b8\u208b:\nturns negative")
    arrow(ax, (own["cx"] - 0.45, own["b"]), (pos["cx"], pos["t"]))
    arrow(ax, (own["cx"] + 0.45, own["b"]), (neg["cx"], neg["t"]))
    label(ax, 1.12, 3.30, "yes")
    label(ax, 2.74, 3.30, "no")
    arrow(ax, (pos["cx"], pos["b"]), (non["cx"] - 0.4, non["t"]))
    arrow(ax, (neg["cx"], neg["b"]), (non["cx"] + 0.4, non["t"]))
    arrow(ax, (non["cx"] - 0.5, non["b"]), (tp["cx"], tp["t"]))
    arrow(ax, (non["cx"] + 0.5, non["b"]), (tn["cx"], tn["t"]))

    # step 2: purchases (x 3.60-6.95)
    cluster(ax, 3.60, 1.42, 6.95, 4.30, "Step 2. Replace cars")
    mkt = diamond(ax, 4.75, 3.55, 1.95, 0.78, "Car at end of\nholding period?")
    keep = box(ax, 6.30, 3.55, 0.85, 0.46, "Keeps\nits car")
    aff = diamond(ax, 4.75, 2.50, 2.05, 0.74, "Can afford a car\nit would consider?")
    used = box(ax, 6.30, 2.50, 0.85, 0.50, "Buys used\npetrol car")
    pick = box(ax, 4.75, 1.76, 2.15, 0.42, "Logit choice in price band\n(EVs only if positive)")
    arrow(ax, (mkt["r"], mkt["cy"]), (keep["l"], keep["cy"]))
    label(ax, 5.78, 3.68, "no")
    arrow(ax, (mkt["cx"], mkt["b"]), (aff["cx"], aff["t"]))
    label(ax, 4.92, 3.04, "yes")
    arrow(ax, (aff["r"], aff["cy"]), (used["l"], used["cy"]))
    label(ax, 5.81, 2.63, "no")
    arrow(ax, (aff["cx"], aff["b"]), (pick["cx"], pick["t"]))
    label(ax, 4.92, 2.05, "yes")

    # year -> step 1 -> step 2
    arrow(ax, (year["cx"] - 0.7, year["b"]), (own["cx"] + 0.3, 4.30))
    arrow(ax, (3.45, 2.85), (3.60, 2.85))

    # record and end
    rec = box(ax, 3.7, 0.95, 3.9, 0.46,
              "Record EV share of sales and fleet,\nand the share of positive attitudes", fill=GREY_FILL)
    end = box(ax, 3.7, 0.25, 3.0, 0.34, "After 2040: average over 100 runs", fill=GREY_FILL)
    arrow(ax, (pick["cx"], pick["b"]), (pick["cx"], rec["t"]))
    arrow(ax, (used["cx"], used["b"]), (rec["r"] - 0.15, rec["t"]), rad=-0.2)
    path_arrow(ax, [(keep["r"], keep["cy"]), (6.85, keep["cy"]), (6.85, rec["cy"]), (rec["r"], rec["cy"])])
    arrow(ax, (rec["cx"], rec["b"]), (end["cx"], end["t"]))
    # yearly loop on the left
    path_arrow(ax, [(rec["l"], rec["cy"]), (0.15, rec["cy"]), (0.15, year["cy"]), (year["l"], year["cy"])],
               dashed=True)
    label(ax, 0.15, 3.0, "next\nyear")
    save(fig, "fig02_flowchart")


if __name__ == "__main__":
    framework()
    flowchart()
    print("diagrams written")
