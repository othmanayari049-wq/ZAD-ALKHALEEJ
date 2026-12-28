# When does sharing stock protect food distributors?
**[Paper](paper/Manuscript.pdf) · [Supplement](paper/Supplement.pdf) · [Analysis plan](PROTOCOL.md)**

Code, analysis plan and results. The simulations use sales and port traffic as proxies. The customs analysis uses import values.

## What is here
| Path | Content |
|---|---|
| `PROTOCOL.md` | Historical internal plan, with later addendum |
| `src/` | Simulator (`sim.c`), analysis, figures and the script that fills the paper's numbers |
| `data/` | 78 port disruptions with weekly supply paths (from IMF PortWatch) and coastlines for the map (Natural Earth) |
| `out/` | All results as JSON or CSV |
| `paper/` | LaTeX source and figures |
| `check.py` | Quick check without raw data: recomputes the primary contrasts and compares the paper with the results |
| `run_all.sh` | Rebuilds analyses from raw sales and customs inputs plus prepared port paths |

## Revision 4 outputs

- [Revision estimates](out/revision.csv) report group counts, completed-episode restriction, supplier limit, policy settings, environment, run count, costs, relative saving and pointwise 95% bounds. N means normal, L means one firm affected and C means all affected. The 1.50 scenario uses assumed costs. The other limits use alternative costs. Costs are percentages of the purchase cost of demand.
- [Customs checks](out/revision_customs.json) list the original definition, ten active months, and ten active months with complete two-month windows, in that order. Each row gives event count, importer-name count, qualifying count, proportion and lower and upper bootstrap bounds.
- [Historical protocol](PROTOCOL.md) preserves the earlier definitions. Supplement S8 describes revisions and differences from implementation.

## Quick check
`pip install -r requirements.txt && python check.py`

## Data you must download yourself
1. **M5** (Walmart daily sales). Get `sales_train_evaluation.csv` from the competition page on Kaggle, or from the organisers' folder linked at https://github.com/Mcompetitions/M5-methods. Put it in `raw/m5x/`. Raw sales are excluded from this repository. We used the public copy at https://github.com/Nixtla/m5-forecasts. All 30,490 series match a second public copy (huggingface.co/datasets/denephew/M5_Forecasting).
2. **FreshRetailNet-50K** (CC BY 4.0). Get `data/train.parquet` from https://huggingface.co/datasets/Dingdong-Inc/FreshRetailNet-50K and put it in `raw/frn/`.
3. **SupplyGraph**. Run `git clone https://github.com/CIOL-SUST/SupplyGraph raw/SupplyGraph`.
4. **Customs records of Argentina** (ARCA, monthly import declarations with importer names). `src/get_firms.py` downloads a public converted copy (https://huggingface.co/datasets/alexbozz1/arca-importaciones-argentina, about 0.9 GB) and checks it. The official files are at https://www.arca.gob.ar/operadoresComercioExterior/informacionAgregada/informacion-agregada.asp. 56 sampled records matched on five fields in the May 2019 and May 2024 files (`data/arca_official_sample.txt`).

## Where the cost and supply values come from
Table 1 of the paper lists the assumed value, the alternative value and its source. `src/sourced.py` runs both. The 53-group comparison gives 38% versus 63% savings under one local shock. Screening only through day 1085 and retuning gives 23% versus 42%. These savings apply to simulated controllable costs. The records contain no actual transfers. Sharing is simulated.

## Full run
Linux with gcc and Python 3.12 or later: `pip install -r requirements.txt && ./run_all.sh`

## Declaration of generative AI use in the manuscript preparation process
During the preparation of this work, the authors used Claude Opus (Anthropic) in order to restructure and edit the manuscript text and to prepare its LaTeX layout. During revision, the authors also used ChatGPT (OpenAI) to assist with code checks, exploratory sensitivity analyses and manuscript editing. The authors are responsible for reviewing the analyses and for the content of the article.

## Revision and limits

The original frozen file records earlier hashes. They differ from current files. This is an internal archive, not evidence of preregistration. Work on a copy before running the full rebuild because it regenerates outputs. The primary checks start from prepared port paths. The original daily snapshot and calibration histories are unavailable. For a separate live extraction run python src/ports/download_portwatch.py and node src/ports/run_detection.mjs from this directory. Live data may differ.

Use Python 3.12 on Linux. After preparing the raw inputs, run bash run_all.sh. To repeat only the additional analyses after preparing the M5 arrays, customs files and compiled simulator, run python src/revision.py --retune. Omitting --retune uses the recorded parameters. The revised results are in out/revision.csv and out/revision_customs.json. The manuscript contains rounded revision results. Compare the tables manually if inputs change. The original plan is preserved with its historical wording. See Supplement S8 for differences. The 1.20 and 27-day settings are scenario assumptions. The updated capacity scenario uses 1.18.
