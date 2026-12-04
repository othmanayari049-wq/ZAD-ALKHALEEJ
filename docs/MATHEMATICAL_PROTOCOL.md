# Selected mathematical validation protocol — frozen direction
Status: design, not completed five-commodity experiments. Read [ACAFCO](ACAFCO.md), [CGPO](CGPO.md), [Ni'mah](NIMAH.md), [validation](VALIDATION.md).

## Primary method
Multi-period multi-company five-commodity scenario-based LP/MILP, with procurement/activation, age-structured stocks, delayed arrivals and transfers, demand fulfillment and protected reserve and participation. Discrete activations make the full model mixed-integer; do not artificially discretize continuous quantities. CVaR for normalized shortage loss, expected economic cost, expiry waste and recovery time. Epsilon-constraint sweep with lexicographic tie breaking and nondominance filtering. Rolling horizon uses only observed history and preserves commitments; no perfect-information comparator as operational baseline.

Priority: safety and authorization; physical feasibility; individual reserve/service/participation; budget/commitments; objective trade-offs. All designated hard constraints must pass; if incompatible, report infeasibility, do not silently relax safety or authorization. Define allowable soft service targets explicitly. Report cash and economic cost separately. Compensation does not substitute for donor service. Exact scenario-conditional no-cooperation reference policy for participant tests; state whether guarantee is scenario-specific, expected or risk-based. No claims outside the modeled uncertainty.

## Method choices
Primary: stochastic LP/MILP (HiGHS), finite scenarios, CVaR, epsilon constraints, rolling horizon/MPC and individual rationality. Candidate: CGPO compared with exact MILP/enumeration and greedy/beam/local search; report full wall time, calls and gap. Later calibrated Wasserstein DRO, decomposition, NSGA-II/III when appropriate, decision-focused learning with sufficient data. No unnecessary blockchain or DRL.

## Pre-register test design before coding/tuning
Start with 3 fictional firms, 5 foods and a proposed 30-day horizon; scale later. Each product in native units; explicit shelf-life and in-transit state. Specify observed event order, lead times, baseline resources, budget type, terminal conditions, cost/shortage coefficients, probability weights and service target. Synthetic assumptions and uncertainty disclosed. Planning scenarios separate from held-out draws/seeds; use paired scenarios across policies. Normal, local, prolonged and market-wide shocks and no-benefit/failure cases. For 95% CVaR on 20 equally weighted samples only one observation occupies the upper 5% tail: use sufficiently many independent evaluation draws, justify sample sizes and report uncertainty. Pilot small enough for exact verification first; not a promise of runtime or outcome.

| Policy | Comparison |
|---|---|
| B0 | Reorder point / safety stock |
| B1 | Independently optimized no sharing |
| B2 | Stochastic independent inventory optimization |
| B3 | Fixed pooling, protected and unprotected variants |
| B4 | Adaptive pooling, including unprotected |
| B5 | Standard joint robust/multi-objective optimization |
| B6 | Protected adaptive cooperation without CGPO |
| ZAD | Full ACAFCO plus candidate CGPO |

Match information, constraints (except explicit ablated mechanism), initial state, resources, budget, objective and evaluation conditions. Avoid comparing different optimization formulations as algorithm-speed claims. Test E01–E10 from VALIDATION. All safety/conservation/budget/authorization and modeled participation checks must pass for accepted plans. Report service, normalized deficits/EBCI, item-level shortage/excess/expiry, CVaR, recovery, modeled cost/cash, individual outcomes and runtime/gap. Higher service at higher expense may be nondominated; no need to win every metric. Report negative/infeasible cases.

## Verification gates
1. Review units, mathematical definitions, time indexing, decision-information structure.
2. Hand-solvable reduced instances, exact LP/MILP and enumeration; independent constraint checker.
3. Independently formulate reduced MATLAB instance and compare objective/feasibility and applicable decisions within documented tolerances (alternate optima possible).
4. Comparative paired held-out evaluation, ablations (pooling, protections, adaptivity, risk, age, CGPO, optional AI), sensitivity, scaling and uncertainty.
5. Record commit/config/seed/scenario/solver versions/status/bounds/runtime, results and limitations. No claims of real-world improvement until authorized operational validation.

## Supporting references
[Rockafellar & Uryasev (2000), CVaR](https://doi.org/10.21314/jor.2000.038) (publisher abstract confirms optimization formulation); [Grahovac & Chakravarty (2001), inventory sharing](https://doi.org/10.1287/mnsc.47.4.579.9826); [Nozari & Yordanova (2026), cognitive supply-chain digital twin](https://doi.org/10.1007/s10287-026-00570-9) (published June 1, abstract supports multi-objective twin precedent; full text restricted). Earlier partial-pooling study [PII S0925527319302324](https://www.sciencedirect.com/science/article/pii/S0925527319302324) is a reference lead; could not reopen publisher page in this update. See REFERENCES for earlier sources. Full systematic review pending.

## Canonical G1 data
Use [data/g1](../data/g1/README.md) and [data contract](../data/g1/DATA_CONTRACT.md). Fixed 12 planning, 400 separate held-out and 8 stress scenarios. Freeze policy before held-out evaluation. Shared supplier capacity must be enforced fairly across independent and cooperative baselines; independent benchmark may need predefined quotas or an exogenous allocation mechanism, not three independent claims on the same stock. G1 validates input structure, not solver outcomes.

## Executed B1 reference
See [G2 completion](G2_BASELINE_COMPLETION.md) and [results](../g2/results/SUMMARY.md). Fixed supplier quotas proportional to reference demand. Soft terminal original target is missed (penalty too low), separate hard target solved; G3 comparisons must use matching variant and fixed quota/knowledge, and matched no-sharing CVaR objective if testing risk. Stress paths are offline oracle diagnostics, not held-out operational evaluation.
