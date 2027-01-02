# Electric car adoption in Pakistan: an agent-based model

> **Note, 2 January 2027: this model is being corrected.** Households in the model ignore cars priced far below their budget. The rule compares the budget with the current price, so a car that becomes cheaper can wrongly drop out of a household's choices. This affects results in which prices change over time, including the baseline projections to 2030 and 2040; in a first check, correcting the rule gives higher electric car shares in later years. Please do not use or cite the numbers below until a corrected version is published here.

This repository contains the model, data, results and paper for **"Can Pakistan reach its electric car target? Adoption, emissions and fiscal costs"**, prepared for *Energy* (Elsevier). The earlier version prepared for *Case Studies on Transport Policy* is kept on the branch `cstp-v1`.

The model simulates 1,000 car-buying households on a small-world social network from 2026 to 2040. Each household compares the total cost of ownership of ten car models on sale in Pakistan in late 2026 (five battery-electric, five petrol) and chooses with bounded rationality. It forms its attitude towards EVs from its friends and from EV owners' experience of real-world energy use. Its uncertain parameters are estimated by approximate Bayesian computation (ABC) from literature priors and Pakistani sales data (the 2026 EV share of new-car sales, about 2.5%, and the split of petrol-car sales), and the model is used to test purchase subsidies, charging prices, home-charging access, petrol prices, levies on petrol cars, information campaigns and the intensity of social discussion against the targets of Pakistan's NEV Policy 2025–30.

## Main results (means of 100 runs)

| Scenario | EV share of new-car sales, 2030 | 2040 |
|---|---|---|
| Baseline (late-2026 prices and policy) | 5.8% | 14% |
| Rs 1 million EV purchase subsidy | 15% | 30% |
| Petrol at Rs 458/L (April 2026 peak) | 14% | 22% |
| 15% levy on new petrol cars | 9.0% | 23% |
| Package: Rs 1m subsidy + Rs 64/kWh public charging + 10% levy + 90% home charging | 27% | 33% |
| Full package (also information campaign, a = 0.7) | 32% | 40% |

NEV Policy targets: 30% of new-vehicle sales by 2030, 90% by 2040. Every number in the paper is generated from `results/` by `scripts/export_tables.py` and `scripts/export_energy_numbers.py`.

### Energy, emissions and fiscal outcomes, 2026–2040 (relative to the baseline, national car-buying segment)

| Scenario | Petrol saved (bn L) | Net CO2 avoided (Mt) | Net fiscal cost (Rs bn) | Rs per tonne CO2 |
|---|---|---|---|---|
| Subsidy Rs 1m | 1.32 | 2.03 | 599 | 295,637 |
| Levy 15% | 0.61 | 1.07 | -998 | -934,156 |
| Economic package | 2.17 | 3.39 | 187 | 55,059 |
| Full package | 3.09 | 4.78 | 512 | 107,010 |

CO2 uses the 2024 average grid intensity (346 g/kWh); `results/energy_outcomes.csv` also reports the 2025 average (245 g/kWh), the IFI combined-margin factor (453 g/kWh, about 4.1 Mt for the full package) and the break-even grid intensity (about 1,060 g/kWh).

### Bayesian calibration

`scripts/abc_calibration.py` draws 40,000 parameter sets from literature-based priors and keeps the 800 that best reproduce the 2026 EV sales share and the Alto/Honda/Toyota split of petrol-car sales (July 2025-April 2026); `scripts/abc_analysis.py` summarises the posterior and checks it against hold-out sales (July 2026, FY2024-25); `scripts/abc_predictive.py` runs the posterior through the main scenarios. 2030 EV sales share across the posterior:

- Baseline: 3.9% (90%: 0.9-11%), 0% of parameter sets reach 30%
- Rs 1m subsidy: 8.9% (90%: 1.7-33%), 7% of parameter sets reach 30%
- Full package: 24.9% (90%: 7.6-67%), 41% of parameter sets reach 30%

A Sobol global sensitivity analysis (`scripts/global_sensitivity.py`, about 16,000 parameter combinations) and a continuous-attitude opinion model (`scripts/robustness.py`) test the robustness of these results.

## Repository layout

```
evabm/                 the model (Python package)
  params.py            every parameter and vehicle, with unit and source
  model.py             agents, network, attitudes, vehicle choice
scripts/
  calibrate.py         calibrates the EV barrier xi to the 2026 sales share
  run_scenarios.py     all policy experiments + sensitivity analysis (100 runs each)
  make_figures.py      results figures (figures/fig03-fig12)
  make_diagrams.py     framework and flowchart (figures/fig01-fig02)
  export_tables.py     data/*.csv, LaTeX tables and paper/generated/numbers.tex
  energy_outcomes.py   electricity, petrol, CO2 and fiscal outcomes scaled to the national market
  abc_calibration.py   approximate Bayesian computation: prior draws simulated for 2026
  abc_analysis.py      posterior, contraction and hold-out checks
  abc_predictive.py    posterior predictive projections and figure 17
  export_abc.py        numbers_abc.tex and the supplementary calibration tables
  global_sensitivity.py  Sobol analysis (SALib)
  robustness.py        continuous opinion model, 10,000-agent check, validation against PAMA sales
  make_energy_figures.py, export_energy_numbers.py, export_supplementary.py
                       figures 13-16, numbers_energy.tex and the supplementary tables
tests/                 verification (boundary) tests
data/                  parameters.csv, vehicles.csv (generated from params.py)
results/               scenarios.csv, sensitivity.csv, calibration.csv, key_numbers.csv
figures/               all figures as PDF and PNG
netlogo/               NetLogo 6.4 port of the model (not used for the results)
paper/                 the manuscript (Elsevier elsarticle, ready for Overleaf), title page and cover letter
submission/            files to upload: highlights, graphical abstract, anonymized code for reviewers
```

## Reproduce everything

Requires Python 3.10+.

```bash
pip install -r requirements.txt
make test        # verification tests
make all         # calibrate, run all scenarios, make figures/tables, copy figures into paper/
```

`make all` takes about 15 minutes on a two-core machine, most of it for the Sobol analysis. Results are deterministic for a given seed.

To run a single scenario from Python:

```python
from evabm import Params, run_scenario
res = run_scenario(Params(ev_subsidy=1_000_000), n_reps=100)
print(res["sales_share"].mean(axis=0))   # EV share of sales, 2026-2040
```

## The paper

`paper/` is a complete Overleaf project. On Overleaf choose **New Project → Upload Project** and upload a zip of the `paper/` folder (or link this repository), set the compiler to pdfLaTeX and the main document to `main.tex`; `supplementary.tex`, `cover_letter.tex` and `highlights.tex` compile on their own. `paper/AUTHOR_CHECKLIST.md` lists what the authors must complete before submission.

## NetLogo version

`netlogo/ev_adoption_pakistan.nls` follows the same rules and default parameters as the Python model, for interactive exploration. It has not been run in this pipeline; compare its baseline (2026 EV sales share about 2.5%) with the Python results before using it. Instructions are at the top of the file.

## Data sources

Vehicle prices and specifications, energy prices, tariffs and policy details come from public Pakistani sources (PAMA, NEPRA, OGRA, the State Bank of Pakistan, government press releases, manufacturers' announcements as reported by ProPakistani, PakWheels and national newspapers), all accessed in 2025–2026. Each parameter's source is listed in `evabm/params.py`, `data/parameters.csv` and Supplementary Table S1 of the paper.

## Licence and citation

Code is released under the MIT licence. Please cite the paper (once published) or use `CITATION.cff`.
