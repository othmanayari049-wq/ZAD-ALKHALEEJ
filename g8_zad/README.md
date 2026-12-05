# ZAD-ALKHALEEJ — G8.8 | Qatar-inspired resilience intelligence

ZAD-ALKHALEEJ (زاد الخليج) is the final project and website brand. This branding-only release preserves the Qatar-inspired visual system and all existing features. Original vector logo combines a stylized Qatar-inspired maroon/ivory serrated motif, dhow, grain and gold accents. It is not an official government or GCC emblem. Dark and light themes, keyboard navigation, reduced-motion preferences and responsive layouts are included.

## Install and launch (Windows PowerShell)

```powershell
cd "$HOME\ZAD-ALKHALEEJ"
Expand-Archive -Path "$HOME\Downloads\ZAD_ALKHALEEJ_Website.zip" -DestinationPath "." -Force
python g8_zad/launch.py
```

Open http://127.0.0.1:8771/. Use a separate terminal for:

```powershell
cd "$HOME\ZAD-ALKHALEEJ"
python g8_zad/verify_replays.py
python g8_zad/smoke_test.py --live
```

The release uses the existing G6 bundle and frozen G4 solver, via the existing HTTP handler. It does not change G4, G5, G6, or ATLAS. Port 8771 is separate. No new frontend dependencies, CDN, paid maps, or API keys. Requires the already working G6 dependencies and its built `g6/bundle.json`. If the bundle is stale, run `python g6/build.py`. The live test requires Playwright and Chromium (already installed for the previous tests). Local loopback only. Stop with Ctrl+C.

## Demonstration sequence

1. Control tower: select P04, choose Guarded Ni'mah and a commodity. Inspect a route, focus the map, play the 30-day simulation; switch policy and inspect changes. Use the scenario controls to launch a real new run.
2. Optimization studio: replay six stages for an inspected day; choose any of 15 company–SKU pairs. View actual observed conditions, persistence horizon illustration, accepted order/transfer commitments, observable safeguards, closing stock and exact EBCI arithmetic. Compare policy costs. Stage animation explains recorded decisions, not internal optimizer iterations. Forecast internals, MILP candidate iterations and objective telemetry are not exported by G6; do not misrepresent them.
3. Calculation lab: independently compute the exact reduced Ni'mah LP as parameters change. The feasible region is 0 ≤ y ≤ min(lim,cap), y/10 ≤ q ≤ y; s eliminated from y ≤ s ≤ 10q and s ≤ cap. Objective fixed+y−10q, optimum q=y at maximal feasible y, min feasible settlement s=y. Sweep trial points along q=y; not a recording of a solver's internal search. Six LP cases use G5 MATLAB verification constants; CVaR is not implemented in this interactive lab. The separate G5 MATLAB test checked weighted CVaR as its seventh case.
4. Simulation theatre: choose one of nine recorded experiments (G8.1, G8.2, seven G8.3 scenarios). Independent simulation clock, clickable timelines and charts, six metric choices, visual stock comparison, rice dispatch/receipt timing, export and source hashes. 26 policy runs / 780 policy-days, original CSVs preserved in `replay_sources/`. G8.1 economic cost unavailable; G8.2 guarded targets differ; G8.3 no material cooperation effect. These are separate heuristic model exports, not a recreation of Simulink or full MPC. No simulation re-execution is implied by theatre playback.
5. Digital twin, scenario studio, policy analytics, decision ledger, evidence laboratory and governance retain ATLAS features. Ctrl+K opens a searchable workspace palette. Map focus is reversible (Esc). The new map retains 44 reference locations, 53 illustrative corridors and four chokepoints. It does NOT calculate actual geographic routing; source classes, not actual ports, are the optimizer inputs.

## Verification in packaging environment

- Original ATLAS regression plus new UI tests passed in Chromium using a clearly marked synthetic UI fixture for Python records, and original MATLAB exports for the theatre. Tested stage selection/replay, matrix filters, calculation controls and sweep, 9 experiment choices and playback, CSV export, keyboard command search, map focus, and mobile overflow. Fixture is not bundled as research data. Screenshots of control tower/optimizer use fixture; calculation screenshot uses the actual reduced equation; theatre uses the original experiment CSVs.
- Exact reduced LP formula independently cross-checked in 256 cases (six reference cases plus 250 deterministic pseudorandom inputs) using SciPy HiGHS; maximum objective discrepancy zero in that test. This validates the reduced formula, not the full network optimizer.
- All 780 imported policy-day records and the original source hashes verified by `verify_replays.py`.
- Python and JavaScript syntax passed. The actual new live integration is pending the user's local execution. Previously passing ATLAS tests are not claimed as tests of this release.

## Geographic attribution and limits

Natural Earth low-resolution admin-0 country geometry, public domain, bundled from local pyogrio Natural Earth fixture; exact dataset version not established. Regional reference geometry, clipped, equirectangular projection. https://www.naturalearthdata.com/downloads/110m-cultural-vectors/110m-admin-0-countries/ ; https://www.naturalearthdata.com/about/terms-of-use/ . Chokepoint reference: U.S. Energy Information Administration, https://www.eia.gov/international/analysis/special-topics/World_Oil_Transit_Chokepoints . Manually authored route waypoints and reference nodes are illustrative, not navigational tracks, actual contracts, real traffic or verified route-specific capacities. Mode-to-supplier-class mapping is a UI scenario proxy. All operational figures are sourced from the frozen solver's existing records or actual new response. No real-company data, trained forecasting AI, authenticated multi-user deployment, validated real-world effects, or actual transactions. G5 evidence remains separate from custom development scenarios and MATLAB exports.

## Branding-only release
No optimization code, simulation data, logo artwork, CSS rules or layout were changed. A smaller wordmark font keeps the longer name within the existing navigation rail. The new folder and port prevent overwriting earlier releases. Use capture.py to capture the local computed scenarios.
