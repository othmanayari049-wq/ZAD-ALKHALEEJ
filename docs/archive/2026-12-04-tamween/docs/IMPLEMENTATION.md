# Implementation specification

The following is a proposed interface contract, not working software. Keep all six layers but implement only testable, data-supported capability in the pilot.

| Workstream | Proposed location | Acceptance criteria |
|---|---|---|
| Data | data/ | Four commodities, clear units, source URL, dates, missingness, synthetic tags |
| Twin & scenarios | src/twin/ | Daily balance, nonnegative inventory, reproducible aggregate shocks |
| Scientific engine | src/optimization/ | Feasible joint portfolio, objective/cost, exact small-case tests |
| Adaptive controller | src/controller/ | Updated observations, no future leakage, verified plan |
| Dashboard | dashboard/ | Inputs, baseline charts, suggested actions, explicit simulation status |
| Experiments | experiments/ | Equal-budget comparisons, reproducible config and results |
| Tests | tests/ | Conservation, budget, capacities, nonanticipativity, edge cases |

## Proposed data interface

Each commodity record: commodity_id, name, unit, pack_quantity, pack_unit, source_url, reference_date, data_origin. Never use retail subsidized price as procurement cost. Preserve item-specific units, do not add kg and litres.

Each scenario: scenario_id, horizon_days, budget_qar, starting_inventory by commodity, daily demand by group and commodity, arrivals, approved recovery options with cost/capacity/lead_time, storage limits, expiry assumptions, data_origin, seed.

Each solver result: status, selected_options, action_schedule, inventory_trajectory, per_item_fulfillment, ebci_percent, total_cost_qar, unmet_demand_by_item, recovery_time_days, runtime_seconds, assumptions, explanation.

## Test gates

- Missing inputs are flagged, not fabricated. No real-time national data represented by synthetic values.
- Zero budget, zero disruption, prolonged disruption, empty inventory and infeasible inputs are handled.
- All baseline policies use the same model, total budget and available information. Enforce capacity and eligibility constraints.
- Infeasibility is reported explicitly; no forced recommendation.
- Dashboard consumes real solver output when connected; mock outputs are visibly marked.
- Human approval is mandatory in the workflow.

## Suggested stack

Python, NumPy, Pandas, SciPy/HiGHS, Streamlit and Plotly. Use simple JSON/CSV to integrate independently developed components. No dependency on an external AI model for the initial solver.

The project owner retains the mathematics and optimization work. Other members focus on data, dashboard, operational rules and strategy.
