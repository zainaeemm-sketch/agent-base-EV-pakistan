# Author checklist before submitting to Case Studies on Transport Policy

## Must do

- [ ] **Authors and affiliation.** Confirm the author list, order, e-mails and corresponding author in `main.tex`. The thesis copyright letter requires the supervisor's written consent for publication and China University of Petroleum (Beijing) as the first affiliation. Prof. Qi Zhang is listed as co-author on that basis; confirm with him.
- [ ] **Relationship to prior work.** The attitude mechanism builds on Li, Jiao & Tang (2020) and on Zhang et al. (2022), the supervisor's group's paper. Both are cited where the mechanism is introduced. Make sure the cover letter states clearly what is new: a Pakistan case, 2026 market data, two-way attitudes, calibration, and policy packages tested against the NEV targets.
- [ ] **Declarations** (`sections/declarations.tex`): CRediT roles, funding, and the generative-AI statement. Elsevier requires the AI statement if AI tools were used for code, data collection or writing.
- [ ] **Highlights**: upload `highlights.tex`, or a .docx copy, as a separate file.
- [x] **References checked** (December 2026) against each publisher or source page; the four earlier `% VERIFY` items are resolved. Never put a raw `%` in a .bib field: it truncates the bibliography and turns later citations into "?".
- [ ] **Check the current Guide for Authors** on the journal website for any change in abstract length (the abstract is 234 words) or other requirements.
- [ ] **Similarity check.** The text is newly written, but run iThenticate or Turnitin on the compiled PDF before submitting.

## Recommended

- [ ] Archive a release of the GitHub repository on Zenodo and put its DOI in the Data availability statement.
- [ ] Consider a short survey of Pakistani car buyers to estimate the attitude threshold, owners' influence and tolerance of the consumption gap. These are assumptions now; see Limitations.
- [ ] Re-run `make all` if any price, tariff or policy changes before submission. Every number in the text updates automatically from `generated/numbers.tex`.

## What changed from the thesis

- **Model**
  - Rebuilt and run in Python. The thesis NetLogo code did not implement the network or attitude model it described.
  - A NetLogo port is included in the repository.
- **Data**
  - Fully updated to late-2026 Pakistani prices, all in PKR: ten real car models, NEPRA tariffs, petrol prices, the SBP rate, and the NEV Policy 2025–30 and its levy.
  - Mixed $/£/Rs values are gone.
- **Calibration and testing**
  - The model is calibrated to the observed 2026 EV sales share.
  - It has verification tests and a sensitivity analysis.
- **Experiments**
  - Petrol price, levy, home-charging access and policy-package scenarios were added.
  - Results are compared with the NEV targets.
- **Results**
  - All results and figures were regenerated from simulation output, with 95% bands across 100 runs.
  - They differ from the thesis. Adoption is far lower and more realistic, attitude and consumption effects are explicit, and social discussion has a two-sided effect that depends on the opinion climate.
- **Text**
  - Fully rewritten in new words.
  - The literature was updated to 2025–26.
  - All references were checked and rebuilt.
