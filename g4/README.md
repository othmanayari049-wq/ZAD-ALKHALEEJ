# G4 — Adaptive Recovery and CGPO 2.0
Executed synthetic research prototype, 4 Dec 2026. G1/G2/G3 preserved. No held-out evaluation files read. This is an online MPC comparator, not deployment of G3's offline CVaR optimizer.

## Reproduce from repository root
Python 3.13.5, NumPy 2.3.5, SciPy 1.17.0. Install g2/requirements.txt, then:
```powershell
python g4/test_g4.py
python g4/development.py
python g4/cgpo.py
python g4/replay.py
```
Compare source/input hashes with POLICY_FREEZE.json before G5. The full ZIP shared in chat includes all 60 daily action traces, full results, benchmark and manifest. The repository contains exact tested sources and compact results.

## Controller
Observe current demand, supplier quotes/access and receipts; serve current orders FEFO; optimize a 14-day or remaining-horizon persistence forecast, execute only today's commitments after checking on a copied actual state. No future scenario is provided to Planner.solve. Preserve commitments and positive leads, fixed supplier quotas, capacity, expiry, cash and transfer caps; reserve all outstanding incoming quantities against space. Future transfer choices deferred. Initial G1 soft terminal penalty, not hard terminal or online CVaR. Current demand is served before dispatch, long-life lots only, enforce usable end-of-day donor reserve. Today's service already fixed. Forecast persistence is not trained AI.

Policies: no_share; cooperative with physical guards; guarded with additional same-state projected company/SKU daily service and projected individual financial protection using capped zero-sum compensation. Proposed settlement not actually executed; realized participation separately checked. On rejection use verified independent plan; if unavailable, no-new-commitment fallback. No actual commercial authorization. Projected safeguards do not guarantee realized outcomes. Five development paths higher modeled cost, sixteen paths at least one company/SKU cumulative service deficit. Do not use as an authorized commercial policy yet.

## CGPO
Five capabilities (alternate, emergency, donor A/B/C), regular always enabled. At most three capabilities. Identical observed state, forecast objective and constraints for all methods. Exact enumeration 26 subsets; greedy; beam width 2; CGPO width 2 with pair interaction gamma = joint gain minus separate gains, rank by joint gain + 0.5 gamma. Count all distinct solver calls, construction and validation time; separate caches per method. Five predeclared snapshots. All methods match exact objective; greedy uses fewer calls than CGPO. No claim of algorithmic superiority. CGPO benchmark is separate from full rolling policies, with physical-sharing rather than projected participation constraints. Higher-order counterexample in regression tests.

## Evidence and next gate
[Summary](results/SUMMARY.md), [test log](results/test_log.txt), [replay](results/replay_report.json), [freeze](POLICY_FREEZE.json). Full 20 paths x 3 policies x 30 days, 1800 network-days, 5400 company-days. Seven tests. No holdout evaluation or MATLAB yet. G5: freeze no_share vs guarded as primary comparison, cooperative diagnostic; evaluate 400 untouched synthetic paths, paired statistics, confidence intervals, normalized shortage CVaR, EBCI, cash, economic cost, realized service/settlement, all failure/fallback outcomes. No tuning on evaluation. Independent MATLAB reduced-instance verification. No operational claims.
