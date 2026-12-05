package com.example.model

object ZadBenchmarkData {

    val presetScenarios: List<PresetScenario> = listOf(
        PresetScenario(
            id = "P01",
            code = "P01",
            title = "Normal Operations",
            family = DisruptionFamily.NORMAL,
            activeDay = 8,
            affectedDistributor = null,
            narrative = "Steady-state synthetic baseline across A, B, and C. Minor batch balancing transfers keep fill rate near 98%."
        ),
        PresetScenario(
            id = "P04",
            code = "P04",
            title = "Localized Port Delay",
            family = DisruptionFamily.LOCALIZED,
            activeDay = 11,
            affectedDistributor = DistributorId.B,
            narrative = "Distributor B faces a 4-day supplier S1 link disruption on Rice and Milk UHT while A & C hold surplus long-life stock."
        ),
        PresetScenario(
            id = "P08",
            code = "P08",
            title = "Regional Demand Surge",
            family = DisruptionFamily.DEMAND_SURGE,
            activeDay = 14,
            affectedDistributor = DistributorId.A,
            narrative = "Distributor A experiences +38% essential-basket demand surge; conditional Ni'mah transfers stabilize daily EBCI."
        ),
        PresetScenario(
            id = "P12",
            code = "P12",
            title = "Market-Wide Shock",
            family = DisruptionFamily.MARKET_WIDE,
            activeDay = 16,
            affectedDistributor = null,
            narrative = "Shared supplier capacity falls across all hubs. Ni'mah mitigates worst-day zero-service risk, but total shortage persists."
        )
    )

    val architectureLayers: List<ArchitectureLayerStatus> = listOf(
        ArchitectureLayerStatus("01", "Food & Risk Intel", "Observation-only stream (no trained AI)", "ACTIVE"),
        ArchitectureLayerStatus("02", "ThermoReserve Twin", "Ambient FEFO cohort & slot ledger", "SYNCED"),
        ArchitectureLayerStatus("03", "Scenario Lab", "6-family geopolitical stress mixture", "READY"),
        ArchitectureLayerStatus("04", "ACAFCO 2.0 Engine", "Ni'mah transfers + zero-sum guard", "OPTIMAL"),
        ArchitectureLayerStatus("05", "MPC Controller", "G4-MPC-1.0 • 14-day persistence horizon", "FROZEN"),
        ArchitectureLayerStatus("06", "Human Authorization", "Dispatch requires operator sign-off", "GATED")
    )

    // Table 7: Complete 400-path evaluation of the frozen G4 controller
    val g5PolicyMetrics: List<G5PolicyMetric> = listOf(
        G5PolicyMetric(
            policy = PolicyType.NO_SHARING,
            economicCostQar = 196596.283,
            cashQar = 149690.118,
            meanDailyEbci = 83.334,
            normalizedShortagePct = 8.861,
            cvar90Pct = 37.465,
            cvar95Pct = 47.350
        ),
        G5PolicyMetric(
            policy = PolicyType.PHYSICAL,
            economicCostQar = 195900.494,
            cashQar = 150886.791,
            meanDailyEbci = 85.591,
            normalizedShortagePct = 8.432,
            cvar90Pct = 37.689,
            cvar95Pct = 47.519
        ),
        G5PolicyMetric(
            policy = PolicyType.GUARDED,
            economicCostQar = 195900.245,
            cashQar = 150964.502,
            meanDailyEbci = 85.667,
            normalizedShortagePct = 8.414,
            cvar90Pct = 37.674,
            cvar95Pct = 47.512
        )
    )

    // Table 8: Paired effects of guarded cooperation vs no sharing (10,000 bootstrap replicates)
    val pairedEffects: List<PairedBootstrapEffect> = listOf(
        PairedBootstrapEffect("Economic Cost", "QAR", -696.038, -852.913, -548.638, isFavorable = true),
        PairedBootstrapEffect("Cash Expenditure", "QAR", 1274.384, 1072.520, 1476.199, isFavorable = false),
        PairedBootstrapEffect("Daily EBCI", "pp", 2.333, 2.099, 2.578, isFavorable = true),
        PairedBootstrapEffect("Normalized Shortage", "pp", -0.447, -0.519, -0.375, isFavorable = true),
        PairedBootstrapEffect("CVaR90 Shortage", "pp", 0.209, 0.106, 0.320, isFavorable = false)
    )

