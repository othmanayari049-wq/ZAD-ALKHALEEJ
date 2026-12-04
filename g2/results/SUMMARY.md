# G2 actual numerical result snapshot — 4 December 2026
Source code Git blob 9c9c4b6f6fd1e74e86839854dbc11479e35a53c6. Data commit bb28cb5c5fbafe72403604daa3b08cea7fc5d84e. Python 3.13.5, NumPy 2.3.5, SciPy 1.17.0/HiGHS. Both models use 274 observation nodes, 12 weighted planning paths, 30 days, three fictional firms, five commodities, no transfers. Full reproducible outputs are generated with the commands in ../README.md; this is a compact snapshot, not the full trajectories.

| Metric | Original soft terminal | Hard terminal sensitivity |
|---|---:|---:|
| Expected modeled cost QAR | 177284.93739635794 | 182276.49831580216 |
| Expected cash QAR | 150238.6964571563 | 164770.63969505057 |
| Lower bound QAR | 177284.937344493 | 182276.49290364626 |
| Relative full-objective optimality gap | 2.9255134411534665e-10 | 2.9692011629810593e-08 |
| Expected daily EBCI % | 96.54429686881136 | 95.22168651877972 |
| Worst daily EBCI % | 0 | 0 |
| Terminal targets | all missed (zero stock) | all met within tolerance |
| Solver optimal status | 3/3 | 3/3 |
| Replay violations above tolerance | 0 | 0 |
| Firm-days replayed | 1080 | 1080 |
| Batch-day operations replayed | 17723 | 20063 |

Each firm problem has 12,390 variables including 1,096 binary variables, 10,746 linear constraint rows. Across three independent problems 37,170 variables, 3,288 binary, 32,238 rows. Solver time for final soft rerun A 14.4196s, B 2.8176s, C 1.1871s; hard A 8.4403s, B 1.6947s, C 3.3907s. Timings machine-specific. Absolute full expected cost bound gap is ~0.000052 QAR soft and 0.005412 QAR hard. Optimal to solver tolerance, not exact arithmetic.

| Expected cost components QAR | Soft | Hard |
|---|---:|---:|
| Procurement | 149544.946457 | 164058.889695 |
| Activation | 693.75 | 711.75 |
| Holding | 3265.989089 | 3780.507279 |
| Shortage | 11693.751850 | 13725.351342 |
| Disposal | 0 | 0 |
| Terminal shortfall penalty | 12086.5 | ~0 |

| SKU | Unit | Expected demand | Soft served | Soft shortage | Soft fulfillment % | Hard fulfillment % | Hard terminal |
|---|---|---:|---:|---:|---:|---:|---:|
| rice | kg | 19761.075 | 19130.634350 | 630.440650 | 96.809684 | 96.355473 | 1230 |
| sugar | kg | 12137.875 | 11832.870395 | 305.004605 | 97.487166 | 97.052322 | 760 |
| oil | L | 10119.525 | 9773.511905 | 346.013095 | 96.580738 | 95.764704 | 630 |
| flour | kg | 17648 | 17193.185455 | 454.814545 | 97.422855 | 97.096552 | 1100 |
| milk | L | 10027.525 | 9712.149194 | 315.375806 | 96.854899 | 96.271766 | 620 |

No expiry waste in either planning solution. Positive expiry case passed in regression tests; cannot claim ThermoReserve reduces waste without a comparative experiment. Expected fulfillment = expected served / expected demand per item. EBCI = probability-weighted mean of daily worst company/SKU service, not an overall fulfillment rate. No mixing kg and L. Hard preparedness costs +4991.560919 QAR (+2.815558%), cash +14531.943238 QAR and daily EBCI −1.322610 pp, but preserves target stock in all leaves.

## Verification residuals
Soft independent replay: max stock/expiry disagreement 7.458709205820924e-10 native units, batch balance 7.457856554538012e-10, cash excess 0, warehouse cap excess 0, shared supplier excess 6.082245818106458e-11 (floating error), terminal slack error 0, modeled cost mismatch 8.003553375601768e-11 QAR. Hard replay: inventory 3.296918293926865e-12, batch balance 3.183231456205249e-12, cash/cap excess 0, supplier excess 2.2737367544323206e-13, terminal 1.1652900866465643e-12, cost mismatch 1.0186340659856796e-10. All below checks' tolerances (inventory/cost equality 1e-4; other physical inequalities 1e-5). Solver matrix residual maxima soft 1.0067748801347374e-9, hard 3.069544618483633e-11; integrality errors below 1e-5. All eight stress paths (24 firm solves) passed solver optimal status and replay; see CSV. No held-out policy evaluations, real data, MATLAB, pooling, CGPO or CVaR optimization executed.
