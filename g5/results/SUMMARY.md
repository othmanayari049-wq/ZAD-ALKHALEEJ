# G5 actual full held-out results — 5 December 2026
G4-MPC-1.0 unchanged; 400 complete paired paths, 1200 policy runs, 36000 network-days, all replayed by independently written ledger without production engine imports. No exceptions or fallback. All 800 settlement feasibility checks passed; 12000 projected guard records verified.

| Metric | No share | Physical | Guarded |
|---|---:|---:|---:|
| Modeled cost QAR |196596.282686|195900.493617|195900.244581|
| Cash QAR |149690.118066|150886.790822|150964.501995|
| Daily EBCI % |83.334074|85.590565|85.667250|
| Normalized horizon shortage % |8.861131|8.431891|8.414419|
| CVaR90 % |37.464926|37.688648|37.673533|
| CVaR95 % |47.350373|47.519279|47.511990|

Guarded minus no share (10000 paired bootstrap resamples, 95% percentile CI):
| Outcome | Mean delta | CI |
|---|---:|---|
| Cost QAR |-696.038104|[-852.912863,-548.638470]|
| Cash QAR |1274.383929|[1072.519779,1476.199311]|
| Daily EBCI pp |2.333177|[2.098638,2.577649]|
| Shortage pp |-0.446712|[-0.519429,-0.374945]|
| CVaR90 pp |0.208608|[0.105964,0.319695]|

Cost reduction 0.354%; relative shortage reduction 5.041%; cash increase 0.851%. Cost lower in 272/400, higher 128; EBCI better in 388/400, worse 7, tied 5; shortage lower 316, higher 84. Guarded CVaR worsens; 202/400 guarded paths have at least one zero worst-service day vs 242/400 no-share. No positive expiry across all evaluated paths, no waste reduction established.

| Family | n | Cost saving QAR | EBCI gain pp | Normalized shortage delta pp |
|---|---:|---:|---:|---:|
| demand surge |65|311.04|2.1492|-0.53886|
| local B |67|3360.05|5.8128|-1.61941|
| market wide |38|-164.25|1.0463|0.09926|
| normal |92|518.70|1.7940|-0.26693|
| prolonged |66|-161.54|1.0726|0.16828|
| temporary |72|31.35|1.7849|-0.35388|

| Commodity | unit | No-share mean shortage | Guarded mean shortage | No-share fill % | Guarded fill % | Guarded mean transferred |
|---|---|---:|---:|---:|---:|---:|
|rice|kg|1760.7939|1656.0402|91.0978|91.6274|350.3468|
|sugar|kg|887.7592|823.7670|92.6865|93.2137|315.2871|
|oil|L|1212.8069|1167.6090|88.0053|88.4523|127.5737|
|flour|kg|1400.8845|1333.9056|92.0866|92.4650|224.4588|
|milk|L|905.8371|858.4253|90.9943|91.4657|180.7047|

## Realized protection (400 paths)
Physical/guarded: financial settlement feasible 272/272, all 15 company-SKU horizon service no worse 14/22, both 11/20. Guarded proportions: 68% financial (95% CI 63.5–72.5), 5.5% all service (3.25–7.75), 5% both (3–7.25). Guarded conditional mean gross compensation QAR 2603.0750, maximum absolute firm settlement QAR 5301.7777. Projected guard does not guarantee realized protection. Company A/B/C mean modeled cost before compensation guarded QAR 62640.76/72475.86/60783.63 vs no-share 62363.38/75411.33/58821.58. All five SKU service protected within A/B/C on 113/279/46 paths respectively.

## Guard ablation: guarded minus physical
Cost delta -0.2490 QAR CI [-6.5721,6.5499]; cash +77.7112 [44.0371,115.4268]; EBCI +0.076685 pp [0.042898,0.112081]; normalized shortage -0.017472 pp [-0.025718,-0.010098]. Guard modest incremental continuity improvement, no resolved economic advantage. CGPO separate G4 benchmark, not online ablation.

## Sensitivity: 12 development pairs
See sensitivity.csv. All improve EBCI vs matched no-share; several increase cost including all four P12 settings. No tuning on holdout.
Independent ledger PASS 1200/1200, 36000 days; zero discrepancies. Independent settlement interval check 800/800; seven reduced arithmetic fixtures passed. MATLAB script unexecuted (no runtime). No claim of generalization beyond synthetic law, deployment readiness, waste reduction, or all-company guarantee. Results now consumed; new policy versions need fresh holdouts.
