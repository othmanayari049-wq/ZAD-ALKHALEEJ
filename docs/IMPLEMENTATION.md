# Product application and technical contract (design only)
No dashboard, software, scripts, database or deployment was created by this documentation update. Product includes five commodities (rice, sugar, cooking oil, wheat flour, milk — initially proposed shelf-stable SKU).

| Application area | Proposed functions |
|---|---|
| Executive Overview | preparedness, cost, service, shortage risk, eligible cooperation |
| Digital Twin | inventory by batch/location/company, incoming orders, state transitions |
| Risk Intelligence | uncertainty in demand, arrivals, costs, provenance |
| Smart Procurement | order quantity/timing, reserve target, alternate supplier eligibility |
| Ni'mah Network | conditional offers/requests, protected transfer proposals, approvals |
| Resilience Laboratory | hypothetical shocks, normal and disruption cases |
| Optimization Center | feasible portfolios, Pareto alternatives, why, counterfactual rejection |
| Business Intelligence | cash vs modeled costs, shortages, waste, recovery, audit and export |

## Inputs / decisions / outputs
Inputs: commodity/SKU and unit, on-hand stock, batches/expiry/condition/owner, demand history and forecasts, supplier quantities/cost/lead times, committed orders, transport time/cost/capacity, storage capacity/condition/cost, service floor, safety rules, budget, emergency action catalog, eligible share maximum and contractual permissions, modeled compensation preferences, scenario severity/duration/probabilities, user authorizations. Missing data flagged.
Decisions: x orders, r reserve target, y transfers, q fulfilled demand and allocation, z activated options, b modeled net compensation; timing and conditional approvals.
Outputs: procurement plan, reserve levels, selected action portfolio, potential transfer amount/from/to/arrival, expected and tail shortages, service by commodity/group, excess stock, expiry, cost and cash, recovery time, Pareto alternatives, solver status/bounds, feasibility reasons, explanations, record of approvals/rejections.

## Proposed interfaces
- Commodity record: commodity_id, sku_id, name, native_unit, pack_quantity/unit, storage_spec, expiry_basis, source_url, date, origin, confidence. 
- Batch/state: company_id, location_id, batch_id, sku_id, qty, expiry, condition, reserved_qty, timestamp, ownership; pipeline event dispatch/arrival, source/destination, qty, status, authorization.
- Scenario: id, horizon, start inventory, daily demand by group and SKU, supplier capacity/prices and arrivals, lead time, storage/quality assumptions, transfer eligibility, cash budget, weights/probabilities, seed, source/origin.
- Solver result: status, model/version, scenario set, decision time, selected capabilities, order and transfer schedule, stock trajectory, service, EBCI, cost breakdown, cash expenditure, shortages/waste by SKU, risk/recovery, runtime, gap, feasible flag, independent checks, assumptions and explanation.
- Decision record: proposal id, authorizer, approval/rejection, constraints, timestamp, execution and observed outcome. No future observations at decision time.

## Later proposed engineering stack and paths
Python NumPy/Pandas; SciPy/HiGHS LP/MILP; Pyomo if model complexity warrants; MATLAB independently formulated reduced verification and plots; Streamlit/Plotly dashboard consuming actual solver outputs; SQLite initially / PostgreSQL enterprise; pytest; GitHub; LaTeX manuscript; Docker optional; LightGBM when data available. Plan data/ → src/twin/ → src/optimization/ → src/controller/ → experiments/ → independent MATLAB verification → dashboard/ → technical report. These are future paths and not implemented directories. No duplicate full solver simply to display multiple languages.

## Acceptance
Conservation, exact timing, no duplicated stock, nonnegative and capacity, five-item SKU units, food safety, budget, donor protection, nonanticipativity, terminal stocks, infeasibility, independent constraint checks, baseline fairness, reproducibility and human approval. Interface shows explicit synthetic/observed and mock/actual status, not placeholders as real results. 
