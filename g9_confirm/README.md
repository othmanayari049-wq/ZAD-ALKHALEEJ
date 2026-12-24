# Replication, fresh sample and rule-based baseline
Run 24 December 2026. The plan and its dated amendments are in [PROTOCOL.md](PROTOCOL.md).

| File | What it holds |
|---|---|
| `per_scenario.csv` | One row per scenario and policy: 1,400 scenarios x 5 policies = 7,000 rows |
| `stats.json` | Means, intervals, adjusted p-values, family and participation results |
| `rule.json`, `rule_share.json` | Tuning grids and outcomes for the order-up-to rule, without and with sharing |
| `oracle.json` | Perfect-information cost for the 400 original scenarios |
| `sens_summary.json`, `sens_rule.json` | Sensitivity results (Table 8) |
| `diagnose.json`, `cover.json` | Cost components (Table 6) and stock by day (Figure 2) |
| `law.py` | Independent scenario generator used for the fresh sample |

`payment_feasible` = a capped zero-sum payment could leave no firm with a higher cost. `no_pair_worse` = none of the 15 firm-product pairs had lower 30-day fulfilment. Both are blank for policies without sharing.
