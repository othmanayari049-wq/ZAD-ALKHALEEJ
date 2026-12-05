# ZAD ALKHALEEJ

A scenario-tree optimization and rolling-horizon decision-support study for five essential commodities in a Qatar-inspired synthetic network

ZAD ALKHALEEJ research team | Working paper v1.0 | 5 December 2026
Author order, affiliations and contributions to be confirmed by all team members before scholarly submission.


### Abstract

Essential-food distributors must balance continuity against procurement expenditure, storage, expiry and the risk of excessive or insufficient reserves. We study a five-commodity decision-support architecture combining a simulation-based digital twin, finite-scenario inventory optimization, conditional inter-company transfers and adaptive model-predictive control. A synthetic benchmark represents three distributors, regular/alternative/emergency suppliers, rice, sugar, cooking oil, wheat flour and shelf-stable milk over 30 days. Exact independent scenario-tree MILPs establish a reference; restricted cooperative LPs add reserve-safe transfer windows, scenario-wise participation and conditional value-at-risk (CVaR). A separately frozen 14-day rolling controller is evaluated against two matched policies on all 400 held-out synthetic paths. Guarded cooperation reduces mean modeled economic cost by QAR 696.04 (95% paired bootstrap interval for savings: 548.64–852.91), increases daily essential-basket continuity by 2.333 percentage points (2.099–2.578), and lowers mean normalized shortage by 0.447 points. Cash rises by QAR 1,274.38 and CVaR90 increases by 0.209 points (0.106–0.320). Only 20/400 scenarios satisfy both realized financial and all-company commodity-service conditions. Independent accounting verifies 36,000 network-days. A local application exposes computed decisions and their limitations. Results support average continuity benefits in the specified simulator, especially localized imbalances, not a commercial guarantee or tail-risk improvement. A separately benchmarked complementarity-guided search does not outperform greedy search at the tested scale.

Keywords: food supply resilience; stochastic mixed-integer programming; inventory pooling; model predictive control; CVaR; individual rationality; synthetic validation.


### Research status

Pre-submission technical manuscript; not peer reviewed. No real company records, commercial pilot, trained forecasting AI, or public deployment. MATLAB reduced verification script is available but not executed. The full research package and frozen policies are linked in Section 12.


## 1. Introduction and research question

Food continuity is a decision problem, not simply a visibility problem. When supply or delivery time changes, a distributor must choose whether to order, hold, diversify or release inventory without compromising its own customers. Firms can face simultaneous local surplus and local shortage, while common scarcity limits the usefulness of redistribution. The target is an enterprise planning tool for importers and distributors, not management of national strategic stocks.

Qatar’s National Food Security Strategy 2030 explicitly includes resilient supply chains, strategic reserves and early warning [1]. Existing oversight and enterprise planning are therefore complements and comparators, not missing infrastructure. The merchandise-import evidence below establishes relevance, not the prevalence of inventory misallocation or a software market size.

| 2024 category (HS) | Quantity (t) | USD million |
| --- | --- | --- |
| Rice (1006) | 214,290 | 201.72407 |
| Solid cane/beet sugar, nes (170199) | 84,090.30 | 58.83055 |
| Wheat/meslin flour (110100) | 27,773.20 | 16.31430 |
| Refined sunflower/safflower oil (151219) | 10,627.50 | 13.16814 |
| Milk/cream 1–6% fat (040120) | 3,423.65 | 5.78851 |

Table 1. WITS/UN Comtrade Qatar gross imports, world partner [2]. Tonnes = kg/1,000. Sum of reported USD-thousand values × 1,000 = USD 295,825,570. India accounted for 188,952,000 / 214,290,000 = 88.18% of rice import quantity. Oil and milk are selected customs categories, not all edible oils or UHT milk. No national demand, inventory or price calibration is inferred.


### Research questions

