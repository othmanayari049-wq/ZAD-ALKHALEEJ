# ZAD strategic food basket — five items
Authoritative scope as of 4 December 2026. These are selected commercial products, not a complete national emergency diet.

| ID | Commodity | Arabic | Suggested unit | Initial storage focus |
|---|---|---|---|---|
| rice | Rice | الأرز | kg | ambient, packaging/moisture/pests |
| sugar | Sugar | السكر | kg | ambient, moisture/contamination |
| oil | Cooking oil | زيت الطعام | L or SKU native unit | heat/light, packaging, shelf life |
| flour | Wheat flour | دقيق القمح | kg | humidity, quality, expiry |
| milk | Milk | الحليب | L for liquid UHT; native unit for other SKU | unopened shelf-stable long-life milk proposed; follow product label |

Milk was added by project owner. Proposed initial SKU is shelf-stable long-life milk to retain ambient scope. Confirm exact SKU and unit with team. Tamween evaporated milk is distinct (MOCI lists 96 × 170 g); do not combine milk formats without explicit conversion and eligibility. Powdered milk may be a later separate SKU within milk category. Raw wheat and wheat flour differ; record correct HS code and sourcing, no direct equivalence.

MOCI published Tamween packs: rice 40 kg/bag, sugar 25 kg/bag, oil 12 L, milk 96 × 170 g cans. These are pack specifications, not monthly household entitlements, national consumption or procurement costs. Flour may have separate distribution arrangements. [MOCI supplies](https://www.moci.gov.qa/en/our-services/consumer/supplies/supply-commodities-and-animal-feed-rations/); [MOCI strategic stocks initiative](https://www.moci.gov.qa/en/mec_news/h-e-minister-of-commerce-and-industry-and-h-e-minister-of-municipality-and-environment-attend-signing-ceremony-of-contracts-to-raise-the-states-strategic-stock-of-food-commodities/).

## Data sources and provenance
Official Qatar GCO/MOCI/QNA, UN Comtrade, World Bank WITS, FAOSTAT; FoodData Central and FoodKeeper as supplementary references, verify product labels/local requirements. National imports are not company orders or Tamween-specific quantities. Distinguish kg, L, packs, cans, gross/net, product variants. Mark source, date, year, HS code, unit, method, limitations and origin (observed/synthetic/assumption). No mixing units. Actual commercial stocks, demand, lead times, capacities and cost not obtained. Leave unknown observations unknown and synthetic inputs explicit. No confidential operational data.

## Next data gate
See [market evidence](../docs/MARKET_EVIDENCE.md) for sourced 2024 trade context; these figures must not be used as actual company demand or UHT-specific imports. The next deliverable is a reproducible synthetic five-commodity instance with explicit units, seed, assumptions, supplier/demand scenarios and protected transfer conditions. See [execution plan](../docs/EXECUTION_PLAN.md).

## G1 delivered
[Canonical G1 dataset](g1/README.md): 420 synthetic scenarios and deterministic generator, with explicit units/assumptions, batch and pipeline records, shared supplier limits, protected transfer rights and structural validation report. The next task is exact baseline optimization (G2). Operational calibration and independent team/domain review remain pending. Public trade context is separate.
