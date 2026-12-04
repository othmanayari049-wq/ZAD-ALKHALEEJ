# G5 — Frozen-policy scientific validation
Completed 5 December 2026: all 400 held-out synthetic G1 scenarios, three unchanged G4-MPC-1.0 policies, 1200 policy runs, 36000 network-days, 108000 company-days. No evaluation exceptions or fallback days. Verified 22 frozen source/input SHA-256 hashes and all ten evaluation Git blob hashes. No tuning on holdout. All operating quantities and costs synthetic.

## Reproduce
From repository root, Python 3.13.5, NumPy 2.3.5, SciPy 1.17.0, matplotlib 3.10.8:
```powershell
python -m pip install -r g2/requirements.txt
python -m pip install matplotlib==3.10.8
python g5/evaluate.py --workers 4
python g5/analyze.py
python g5/independent_audit.py
python g5/sensitivity.py
python g5/supplement.py
python g5/verify_reduced.py
```
Evaluator writes one compressed JSON per scenario atomically; restart skips completed files. Full reproducibility ZIP shared in conversation contains all 400 compressed records, original inputs and frozen source, all eight PNG/SVG figure pairs, complete CSV/JSON tables, logs, six-page PDF, report generator and manifest. GitHub contains exact tested core source and compact summary. Run g5/verify_reduced.m in MATLAB with Optimization Toolbox; MATLAB not available in execution environment, so script is unexecuted. The separate Python arithmetic enumeration passed seven reduced checks.

## Protocol
Guarded vs no-share primary comparison; physical-only diagnostic ablation. Same quotas, current observations, 14-day persistence forecast, soft terminal, long-life eligible transfers. CVaR measured ex post, not optimized online. Resample scenario pairs, not individual days: 10000 paired percentile bootstrap samples seed 541026. Intervals unadjusted exploratory, conditional on synthetic law. Native units kg/L never combined. EBCI mean of daily minimum company-SKU fulfillment ratios; shortage equal-weight mean horizon deficits of 15 company-SKU pairs. CVaR90/95 empirical worst 10/5% loss means. Costs include penalties, cash separate. Ex-post participation checks compare realized outcomes of paired policies; capped zero-sum settlement not actually executed. Sensitivity only three development paths with 7/21-day horizons and half/double reserve; do not tune on evaluation. Independent expiry-cohort ledger imports no G2/G3/G4, reconstructs physical and cost accounting for every log, not independent full optimizer. Settlement interval feasibility checked independently. All 400 paths now consumed: future policy modifications need fresh test data. No real-world validation, online CVaR, robust realized guarantee, CGPO superiority or complete factorial sensitivity claim.

References: Efron (1979) https://doi.org/10.1214/aos/1176344552 ; Rockafellar & Uryasev (2000) https://doi.org/10.21314/jor.2000.038. [Results](results/SUMMARY.md) · [Completion](../docs/G5_COMPLETION.md).