RQ1: Does conditional inventory cooperation improve cost and continuity over a matched independent planning policy? RQ2: Can projected service and capped zero-sum compensation protect realized participant outcomes? RQ3: What preparedness and tail-risk trade-offs emerge under common scarcity? RQ4: Does complementarity-guided portfolio search improve the runtime-quality trade-off against exact and conventional search?


### Contributions and limits of novelty

The contribution is an integrated, reproducible test framework: comparable no-sharing and cooperation models, physical and participation constraints, observation-only execution, and independent accounting. Individual components are established techniques. The proposed combination and algorithm are research hypotheses, not a claim of first-ever invention. The design deliberately reports negative results.


## 2. Related research and competitive context

Hassna et al. [3] study Qatar food-import resilience using multi-objective optimization and uncertain crop water requirements. Their strategic supplier-selection question differs from the daily inventory and transfer decisions here. Chen and Chen [4] formulate multi-objective distributionally robust network design with a Wasserstein-moment ambiguity set. Distributional robustness is an extension, not an implemented property of the present controller.

Yordanova and Nozari [5] describe fuzzy-AI digital twins for resilient food supply chains; Ashraf et al. [6] combine disruption detection and recovery planning in a cognitive supply-chain twin. These precedents establish that digital twins and recovery recommendations are not novel by themselves. Asghari et al. [7] address cascading disruption with stability-constrained robust planning. We use a simpler finite-scenario model and transparent persistence forecasting, with no claim to match these studies’ datasets or reported benefits.

Risk measurement uses the established Rockafellar–Uryasev CVaR formulation [8]. Inventory-sharing incentives and cost allocation have prior literature [9]. Paired bootstrap inference follows the resampling principle introduced by Efron [10]. The current CGPO search uses finite differences of a portfolio value function; the interaction expression is not a new mathematical identity.

| Existing capability | ZAD research position |
| --- | --- |
| National food-security strategy / MOCI oversight [1,11] | Complement authorized company data and planning; no government connection or replacement. |
| SAP IBP, o9 inventory optimization [12,13] | Mature planning, analytics and inventory optimization already exist. Test a specific protected emergency-cooperation workflow. |
| Academic robust planning and twins [3–7] | Combine age-aware five-food planning, constrained transfer and measured realized participation. |
| Routing-focused simulations | Optimize stock quantities, financial budgets, eligibility and service; route simulation alone is not the research focus. |

Table 2. Publicly documented capabilities are not an exhaustive audit. Absence of equivalent proprietary functionality cannot be established. No head-to-head implementation benchmark against commercial products was conducted.


### Research boundary

We do not claim that Qatar is currently short of food, that businesses presently lack optimization, or that any system has adopted ZAD. Real inventory pain, willingness to pay and integration access remain customer-discovery questions.


## 3. Architecture and benchmark design

| Layer | Implemented scope / research extension |
| --- | --- |
| Food & risk intelligence | Synthetic exogenous demand, access, prices and delays. Trained probabilistic AI is future work. |
| Simulation-based digital twin | Company/SKU batches, pipeline, cash, supplier access, capacities. |
| Scenario laboratory | 12 planning, 8 stress, 400 separate evaluation paths; 30 days. |
| ACAFCO scientific engine | Independent MILP, restricted cooperative LP, CVaR and sampled cost-risk alternatives; CGPO separate benchmark. |
| Adaptive recovery | 14-day persistence-based MPC; verified action and fallback. |
| Decision intelligence | G6 local application; offline presets and custom solver runs. |

Table 3. Architecture maturity. An operational digital twin would require authenticated synchronized enterprise data; this is a simulation-based implementation.


### Benchmark design

Three fictional companies A/B/C, two customer groups, five SKUs, 45 opening batches, 30 prepaid commitments, 15 supplier-SKU capacities, 45 access links, six directed transfer arcs and 30 transfer rights. Quantity is continuous in kg (rice, sugar, flour) and L (oil, milk); shared handling slots use explicit synthetic conversion factors. UHT milk is assumed unopened and shelf-stable. Product labels and actual legal safety requirements supersede all illustrative shelf-life values.

