# System architecture — refined Tamween application

## Diagram 1 — Six layers, one decision loop

```mermaid
flowchart TD
 X["External environment: geopolitical disruptions, market conditions, supply interruptions, changing demand"] --> L1["01 Observe · Food & Risk Intelligence"]
 L1 --> L2["02 Represent · Multilayer Digital Twin"]
 L2 --> L3["03 Anticipate · Geopolitical Simulation Laboratory"]
 L3 --> L4["04 Optimize · ACAFCO Scientific Engine"]
 L4 --> L5["05 Adapt · Adaptive Self-Healing Controller"]
 L5 --> L6["06 Decide · Decision Intelligence Platform"]
 L6 --> H["Human approval / modeled execution"]
 H --> O["Target: safe, affordable essential food continuity"]
 O -->|Updated observations| L2
 L2 --- N["Procurement · transportation · clearance · inventory · distribution · demand"]
 L4 --- P["Recovery Portfolio Compiler · Food Continuity Compiler · Complementarity/CGPO"]
 L4 --- Q["Smart Reserves · ThermoReserve · Fairness"]
 L4 --- R["Continuity–Complexity Frontier · GCC Cooperation · Nutrition extension"]
```

| Layer | Inputs | Outputs | Pilot scope |
|---|---|---|---|
| 01 Intelligence | Public data, scenario and planner inputs | Validated, timestamped dataset | Traceable CSV, hypothetical shocks |
| 02 Twin | Stocks, arrivals, demand, capacity | Time-indexed system state | Dynamic simulation; six supply stages represented at appropriate abstraction |
| 03 Simulation | State, uncertainty assumptions | Candidate scenarios and trajectories | Configurable aggregate delays, reduced deliveries, prices and demand |
| 04 Optimization | Scenarios, constraints, approved action catalog | Feasible portfolio and allocation | Exact solver, fairness, complementary actions, budget frontier |
| 05 Controller | New observations and previous plans | Re-optimized and verified proposal | Periodic rolling-horizon decision support |
| 06 Platform | State, candidates, solver outputs | Charts, trade-offs, explanations | Interactive dashboard and human approval |

## Diagram 2 — Continuous decision loop

```mermaid
flowchart LR
 A[01 Observe] --> B[02 Update twin] --> C[03 Simulate] --> D[04 Optimize]
 D --> E[05 Verify] --> F[06 Approve] --> G[07 Evaluate] --> H[08 Adapt]
 H --> A
```

Never automatically execute operational actions. In a simulation, an approved action updates the modeled state; for real use, the responsible human must approve and execute it externally. No future observations are accessible to the planner.

## Diagram 3 — Recovery Portfolio Compiler

```mermaid
flowchart TD
 A["Strategic reserves · alternative procurement · approved product alternatives"]
 B["Stock redistribution · delivery rescheduling · emergency purchasing"]
 A --> C[Recovery Portfolio Compiler]
 B --> C
 C --> D["Generate and evaluate feasible combinations"]
 D --> E["Budget · continuity · inventory · fairness · storage · food safety"]
 E --> F["Optimal feasible modeled portfolio"]
 F --> G["Explain recommendations and verify feasibility"]
```

Only approved options with documented eligibility, capacity, cost and lead time enter the model. For the Tamween pilot, preserve commodity-specific entitlements; do not interchange commodities solely on nutritional value.

ThermoReserve: ambient storage and expiry first; refrigeration energy for broader products. GCC cooperation: future voluntary coordination, not an operational agreement. Risk intelligence: scenario inputs first; validated AI prediction only when data permits.
