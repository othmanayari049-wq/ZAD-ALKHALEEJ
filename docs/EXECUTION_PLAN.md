# Execution plan — next step after framework freeze
No software is created in this documentation revision. Prioritize evidence and core solver, not dashboard decoration. Storytelling/presentation responsibilities are deferred to the team's later coordination.

| Gate | Work and deliverable | Acceptance |
|---|---|---|
| G0 | Consolidate master decisions, evidence and protocol | Current commit and issue tracker |
| G1 **STRUCTURAL AUDIT PASSED** | Reproducible five-commodity synthetic instance and data contract: 3 firms, daily demand/stock by SKU, arrivals, prices/costs, storage/expiry, service floors, transfer rights, budget, planning/held-out scenarios, seed | Units consistent, every assumption explicit, no national data inferred, peer-reviewed constraints |
| G2 **NEXT** | Minimal exact LP/MILP: conservation, procurement, lead times, shortages, expiry; independent no-sharing B1 | Hand-solvable tests, solver status, independent feasibility check |
| G3 | Ni'mah and risk-aware adaptive joint model: protected fixed vs conditional release, budget/participation, CVaR and Pareto | Same information/resources; donor protections and trade-off verified |
| G4 | Extend age structure, rolling horizon and candidate CGPO search | Exact baselines, runtime/gap and fail-safe checks |
| G5 | Scientific comparisons, ablation, sensitivity, held-out evaluation and independent MATLAB reduced model | Reproducible outputs, no constraint violations in accepted plans, limitations documented |
| G6 | Application/PoC using actual solver outputs if ready; otherwise honest allowed storyboard | No fabricated outputs; user can see recommendation and rationale |
| G7 | Technical report and business validation | Cited evidence, results/limitations, customer hypothesis and pilot plan |
| G8 | Eight slides, <=2-minute video and submission | Handbook requirements and access checked |

G1 and G2 are prerequisites for credible five-food results. Run Python data/solver/tests first in later implementation; MATLAB independent validation next, then application. Do not spend deadline time on GNN, DRO, blockchain or large-scale CGPO if basic model and submission are unfinished. Prior narrow proof remains historical, not full five-food evidence.

## Deadline risk
Round 1 deadline per handbook: 5 Dec 2026 11:59 PM Qatar time (confirm organizer updates). The full research plan is not a prerequisite for the required proof of concept; use a truthful storyboard/wireframe if full working system is not ready. Reserve time to prepare mandatory submission materials even if experiments are incomplete. Do not claim tomorrow's full implementation is guaranteed. No video, deck, dashboard or new experiments made in this commit.

Parallel work: data/engineering define G1 and G2; commercial lead validates buyers and evidence; domain teammate reviews food safety/logistics and cooperation rules. Team confirms owners. No private data or external outreach without consent.

## G1 completion supplement
[Completion record](G1_DATA_COMPLETION.md) and [canonical benchmark](../data/g1/README.md) contain the generated 420-scenario synthetic dataset, generator, data contract and actual structural audit. Independent domain review remains open; next G2 baseline LP/MILP and feasibility tests. No optimization results yet.

## G2 gate update
G2 synthetic planning-model gate passed: exact independent stochastic MILP, positive lead times, age cohort and FEFO replay, fixed shared supplier quota, pathwise cash, soft terminal + separate hard sensitivity. See [completion](G2_BASELINE_COMPLETION.md) and [model](../g2/README.md). G3 next; compare identical resource/information/terminal conditions, and match CVaR objectives to separate risk and cooperation effects. Independent domain review, holdouts and MATLAB remain open.

## G3 executed update
[G3](G3_COMPLETION.md) restricted planning-tree model completed, eight analytical checks, 22 replay-verified model runs (one time-limited MILP). Full unrestricted activation/age-sensitive transfers and live evaluation remain open. G4 controller and CGPO, G5 held-out validation next.

## G4 update
[G4](G4_COMPLETION.md) research prototype passed physical replay and regression checks. G5 frozen paired evaluation next. Online CVaR/terminal and stronger realized protections remain research tasks; no tuning on evaluation.

## G5 completed at synthetic policy-evaluation level
[G5](G5_COMPLETION.md): full frozen 400 scenarios and independent accounting, paired bootstrap, sensitivity, reduced enumeration. MATLAB pending. G6 application integration next, showing limitations and actual solver outputs. Do not tune on consumed holdout.

## G6/G7 delivery
[G6](../g6/COMPLETION.md) local research PoC, 450 new audited network-days. [G7](G7_COMPLETION.md) full research working paper and draft competition assets. Original G6 source + G5 evidence JSON and G7 manuscript/figures are committed. G8 final roster, narration, permissions and submission pending. Round 2 target: authorized data, risk-aware adaptive model, stronger realized participant protection and pilot-ready prototype. Phase 3 real-life testing/MVP per handbook.
