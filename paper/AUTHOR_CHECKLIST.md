# Submission checklist: Case Studies on Transport Policy

Checked against the journal's Guide for Authors on 26 December 2026.

## Only you can do these

- [ ] **Your e-mail, postal address and Palermo department.** Replace `[Department]` in `main.tex`, `title_page.tex` and `cover_letter.tex`.
- [ ] **Your e-mail and postal address.** Replace `[your e-mail address]` (and `[your full postal address]`) in `title_page.tex` and `cover_letter.tex`. If you no longer work at China University of Petroleum (Beijing), keep it as the affiliation (where the work was done) and add your current address as a "Present address".
- [ ] **Prof. Zhang's written consent to publish.** He replied (27 Dec 2026) that he and the group need not be authors, so the paper is now sole-authored. The thesis copyright letter still asks for his written consent to publish and CUPB as affiliation: get a one-line confirmation from him (reply drafted in chat). The manuscript keeps CUPB as affiliation with Palermo as present address; change this if he prefers otherwise.
- [ ] **Funding.** The files say the research received no specific grant. If the thesis was funded (for example by a scholarship or a project of Prof. Zhang), change the Funding text in `title_page.tex` and `sections/declarations.tex`.
- [ ] **Similarity check.** Run iThenticate or Turnitin on the compiled PDF (your university library can do this).
- [ ] **Submit** at https://www.editorialmanager.com/cstp/ and fill in the online Declaration of Interest form.

## Done

- [x] Double-anonymized review: `main.tex` has `\anonymoustrue`, so the manuscript shows no names, affiliations, CRediT, funding or repository link. These are in `title_page.tex`. Switch to `\anonymousfalse` at revision.
- [x] Declarations: competing interests ("none"), CRediT roles, funding sentence, data availability, and the generative-AI statement in the journal's required wording, placed before the references.
- [x] Highlights: 5 bullets, each at most 85 characters, as `submission/Highlights.docx` (file name contains "Highlights").
- [x] Keywords: 6, singular, American spelling.
- [x] Length: about 6,500 words of main text (limit 7,000), 12 figures, 2 tables.
- [x] Case-study requirement: new subsection 6.2 on the context variables behind the results and how the lessons transfer to other markets.
- [x] References: every entry checked against its source; DOIs added; web references carry an access date; no raw `%` in any field.
- [x] Cover letter with novelty statement, the thesis disclosure and four suggested reviewers (`cover_letter.tex`).
- [x] Graphical abstract (optional but encouraged): `submission/graphical_abstract.pdf`, 13 x 5 cm.
- [x] Anonymized code and data for reviewers: `submission/Supplementary_code_anonymized.zip` (tests pass).
- [x] `.zenodo.json` in the repository, so a Zenodo DOI can be minted after acceptance.

## What to upload

| Item in Editorial Manager | File |
|---|---|
| Manuscript (anonymized) | PDF of `main.tex` compiled on Overleaf, plus the LaTeX source if asked |
| Title page | `submission/title_page.pdf` (after adding your e-mail) |
| Cover letter | `submission/cover_letter.pdf` (after adding your e-mail) |
| Highlights | `submission/Highlights.docx` |
| Graphical abstract | `submission/graphical_abstract.pdf` |
| Supplementary material | `submission/Supplementary_code_anonymized.zip` |

## After acceptance

- Set `\anonymousfalse`, enable the Zenodo integration for the GitHub repository, make a release, and add the DOI to the Data availability statement.
- The NetLogo port in the repository is experimental and was not run here (NetLogo could not be downloaded in this environment); the paper describes it that way.
