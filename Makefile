# Reproduce every result, figure and number in the paper.
#   make all       calibrate, run scenarios, make figures and tables, copy figures into paper/
#   make test      run the verification tests
PY ?= python3

all: calibrate scenarios figures tables paper-figures

calibrate:
	$(PY) scripts/calibrate.py

scenarios:
	$(PY) scripts/run_scenarios.py --reps 100

figures:
	$(PY) scripts/make_figures.py
	$(PY) scripts/make_diagrams.py

tables:
	$(PY) scripts/export_tables.py

paper-figures:
	mkdir -p paper/figures
	cp figures/fig*.pdf paper/figures/

test:
	$(PY) -m pytest -q

.PHONY: all calibrate scenarios figures tables paper-figures test
