# Six-layer architecture — five-commodity master design
Rice · Sugar · Cooking oil · Wheat flour · Milk (initially proposed shelf-stable SKU).

```mermaid
flowchart TD
 X["External environment: geopolitical uncertainty, demand, suppliers, costs"] --> A["01 Probabilistic Food & Risk Intelligence"]
 A --> B["02 Age-Structured Multilayer Digital Twin"]
 B --> C["03 Geopolitical Scenario Laboratory"]
 C --> D["04 ACAFCO 2.0 Scientific Engine"]
 D --> E["05 Adaptive Recovery Controller"]
 E --> F["06 Explainable Decision Intelligence"]
 F --> H["Human authorization and external execution"]
 H --> O["Observed outcomes"]
 O --> B
 A --- A1["Demand / supplier / market / inventory / provenance"]
 B --- B1["Procurement / transportation / clearance / inventory / storage / distribution / demand"]
 D --- D1["Recovery Portfolio Compiler / CGPO / Ni'mah"]
 D --- D2["Smart Reserves / ThermoReserve / EBCI"]
 D --- D3["CVaR / Pareto / continuity-complexity frontier"]
```

| Layer | Inputs | Process and outputs | Keep / upgrade / avoid |
|---|---|---|---|
| L1 Intelligence | demand, stock, supplier and price history, delivery observations, verified external events | validated state and probabilistic inputs; missingness, provenance, forecast calibration | Keep data intelligence; upgrade decision-focused uncertainty; avoid fabricated AI/risk scores |
| L2 Twin | batch stock, shipment pipeline, orders, capacity, expiry, ownership | time-indexed business state, inventory/aging conservation, physical transfers and arrivals | Keep network layers; upgrade age/ownership/pipeline; avoid decorative maps/live claims |
| L3 Lab | state, correlated uncertainty, plausible durations | scenario trajectories, planning and held-out tests | Keep shocks; upgrade normal/temporary/prolonged/unequal and correlated demand/delay scenarios; avoid cherry-picking or exposing sensitive infrastructure |
| L4 ACAFCO | scenarios, authorized actions, budget, constraints | feasible portfolios, risk-aware procurement, reserves, transfers, waste/service/cost trade-offs | Keep joint model; upgrade CVaR, CGPO, conditional pooling, age-sensitive storage, EBCI; avoid novelty claims without benchmarks |
| L5 Controller | current observations, commitments, prior plan, preferences | rolling horizon, independent feasibility checks, stable recommendation, authorization/fallback | Keep feedback; upgrade nonanticipativity and event triggers; avoid uncontrolled autonomous execution |
| L6 Platform | solver outputs, state and trade-offs | executive overview, twin, risk, procurement, Ni'mah, lab, optimization and report concepts | Keep human-facing interface; upgrade counterfactual explanations; avoid passive monitoring or mock results labeled real |

## Logical network
```mermaid
flowchart TD
 S["Authorized suppliers / local producers"] --> P["Orders and shipment pipeline"]
 P --> A["Distributor A"]
 P --> B["Distributor B"]
 P --> C["Distributor C"]
 A <-->|"Eligible conditional transfers"| B
 B <-->|"Eligible conditional transfers"| C
 A <-->|"Eligible conditional transfers"| C
 A --> D["Retailers / bakeries / institutions"]
 B --> D
 C --> D
 D --> H["Household and commercial demand"]
```
Fictional logical model; no sensitive facility details. Government stocks require express authorization. Product units and SKU-specific safety constraints retained. No assumed cross-commodity substitution.

## Continuous eight-stage loop
```mermaid
flowchart LR
 A[Observe] --> B[Update twin] --> C[Anticipate and simulate] --> D[Optimize] --> E[Verify] --> F[Approve] --> G[Evaluate] --> H[Adapt] --> A
```
Only currently observed information may determine current decisions. Approved actions update simulated state; for real operation external people/systems execute and report results. If infeasible, stale, missing data or solver timeout, surface status, reject invalid plans and use approved fallback.

## Recovery Portfolio Compiler
```mermaid
flowchart TD
 A["Regular and alternative procurement / reserves / authorized transfers"] --> C["Compile eligible capabilities"]
 B["Delivery rescheduling / emergency purchasing / allocation / rotation"] --> C
 C --> D["Joint model / CGPO candidate search"]
 D --> E["Budget / risk / service / ownership / quality / lead time / participation"]
 E --> F["Feasible Pareto alternatives"]
 F --> G["Independent verification and explanation"]
 G --> H["Human approval"]
```
CGPO does not replace the exact solver. ACAFCO outputs an achievable set, not a guaranteed global optimum when heuristic/time-limited. More detail: [math](ACAFCO.md), [Ni'mah](NIMAH.md), [ThermoReserve](THERMORESERVE.md), [intelligence/control](INTELLIGENCE_CONTROL.md), [application](IMPLEMENTATION.md).

## Cross-cutting interfaces
Each input and output carries source, timestamp, unit, model version, scenario and uncertainty status. State changes have event ID, source and authorization. Risk layer cannot overwrite food-safety constraints. Optimizer cannot authorize commercial transfer. Application cannot display pending or mock values as verified. 