| SKU | Reference daily demand A/B/C | Base price QAR/unit | Remaining life at dispatch (d) |
| --- | --- | --- | --- |
| Rice kg | 210 / 230 / 175 | 3.10 | 330 |
| Sugar kg | 125 / 110 / 145 | 2.35 | 360 |
| Oil L | 100 / 120 / 95 | 5.25 | 240 |
| Flour kg | 185 / 155 / 210 | 2.65 | 150 |
| Milk L | 95 / 115 / 100 | 3.85 | 120 |

Table 4. Synthetic assumptions (G1); not wholesale market estimates. New cash budgets A/B/C: 105,000 / 92,000 / 116,000 QAR. Initial coverage varies 4–10 reference days by company/SKU. Reserve and terminal targets are two reference-demand days.

Planning mixture: normal 20%, localized 20%, temporary 20%, prolonged 15%, demand surge 15%, market-wide 10%; two variants per family. Shared observed histories branch on days 5 and 12, yielding 274 nodes. Evaluation uses separate seeds and varied onset/duration; 400 draws from the assumed mixture. Stress cases include zero new supply, zero cash, unavailable transfer and near-expiry. These are design distributions, not calibrated geopolitical probabilities.


## 4. Mathematical model: independent baseline

Let i index companies, k SKUs, r suppliers, t days, n scenario-tree observation nodes and s complete paths. D denotes demand, x new procurement, q fulfilled demand, I inventory, W expired stock, z supplier activation, a activation increment, B cumulative cash and h terminal shortfall. Each node has probability p(n) equal to the sum of descendant leaf probabilities. One decision vector per node enforces nonanticipativity. Variables are continuous except activation binaries.


### Objective and conservation

`min J = Σₙ p(n) [Σₖᵣ cₙₖᵣ xₙₖᵣ + Σᵣ fᵣ aₙᵣ + Σₖ (hₖᴵ Iₙₖ + ℓₖ(Dₙₖ − qₙₖ) + wₖ Wₙₖ + 1ₜ₌₃₀ τₖ hₙₖ)]`

The economic objective includes orders, activation, holding, lost-sale penalties, expiry disposal and terminal shortfall. Cash covers new purchases and activation, not the modeled penalties. Prepaid commitments are not charged again. In G2, each firm independently minimizes its own expected cost with fixed capacity quotas.

`I(i,k,t) = I(i,k,t−1) + A(i,k,t) − q(i,k,t) − W(i,k,t)`

A includes prepaid receipts and accepted orders reaching their quoted positive lead time. Age cohorts preserve expiry; only cohorts with identical within-horizon usability are aggregated in the optimization. Independent FEFO (first-expiry-first-out) replay tracks original lots. No cross-SKU substitution. Unserved demand is lost sales, not backlog.


### Capacity, access and cash

`0 ≤ x(i,r,k,t) ≤ min[link(i,r,k,t), A(r,k,t) d̄(i,k) / Σⱼ d̄(j,k)]`

This fixed demand-proportional allocation guarantees that aggregate orders do not exceed a supplier’s shared capacity; unused quotas are not reassigned in the primary comparison. Warehouse per-SKU bounds and shared slot bounds apply to receipts before service. Cash constraints hold on every scenario path; activation charged once per realized supplier use. No orders due after the horizon. Terminal shortfall h ≥ target − I, h ≥ 0; hard sensitivity fixes h=0.


### Verification

G2 solved three stochastic MILPs (37,170 variables in total, including 3,288 binaries; 32,238 linear rows). Five analytical cases pass: lead/shortage, expiry, cash, nonanticipativity and terminal slack. Replay independently reconstructs 1,080 firm-days; no violation above tolerance. Eight perfect-information stress solutions are feasibility diagnostics, not online policy comparisons.


## 5. Mathematical model: Ni’mah, risk and portfolio selection

