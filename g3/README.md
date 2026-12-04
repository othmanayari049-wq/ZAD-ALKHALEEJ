# G3 — Protected Ni'mah and CVaR optimization
Executed 4 December 2026. Synthetic scenario-tree research prototype. Requires original G1 dataset and G2 generated reference files. Python, NumPy 2.3.5, SciPy 1.17.0 / HiGHS. Source SHA be03fb74f336065f30752069a55df98852213431, tests SHA 9d3cf3f847f80d05c0cc15a0a774d821905d6394. No deployed rolling horizon or real-world claim.

## Reproduce
From repo root, first regenerate G2 soft and hard terminal reference files using g2/README.md (the complete G3 ZIP shared in conversation includes exact references and all detailed outputs). Then:
```powershell
python -m pip install -r g2/requirements.txt
python g3/test_cooperative.py
python g3/cooperative.py --reference g2/results --out g3/results
python g3/cooperative.py --reference g2/results/hard_terminal --out g3/results_hard
python g3/cooperative.py --reference g2/results --out g3/results --full-reserve
```
The last command repeats restricted runs and attempts a broader binary reserve gate with a 12-second time limit. No guarantee of optimality or feasible incumbent on different hardware. Source checks all 13 G1 input hashes. G2 inputs and original references unchanged. Alternate equal-cost G2 solutions may affect frozen offer windows; use exact ZIP references for reproducing the reported figures.

## Formulation and safeguards
Three firms, five foods, 30 days, 12 planning paths, 274 observation nodes. Same fixed proportional supplier quotas, physical units, company cash, demand, lead times and terminal policies as G2. Fixed supplier activation schedule reconstructed from G2 first-use orders and matched per-leaf fees. No automatic access to government stock. Default exact LP restricted to reserve-safe offer windows derived from G2 node ending inventory >= reserve; reserve imposed in these windows for both sharing and matched no-sharing models. Optional conditional binary gate removes window restriction but still fixes activation. Old cohort conservatively excluded from sharing, long-life lots checked against receipt eligibility for entire horizon. Positive lead, arc slots and day/horizon limits, total donor outgoing cap, sender-paid transport. Serve own customers first, dispatch eligible batches, retain reserve; record in-transit stock. Independent FEFO replay by original lot IDs and physical conservation including pending transfers. All authorization simulated.

Daily served amount for each company/SKU at every node >= matched reference (within tolerance); retail and food service proportional rationing. For each leaf, J_i(coop)-b_i <= J_i(reference), sum_i b_i=0, abs(b_i)<=settlementCap. End-of-scenario modeled settlement separate from procurement cash; minimal total compensation with deterministic payer order. Weak individual rationality, not guaranteed strictly positive incentive for all. Actual financial settlement, credit and legal terms unresolved. Risk-aware no-sharing uses network objective but no physical sharing; fixed resource quotas and baseline daily service floors. Financial protection reference for cost-only cooperation is B1_matched, for CVaR cooperation B1_CVaR. Keep objectives and terminal policy matched; do not interpret cross-reference Pareto points as one feasible set.

Normalized loss L_s = (100/15) sum over firms and SKUs of (1 - total served/total demand) in each scenario; all demand denominators positive. CVaR90 = min_eta eta + sum_s p_s max(L_s-eta,0)/0.10. Optimize expected modeled cost plus illustrative QAR 1000 per percentage point of CVaR. Verify weighted tail independently. Cost-only Pareto family uses a single B1_matched financial reference, cost endpoint, risk-only minimum, then cost-minimizing epsilon-constrained risk endpoint and three intermediate caps. Five sampled tradeoffs, not exhaustive frontier. No raw risk-only solution as cost-efficient point.

## Results and limitations
See [summary](results/SUMMARY.md), [compact results](results/comparison.csv), [test log](test_log.txt), [completion](../docs/G3_COMPLETION.md). 20 optimal restricted LP runs plus one broader no-sharing LP and one time-limited conditional reserve MILP. All 22 replay-verified. Six integrated analytical fixtures and two additional tests passed. No 400 held-out paths, real operation, full activation search, old-lot transfer optimization, unprotected comparison, MATLAB, CGPO or rolling-horizon evaluation. Expected commercial savings modest; settlement may be much larger than net gain. Next prioritize rigorous online controller and evaluation, not claim global novelty.