    // Table 6: G4 portfolio benchmark across 5 observed operating states
    val portfolioBenchmarks: List<PortfolioBenchmarkRow> = listOf(
        PortfolioBenchmarkRow("Enumeration", 130, 2.949, "5/5", "Exact baseline reference"),
        PortfolioBenchmarkRow("Greedy Search", 65, 1.436, "5/5", "Preferred at 3-firm scale"),
        PortfolioBenchmarkRow("Beam (width 2)", 90, 1.987, "5/5", "Bounded frontier expansion"),
        PortfolioBenchmarkRow("CGPO (width 2)", 106, 2.329, "5/5", "18.5% fewer calls than exact; > greedy")
    )

    fun buildInventoryForScenario(
        scenario: PresetScenario,
        day: Int
    ): List<CommodityInventoryState> {
        val list = mutableListOf<CommodityInventoryState>()
        DistributorId.entries.forEach { dist ->
            CommodityId.entries.forEach { sku ->
                val demand = sku.dailyDemand(dist)
                val reserveTarget = demand * 2
                val baseCoverageDays = when (dist) {
                    DistributorId.A -> if (scenario.affectedDistributor == DistributorId.A) 2.2 else 6.4
                    DistributorId.B -> if (scenario.affectedDistributor == DistributorId.B) 1.5 else 5.8
                    DistributorId.C -> 7.2
                }
                val marketStress = if (scenario.family == DisruptionFamily.MARKET_WIDE) 0.52 else 1.0
                val dayDrift = ((day % 5) - 2) * 0.12
                val skuBias = when (sku) {
                    CommodityId.RICE -> 0.4
                    CommodityId.SUGAR -> 0.6
                    CommodityId.OIL -> -0.2
                    CommodityId.FLOUR -> -0.1
                    CommodityId.MILK -> -0.35
                }
                val effectiveDays = (baseCoverageDays * marketStress + dayDrift + skuBias).coerceAtLeast(0.8)
                val onHand = (demand * effectiveDays).toInt()
                val pipeline = if (scenario.affectedDistributor == dist || scenario.family == DisruptionFamily.MARKET_WIDE) {
                    (demand * 1.5).toInt()
                } else {
                    (demand * 3.0).toInt()
                }
                val earlierLotQty = (onHand * 0.24).toInt()
                val mainLotQty = (onHand - earlierLotQty).coerceAtLeast(0)
                val earlierLife = (sku.refShelfLifeDays * 0.22).toInt().coerceAtLeast(18)
                val mainLife = (sku.refShelfLifeDays - day).coerceAtLeast(45)
                list.add(
                    CommodityInventoryState(
                        commodity = sku,
                        distributor = dist,
                        onHandQty = onHand,
                        pendingPipelineQty = pipeline,
                        reserveTargetQty = reserveTarget,
                        dailyDemand = demand,
                        cohorts = listOf(
                            ExpiryCohort(
                                batchId = "${dist.code}-${sku.name.take(2)}-L1",
                                quantity = earlierLotQty,
                                remainingDays = earlierLife,
                                isTransferEligible = false // Earlier-expiring cohort excluded from transfers per G3/G4 rule
                            ),
                            ExpiryCohort(
                                batchId = "${dist.code}-${sku.name.take(2)}-L2",
                                quantity = mainLotQty,
                                remainingDays = mainLife,
                                isTransferEligible = mainLife > 60
                            )
                        )
                    )
                )
            }
        }
        return list
    }

