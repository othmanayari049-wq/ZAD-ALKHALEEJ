# Scientific validation and reproducibility plan — future
This update creates no new software or experiments. Earlier proof is recorded separately in [INITIAL_PROOF](evidence/INITIAL_PROOF.md). No five-commodity results yet.

## Proposed initial full experiment
Three fictional companies, five commodities (rice, sugar, oil, flour, milk; shelf-stable milk SKU assumption), 30-day illustrative horizon (team can refine), distinct units, realistic authorized recovery options, explicit synthetic inputs. Normal, temporary/prolonged interruption, local demand surge, unequal inventory, correlated all-company shortage, capacity stress and combined conditions. Planning scenarios separated from held-out scenarios and seeds. Fixed budgets, initial stocks, pipeline, capacity, constraints and information availability across policies; compare network vs per-company resource accounting and disclose differences. No future leakage. Use same objectives and cost definitions when comparing optimization algorithms. Report failed and infeasible cases as well as successes.

| Baseline | Purpose |
|---|---|
| B0 reorder-point/safety-stock | conventional policy |
| B1 independently optimized no sharing | strong individual benchmark |
| B2 standard stochastic inventory optimization | compare uncertainty treatment |
| B3 fixed pooling (protected/unprotected variants) | compare fixed vs adaptive |
| B4 adaptive pooling (protected/unprotected variants) | isolate protection effect |
| B5 standard joint robust multi-objective optimization | competent integrated benchmark |
| B6 protected adaptive cooperation without CGPO | isolate search |
| ZAD full | risk-aware protected joint recovery + candidate CGPO |

## Experiment matrix
E01 over/understock vs B0/B1; E02 cooperation benefit; E03 fixed vs conditional adaptive; E04 individual protection and compensation; E05 CVaR vs expected-loss policy; E06 expiry-aware vs ordinary handling at equal safety; E07 CGPO runtime/optimality gap vs exact/greedy/beam/local search and appropriate NSGA-II/III; E08 held-out scenario generalization; E09 market-wide shortage and infeasibility; E10 economic adoption sensitivity. Also test continuity–cost–complexity frontier, higher-order complementarity, event-triggered adaptive vs static, stability, no disruption, zero budget/stock, delayed/failed transfers, expiration, invalid input, pipeline and terminal stocks.

## Metrics
- Expected fulfillment and item/group/time EBCI, worst-period and cumulative fulfillment, duration of shortages and recovery time to defined threshold.
- Item-level unfulfilled demand, excess stock and expired inventory in native units; normalized ratios only with explicit denominator. Waste != all excess.
- Expected total modeled cost and cash expense separately, cost breakdown, CVaR/worst-case shortage, risk threshold and scenario weights.
- Donor reserve/service compliance and individual cost/risk after modeled compensation; compensation balances.
- Runtime, solver calls, optimality gap/bounds, feasibility and constraint violations; report hardware/software/version.
- Ambient storage costs/energy only where measured or labeled assumptions.

Compare uncertainty via paired held-out draws and multiple seeds, confidence intervals when justified; conduct sensitivity to demand, lead time, budget, capacity, shortage penalties, service floor, shelf life, correlated shocks, sharing rights and scenario weights. Ablate CGPO, CVaR, pooling, donor safeguards, age modeling and adaptation individually. Report whether trade-off is dominated; no cherry-picked best results. Independent MATLAB reduced problem should use separate formulation and compare objective, feasibility and decisions within documented tolerance; do not merely plot Python output.

## Reproduction and verification gates
Versioned data/schema/config, code commit, solver version, seeds, assumptions, output CSV/JSON, figures, test assertions and known limitations. Verify inventory/transfer conservation including in-transit, capacity, expiry, nonnegativity, lead time, budget, service/participation, terminal inventory, nonanticipativity, solver infeasibility. Human approvals in operational workflow. Future dashboard must consume actual solver outputs and visibly distinguish mock data. Research report describes methods and limitations; no real-world effect claims without operational validation.

## Expected failure modes
Correlated shortages, excessive protection preventing transfers, poor forecast calibration, high transport/handling costs, expiry during transit, insufficient data, optimizer slow/infeasible, participation refusal. Report these as useful findings, not hide them.

## Selected final protocol
Use [MATHEMATICAL_PROTOCOL](MATHEMATICAL_PROTOCOL.md) for method selection and test gates, [EXECUTION_PLAN](EXECUTION_PLAN.md) for implementation order. Prior proof not a five-food result. No new tests executed in this update.

## G2 actual verification
[Results](../g2/results/SUMMARY.md) and [tests](../g2/test_log.txt): 12 planning paths, 274 observation nodes, 3/3 solver optimal status, independent batch/pipeline and financial replay. 5/5 hand-checks, 8/8 offline stress diagnostics, separate hard terminal sensitivity. No Ni'mah comparison, held-out online test or MATLAB validation yet.

## G3 actual evidence
[Results](../g3/results/SUMMARY.md): matched cost and CVaR no-share/cooperation, soft/hard terminal variants, sampled epsilon frontier, zero rights and analytical tests. 22 verified runs, one time-limited. In-sample synthetic evidence only; risk-only and cooperative contributions isolated. Holdouts untouched.

## G4 development evidence
[Results](../g4/results/SUMMARY.md) and [policy freeze](../g4/POLICY_FREEZE.json). No holdout results yet. Report failed realized participation and tail-risk outcomes; no CGPO superiority claim.

## G5 actual held-out results
[Summary](../g5/results/SUMMARY.md) and [reproduction](../g5/README.md): full 400 synthetic paths, 1200 runs, independent ledger 36000 network-days, 800 settlement checks, paired bootstrap, 12 sensitivity configurations. MATLAB script not executed. Average gains do not establish tail or realized participation improvement guarantees.

## G6/G7 validation status
[G6 integration](../g6/COMPLETION.md) audited 450 additional demonstration network-days, separate from G5 evaluation. G7 manuscript uses actual prior results, no new experiments or altered policy. [Manuscript](G7_MANUSCRIPT.md) documents limitations and reproduction. MATLAB unexecuted, no real operational validation.
