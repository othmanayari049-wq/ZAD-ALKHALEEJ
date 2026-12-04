# G1 — five-commodity synthetic benchmark data | v1.0.0
**Generated and structurally checked 4 December 2026.** This is a reproducible dataset for scientific testing, not actual Qatar distributor data and not an optimization result. The five commodities are rice, sugar, cooking oil, wheat flour and unopened shelf-stable UHT milk (initial fictional SKU definition). All operating parameters are hypothetical, chosen before solver evaluation. Government data and trade context are separate.

## Start here
- [Data contract](DATA_CONTRACT.md): model semantics, variable inputs, units, constraints and observation timing.
- [Parameter register](PARAMETERS.md): assumptions, ranges, rationale and sensitivity plan.
- [Validation report](validation_report.json): actual executed structural checks.
- [Scenario manifest](scenario_manifest.csv): IDs, split, seed, probability, family, onset/end and stress overrides. **Evaluator-only metadata**.
- [National trade context](national_context.csv): WITS 2024 selected HS rows; never use as company demand/cost.
- [Generator](generate.mjs): deterministic JS source, no dependencies, executed as a pure function in the tool environment; Node CLI provided for local reproduction and export.

## Dataset inventory
| Group | Files / content |
|---|---|
| Products | commodities.csv: native kg/L, fictional pack, cost coefficients, life, slots |
| Companies | companies.csv and company_sku.csv: 3 firms × 5 SKUs; demand, reserves, capacity, budget and service |
| State | initial_batches.csv (45), committed_orders.csv (30), warehouse_capacity.csv |
| Supply | suppliers.csv (3), supplier_sku.csv (15), supplier_access.csv (45) |
| Cooperation | transfer_arcs.csv (6), transfer_rights.csv (30) |
| Scenario design | metadata.json, scenario_manifest.csv, planning.json, stress.json, evaluation/eval_01.json ... eval_10.json |
| Worked input | example/P01_demand.csv, P01_quotes.csv, P01_links.csv, P01_transfer.csv, P01_receipts.csv |
| Reproduction | generate.mjs, validation_report.json |

## Reproduce / export
From repository root (Node.js 18+; no third-party package):
```powershell
node data/g1/generate.mjs --check
node data/g1/generate.mjs --export P01 data/g1/exports/P01
node data/g1/generate.mjs --export E001 data/g1/exports/E001
```
Without flags, generator rewrites canonical generated files deterministically and runs structural assertions. The export command generates ordinary CSV tables for one chosen case, consumable by Python's csv module or pandas and MATLAB readtable. The five example CSV files are checked in. The 420 full expanded tables are not all duplicated in Git: factor matrices and exact generator are canonical. Export directories are derived artifacts; do not commit them. The local Node CLI has not been executed in the tool environment; generation/expansion and structural assertions were actually executed in its JavaScript runtime.

For Python downstream:
```python
from pathlib import Path
import csv, json
root = Path("data/g1")
with (root / "company_sku.csv").open(newline="", encoding="utf-8") as f:
    company_sku = list(csv.DictReader(f))
with (root / "planning.json").open(encoding="utf-8") as f:
    planning = json.load(f)
with (root / "example/P01_demand.csv").open(newline="", encoding="utf-8") as f:
    day1 = [r for r in csv.DictReader(f) if int(r["day"]) == 1]
# Convert CSV numeric fields explicitly; do not feed planning future or manifest to online policy.
```
G2 will build a typed Python adapter and state/solver tests. No new solver, dashboard or MATLAB validation yet.

## Evidence / acceptance
420 scenarios × 30 days = 12,600 scenario-days. 12 weighted planning, 400 independently seeded evaluation draws, 8 unweighted stress cases. Two customer groups. Expanded demand 378,000, quotes 189,000, links 567,000, transfer 75,600, receipt records 12,600 = 1,222,200 records. These were generated and checked in memory, not all stored as expanded CSV. All 19 structural assertions passed; actual model feasibility, safety, data calibration, participant outcomes and solver performance remain to be tested in G2+. Independent domain/team review of assumptions remains open.

Sources: [WITS / UN Comtrade](../README.md), [Qatar market evidence](../../docs/MARKET_EVIDENCE.md). [US food-safety guidance for pantry foods](https://www.foodsafety.org/keep-food-safe/storing-and-handling-food/safe-food-handling-by-food-type/pantry-foods/) supports unopened shelf-stable distinction; manufacturer labels and applicable local requirements govern actual storage. No procurement coefficients, remaining life, warehouse slot factors or probabilities are claimed to be measured.