Ni’mah is a proposed voluntary inventory-sharing arrangement, not insurance and not a deployed contract. Outgoing transfers leave stock at dispatch; the recipient obtains the original lot only after positive transit time. Arc handling, daily and horizon rights, total donor limits, individual cash, reserve, quality and remaining life are enforced. The executed G3 model excludes the old cohort from transfer and fixes G2 activation schedules. The exact restricted LP uses precomputed G2 reserve-safe offer windows; the broader conditional binary gate was only time-limited.

`I(i,k,t) = I(i,k,t−1) + A(i,k,t) + Rⁱⁿ(i,k,t) − Rᵒᵘᵗ(i,k,t) − q(i,k,t) − W(i,k,t)`

A positive dispatch must preserve the donor’s reserve after its own customer fulfillment. The original lot’s expiry travels with the transfer. The G3 daily node-level service reference and leaf-specific participation constraint are:

`qᶜᵒᵒᵖ(i,k,n) ≥ qʳᵉᶠ(i,k,n) ;  Jᶜᵒᵒᵖ(i,s) − b(i,s) ≤ Jʳᵉᶠ(i,s)`

`Σᵢ b(i,s) = 0 ;  |b(i,s)| ≤ settlementCap(i)`

Here positive b is compensation received. This is weak modeled individual rationality with a separate bounded settlement account. It does not prove truthful reporting, contract enforceability or willingness to participate. Matched no-share models preserve the same fixed quotas, activation and reference reserve windows.


### Risk and cost-continuity alternatives

`L(s) = (100/15) Σᵢₖ [1 − Σₜ q(i,k,t,s) / Σₜ D(i,k,t,s)]`

`CVaRα(L) = minη {η + Σₛ pₛ max[L(s)−η,0]/(1−α)}`

G3 minimizes expected cost + 1,000 QAR per percentage point of CVaR90. The weight is illustrative. Five epsilon-constraint points per terminal variant approximate cost-risk alternatives under one participation reference; not a complete Pareto frontier. G4 instead uses deterministic persistence forecasts; CVaR is measured after execution, not optimized online.


### CGPO candidate heuristic

`Γ(i,j|S) = V(S∪{i,j}) − V(S∪{i}) − V(S∪{j}) + V(S)`

V is negative optimized cost. Pair ranking combines joint gain with half the interaction; width-two expansion and cached evaluations restrict search. With five optional capabilities and cardinality ≤3, exact enumeration evaluates 26 portfolios. Compare identical states, objective and constraints; no claim of new formula or superiority.


## 6. Observation-only adaptive control and study protocol

At day t, receive actual due receipts and observe current demand, current quotes/access and transfer capacity. Serve current orders FEFO. Reconstruct lot, pipeline, cash and cumulative transfer state. Solve a 14-day (or remaining-horizon) persistence forecast using only current information. Apply first-day commitments after a copied-state feasibility check; carry accepted shipments forward. Future path metadata is not a planner input. The original soft terminal rule is retained; future transfer choices are deferred. The controller has no trained forecasting AI or online CVaR.

`uₜ* = argmin Ĵ(xₜ, uₜ,…,uₜ₊ₕ₋₁); execute uₜ* only`

| Policy | Definition |
| --- | --- |
| No sharing | Same-state adaptive procurement; no inter-company transfers. |
| Physical cooperation | Long-life eligible transfers with reserve, own-service, capacity and budget checks. |
| Guarded cooperation | Physical policy plus projected same-state daily service and capped zero-sum financial protection; fallback to verified independent plan if rejected. |

Table 5. Primary comparison: guarded versus no share. Physical cooperation isolates the extra projected guard. Projected protection does not imply realized protection because policies diverge under future shocks. No actual settlement was executed.


### Predefined evaluation and metrics

G4-MPC-1.0 source and input hashes frozen before held-out evaluation. G5 verifies 22 SHA-256 hashes and all ten held-out Git blob hashes. All 400 paired scenarios run three policies. Each 30-day outcome yields economic cost, cash, equal-weight normalized horizon shortage, and daily essential basket continuity index (EBCI):

