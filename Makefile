# Reproduce every result, figure and number in the paper.
#   make all       calibrate, run scenarios, make figures and tables, copy figures into paper/
#   make test      run the verification tests
PY ?= python3

all: calibrate scenarios energy sobol robustness abc figures tables paper-figures

abc:
	$(PY) scripts/abc_calibration.py --n 40000
	$(PY) scripts/abc_analysis.py
	$(PY) scripts/abc_predictive.py
	$(PY) scripts/export_abc.py

calibrate:
	$(PY) scripts/calibrate.py

scenarios:
	$(PY) scripts/run_scenarios.py --reps 100

energy:
	$(PY) scripts/energy_outcomes.py --reps 100

sobol:
	$(PY) scripts/global_sensitivity.py --n 1024 --reps 6 --procs 2

robustness:
	$(PY) scripts/robustness.py

figures:
	$(PY) scripts/make_figures.py
	$(PY) scripts/make_diagrams.py
	$(PY) scripts/make_energy_figures.py
	$(PY) scripts/make_graphical_abstract.py

tables:
	$(PY) scripts/export_tables.py
	$(PY) scripts/export_energy_numbers.py
	$(PY) scripts/export_supplementary.py

paper-figures:
	mkdir -p paper/figures
	cp figures/fig*.pdf paper/figures/

test:
	$(PY) -m pytest -q

.PHONY: all abc calibrate scenarios energy sobol robustness figures tables paper-figures test
