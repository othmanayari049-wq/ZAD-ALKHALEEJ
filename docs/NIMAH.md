# Ni'mah Resilience Pool | نعمة
Voluntary collaborative emergency inventory network; not financial insurance, not a forced sharing or donation scheme. Ni'mah is the spirit of protecting food; ZAD is the platform; ACAFCO is the engine.

## Why
Independent firms can respond to uncertainty by ordering precautionary stock while another firm's inventory is insufficient. Pooling may reduce duplicated preparedness, unmet demand or waste when feasible. It cannot create stock during a correlated market-wide shortage. Existing lateral transshipment/risk-pooling research is a precedent, not novelty.

## Conditional sharing design
Participating companies keep ownership and physical stock in their warehouses. Advance agreement defines eligible SKUs/batches, maximum conditional quantity, eligibility window, recipient rules, quality, compensation method, lead time, logistics and cancellation. Actual dispatch is decided only after relevant observations arrive, optimized and independently verified, with both parties' authorization. No permanent blanket access; no government stock unless explicitly authorized.

```mermaid
flowchart TD
 A["Donor eligible stock"] --> B["Advance conditional permission"]
 C["Recipient shortage / forecast"] --> D["Updated scenario state"]
 B --> E["ACAFCO proposal"]
 D --> E
 E --> F["Check reserve/service, contract, batch safety, transport, financial conditions"]
 F --> G{"All checks and both approvals?"}
 G -->|Yes| H["Authorized dispatch / receipt / settlement"]
 G -->|No| I["Reject / revise / other recovery option"]
 H --> J["Update inventory and decision audit"]
```

## Protection rules
- Maximum authorized quantity and transfer only from eligible, safe stock with adequate remaining life after transport. Respect cold-chain requirement if a later approved milk SKU requires it; initial SKU shelf-stable.
- Donor's own demand and minimum reserve/service floors must be protected relative to the specified independent benchmark and scenario. Transfer cannot count in two warehouses or satisfy unmet demand before arrival.
- Participation condition: J_i(cooperative) - b_i <= J_i(independent), with b_i net compensation received (can be negative) and sum_i b_i=0 for budget-neutral modeled settlement. Define J_i cost/risk and evaluation horizon consistently. Cash compensation does not restore unavailable food; service protection separate. Compensation requires commercial consent, not automatic entitlement.
- Benchmark independent optimized decisions under the same budget, resources and information; disclose whether per-company budgets or network budgets are used. No guarantees for unseen outcomes; adverse scenarios may prevent any sharing.
- Only necessary data shared; no pricing coordination or market allocation, independent buying/selling authority. Regulatory/contractual review required.

## Candidate scientific contribution
Compare fixed advance transfer vs adaptive release after observed demand/deliveries; protected vs unprotected; pooling only vs combined procurement/reserve/transfer recovery. The prior narrow synthetic proof found that strict fixed protection could eliminate useful sharing, while conditional adaptive release restored modeled network benefits. See [evidence](evidence/INITIAL_PROOF.md). This does not establish multi-period performance. Extend to five commodities, lead times, batch safety, contractual participation, holdouts and sensitivity.

## Commercial model
Optional Ni'mah service; single-company ZAD Core has standalone value. Enterprise subscriptions and integration; collaborative preparedness as a future service (Resilience-as-a-Service is a marketing hypothesis). Validate incentives, willingness to pay, trust, audit, confidentiality, transfer price/compensation and responsibility for quality. No financial insurance or pooled premiums. See [governance](GOVERNANCE.md).
