# Research and mathematical plan

**ACAFCO** — Adaptive Complementarity-Aware Food Continuity Optimization. Proposed research formulation, not established global novelty.

## Research directions

| ID | Question | Initial status |
|---|---|---|
| G1 | Does joint selection of recovery capabilities improve continuity relative to independent selection? | Core experiment |
| G2 | Does a worst-served commodity/group metric reveal shortages hidden by averages? | Core metric |
| G3 | What budget and maximum number of options achieve a continuity target? | Core frontier |
| G4 | What benefit does sequential re-optimization deliver under equal information? | Core experiment |
| G5 | How do storage costs, shelf life and energy interact with reserve planning? | Ambient pilot; thermal extension |
| G6 | Can voluntary GCC coordination improve continuity without worsening participant outcomes? | Future research |

## Formulation

Define commodities i, groups g, times t and scenarios s. Supply q, demand d, stock I, arrivals A and expiry w use commodity-specific units. Inventory conservation: I(t) = I(t-1) + A(t) - q(t) - w(t), with procurement and transfers represented once, nonnegative stock and valid lead times.

EBCI(s) = 100 × min over positive-demand commodity/group pairs of min(1, cumulative supplied / cumulative required). Also measure daily and worst-period fulfillment and interruption duration; cumulative ratios may conceal shortfalls.

Maximize z, the worst-case EBCI fraction, with 0 ≤ z ≤ 1. Then minimize total modeled cost at optimal z. Reserve decisions are scenario-independent before information arrives; later actions use only observed history (nonanticipativity). Budget must include preparedness and recovery costs; enforce storage, capacities, food safety, eligibility and feasibility.

Complementarity: Gamma(i,j;S,B) = V(S∪{i,j};B) − V(S∪{i};B) − V(S∪{j};B) + V(S;B), with identical total budget and other assumptions. Positive values indicate modeled complementary effects. This finite difference is not new mathematics. CGPO is a proposed interaction-aware search heuristic; compare against exact enumeration or solver bounds before claiming effectiveness.

Continuity–complexity frontier F(B,K): best worst-case fulfillment with budget B and at most K approved recovery capabilities. Plot sensitivity; include cost of activation and operational constraints.

## Evaluation protocol

- E1: fixed reserve/contingency policy.
- E2: independently ranked greedy selection, feasible under the same constraints.
- E3: exact joint portfolio optimization (small cases).
- E4: adaptive versus static using equal information availability.
- E5: complementarity heuristic versus greedy and exact search; report optimality gap/runtime.
- E6: budget, capacity, expiry, delay, duration and demand sensitivity.
- E7: held-out scenarios, infeasibility checks, reproducibility and honest negative results.

Report per-commodity fulfillment, EBCI, daily service, total cost, unmet demand by unit, time to restore a specified service level, minimum group fulfillment and runtime. No actual results claimed until experiments run.

## Literature benchmarks from mentor brief

- [Hassna et al. (2025), Qatar food import resilience](https://doi.org/10.3390/su17052025).
- [HBKU SECURE](https://elmi.hbku.edu.qa/en/projects/secure-development-of-sustainable-and-resilient-food-systems-in-q/).
- [HBKU IoT-enabled smart food supply chain](https://elmi.hbku.edu.qa/en/projects/iot-enabled-smart-food-supply-chain-strengthening-food-security-b/).
- [Hanasusanto, Kuhn & Wiesemann (2015), K-adaptability](https://doi.org/10.1287/opre.2015.1392).
- [Energy implications of lot sizing (2020)](https://doi.org/10.3390/en13071739).

A systematic review and operational validation are required. Do not claim first-ever digital twin, first robust optimizer or measured real-world impact.
