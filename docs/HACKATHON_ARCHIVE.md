# Hackathon project archive

Plans, milestone notes and drafts from the Nestlé hackathon project ZAD ALKHALEEJ (December 2026). They are kept as a record. Some lines say that software or papers are "planned": those lines were true when written. For current results see the [main page](../README.md).

## Enterprise Food Resilience Intelligence Platform
*Protecting a blessing. Engineering resilience.*

**Master framework — 4 December 2026 · NextGen Founders · Track 01: Food Security & Supply Resilience**

> Food security is our mission. Overstocking and understocking under geopolitical uncertainty are our business problem. Adaptive cooperative optimization is our solution.

ZAD is a proposed Qatar-first enterprise decision-support platform for food importers, wholesalers and distributors. It determines how businesses should purchase, reserve, share and allocate food under uncertain deliveries, demand and prices, with protected business interests and human authorization.

**Frozen application scope: five commodities** — rice (الأرز), sugar (السكر), cooking oil (زيت الطعام), wheat flour (دقيق القمح), milk (الحليب). Initial milk modeling assumption: unopened shelf-stable long-life milk; milk scope confirmed by project owner; exact operational SKU/pack/units remain to be specified. Tamween evaporated milk is a distinct optional use case, not a substitute for all milk. No poultry, frozen foods, unrelated produce, or complete nutritional-diet claim.

## Historical decisions and next steps from the hackathon

The owner reports team alignment. Read [Final Decisions](FINAL_DECISIONS.md), [Qatar Ecosystem](QATAR_ECOSYSTEM.md), [Market Evidence](MARKET_EVIDENCE.md), [Competitive Advantage](COMPETITIVE_ADVANTAGE.md), [Mathematical Protocol](MATHEMATICAL_PROTOCOL.md) and [Execution Plan](EXECUTION_PLAN.md). **G1 synthetic data generated and structurally validated:** [dataset](../data/g1/README.md) · [G1 completion](G1_DATA_COMPLETION.md). **Next: G2 exact baseline solver and independent feasibility tests.** No optimization/dashboard added in this revision.

## Read in this order