`EBCI(s) = (100/T) Σₜ minᵢₖ:D>0 [q(i,k,t,s)/D(i,k,t,s)]`

EBCI emphasizes the worst served company/SKU per day; not total tonnage or a nutrition measure. CVaR90/95 empirical upper-tail means use 40/20 of 400 equally weighted paths. Resampling is at the paired scenario level (10,000 percentile bootstrap resamples, seed 541026). Intervals are unadjusted and conditional on the synthetic generator. Subgroups are exploratory, not independent confirmation. All 400 are now consumed and future changes require fresh test paths.

G5 second ledger reconstructs expiry cohorts, orders, receipts, shared quotas, cash, donor reserves, economic cost and EBCI independently of optimizer/controller imports. Separate capped settlement interval checks test feasibility. The independent MATLAB reduced script is unexecuted; seven arithmetic fixtures passed.


## 7. Results: exact and cooperative planning

| G2 measure | Soft terminal | Hard terminal |
| --- | --- | --- |
| Expected cost QAR | 177,284.94 | 182,276.50 |
| Cash QAR | 150,238.70 | 164,770.64 |
| Daily EBCI (%) | 96.544 | 95.222 |
| Closing stock | Zero; targets missed | All targets met |
| Relative bound gap | 2.93 × 10⁻¹⁰ | 2.97 × 10⁻⁸ |

Table 6. G2 planning-tree results [14]. Requiring two reference-demand days of closing stock costs +4,991.56 QAR (+2.82%) and lowers in-horizon EBCI by 1.323 pp. The original soft terminal rule is retained, rather than silently replacing the unfavorable zero closing inventory.

| Terminal / model | Expected QAR | CVaR90 (%) | EBCI (%) |
| --- | --- | --- | --- |
| Soft / B1 matched | 177,284.94 | 23.636 | 96.544 |
| Soft / Ni’mah cost | 177,024.75 | 23.612 | 96.579 |
| Soft / B1 CVaR | 177,783.07 | 18.741 | 96.702 |
| Soft / Ni’mah CVaR | 177,474.64 | 18.545 | 96.737 |
| Hard / B1 matched | 182,276.50 | 26.628 | 95.222 |
| Hard / Ni’mah cost | 181,986.08 | 26.628 | 95.894 |
| Hard / B1 CVaR | 182,750.87 | 20.695 | 95.390 |
| Hard / Ni’mah CVaR | 182,423.84 | 20.517 | 96.062 |

Table 7. G3 restricted planning-tree results [14]. Risk objective alone reduces soft tail exposure by 20.71%; matched cooperation yields an additional 1.05% relative reduction and QAR 308.43 savings. Hard matched savings QAR 327.02. Do not attribute risk-objective benefits to cooperation. All 22 runs replayed; 21 optimal LPs, one time-limited MILP. Broader gate lower bound QAR 177,001.22; feasible restricted cost QAR 177,024.75, bound difference QAR 23.53 (0.0133%) conditional on fixed activation and eligible lots. Unrestricted optimality is not established.


### Adaptive development and algorithm benchmark

G4 20 development paths × three policies × 30 days = 1,800 verified network-days. Weighted guarded cost 194,869.00 vs independent 196,060.22 QAR; EBCI 87.493% vs 84.323%; CVaR slightly worse. Five portfolio snapshots: exact 130 calls, greedy 65, beam 90, CGPO 106; all match exact objective. Pair-synergy toy test favors CGPO, higher-order test defeats it. Greedy is preferred at the tested scale. These results are distinct from G5 holdout evidence.


## 8. Results: frozen 400-scenario evaluation

| Metric | No sharing | Physical | Guarded |
| --- | --- | --- | --- |
| Economic cost QAR | 196,596.283 | 195,900.494 | 195,900.245 |
| Cash QAR | 149,690.118 | 150,886.791 | 150,964.502 |
| Daily EBCI % | 83.334 | 85.591 | 85.667 |
| Normalized shortage % | 8.861 | 8.432 | 8.414 |
| CVaR90 % | 37.465 | 37.689 | 37.674 |
| CVaR95 % | 47.350 | 47.519 | 47.512 |

