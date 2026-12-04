# G4 executed numerical snapshot
Synthetic development only. All 60 runs replayed without optimizer; 1800 network-days, 5400 firm-days, 600 projected guard records. Max saved value difference 0.0, zero fallback in final suite; injected failure fallback tested. 7/7 tests. No evaluation files read.

| Weighted planning metric | Online no-share | Physical cooperation | Guarded cooperation |
|---|---:|---:|---:|
| Modeled cost QAR |196060.223762|194885.889186|194868.995222|
| Cash QAR |152818.059812|155175.617504|155307.361210|
| Daily EBCI % |84.323185|87.474368|87.493386|
| CVaR90 normalized horizon shortage % |40.013593|40.030334|40.030334|

Guarded: cost -1191.228541 QAR (-0.6076%), EBCI +3.170200 pp, cash +2489.301398 QAR, CVaR +0.016741 pp. Stress cases excluded from probability-weighted metrics. CVaR is evaluated, not optimized in G4. Five of 20 paths higher cost, capped realized settlement feasible in 15/20, all company-SKU cumulative service no-worse in 4/20, for both cooperation variants. No global pathwise participation guarantee. P04 cost saving 5872.86 QAR, daily EBCI +5.46 pp; P12 cost increase 140.415 QAR, EBCI +1.108 pp. S02/S05/S06/S07 same across all policies. No direct comparison to offline G2/G3 objectives.

| Portfolio search (5 snapshots) | Calls | Total wall s | Max gap |
|---|---:|---:|---:|
|Exact|130|2.948982|0|
|Greedy|65|1.436277|0|
|Beam2|90|1.987463|0|
|CGPO2|106|2.328979|0|

All 5 snapshots each method attained exact enumerated objective. CGPO 18.46% fewer calls than exact, 63.08% more than greedy; not superior at this scale. Constructed pair synergy test: exact/CGPO 90, greedy 95. Higher-order counterexample exact 80, CGPO 95. Toy tests, not operational results. Full detailed outcomes in ZIP shared in conversation and reproducible by source. No real-world savings, tail risk improvement or CGPO superiority established.
