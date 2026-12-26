"""Draw the model framework and the yearly simulation flowchart with Graphviz.

Usage:  python scripts/make_diagrams.py      (needs the `dot` program)
Writes: figures/fig01_framework.{pdf,png}, figures/fig02_flowchart.{pdf,png}
"""
import subprocess
from pathlib import Path

FIG = Path(__file__).resolve().parents[1] / "figures"
FIG.mkdir(exist_ok=True)

COMMON = '''
  graph [fontname="Helvetica", fontsize=10, nodesep=0.25, ranksep=0.35, pad=0.15, bgcolor="white"];
  node  [fontname="Helvetica", fontsize=9, shape=box, style="rounded,filled", fillcolor="#ffffff",
         color="#c2c2c2", fontcolor="#191919", penwidth=1.0, margin="0.12,0.06"];
  edge  [color="#666666", arrowsize=0.6, penwidth=0.9, fontname="Helvetica", fontsize=8, fontcolor="#666666"];
'''

FRAMEWORK = '''digraph G {
  rankdir=TB; newrank=true;
''' + COMMON + '''
  subgraph cluster_data { label="Inputs (Pakistan, 2026)"; fontsize=9; fontcolor="#666666"; color="#e7e7e7"; style="rounded";
    veh  [label="Vehicles on sale\\n5 EVs, 5 petrol cars\\n(price, range, energy use)"];
    hh   [label="Households\\nbudget, distance,\\nhome-charging access"];
    pr   [label="Energy prices\\npetrol, home and\\npublic electricity"];
  }
  subgraph cluster_pol { label="Policy levers"; fontsize=9; fontcolor="#666666"; color="#e7e7e7"; style="rounded";
    eco  [label="Economic\\nsubsidy, ICE levy, public\\ncharging price, home access", fillcolor="#cce3fd", color="#84b9f3"];
    inf  [label="Information\\ncampaigns (a),\\nsocial discussion (K)", fillcolor="#cce3fd", color="#84b9f3"];
  }
  tco  [label="Net utility of each model\\nV = W - TCO  (Eqs. 1-5)"];
  net  [label="Small-world social network\\nfriends' attitudes and owners'\\nfirst-hand experience"];
  att  [label="Attitude towards EVs\\n(positive / negative)"];
  ch   [label="Bounded-rational choice\\nprice band + logit"];
  out  [label="EV sales share and\\nEV fleet share", fillcolor="#efefef"];
  { rank=same; veh; hh; pr; eco; inf; }
  { rank=same; tco; att; }
  veh -> tco; hh -> tco; pr -> tco; eco -> tco;
  inf -> att; net -> att;
  tco -> ch; att -> ch [label=" EVs considered\\n only if positive"];
  ch -> out;
  out -> net [style=dashed, label=" new owners report\\n real energy use"];
  { rank=same; ch; net; }
}
'''

FLOW = '''digraph G {
  rankdir=TB;
''' + COMMON + '''
  start [label="Start: build network,\\ndraw households,\\nseed 1% EV owners", shape=box];
  year  [label="Year t (2026 ... 2040)", fillcolor="#efefef"];
  own   [label="EV owners: real/rated energy use\\n<= tolerance tau ?"];
  pos1  [label="Owner positive"]; neg1 [label="Owner negative"];
  non   [label="Non-owners: share P of positive friends\\n(owners weighted w)"];
  tp    [label="Negative and P >= theta\\n-> turns positive"];
  tn    [label="Positive and 1 - P >= theta_neg\\n-> turns negative"];
  mkt   [label="Car reached end of\\nholding period?", shape=diamond, margin="0.02,0.02"];
  aff   [label="Can afford a car\\nit would consider?", shape=diamond, margin="0.02,0.02"];
  used  [label="Buys a used petrol car"];
  choose[label="Logit choice in price band\\n(EVs only if attitude positive)"];
  rec   [label="Record EV sales and fleet shares"];
  last  [label="t = 2040?", shape=diamond, margin="0.02,0.02"];
  end   [label="End: average 100 runs", fillcolor="#efefef"];
  start -> year -> own;
  own -> pos1 [label="yes"]; own -> neg1 [label="no"];
  pos1 -> non; neg1 -> non;
  non -> tp; non -> tn; tp -> mkt; tn -> mkt;
  mkt -> aff [label="yes"]; mkt -> rec [label="no"];
  aff -> choose [label="yes"]; aff -> used [label="no"];
  choose -> rec; used -> rec; rec -> last;
  last -> end [label="yes"]; last -> year [label="no: t+1", constraint=false];
}
'''

for name, src in [("fig01_framework", FRAMEWORK), ("fig02_flowchart", FLOW)]:
    for fmt in ("pdf", "png"):
        args = ["dot", f"-T{fmt}", "-o", str(FIG / f"{name}.{fmt}")]
        if fmt == "png":
            args.insert(1, "-Gdpi=300")
        subprocess.run(args, input=src.encode(), check=True)
print("diagrams written")
