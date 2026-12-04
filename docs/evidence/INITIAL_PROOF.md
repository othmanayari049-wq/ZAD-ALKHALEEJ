# Earlier initial numerical proof — historical record
This is the earlier reported Python/HiGHS single-period synthetic proof, not a newly executed experiment, not a five-commodity result, and not independently reverified in this documentation update. Original ZIP name: ZAD_ACAFCO_Initial_Proof.zip (shared in prior conversation). It is not uploaded here because the current request is documentation only. Future reproduction: pilot.py and adaptive.py, requirements.txt, results.json/adaptive_results.json in the original package; check original before citing figures.

Three fictional distributors, one commodity in kg, four assumed scenarios, common QAR 3,000 cash ceiling, CVaR alpha 0.75, illustrative donor safeguards and compensation. Prior reported initial stock A 1200, B 600, C 1100 kg. Prior reported scenario demand totals 2800/3500/2950/4000 kg, order arrival fractions 90/55/75/25%; verify exact original configuration and weights before using.

| Policy | Expected demand fulfillment | Expected shortage kg | Expected modeled cost QAR | Individual protections |
|---|---:|---:|---:|---|
| Optimized no sharing | 85.70% | 455.34 | 9,026.98 | Reference |
| Fixed pooling | 92.62% | 235.07 | 6,713.15 | No |
| Protected fixed pooling | 85.70% | 455.34 | 9,026.98 | Yes |
| Adaptive pooling | 92.62% | 235.07 | 6,619.77 | No |
| Protected adaptive pooling | 92.62% | 235.07 | 6,619.77 | Yes |

Earlier reported protected adaptive vs no sharing: shortage reduction (455.34−235.07)/455.34 ≈48.38%; modeled cost reduction (9026.98−6619.77)/9026.98 ≈26.67%; service +6.92 percentage points; CVaR 833.86→704.57 kg (~15.51% decrease). Cash spending increased QAR 1,954.55→2,906.63; total modeled cost included assumed shortage penalties. No observed savings. Reported localized-demand scenario transfers A→B 200 kg and C→B 200 kg; verify against original output.

The finding worth testing: strict protection with fixed advance transfers can prevent sharing, while conditional adaptive release after observation may retain benefits. No universal guarantee; one-period model excludes realistic multi-period lead times, aging, calibrated probabilities and real business contracts. No claim of full ACAFCO, CGPO speed, five-food performance or live twin. Earlier proposed one-commodity toy example (2,900 kg total, demand 2,800 kg, shortages 400 kg without transfers and 0 with feasible transfers) is illustrative arithmetic, not this solver result.
