# ACAFCO 2.0 — mathematical specification (proposed)
Adaptive Complementarity-Aware Food Continuity Optimization. A risk-aware multi-period, multi-commodity, multi-company model. Five commodities: rice, sugar, cooking oil, flour and milk. Milk modeled initially as selected unopened shelf-stable SKU. This is a specification, not an implemented five-product model.

## Sets, variables and information
- i,j: companies; k: commodity/SKU; a: remaining shelf-life class or batch; t: day/decision period; s: scenario; g: authorized customer group; m: supplier; h: recovery capability.
- Inputs: demand D, existing stock, committed order pipeline, stochastic arrivals and prices, lead time, shelf-life and storage conditions, capacity, approved suppliers/options, budget, service floors, transfer rights and donor protections. Probabilities are assumptions unless calibrated.
- Decisions: order quantity x(i,m,k,t), activation z(h,t) binary, reserve target r(i,k,t), transfer y(i,j,k,a,t), fulfilled demand q(i,k,g,a,t), disposal/expiry w(i,k,a,t), ending stock I(i,k,a,t), possible compensation b(i). Decisions can depend on observed scenario history, not unknown future.
- Track pending orders/shipments/transfer-in-transit separately. Specify event order (observe, receive, release, fulfill, age) to avoid counting one batch twice. Lead times may vary by scenario. In a delayed-transfer model, subtract at dispatch, add at actual arrival if eligible; no teleportation or same-period use unless explicitly justified.
- Only contractual, food-safe, authorized quantities enter decision set. Reserve target is a protection constraint/policy, not a separate supply source.

## State and conservation
Aggregated illustrative equation:
```math
I_{t+1}=I_t+A_t+R_t^{in}-R_t^{out}-Q_t-W_t
```
Batch transition: eligible remaining stock after sales, dispatches, disposal and receipts moves from shelf-life class a to a-1 at the period boundary; expired residual is recorded as waste and never fulfilled. Each arrival inherits remaining life, including in-transit aging. Check per-company and network-wide balances including in-transit inventory. Lost sales versus backorders must be defined, not silently mixed. Preserve nonnegative inventory and prohibit demand fulfillment above demand.

## Objectives and trade-offs
```math
\min_{x\in\mathcal X}(\mathbb E[C(x,\xi)],\operatorname{CVaR}_{\alpha}(U(x,\xi)),\mathbb E[W(x,\xi)],\mathbb E[T(x,\xi)])
```
C includes purchasing, storage/holding, logistics, activation, transfers, disposal, and explicitly modeled shortage economic loss. Report procurement/transfer cash expenditure separately from modeled opportunity cost/shortage penalties; avoid double counting lost margin and lost revenue. W and U require per-commodity units or defined normalization. T = time to specified service threshold for a specified consecutive period; censored if not reached. Fairness, safety and protected service are constraints and indicators. Energy as appropriate ambient storage cost/indicator, not a new frozen chain. No guaranteed food retail price or profitability.

Tail risk:
```math
\operatorname{CVaR}_\alpha(L)=\min_\eta\left(\eta+\frac{1}{1-\alpha}\sum_s p_s\max(L_s-\eta,0)\right)
```
Introduce auxiliary u_s >= L_s-eta, u_s >=0 for linear scenario formulation. Define alpha and probabilities before experiments. CVaR is an upper-tail loss measure, not a guarantee. Finite-scenario optimization first; Wasserstein/moment DRO only with justified ambiguity radius and data. Never imply synthetic probabilities are observed frequencies.

Epsilon-constraint: minimize expected cost subject to CVaR(U) <= epsilon, minimum service and waste bounds; sweep thresholds, remove dominated results, use lexicographic tie-breaking. Infeasible targets explicitly reported. Pareto trade-offs are efficient alternatives, not a universal optimum. A one-dimensional curve is only a projection of multi-objective results.

## Constraints
| Constraint | Reason |
|---|---|
| Inventory and shipment/transfer balance | No duplication/creation |
| Lead times and availability | No early arrival |
| Capacity by compatible unit/volume and warehouse | No unrealistic overstock |
| Demand fulfillment | No oversupply counted as service |
| Budget including activation and modeled operational cash commitments | Real resource ceiling |
| Batch age, expiry, permitted conditions, FEFO eligibility | Safety and avoidable waste |
| Authorized supplier and transfer limits | Contractual feasibility |
| Protected reserve and donor service floor | Prevent unsafe contribution |
| Individual rationality and compensation settlement | Commercial participation |
| Nonanticipativity for identical observed histories | No future information leakage |
| Terminal inventory / committed pipeline target or valuation | Prevent artificial end-of-horizon depletion |
| Decision stability and cancellation limits | Avoid excessive order churn |
| Human authorization | No automatic execution |

If hard constraints are infeasible, report why. Safety/eligibility cannot be relaxed to achieve service. If service cannot be met, report shortage; approved soft service targets may have explicit slacks and penalties.

## Essential Basket Continuity (EBCI)
```math
EBCI_{s,t}=100\min_{k,g:D_{k,g,s,t}>0}\min(1,Q_{k,g,s,t}/D_{k,g,s,t})
```
For example rice 100%, sugar 100%, oil 95%, flour 60%, milk 90% yields 89% simple five-item average and 60% EBCI. This is illustrative arithmetic, not a solver result. Define treatment of zero demand; no ratio if every pair has zero demand. Report daily minimum, cumulative item-specific service, worst period, shortage duration and average normalized fulfillment. Not a nutritional adequacy index. Do not add litres to kilograms or infer substitution across these foods. Consider worst-case / CVaR of normalized deficits and sensitivity to group granularity.

## Continuity–cost–complexity frontier
F(B,K) = maximum achievable continuity for budget B and at most K activated/prepared recovery options. Include activation/operational complexity costs. Sweep B,K, report infeasible targets and marginal cost of improved service. Same resource definitions for all comparisons. Older continuity-first lexicographic objective remains a benchmark, not the sole product objective.

## Algorithm choices
MILP/LP (HiGHS) first; epsilon-constraint, finite scenarios and CVaR; rolling horizon/MPC. CGPO candidate heuristic is separate ([CGPO](CGPO.md)). Compare exact enumeration, greedy, beam/local search and standard joint robust models. Later: Wasserstein DRO, Benders/column-and-constraint generation, NSGA-II/III where appropriate, data-driven DFL and GNN. Do not add DRL merely for novelty. Use time limits, solver status, primal/dual bounds and tolerance when reporting optimum. Independent MATLAB verification of a reduced formulation is planned, not implemented.
