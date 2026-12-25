# Manuscript

[Full manuscript](ZAD_manuscript.pdf) · [Anonymous manuscript](ZAD_anonymous.pdf) · [Public research materials](https://huggingface.co/datasets/f6oxc/zad-alkhaleej-inventory-sharing)

The source files are [main.tex](main.tex) and [blinded.tex](blinded.tex). Each uses the same [bibliography](references.bib) and three monochrome vector figures. Run pdfLaTeX, BibTeX and then pdfLaTeX twice on the selected file, or use latexmk. Include the figures directory and bibliography in the source ZIP.

The full copy marks the author details and AI information that remain to be completed. Confirm any additional AI use in both versions before submission. The anonymous copy omits the team name, author details and identifying repository links.

| In the paper | Script | Data |
|---|---|---|
| Tables 1-3 (benchmark) | `data/g1/generate.mjs` | `data/g1/*.csv`, `data/g1/metadata.json` |
| Tables 4, 5, 7 and Section 6.3 | `g9_confirm/stats.py` | `g9_confirm/stats.json`, `per_scenario.csv` |
| Table 6 | `g9_confirm/diagnose.py` | `g9_confirm/diagnose.json` |
| Table 8 | `g9_confirm/sens.py`, `sens_sum.py`, `sens_rule.py` | `sens_summary.json`, `sens_rule.json` |
| Figures 1-3 | `g9_confirm/figs.py` | `stats.json`, `cover.json` |
| Perfect-information bound | `g9_confirm/oracle.py` | `oracle.json` |
| Offline CVaR test (Section 6.4) | `g2/baseline.py`, `g3/cooperative.py` | `g3/results/comparison.csv` |
| Ledger checks (Section 6.7) | `g5/independent_audit.py`, `g9_confirm/audit_rule.py`, `audit_confirm.py` | printed on screen |

`python paper/check_paper.py` recomputes 43 values in Tables 4, 5 and 7 and the text from the saved data and compares them with `main.tex`.