| Reference | Contents |
|---|---|
| [Master application](MASTER_FRAMEWORK.md) | Authoritative problem, identity, five-commodity application, full architecture and decisions |
| [Architecture](ARCHITECTURE.md) | Six upgraded layers and eight-stage feedback cycle; interfaces and diagrams |
| [Mathematical specification](ACAFCO.md) | ACAFCO 2.0, CVaR, constraints, EBCI, Pareto, formal decisions |
| [CGPO algorithm](CGPO.md) | Candidate complementarity-guided search, complexity and exact benchmarks |
| [Ni'mah](NIMAH.md) | Conditional stock commitments, individual protection, compensation and governance |
| [ThermoReserve](THERMORESERVE.md) | Shelf-life and ambient storage; milk SKU safeguards |
| [Intelligence and adaptive control](INTELLIGENCE_CONTROL.md) | Probabilistic AI, digital twin state, stress testing, rolling horizon |
| [Research gaps and literature](RESEARCH.md) | Candidate contributions, published precedents, why, differentiation |
| [References](REFERENCES.md) | Source register, earlier research leads, evidence rules |
| [Competitive analysis](COMPETITION.md) | Academic, commercial and hackathon comparison; no unsupported superiority |
| [Business strategy](STRATEGY.md) | Customer, value, economic model, commercialization and pilot |
| [Application specification](IMPLEMENTATION.md) | Product functions, inputs/outputs, planned technical stack; no code |
| [Governance](GOVERNANCE.md) | Safety, confidentiality, law, traceability, blockchain decision |
| [Validation plan](VALIDATION.md) | Baselines, metrics, ablations, holdouts, numerical evidence and limitations |
| [Previous proof](evidence/INITIAL_PROOF.md) | Earlier single-period synthetic experiment; not a five-food result |
| [Assessment](ASSESSMENT.md) | Earlier and revised design scores, evidence maturity, keep/upgrade/add/avoid |
| [Data scope](../data/README.md) | Five foods, units, SKU metadata, source and uncertainty rules |
| [Roadmap](../ROADMAP.md) | Tonight/tomorrow plans and future releases |
| [Team workflow](../CONTRIBUTING.md) | Ownership proposals and integration gates |
| [Presentation and report plan](PRESENTATION.md) | Future eight slides, two-minute video, academic report; planning only |
| [Mentor pack](mentor/README.md) | Prior mentor documents and decisions, historical PDF status |
| [History](archive/README.md) | Superseded scope snapshots and prior visuals |

```mermaid
flowchart TD
 A["01 Probabilistic Food & Risk Intelligence"] --> B["02 Age-Structured Multilayer Digital Twin"]
 B --> C["03 Geopolitical Scenario Laboratory"]
 C --> D["04 ACAFCO 2.0 Scientific Engine"]
 D --> E["05 Adaptive Recovery Controller"]
 E --> F["06 Explainable Decision Intelligence"]
 F --> H["Human authorization / observed outcomes"]
 H --> B
```

**Status:** This update is documentation only. Full software, trained AI, operational integration, dashboard, MATLAB verification, paper, video and pitch remain planned. Earlier synthetic Python proof was reported in the project conversation; no source code or proof artifact added by this update. No real Qatar stock estimates, customers, performance, partnerships, global novelty or regulatory approval are claimed.

**One source of truth:** The master framework supersedes previous four/seven-commodity proposals. Archived documents and earlier SVGs are retained for history and may show outdated scope. No authorized government stock or confidential commercial records are assumed available.

## G2 executed baseline
[Python model and reproduction](../README.md) · [G2 completion](G2_BASELINE_COMPLETION.md) · [Numerical result snapshot](../g2/results/SUMMARY.md). G2 synthetic planning-tree baseline and hard-terminal sensitivity passed; all 5 hand-derived tests and 8 offline stress paths passed. **Next: G3 protected Ni'mah and matched risk-aware optimization.** No held-out online evaluation or MATLAB yet.

## G3 executed protected-cooperation prototype
[Model](../README.md) · [Results](../g3/results/SUMMARY.md) · [Completion](G3_COMPLETION.md). Restricted exact LP and time-limited conditional-reserve MILP tested. Matched risk-aware cooperation yields modest synthetic economic and tail-risk improvements. **Next G4 rolling-horizon and CGPO; G5 holdout/independent validation.**

## G4 executed adaptive prototype
[Controller and CGPO](../README.md) · [Results](../g4/results/SUMMARY.md) · [Completion](G4_COMPLETION.md) · [Frozen policies](../g4/POLICY_FREEZE.json). 20 development paths, 3 policies, 1800 verified network-days; CGPO matches exact but greedy is cheaper computationally. G5: untouched held-out evaluation and independent verification.

## G5 completed full synthetic evaluation
[Reproduction](../README.md) · [Results](../g5/results/SUMMARY.md) · [Completion](G5_COMPLETION.md). 400/400 paths, 1200 policy runs, independent ledger and paired bootstrap. Mean cost and continuity improve; CVaR worsens and realized protection limited. MATLAB pending. Next G6 honest prototype/application.

## G6/G7 executed integration and working paper
[Local application](../README.md) · [G6 completion](../g6/COMPLETION.md) · [Full G7 manuscript](G7_MANUSCRIPT.md) · [G7 submission preparation](G7_COMPLETION.md) · [Video script](../g7/VIDEO_SCRIPT.md). Original G6 source and exact G5 evidence JSON are committed; rebuild offline HTML via `python g6/build.py`. G7 full working paper and eight-slide/timed rehearsal materials prepared separately. **Next: confirm team roster, final narration, accessible PoC/video/folder, and submit before organizer deadline.** Real-company data, online CVaR, stronger realized protection, MATLAB execution and commercial validation remain open.
