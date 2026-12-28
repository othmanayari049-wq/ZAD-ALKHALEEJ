# Test plan for the real-data study (written before any policy was run on the test period)
Date: 28 December 2026.

## Why
An earlier version used only invented inputs, and compared a tuned stocking rule with an optimiser that held no safety stock. This study replaces the inputs with recorded data and gives every ordering policy the same planner, so that "good ordering" and "poor ordering" differ in one thing only: safety stock.

## Data
- Demand: M5 (Walmart), daily unit sales. Food items sold in every store of a state with a mean of at least 2 units a day from day 366 and no run of more than 14 days without sales (all days up to 1,941). Each store's demand stands for one distributor; stores of one state form a group (CA 4, TX 3, WI 3). 53 item-state groups.
  This filter uses the whole period, so it sees the test years; no policy result did.
- Supply: 78 port disruptions with weekly supply paths from the companion study (IMF PortWatch), split there before this study: 42 training, 35 test, 1 dropped.
- Tuning: year-long runs starting on days 401-721. Test: runs starting on days 1,251-1,571. The two sets share no evaluated day.

## Runs
One run per group and disruption: 100 warm-up days, 365 evaluated days, random start, disruption onset 0-90 days after the start, random firm hit. Three environments on the same demand: N no disruption, L the disruption hits one firm's supplier, C it hits every firm's supplier.

## Policies
- Ordering: rolling plan with safety stock k x (standard deviation of the lead-time forecast error). k=0 is the plan that trusts its forecast. k* minimises tuning cost without sharing.
- Sharing: a firm whose projected cover falls below a + transit days receives stock from partners with the most cover, which keep r days for themselves. (a, r) tuned with ordering fixed, separately for k=0 and k*. Joint tuning of (k, a, r) gives the re-optimised design.
- Reference: ideal pooling (free, instant), and a perfect-information linear programme on a sample.

## Base values (assumed; all varied later)
Lead time 7 days, transfer 1 day, supplier limit 1.5 x mean demand, holding 30% of unit cost a year, lost sale 0.5 x unit cost, transfer 0.05 x unit cost.

## Tuning weights
Expected cost of a year = (1-wL-wC) N + wL L + wC C, with wL = 0.039 x n x 0.55 and wC = 0.039 x 0.45: 0.039 is the observed yearly rate of a new disruption per port, 0.55 the share of disruptions in which no other tracked port of the country was down (39 of 71), n the group size.

## Outcomes
Primary: controllable cost (holding + lost sales + transfers + emergency premium) as % of the purchase cost of demand. Secondary: lost sales %, mean cover, share moved.
Primary comparisons, each in N, L and C: (1) ordering: k* minus k=0, no sharing; (2) sharing at k=0; (3) sharing at k*; (4) re-optimised design minus k* without sharing.
Intervals: 95%, two-way bootstrap (items; countries of the disruptions), 10,000 draws. Holm over the 12 primary comparisons.

## Further tests
Lead time 3, 14, 28; supplier limit 1.15, 1.25, 2; lost-sale cost 0.25, 1, 2; holding 15%, 60%, 200%; transfer cost 0.02, 0.10, 0.20; transfer time 2, 3; group of 2; all 10 stores; stricter and looser item filters; emergency supplier; disruption frequency x1-x20. Policies are re-tuned on tuning data for every setting.
Firm level: who gains and loses, and the transfer price that leaves every partner no worse off on average.
Real stockouts (FreshRetailNet-50K): how often a product is available in another store of the same city when one store has none, split by how widespread the stockout is. Compared with the simulator's figure for N, L, C.
Real distributor orders (SupplyGraph): variability of orders and delivery delay, to judge whether store demand is a fair stand-in.
All results are reported whatever their sign.
