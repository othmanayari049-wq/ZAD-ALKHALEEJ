# G2 — independent stochastic mathematical baseline

Version G2-B1-v1.0; synthetic G1-v1.0.0 data. Three firms, five SKUs, 30 days, 12 weighted planning paths / 274 observation nodes. No intercompany transfers, compensation, CGPO, CVaR objective, online holdout evaluation or dashboard. Each firm independently minimizes expected economic cost. Fixed ex-ante capacity quotas proportional to reference demand prevent double counting. All firms are assumed to know the same observed planning-tree history, not one another's private decisions. Keep the quotas unchanged for the primary G3 comparison; reallocation is a separate experiment. Continuous native units (kg/L), no cross-item substitution. Regular supplier already eligible, alternative/emergency supplier activation paid once per realized path. No orders due after the horizon. The program verifies the 11 consumed data files against exact Git blob hashes of G1 commit bb28cb5.

## Reproduce (Windows PowerShell)
From repo root, with Python 3.11+ compatible with the pinned package wheels:
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r g2/requirements.txt
python g2/test_baseline.py
python g2/baseline.py --out g2/results --seconds 90
python g2/baseline.py --stress --out g2/results --seconds 30
python g2/baseline.py --hard-terminal --out g2/results/hard_terminal --seconds 90
```
Executed locally in Python 3.13.5, NumPy 2.3.5, SciPy 1.17.0 / HiGHS. Use the generated planning_summary.json, planning_daily.csv and stress.json as detailed evidence. The repo includes the compact result snapshot and source; the downloadable local ZIP additionally contains the full generated results and exact 11 input files. Timing depends on hardware.

## Formulation
For firm i, observation node n (day t), SKU k and supplier s: orders x, served demand q, ending stock I, expiring cohort inventory I_old and use u_old, expiry waste W, cumulative cash B, binary activation state z and increment a, terminal shortfall h. Probability of a node is the sum of descendant scenario weights. Minimize expected economic cost:
```math
\min\sum_n p_n\left[\sum_{k,s}c_{nks}x_{nks}+\sum_s f_s a_{ns}+\sum_k(h_k^{hold} I_{nk}+\ell_k(D_{nk}-q_{nk})+w_k W_{nk}+\mathbf 1_{t=30}\tau_k h_{nk})\right]
```
Cash includes purchases and activation; prepaid orders are not charged again. Inventory I equals prior ending stock + exogenous receipts + accepted orders reaching their quoted lead − served − expiry. A separate old-cohort balance captures the only within-horizon expiry cohort in each SKU, while all later-expiring batches/new purchases are equivalent within this no-sharing horizon and independently replayed by original batch ID in FEFO order. Receive-before-service SKU and shared warehouse slot capacities, demand bounds, nonnegative stock, supplier quotas/link eligibility, integer activation and pathwise cash. Terminal h >= max(target−I,0), soft under G1; separate hard test fixes h=0. Proportional rationing between two customer groups within each company/SKU avoids arbitrary group allocation at equal modeled unit shortage penalty. EBCI is the minimum positive-demand company/SKU service ratio per day, weighted mean across days and scenario probabilities. Not an aggregate kg/L sum or a nutrition indicator. No unconditional reserve during independent operation.

One decision vector per node; observation histories checked using realized demand, quotes, access and actual receipts, so common-prefix decisions are identical. This is a stochastic planning-tree optimization, not a deployed rolling-horizon policy. Held-out 400 G1 scenarios remain untouched. Stress tests solve each complete path offline with perfect future information; they are feasibility diagnostics, not fair policy comparisons or predictions. No pooling is enabled; S06 transfer restriction is therefore trivial. S07 zero cash, S05 zero new supply, S08 near-expiry applied. S08 consumes all old stock before expiry; a positive expiry case is explicitly tested in the reduced fixtures.

## Independent verification and results
Five hand-derived regression cases pass: lead time/shortage (20 QAR), expiry (2.2), cash (56), nonanticipative choice (20), terminal soft target (8). Replay reconstructs original batch IDs, FEFO, actual receipt schedules, pending pipelines, cash, quotas, supplier activation, capacity, terminal and costs independently of the optimizer matrix. Failure raises an exception. Solver also verifies matrix residuals and integer variables. Full soft/hard tree and all eight offline stress cases passed. See [result snapshot](results/SUMMARY.md), [planning paths](results/planning_paths.csv), [stress cases](results/stress_cases.csv), [tests](test_log.txt) and [G2 completion](../docs/G2_BASELINE_COMPLETION.md).

## Terminal insight
Original G1 soft terminal penalty is lower than purchase cost; every SKU ends at zero. Keep this original benchmark, do not conceal it. Hard terminal sensitivity enforces the existing two-day target in every leaf; higher cost and lower in-horizon service demonstrate a preparedness trade-off, not a benefit on all metrics. Compare G3 to B1 under identical terminal treatment, resource and information constraints; evaluate matched alternatives. Neither case is real Qatar operating data or evidence of Ni'mah's benefits.
