# Synthetic parameter design and sensitivity register
All operating assumptions here are deliberately fictional, not measured or calibrated to Qatar. The aim is to create a varied, internally consistent benchmark before any optimization or tuning. Public evidence only motivates commodity relevance, not coefficient values. Do not quote any table here as actual company prices, warehouse sizes, stocks or demand. Team/domain review remains pending.

| SKU | Unit | Base cost QAR/unit | Holding QAR/unit/day | Shortage penalty QAR/unit | Disposal QAR/unit | Remaining life at dispatch days | Receipt min life days | Units per modeled slot |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| rice | kg | 3.10 | .018 | 5.30 | .45 | 330 | 14 | 750 |
| sugar | kg | 2.35 | .014 | 4.10 | .35 | 360 | 14 | 750 |
| oil | L | 5.25 | .026 | 8.20 | .75 | 240 | 21 | 480 |
| flour | kg | 2.65 | .017 | 4.80 | .45 | 150 | 10 | 600 |
| milk | L | 3.85 | .024 | 6.60 | .80 | 120 | 10 | 480 |

Life values are synthetic remaining life, not shelf-life safety guidance. Manufacturer labels govern real use. UHT unopened shelf-stable assumption avoids imposing cold chain; product-specific actual storage conditions to be verified. Oil/milk trade records kg, operational L, no implied conversion.

## Company design
| Firm | Rice kg/day | Sugar kg/day | Oil L/day | Flour kg/day | Milk L/day | New cash QAR |
|---|---:|---:|---:|---:|---:|---:|
| A | 210 | 125 | 100 | 185 | 95 | 105000 |
| B | 230 | 110 | 120 | 155 | 115 | 92000 |
| C | 175 | 145 | 95 | 210 | 100 | 116000 |

Opening coverage (days by rice/sugar/oil/flour/milk): A 9/8/6/5/7; B 4/5/5/7/4; C 7/10/8/8/9. Opening quantity = reference demand × coverage. 8%, 37% (floored), remaining batch shares; expiry varied to expose age effects. Initial stock fits 18-day per-SKU capacity and shared slots (86% of sum of dedicated max slots). Prepaid initial shipments day 3 and day 8 scheduled (2 and 3 reference demand days); realized delays by scenario. Donor reserve and terminal target 2 reference days, daily service target 90%; no guarantee. Settlement caps A18k/B15k/C20k. All fictional.

Regular/alternate/emergency supplier capacity = floor(network reference demand × 1.15/.65/.40), cost multipliers 1/1.17/1.42, leads 5/8/2 days, once-per-firm activation fees 0/250/180 QAR. Shared capacities constrain sum across firms. Alternative and emergency capacity not infinite. Access limits individual daily demand ×1.5/1/.8 rounded upward. Inter-firm 1–2 day lead, arc 2.5 handling slots/day; rights per arc/day 0.8 reference days, per arc/horizon 2 days, aggregate donor per-SKU/horizon 4 days, native-unit transport cash coefficient from 0.14+0.04*sku_index+0.03*(sender_index+recipient_index). No actual agreements.

## Scenario design
| Family | Assumed planning mixture | Mechanism |
|---|---:|---|
| normal | 20% | routine variation |
| local_B | 20% | B demand rises and access to regular supplier falls |
| temporary | 20% | temporary shared regular capacity reduction |
| prolonged | 15% | longer supply reduction and increased prices/delays |
| demand_surge | 15% | stronger demand with relatively available supply |
| market_wide | 10% | correlated demand, price, capacity and transit pressure |
Planning variants equally weighted within family; common initial 4 days, family branch 5, variant branch 12; disrupted variant ends 15 or 25. Evaluation separate 400 draws, sampled family weights, random onset 3–10 and duration 5–24 (normal none), bounded at day 30; seed stable. Daily triangular integer noise (sum of two independent uniforms [-25,25] per-mille) around common shock levels, clamped. Drivers are design stressors, not estimated stochastic law. Correlations through shared regime and daily global factors, not fitted covariance. See generate.mjs for precise equations. Stress cases intentionally include zero new supply, no sharing, zero budget and near-expiry. No tuning to favor ZAD.

## Pre-specified sensitivity (future experiments; not generated as outcome claims)
- Cash 0.5/0.75/1/1.25/1.5 × base; shortage penalty 0.5/1/2; holding and transport 0.5/1/2.
- Donor reserve 1/2/4 reference days; authorized share cap 0/0.5/1/1.5 ×; 0.8/0.9/0.95 service target; terminal target 1/2/4 days.
- Shelf life and age distribution shorter/base/longer synthetic variants within product assumptions; lead times plus 0/2/5 days; warehouse capacity 0.75/1/1.25 with opening feasibility checked.
- Correlated market-wide severity, local vs shared shock, onset/duration, scenario probabilities (do not retroactively tune holdout), CVaR alpha .75/.90/.95. 400 equally weighted held-out draws yield ~20 observations in worst 5%; uncertainty must be reported, increase sample if needed.
- Scale firms and horizons only after exact small-case baseline; compare paired instances, budgets, information and constraints. Use separate development draws when choosing parameters; do not tune on frozen evaluation set.

## Missing real inputs to request later
Actual SKU labels and dates, anonymized supplier quotes and schedules, order/demand history, warehouse SKU/slot capacity, stock ownership/expiry and conditions, operating costs, shortage economics, transfer contracts and approval/lead times, per-company service policy and cash budgets. National trade data cannot substitute. See [market context](../../docs/MARKET_EVIDENCE.md).
