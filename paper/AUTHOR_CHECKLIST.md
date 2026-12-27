# Submission checklist: Energy (Elsevier)

Checked against the journal's Guide for Authors on 27 December 2026. The CSTP version is on the GitHub branch `cstp-v1`.

## Journal requirements and status

| Requirement (Energy guide) | Status |
|---|---|
| Full Length Article, 5,000–7,000 words; text, tables, figures and appendices count, references and acknowledgements do not | About 6,500 words of text, tables and captions. The parameter table and five secondary figures are in `supplementary.tex` (supplementary material is not counted). |
| Abstract of at most 250 words | 242 words |
| Highlights: 3–5 bullets, at most 85 characters each, separate editable file with "highlights" in the name | `submission/Highlights.docx` (5 bullets, 60–82 characters) |
| Single-anonymized review | `main.tex` has `\anonymousfalse`, so the author block is shown; no separate title page is needed |
| Competing interests, funding, CRediT, data availability | In `sections/declarations.tex`; also complete Elsevier's online declarations tool and upload the Word file it produces |
| Generative AI declaration before the references, in the journal's wording | Done |
| Numbered sections, single corresponding author | Done |

## Only you can do these

- [ ] **Your details.** Replace `[your e-mail address]` and `[Department]` in `main.tex` and `cover_letter.tex`.
- [ ] **Prof. Zhang's written consent to publish.** He agreed (27 Dec 2026) not to be a co-author; the thesis copyright letter still asks for his written consent to publish and CUPB as affiliation. The manuscript keeps CUPB as affiliation with Palermo as present address.
- [ ] **Funding.** The paper says no specific grant. Change it if the thesis or your PhD funding should be acknowledged.
- [ ] **Similarity check** of the compiled PDF (your library can run iThenticate/Turnitin).
- [ ] **Compile on Overleaf** (`main.tex`, `supplementary.tex`, `cover_letter.tex`) and check that the log shows no undefined citations.
- [ ] **Submit** at https://submit.elsevier.com/EGY with: manuscript PDF and LaTeX source, supplementary PDF, highlights (.docx), cover letter and declarations file; the graphical abstract (`submission/graphical_abstract.pdf`) is optional.

## If Energy declines

Switch back to the `cstp-v1` branch for Case Studies on Transport Policy (double-anonymized), or adapt this version: set `\anonymousfalse` to `\anonymoustrue`, restore a separate title page, and shorten the energy section if needed.

## Done

- [x] Energy, emissions and fiscal outcomes (Section 5.5, Table 2, Figs. 8–9, Supplementary Table S3), with every conversion factor sourced.
- [x] Sobol global sensitivity analysis (Section 5.6, Fig. 10) and robustness to a continuous opinion model (Section 5.7, Fig. 11); 10,000-agent check; pattern validation against PAMA model-level sales.
- [x] Literature updated with 2022–2026 agent-based EV studies from Applied Energy, Energy Economics, Energy Policy, Energy and iScience.
- [x] All references checked against their sources; no raw `%` in any field.
