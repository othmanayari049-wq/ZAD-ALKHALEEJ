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
| `run_all.sh` | Rebuilds everything from the raw data (about 25 minutes on two cores) |

## Quick check
`pip install -r requirements.txt && python check.py`

## Data you must download yourself
1. **M5** (Walmart daily sales). Get `sales_train_evaluation.csv` from the competition page on Kaggle, or from the organisers' folder linked at https://github.com/Mcompetitions/M5-methods. Put it in `raw/m5x/`. Its terms do not let us share it here. We used the public copy at https://github.com/Nixtla/m5-forecasts. All 30,490 series match a second public copy (huggingface.co/datasets/denephew/M5_Forecasting).
2. **FreshRetailNet-50K** (CC BY 4.0). Get `data/train.parquet` from https://huggingface.co/datasets/Dingdong-Inc/FreshRetailNet-50K and put it in `raw/frn/`.
3. **SupplyGraph**. Run `git clone https://github.com/CIOL-SUST/SupplyGraph raw/SupplyGraph`.

## Full run
Linux with gcc and Python 3.12 or later: `pip install -r requirements.txt && ./run_all.sh`

## Use of AI
The design was proposed and refined with Claude (Anthropic), which also wrote and ran this code and drafted the paper. See the statement in the paper.

`out/frozen.json` holds the tuned policies and fingerprints of the plan and code at that moment. Later code edits allowed groups larger than four firms and made file paths relative. A clean rebuild gives the same results.