Table 8. All 400 paired synthetic paths (1,200 completed policy runs), arithmetic means except empirical tail metrics. Source: G5 summary.json [14].

| Guarded minus independent | Mean difference | 95% paired bootstrap CI |
| --- | --- | --- |
| Cost QAR | -696.038 | [-852.913, -548.638] |
| Cash QAR | +1,274.384 | [+1,072.520, +1,476.199] |
| EBCI pp | +2.333 | [+2.099, +2.578] |
| Shortage pp | -0.447 | [-0.519, -0.375] |
| CVaR90 pp | +0.209 | [+0.106, +0.320] |

Table 9. Difference is guarded minus no-sharing. Cost falls 0.354%; cash rises 0.851%; shortage falls 5.041% relative. EBCI rises in 388/400 paths (97%); 7 worse, 5 ties. Economic cost lower in 272/400, higher in 128. Intervals exclude zero for both primary endpoints, but also for unfavorable CVaR90. This is synthetic generalization, not a causal estimate of real-world benefit.

Figure 1. Paired effects and 95% bootstrap intervals, source: G5 reproducible figure.

![Figure](../g7/figures/paired_confidence_intervals.svg)


## 9. Results: commodities, disruption and sensitivity

| SKU | No-share shortage | Guarded shortage | Fill gain pp | Mean transfer |
| --- | --- | --- | --- | --- |
| rice (kg) | 1,760.79 | 1,656.04 | +0.530 | 350.35 |
| sugar (kg) | 887.76 | 823.77 | +0.527 | 315.29 |
| oil (L) | 1,212.81 | 1,167.61 | +0.447 | 127.57 |
| flour (kg) | 1,400.88 | 1,333.91 | +0.378 | 224.46 |
| milk (L) | 905.84 | 858.43 | +0.471 | 180.70 |

Table 10. Native-unit means per scenario. All five aggregate fulfillment rates improve; this does not imply every firm/SKU improves. No positive expiry in these evaluation runs, so no measured waste-reduction benefit.

| Family | n | Savings QAR | EBCI gain pp | Shortage delta pp |
| --- | --- | --- | --- | --- |
| normal | 92 | +518.70 | +1.794 | -0.267 |
| local_B | 67 | +3,360.05 | +5.813 | -1.619 |
| temporary | 72 | +31.35 | +1.785 | -0.354 |
| prolonged | 66 | -161.54 | +1.073 | +0.168 |
| demand_surge | 65 | +311.04 | +2.149 | -0.539 |
| market_wide | 38 | -164.25 | +1.046 | +0.099 |

Table 11. Localized disruption is the strongest observed subgroup: QAR 3,360.05 savings (1.89% of mean independent modeled cost), EBCI +5.813 pp, shortage 3.814% to 2.194% (−42.46% relative). Market-wide and prolonged shocks increase cost and normalized shortage. Subgroup analyses are exploratory.

Figure 2. Development-only matched sensitivity: 7/21-day horizon and half/double donor reserve in P01/P04/P12. All 12 increase EBCI, several increase cost. No held-out tuning.

![Figure](../g7/figures/sensitivity.svg)


## 10. Participation, ablation and independent verification

| Realized protection / 400 | Physical | Guarded |
| --- | --- | --- |
| Capped compensation feasible | 272 (68%) | 272 (68%) |
| All company/SKU service no worse | 14 (3.5%) | 22 (5.5%) |
| Both criteria | 11 (2.75%) | 20 (5%) |

Table 12. Realized participation conditions. Guarded financial feasibility CI 63.5–72.5%; service 3.25–7.75%; both 3.0–7.25%. Conditional gross compensation averages QAR 2,603.08 where feasible; largest absolute realized settlement QAR 5,301.78. Conditional compensation and unconditional mean savings cannot be interpreted as a benefit-cost ratio. Actual payments are not executed. Before compensation, company A and C mean cost rises while B falls; aggregate gains do not imply participant gains.

