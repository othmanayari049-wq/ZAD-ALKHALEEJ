# Confirmation protocol (written before any confirmation run)
Date: 24 December 2026. Policies: G4-MPC-1.0, unchanged and hash-checked against g4/POLICY_FREEZE.json.

1. Replication. Re-run g5/evaluate.py on the 400 original held-out paths in a new environment; compare all summary values with g5/results/summary.json.
2. Fresh confirmation sample. N = 1,000 new 30-day paths from an independent Python implementation of the scenario law (NumPy PCG64, master seed 20261224), not the original xorshift generator. Reason: the original generator seeds a new xorshift stream each day and shows lag-1 correlation in the +/-5% daily noise (about -0.30 for global demand).
   Primary outcomes, guarded minus no-sharing: economic cost, mean daily EBCI. Secondary: normalized shortage, cash, CVaR90 of normalized shortage.
   Directional expectations from the first sample: cost lower, EBCI higher, shortage lower, cash higher, CVaR90 HIGHER (worse).
   95% paired percentile bootstrap, 10,000 resamples, seed 20261225. Holm adjustment over the five outcomes (two-sided bootstrap p).
3. Rule-based baseline (B0 in docs/MATHEMATICAL_PROTOCOL.md, never executed). Order-up-to rule with emergency trigger; parameters chosen by grid search on the 12 planning paths only, minimum probability-weighted cost; then run once on both samples.
4. Perfect-information reference. Independent planning (no sharing) with the full path known, G2 model, one tree per path, on the 400 original paths. Diagnostic bound, not a feasible policy.
5. Sensitivity. 120 further fresh paths (seed 20261226). One-at-a-time: look-ahead 7/21; donor reserve x0.5/x2; shortage penalty x0.5/x2; transfer cost x2. Guarded vs matched no-sharing. No policy change follows from these runs.
All results are reported whatever their sign.

## Amendment A (24 December 2026, after item 3 was seen on the original sample; before any run below)
Finding that prompted it: the order-up-to rule had lower mean cost and higher EBCI than all three MPC policies.
6. Does sharing help when ordering is already good? Add a transfer rule to B0 with B0's ordering parameters held fixed. Daily, per SKU: a firm whose on-hand plus arrivals due within the lead covers fewer than `a` days of current demand may receive up to that level from firms holding more than max(donor reserve, `b` days) of long-life stock after serving their own customers. Same rights, caps, arcs, cash and physics as the MPC. (a, b) chosen on the 12 planning paths only by probability-weighted cost. Evaluated on both samples; the 1,000-path sample is the primary one.
7. Realized participation (capped zero-sum compensation; no firm-SKU worse) computed for B0+sharing against B0 exactly as for the MPC policies.

## Amendment B (24 December 2026, before running)
8. Apply the item-5 variants that concern the network (reserve x0.5/x2, penalty x0.5/x2, transfer cost x2) to B0 with and without the transfer rule, on the same 120 sensitivity paths, rule parameters unchanged.
