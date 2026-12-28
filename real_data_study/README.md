# When does sharing stock protect food distributors?
**[Paper](paper/Manuscript.pdf) · [Supplement](paper/Supplement.pdf) · [Analysis plan](PROTOCOL.md)**

Code, analysis plan and results. The study uses recorded demand and recorded supply disruptions.

## What is here
| Path | Content |
|---|---|
| `PROTOCOL.md` | Analysis plan, written before the test years were used |
| `src/` | Simulator (`sim.c`), analysis, figures and the script that fills the paper's numbers |
| `data/` | 78 port disruptions with weekly supply paths (from IMF PortWatch) and coastlines for the map (Natural Earth) |
| `out/` | All results as JSON or CSV |
| `paper/` | LaTeX source and figures |
| `check.py` | Quick check without raw data: recomputes Table 1 and compares the paper with the results |
| `run_all.sh` | Rebuilds everything from the raw data (about 45 minutes on two cores, plus downloads) |

## Quick check
`pip install -r requirements.txt && python check.py`

## Data you must download yourself
1. **M5** (Walmart daily sales). Get `sales_train_evaluation.csv` from the competition page on Kaggle, or from the organisers' folder linked at https://github.com/Mcompetitions/M5-methods. Put it in `raw/m5x/`. Its terms do not let us share it here. We used the public copy at https://github.com/Nixtla/m5-forecasts. All 30,490 series match a second public copy (huggingface.co/datasets/denephew/M5_Forecasting).
2. **FreshRetailNet-50K** (CC BY 4.0). Get `data/train.parquet` from https://huggingface.co/datasets/Dingdong-Inc/FreshRetailNet-50K and put it in `raw/frn/`.
3. **SupplyGraph**. Run `git clone https://github.com/CIOL-SUST/SupplyGraph raw/SupplyGraph`.
4. **Customs records of Argentina** (ARCA, monthly import declarations with importer names). `src/get_firms.py` downloads a public converted copy (https://huggingface.co/datasets/alexbozz1/arca-importaciones-argentina, about 0.9 GB) and checks it. The official files are at https://www.arca.gob.ar/operadoresComercioExterior/informacionAgregada/informacion-agregada.asp. 56 records from two official files matched the copy (`data/arca_official_sample.txt`).

## Where the cost and supply values come from
Table 1 of the paper lists the assumed value, the published value and its source. `src/sourced.py` runs both. With published values sharing saves less (38% in place of 63% when one firm is hit). No public record shows real competitors sharing stock, so sharing itself is simulated.

## Full run
Linux with gcc and Python 3.12 or later: `pip install -r requirements.txt && ./run_all.sh`

## Use of AI
The design was proposed and refined with Claude (Anthropic), which also wrote and ran this code and drafted the paper. See the statement in the paper.

`out/frozen.json` holds the tuned policies and fingerprints of the plan and code at that moment. The addendum at the end of `PROTOCOL.md` was added later, before its own results. Later code edits allowed groups larger than four firms and made file paths relative. A clean rebuild gives the same results.