| Guarded minus physical | Mean difference | 95% interval |
| --- | --- | --- |
| cost | -0.2490 | [-6.5721, +6.5499] |
| cash | +77.7112 | [+44.0371, +115.4268] |
| mean_daily_ebci | +0.0767 | [+0.0429, +0.1121] |
| normalized_shortage_pct | -0.0175 | [-0.0257, -0.0101] |

Table 13. Additional guard improves continuity by 0.077 pp but its cost advantage is unresolved. No commercial participation guarantee. CGPO is not part of this ablation or the online policy.


### Independent verification and software quality

G5: 1,200/1,200 policy runs, 36,000 network-days and 108,000 company-days; zero reported evaluation exceptions/fallbacks. Independent expiry-cohort accounting found no discrepancies above tolerance; 800 settlement checks, 12,000 projected guard records, seven reduced mathematical fixtures passed. The MATLAB linprog formulation reproduces the intended small problems independently, but the runtime was unavailable and its actual execution remains pending. Independent replay is not independent full-optimizer verification.

G6: 22/22 frozen hashes verified, 12 preset policy runs and 360 network-days, plus one custom simulation with three policies and 90 independently audited days; six invalid configurations rejected. Desktop/mobile UI interactions and export tested in isolated Chromium. HTTP endpoint tested separately; direct localhost/file navigation was blocked. Full G6 manifest 45/45 hashes matched on reinspection for G7. The 450 G6 days are additional demonstration runs, not additional holdout evidence.


## 11. Discussion, commercialization and limitations

The principal supported claim is average continuity improvement under the assumed scenario law. Local inventory imbalance creates opportunities for redistribution; common scarcity constrains every participant. In severe paths the G4 online controller’s persistence forecast and soft terminal treatment can exacerbate tail shortage. The offline G3 CVaR improvement cannot be transferred to G4/G5. Online CVaR, robust service safeguards, transaction costs, liquidity and alternative settlement mechanisms require new development experiments and fresh holdouts.

Internal validity is supported by matched quotas, same scenario inputs and policy freeze, but synthetic parameter choices and equal-weight service metrics limit realism. The sample reflects a designed mixture, not actual event frequencies. Bootstraps quantify simulator variability only. There is no validated forecast model, actual commercial data, real expiry-waste reduction, independent full solver replication, or proven algorithmic novelty. Brand availability, food safety, confidentiality, competition-law and contractual review are required before real sharing. No automatic physical actions are authorized.


### Commercial hypothesis and pilot

Primary buyer: food importer/distributor operations and procurement leadership. Primary user: supply-chain/inventory planner. Entry product: standalone single-company decision support and scenario assessment, with optional Ni’mah only after agreements. Proposed revenue: enterprise subscription, integration and assessment services. Pricing, customer count, willingness to pay, acquisition cost and actual ROI unverified. Public import value is not software TAM. Interview and validate workflows before product pricing.

Round 2 (21–24 January 2027 per handbook): build a pilot-ready integrated prototype, authorized data ingestion, uncertainty-aware forecasting with calibration, risk-aware MPC, robust realized protection, gain-sharing and audit/approval workflow. Measure runtime and acceptance on fresh scenarios, conduct controlled shadow-mode validation with a willing partner, and document security/data agreements. Actual real-life testing and MVP are Phase 3 objectives (March 2027 TBC), not guaranteed Round 2 outcomes. No government or company partnership is established.


### Conclusion

The study demonstrates a working five-food constrained planning and adaptive cooperation prototype with reproducible average gains, unfavorable tail risk and limited realized participation. The strongest next research step is to improve protection and risk under online uncertainty, while preserving fair baselines and reporting failures. The commercial opportunity is a focused decision-support layer, not a replacement for established national or enterprise systems.


### Declarations

Funding, conflicts of interest, authorship and acknowledgments require team confirmation. No human-participant or confidential business data used in these simulations. Manuscript prepared with AI assistance; authors must verify content, disclose use according to venue policy, and approve final submission. No journal acceptance or peer review claimed.