    fun buildProposalsForScenario(
        scenario: PresetScenario,
        day: Int,
        policy: PolicyType
    ): List<DecisionProposal> {
        if (policy == PolicyType.NO_SHARING) {
            return listOf(
                DecisionProposal(
                    id = "ORD-${scenario.code}-D$day-1",
                    day = day,
                    kind = ProposalKind.EMERGENCY_PROCUREMENT,
                    commodity = CommodityId.MILK,
                    fromDistributor = null,
                    toDistributor = scenario.affectedDistributor ?: DistributorId.B,
                    quantity = 180,
                    costOrTransferQar = 180 * CommodityId.MILK.unitPriceQar * 1.12,
                    compensationCapQar = 0.0,
                    donorReserveDaysAfter = 0.0,
                    batchRemainingLifeDays = 115,
                    projectedEbciGainPp = 1.15,
                    rationale = "Independent B1 replenishment only (inter-company Ni'mah transfers disabled). Uses allocated supplier quota."
                ),
                DecisionProposal(
                    id = "ORD-${scenario.code}-D$day-2",
                    day = day,
                    kind = ProposalKind.EMERGENCY_PROCUREMENT,
                    commodity = CommodityId.RICE,
                    fromDistributor = null,
                    toDistributor = scenario.affectedDistributor ?: DistributorId.A,
                    quantity = 260,
                    costOrTransferQar = 260 * CommodityId.RICE.unitPriceQar * 1.05,
                    compensationCapQar = 0.0,
                    donorReserveDaysAfter = 0.0,
                    batchRemainingLifeDays = 320,
                    projectedEbciGainPp = 0.90,
                    rationale = "Adaptive 14-day persistence procurement to protect 2-day terminal stock target."
                )
            )
        }

        val targetDist = scenario.affectedDistributor ?: DistributorId.B
        val donorPrimary = if (targetDist == DistributorId.C) DistributorId.A else DistributorId.C
        val donorSecondary = if (targetDist == DistributorId.A) DistributorId.B else DistributorId.A
        val guardText = if (policy == PolicyType.GUARDED) {
            "Zero-sum financial guard satisfied (+QAR 434 cap)."
        } else {
            "Physical sharing mode (no forecast financial guard)."
        }

        return listOf(
            DecisionProposal(
                id = "NIM-${scenario.code}-D$day-1",
                day = day,
                kind = ProposalKind.NIMAH_TRANSFER,
                commodity = CommodityId.RICE,
                fromDistributor = donorPrimary,
                toDistributor = targetDist,
                quantity = 140,
                costOrTransferQar = 140 * 0.42,
                compensationCapQar = if (policy == PolicyType.GUARDED) 434.0 else 0.0,
                donorReserveDaysAfter = 4.6,
                batchRemainingLifeDays = 310,
                projectedEbciGainPp = if (scenario.family == DisruptionFamily.LOCALIZED) 4.85 else 1.95,
                rationale = "Long-life lot (${donorPrimary.code}-RI-L2, 310d life) exceeds minimum receipt threshold. Donor retains 4.6d > 2.0d reserve. $guardText"
            ),
            DecisionProposal(
                id = "NIM-${scenario.code}-D$day-2",
                day = day,
                kind = ProposalKind.NIMAH_TRANSFER,
                commodity = CommodityId.MILK,
                fromDistributor = donorSecondary,
                toDistributor = targetDist,
                quantity = 85,
                costOrTransferQar = 85 * 0.55,
                compensationCapQar = if (policy == PolicyType.GUARDED) 327.25 else 0.0,
                donorReserveDaysAfter = 3.1,
                batchRemainingLifeDays = 108,
                projectedEbciGainPp = if (scenario.family == DisruptionFamily.LOCALIZED) 3.40 else 1.25,
                rationale = "Unopened shelf-stable UHT Milk cohort (${donorSecondary.code}-MI-L2). Earlier-expiring lot excluded per ThermoReserve FEFO gate."
            ),
            DecisionProposal(
                id = "ORD-${scenario.code}-D$day-3",
                day = day,
                kind = ProposalKind.EMERGENCY_PROCUREMENT,
                commodity = CommodityId.FLOUR,
                fromDistributor = null,
                toDistributor = targetDist,
                quantity = 210,
                costOrTransferQar = 210 * CommodityId.FLOUR.unitPriceQar * 1.08,
                compensationCapQar = 0.0,
                donorReserveDaysAfter = 0.0,
                batchRemainingLifeDays = 142,
                projectedEbciGainPp = 1.40,
                rationale = "Alternative supplier S2 activation within cash budget to cover multi-day lead time gap."
            )
        )
    }

    fun buildTransferArcs(
        scenario: PresetScenario,
        proposals: List<DecisionProposal>
    ): List<TransferArcState> {
        val allPairs = listOf(
            DistributorId.A to DistributorId.B,
            DistributorId.B to DistributorId.A,
            DistributorId.A to DistributorId.C,
            DistributorId.C to DistributorId.A,
            DistributorId.B to DistributorId.C,
            DistributorId.C to DistributorId.B
        )
        return allPairs.map { (from, to) ->
            val matching = proposals.firstOrNull {
                it.kind == ProposalKind.NIMAH_TRANSFER &&
                    it.fromDistributor == from &&
                    it.toDistributor == to &&
                    it.status != ProposalStatus.REJECTED_FALLBACK
            }
            TransferArcState(
                from = from,
                to = to,
                transitDays = 1,
                activeFlowQty = matching?.quantity ?: 0,
                activeCommodity = matching?.commodity,
                slotUtilizationPct = if (matching != null) 68 else 18,
                rightsActive = scenario.family != DisruptionFamily.MARKET_WIDE || matching != null
            )
        }
    }
}
