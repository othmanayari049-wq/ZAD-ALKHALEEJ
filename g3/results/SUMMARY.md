# G3 executed numerical snapshot
Synthetic G1 12-path 30-day tree, 3 firms, 5 foods. Fixed G2 activation and reserve-safe offer windows. All 20 restricted LP runs optimal to solver tolerance; extra no-sharing LP optimal, one conditional reserve MILP time-limited, 22/22 replay verified. No held-out or real-world results.

| Terminal | Model | Expected economic cost QAR | CVaR90 normalized shortage % | Expected daily EBCI % |
|---|---|---:|---:|---:|
| Soft | B1 | 177284.9374 | 23.63598 | 96.54430 |
| Soft | Ni'mah cost | 177024.7493 | 23.61178 | 96.57947 |
| Soft | B1 CVaR | 177783.0679 | 18.74147 | 96.70215 |
| Soft | Ni'mah CVaR | 177474.6357 | 18.54528 | 96.73733 |
| Hard | B1 | 182276.4983 | 26.62838 | 95.22169 |
| Hard | Ni'mah cost | 181986.0821 | 26.62838 | 95.89352 |
| Hard | B1 CVaR | 182750.8676 | 20.69519 | 95.38993 |
| Hard | Ni'mah CVaR | 182423.8448 | 20.51691 | 96.06176 |

Soft sharing cost reduction 260.1881 (0.14676%) and matched risk-aware 308.4322 (0.17349%); risk-aware incremental tail reduction 1.04686%. CVaR alone reduces risk 20.7079% for 498.1305 more modeled cost. Hard sharing savings 290.4162 (0.15933%) / 327.0228 (0.17894%); incremental tail reduction 0.86143%, daily EBCI +0.67183 percentage points. Worst daily EBCI remains zero in severe paths. No positive planning waste; cannot claim waste reduction.

Soft CVaR cooperation expected transfer by SKU: rice 182.4335 kg, sugar 56.9755 kg, oil 43.7262 L, flour 59.8536 kg, milk 51.6944 L. Expected net modeled savings A approximately zero, B 262.0883, C 46.3439; expected gross settlement 1456.3044 QAR, maximum absolute realized firm settlement 9993.3094. No guaranteed strictly positive gain to A or real settlement. Hard target preserved, cash 168055.6292 vs matched no-share 167970.2581; modeled economic savings not cash savings.

## Sampled cost-risk trade-offs (same cost-only participation reference)
| Soft cost QAR | CVaR % | Hard cost QAR | CVaR % |
|---:|---:|---:|---:|
|177024.7493|23.61178|181986.0821|26.62838|
|177025.872|23.58640|181986.284|26.51723|
|177027.729|23.56102|181986.679|26.40608|
|177030.578|23.53564|181987.447|26.29493|
|177038.081|23.51026|181990.686|26.18378|

All 22 replay accepted. Soft matched CVaR sharing: 1080 firm-days, max network conservation error 1.46e-11 native units, reserve deficit 3.41e-13, daily service deficit 1.00e-7, financial excess 7.28e-11 QAR, cash excess 0. Hard counterpart: 6.49e-9, 3.98e-13, 1.00e-7, 6.55e-11, cash 0. Below 2e-4 numerical tolerance. 6 analytical integrated cases and two weighted-tail/minimal settlement checks passed. Both zero-rights models reproduce baseline objective.

## Broader conditional reserve model
Soft model, fixed activations, long-life eligibility, daily service and scenario IR. 45601 variables, 36588 rows, 3930 binaries. Status 1 time limit, 12.16 seconds, replay verified incumbent 177117.1819 QAR, lower bound 177001.2193. Restricted solution 177024.7493 is a better known feasible cost from a subset of this formulation, subject to numerical tolerance. Combined bound gap <=23.5300 QAR (~0.01330%); not an unrestricted optimality claim. No unrestricted supplier activation or old-lot transfer optimization.

Detailed per-path settlement, lot transfer and inventory trajectories included in ZIP shared in chat. All outcomes synthetic; additional commercial constraints/transaction costs can erase small gains. G4 online policy, G5 independent and held-out testing necessary.
