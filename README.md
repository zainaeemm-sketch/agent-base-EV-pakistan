# Electric car adoption in Pakistan: an agent-based model

This repository contains the model, data, results and paper for **"Can Pakistan reach its electric car target? Adoption, energy, emissions and fiscal outcomes from an agent-based model"**, prepared for *Energy* (Elsevier). The earlier version prepared for *Case Studies on Transport Policy* is kept on the branch `cstp-v1`.

The model simulates 1,000 car-buying households on a small-world social network from 2026 to 2040. Each household compares the total cost of ownership of ten car models on sale in Pakistan in late 2026 (five battery-electric, five petrol) and chooses with bounded rationality. It forms its attitude towards EVs from its friends and from EV owners' experience of real-world energy use. The model is calibrated to the observed 2026 EV share of new-car sales (about 2.5%) and is used to test purchase subsidies, charging prices, home-charging access, petrol prices, levies on petrol cars, information campaigns and the intensity of social discussion against the targets of Pakistan's NEV Policy 2025–30.

## Main results (means of 100 runs)

| Scenario | EV share of new-car sales, 2030 | 2040 |
|---|---|---|
| Baseline (late-2026 prices and policy) | 6.1% | 18% |
| Rs 1 million EV purchase subsidy | 18% | 29% |
| Petrol at Rs 458/L (April 2026 peak) | 15% | 26% |
| 15% levy on new petrol cars | 9.5% | 27% |
| Package: Rs 1m subsidy + Rs 64/kWh public charging + 10% levy + 90% home charging | 31% | 34% |
| Full package (also information campaign, a = 0.7) | 37% | 40% |

NEV Policy targets: 30% of new-vehicle sales by 2030, 90% by 2040. Every number in the paper is generated from `results/` by `scripts/export_tables.py` and `scripts/export_energy_numbers.py`.

### Energy, emissions and fiscal outcomes, 2026–2040 (relative to the baseline, national car-buying segment)

| Scenario | Petrol saved (bn L) | Net CO2 avoided (Mt) | Net fiscal cost (Rs bn) | Rs per tonne CO2 |
|---|---|---|---|---|
| Subsidy Rs 1m | 1.33 | 2.00 | 621 | 310,378 |
| Levy 15% | 0.77 | 1.41 | -841 | -597,128 |
| Economic package | 2.31 | 3.61 | 317 | 87,876 |
| Full package | 3.25 | 5.02 | 640 | 127,422 |

CO2 uses the 2024 average grid intensity (346 g/kWh); `results/energy_outcomes.csv` also reports the 2025 average (245 g/kWh), the IFI combined-margin factor (453 g/kWh, about 4.3 Mt for the full package) and the break-even grid intensity (about 1,050 g/kWh).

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
