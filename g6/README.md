# G6 — ZAD research proof of concept

Application integration of G4-MPC-1.0 and the G5 evidence, 5 Dec 2026. All operational quantities are synthetic; no real companies, transactions or public deployment. No changes to the frozen solver. This is not a fully validated enterprise product.

## Fastest demonstration
Open `g6/ZAD_Research_Demo.html` in a regular browser (the complete ZIP includes this file). No internet, Python, installation or server required. Four presets are actual freshly executed G4 runs, not mock values. Offline mode supports scenario, policy, day and company selection, outcome chart, inventory, batch and shipment ledgers, orders, Ni'mah, projected/ex-post participation and JSON export. It cannot calculate new scenarios. Scientific evidence is sourced from G5 summary/audit/supplement files. The default P04 day 8 is an illustrative localized disruption snapshot, not a representative statistic. Switch to P12 and S05 to expose limitations.

## Live local solver
From the repository or extracted package root (Python 3.13.5 used, NumPy 2.3.5, SciPy 1.17.0):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r g2/requirements.txt
python g6/build.py # optional if the standalone HTML already exists; required on fresh git clone
python g6/serve.py
```

Open http://127.0.0.1:8765/ if not opened automatically. Expand Custom disruption; configure start, duration, supplier availability, demand, local B access/demand, price, regular lead delay and transfer capacity. Run all three matched policies. Each new run executes 90 network-days, current-day inputs only, with accepted action checks. Presets remain replays. Stop server with Ctrl+C. Bind loopback only; do not expose to public internet. The local solver uses the existing 14-day persistence forecast and soft terminal penalty; no online CVaR, no trained AI and no CGPO-driven action selection. The custom scenario is exploratory, not new held-out validation.

## Research validation
- 22 frozen source/input hashes match.
- Four solver presets × three policies × 30 days = 360 network-days independently audited using G5 ledger, plus lot reconciliation and positive transfer/order timing checks.
- Six invalid custom configurations rejected; scenario boundaries checked.
- Desktop and mobile browser rendering/interaction verified with Playwright Chromium by loading the HTML into an isolated page. This environment blocks direct file:// and localhost browser navigation. Real HTTP verified separately with Python urllib: health, HTML delivery, custom run, 90 independently audited network-days, blocked transfers during zero-capacity shock, invalid request HTTP 400. Direct browser end-to-end test available via `--direct` on a normal local browser; not executed here.
- G5 results: 400 synthetic holdouts, 1200 policy runs, 36000 independently audited network-days; modeled economic cost -696.04 QAR, daily EBCI +2.333 pp, tail CVaR90 +0.209 pp (unfavorable), both realized safeguards only 20/400. No waste reduction established; no commercial readiness or real-world generalization claim.

```powershell
python g6/test_g6.py
# Optional browser smoke test: pip install playwright; playwright install chromium
python g6/browser_test.py
# Start local server in separate terminal first
python g6/http_test.py
python g6/browser_test.py --direct
```

Generated `bundle.json`, `ZAD_Research_Demo.html` and preview PNGs are provided in the ZIP; rebuild from source in GitHub. No new holdout scenarios were used or policy tuning performed. G5 evaluation data are consumed. All user-entered values are validated; no real data input or external execution. A public link, actual ERP integration, authorization/security review and pilots remain Round 2 tasks. 

## Suggested demo sequence
1. Open P04 guarded mode on day 8. Compare daily EBCI with no sharing and inspect inventory and recommendations; switch company B to see the local imbalance.
2. Show delayed Ni'mah receipts, reserve and batch eligibility; inspect projected/ex-post participation separately.
3. Switch P12 and S05: cooperation cannot eliminate severe or common scarcity; show economic warnings.
4. Open scientific evidence: full held-out results, intervals, all five foods and adverse tail/participation outcomes. The localized example is not the full evaluation.
5. If local Python is available, run a new custom disruption and inspect the generated matched results. No fabricated business benefit, data or deployment claim.
