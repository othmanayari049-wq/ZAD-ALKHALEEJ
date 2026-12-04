# CGPO 2.0 — candidate complementarity-guided portfolio search
**Not yet implemented or proven novel.** The problem is that recovery capabilities can be complementary, redundant or conflicting under a shared budget. Reserves can bridge the time before a backup supplier arrives; eligible Ni'mah stock can bridge local deficits. Two suppliers may compete for identical storage/budget.

## Value function
Define V(S;B) by solving the underlying ACAFCO model with exactly the allowed capability set S, common budget B, same initial state and uncertainty and a fixed value definition (e.g. maximize continuity subject to cost/risk limits, then tie-break cost). Capability sets are permissions, not mandatory activation; infeasible values are flagged, not assigned arbitrary gains.

```math
\Gamma_{ij}(S;B)=V(S\cup\{i,j\};B)-V(S\cup\{i\};B)-V(S\cup\{j\};B)+V(S;B)
```
Positive conditional interaction means joint value exceeds summed individual marginal gains in that model; negative means redundancy/conflict. This finite difference is established mathematics, not novelty alone. Its magnitude depends on S, budget, objective and scenarios. Pairwise scores can miss triples or larger synergies; no submodularity or approximation guarantee assumed.

## Proposed algorithm
1. Compile authorized options and mandatory commitments, determine feasible base S.
2. Evaluate individual marginal values under consistent ACAFCO model; memoize with state/scenario/budget/objective version.
3. Evaluate selected pair interactions and prioritize promising pairs with actual joint marginal value and incremental resource cost. Handle zero cost without dividing by zero.
4. Expand candidate portfolios within activation/budget limits; re-evaluate conditional scores as S changes.
5. Check higher-order combinations and use bounded beam/local search (swap, add, remove).
6. Verify candidate feasibility using independent constraints; retain nondominated alternatives.
7. Reuse valid cache/warm starts only when model/state permits; valid dominance screening only, no pruning solely on negative pair score.
8. Compare exact enumeration for small instances and solver bounds; return status, runtime, gap, portfolio and explanation.

## Experiments
Compare greedy single-action, ordinary beam/local search, exact MILP, enumeration and applicable evolutionary search under same objective, budget, information and compute limit. Count actual solver calls and total wall time including interaction computation; report quality gap and feasibility. Test sparse/dense interactions and higher-order cases. Cache invalidation for updated observations is mandatory. For small problems an ordinary MILP may be faster; remove or limit CGPO if it adds no measured value. Potential large-scale decomposition later. No algorithmic superiority until benchmarks.
