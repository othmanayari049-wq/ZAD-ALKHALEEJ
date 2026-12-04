# ThermoReserve — five-commodity storage and preservation
For the current five-food application, ThermoReserve is an ambient storage quality, shelf-life, capacity and cost module. Milk initially assumed unopened shelf-stable long-life product (e.g. UHT); team confirmation required. Fresh refrigerated milk is not silently included. If it is selected later, define a separate SKU and validate cold-chain and handling requirements before modeling. No chicken or frozen-food refrigeration control.

| Commodity | Considerations (product specifications determine limits) |
|---|---|
| Rice | moisture, pests, packaging, shelf life |
| Sugar | moisture, contamination, packaging integrity |
| Cooking oil | heat/light, oxidation, packaging, expiry |
| Wheat flour | humidity, pests, quality, shelf life |
| Milk | specific SKU, intact packaging, label expiry/storage instructions; unopened long-life product only in initial ambient scenario |

Track lot, quantity, unit, expiry, storage specification, condition observation, damage status and owner. FEFO (first-expiring first-out) among suitable stock, subject to delivery and customer requirements. Minimum usable shelf life at receipt: remaining life >= transport time + recipient minimum required life; check transit conditions as well. Reject unsafe, damaged or expired stock; never optimize safety away. Distinguish expiry from excess stock (not all excess becomes waste). Use appropriate storage capacity units, holding costs, quality losses and measured energy cost where available. Record disposal separately, no mixing kg and L. No claim of actual waste prevention or energy savings before experiments.

Future: validated temperature/quality sensing, GS1 EPCIS events, energy/shelf-life modeling calibrated to data; refrigeration optimization only if approved scope changes. 
