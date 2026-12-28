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

# Addendum: real competing importers and sourced values (written before any result below was computed)
Date: 28 December 2026. Seen before writing: the main results above; file structure, units and the count of regular importers per product in the customs records. Not seen: any importer's falls, how other importers did in those months, or any run with the values below.

## A. Real competing food firms (Argentina, customs import records)
Source: ARCA (tax and customs authority), "Informacion de comercio exterior", item-level import declarations with the importer's name, monthly; converted copy at huggingface.co/datasets/alexbozz1/arca-importaciones-argentina (checksums checked; a sample compared with the official files). October 2018 to August 2026; months missing from the copy are treated as missing, not zero.
- Measure: FOB dollars per firm, product (8-digit code) and month, because many foods are recorded in packs, not kilograms. Check: weight, for records in kilograms or tonnes.
- Products, main set: codes with at least 3 regular importers in at least 36 months whose official text names one food, so that one firm's stock could serve another's customers: 0203.29.00, 0302.14.00, 0701.90.00, 0803.10.00, 0803.90.00, 0804.30.00, 0804.40.00, 0807.20.00, 0810.50.00, 0901.11.10, 0901.21.00, 0910.11.00, 1604.14.10, 1604.20.10, 1803.10.00, 1804.00.00, 1805.00.00, 1905.32.00, 2005.80.00, 2008.91.00, 2106.10.00. Check: every edible code (chapters 02-04, 07-11, 15-22) meeting the count.
- Regular importer in month t: imports in at least 10 of the 12 months before t. Usual supply u: mean of those months.
- Cut: a regular importer receives less than 50% of 2u over months t and t+1. One event per firm until two-month receipts are back to 75% of u. Main set: events that recover within 12 months (a firm that never returns may have left the product by choice); start no later than August 2025. Checks: below 25%; three-month window; all events.
- Questions: (1) in the same two months, what share of their usual supply did the product's other regular importers receive, together and singly; compared with the same figure in months without a cut to the firm; (2) how much extra supply the others would have needed to cover the whole gap, as a share of their usual supply, to compare with spare supply of 20% and 50%; (3) how often a regular importer is cut, per year.
- Limits known now: a fall in a firm's imports is not always a supplier failure (it can be the firm's sales, credit or licences); seasons make falls look common, which works against sharing.

## B. Simulator driven by the recorded firms (environment R)
Each cut event gives one run per item-state group. The hit firm and the n-1 largest other regular importers of the product (events with fewer are dropped) become the n firms. From the event month, for 12 months, a firm that is itself in a cut has supply limited to its recorded monthly receipts / u (at most the usual limit) until it recovers; a firm not in a cut has the usual limit. Onset day, start day and groups as in the main test. Policies: the ones already tuned, unchanged.

## C. Sourced values in place of assumed ones
- Lost sale: gross margin / cost of goods, US grocery wholesalers 2024 (Census AIES): 159.2/(897.0-159.2) = 0.216.
- Supplier limit: 1/capacity use in US food manufacturing, 83.0% in 2026 Q3 (Federal Reserve G.17): 1.20.
- Holding: cost of capital of food wholesalers 6.5% (Damodaran, January 2026) + storage 19.37 dollars a pallet and month on a pallet of one short ton worth 1,315 dollars (Commodity Flow Survey 2022, SCTG 06+07) = 17.7%; total 24% a year. Spoilage not included.
- Transfer: 100 miles with an empty return at 2.336 dollars a mile (ATRI) with 20 tons, plus pallet handling at both ends (8.75 each) = 40.9 dollars a ton = 0.03. Distance and load are assumptions.
- Lead time stays 7 days (no public source for distributors); 3, 14 and 28 already tested.
Policies re-tuned on the tuning data with these values, then run once on the test set in N, L, C and R. Also: the sharing effect with the safety stock that gives 27 days of stock, the 2024 average of US grocery wholesalers (Census).
All results are reported whatever their sign; if sharing loses its value with sourced values, the paper says so.