## 12. Reproducibility and references

Code and compact results: https://github.com/othmanayari049-wq/ZAD-ALKHALEEJ (G5 commit ef758065d0f665298b80b6689d494d93eb4d3032). Full G5 archive contains all 400 records, policy freeze, result tables and figures. G6 local package contains source, generated HTML, manifest, evidence and tests. Reproduction from root: install g2/requirements.txt and matplotlib==3.10.8; run g5/evaluate.py --workers 4, g5/analyze.py, g5/independent_audit.py, g5/sensitivity.py, g5/supplement.py and g5/verify_reduced.py. MATLAB: run g5/verify_reduced.m with Optimization Toolbox. No new result generation in G7.

[1] Qatar Government Communications Office. Prime Minister launches the National Food Security Strategy 2030. https://www.gco.gov.qa/en/media-centre/top-news/prime-minister-launches-the-national-food-security-strategy-2030/

[2] World Bank WITS / UN Comtrade. Qatar imports by country, 2024: HS 1006, 170199, 110100, 151219, 040120. https://wits.worldbank.org/trade/comtrade/en/country/QAT/year/2024/tradeflow/Imports/partner/ALL/product/ (append HS code). Accessed 5 December 2026.

[3] Hassna, B., Mahmood, F., Namany, S., et al. (2025). Optimizing Qatar’s Food Import Resilience: A Multi-Objective Framework Integrating Water Requirement Variability for Key Crops. Sustainability 17(5), 2025. https://doi.org/10.3390/su17052025

[4] Chen, S., Chen, Y. (2025). Designing a resilient supply chain network: A multi-objective data-driven distributionally robust optimization method. Computers & Operations Research 173, 106868. https://doi.org/10.1016/j.cor.2024.106868

[5] Yordanova, Z., Nozari, H. (2026). Fuzzy–AI digital twins for sustainable, resilient food supply chains. International Journal of Information Management Data Insights 6, 100458. https://doi.org/10.1016/j.jjimei.2026.100458

[6] Ashraf, M., Ali, I., Eltawil, A. (2026). A hybrid deep learning-based approach for disruption detection and recovery planning in a prototype cognitive digital supply chain twin. Expert Systems with Applications 297, 129531. https://doi.org/10.1016/j.eswa.2025.129531

[7] Asghari, M., Afshari, H., Jaber, M.Y., Searcy, C. (2026). Cascading disruptions in multi-factory supply chains: Stability-constrained distributionally robust planning. European Journal of Operational Research, article in press in supplied PDF. https://doi.org/10.1016/j.ejor.2026.07.022

[8] Rockafellar, R.T., Uryasev, S. (2000). Optimization of conditional value-at-risk. Journal of Risk 2(3), 21–41. https://doi.org/10.21314/jor.2000.038

[9] Grahovac, J., Chakravarty, A. (2001). Sharing and lateral transshipment of inventory in a supply chain with expensive low-demand items. Management Science 47(4), 579–592. https://doi.org/10.1287/mnsc.47.4.579.9826

[10] Efron, B. (1979). Bootstrap methods: another look at the jackknife. Annals of Statistics 7(1), 1–26. https://doi.org/10.1214/aos/1176344552

[11] Qatar Ministry of Commerce and Industry, ERP integration circular, 19 March 2026. https://www.moci.gov.qa/en/news/471

[12] SAP Integrated Business Planning. https://www.sap.com/products/scm/integrated-business-planning.html

[13] o9 Solutions. Multi-echelon inventory optimization. https://o9solutions.com/solutions/multi-echelon-inventory-optimization

[14] ZAD ALKHALEEJ team (2026). G1–G5 code, result snapshots and G6 local package; see repository and archives above. Internal technical evidence, not peer-reviewed.

[15] NextGen Founders Participant Handbook, Round 1, pp. 2, 10–12. QSTP, 3–5 December 2026. Organizer-provided PDF.