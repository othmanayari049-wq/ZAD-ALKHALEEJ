package com.example.model

enum class DashboardTab(val label: String) {
    COMMAND("Command"),
    DIGITAL_TWIN("Digital Twin"),
    SCENARIO_LAB("Scenario Lab"),
    EVIDENCE("Evidence")
}

enum class CommodityId(
    val title: String,
    val arabicName: String,
    val unit: String,
    val hsCode: String,
    val qatarImportTonnes: Double,
    val qatarImportUsdM: Double,
    val unitPriceQar: Double,
    val refShelfLifeDays: Int,
    val demandA: Int,
    val demandB: Int,
    val demandC: Int,
    val g5NoShareShortage: Double,
    val g5GuardedShortage: Double,
    val g5FillGainPp: Double,
    val g5GuardedTransfer: Double
) {
    RICE(
        title = "Rice",
        arabicName = "الأرز",
        unit = "kg",
        hsCode = "1006",
        qatarImportTonnes = 214290.00,
        qatarImportUsdM = 201.72,
        unitPriceQar = 3.10,
        refShelfLifeDays = 330,
        demandA = 210,
        demandB = 230,
        demandC = 175,
        g5NoShareShortage = 1760.79,
        g5GuardedShortage = 1656.04,
        g5FillGainPp = 0.530,
        g5GuardedTransfer = 350.35
    ),
    SUGAR(
        title = "Sugar",
        arabicName = "السكر",
        unit = "kg",
        hsCode = "170199",
        qatarImportTonnes = 84090.30,
        qatarImportUsdM = 58.83,
        unitPriceQar = 2.35,
        refShelfLifeDays = 360,
        demandA = 125,
        demandB = 110,
        demandC = 145,
        g5NoShareShortage = 887.76,
        g5GuardedShortage = 823.77,
        g5FillGainPp = 0.527,
        g5GuardedTransfer = 315.29
    ),
    OIL(
        title = "Cooking Oil",
        arabicName = "زيت الطعام",
        unit = "L",
        hsCode = "151219",
        qatarImportTonnes = 10627.50,
        qatarImportUsdM = 13.17,
        unitPriceQar = 5.25,
        refShelfLifeDays = 240,
        demandA = 100,
        demandB = 120,
        demandC = 95,
        g5NoShareShortage = 1212.81,
        g5GuardedShortage = 1167.61,
        g5FillGainPp = 0.447,
        g5GuardedTransfer = 127.57
    ),
    FLOUR(
        title = "Wheat Flour",
        arabicName = "دقيق القمح",
        unit = "kg",
        hsCode = "110100",
        qatarImportTonnes = 27773.20,
        qatarImportUsdM = 16.31,
        unitPriceQar = 2.65,
        refShelfLifeDays = 150,
        demandA = 185,
        demandB = 155,
        demandC = 210,
        g5NoShareShortage = 1400.88,
        g5GuardedShortage = 1333.91,
        g5FillGainPp = 0.378,
        g5GuardedTransfer = 224.46
    ),
    MILK(
        title = "Milk (UHT)",
        arabicName = "الحليب",
        unit = "L",
        hsCode = "040120",
        qatarImportTonnes = 3423.65,
        qatarImportUsdM = 5.79,
        unitPriceQar = 3.85,
        refShelfLifeDays = 120,
        demandA = 95,
        demandB = 115,
        demandC = 100,
        g5NoShareShortage = 905.84,
        g5GuardedShortage = 858.43,
        g5FillGainPp = 0.471,
        g5GuardedTransfer = 180.70
    );

    fun dailyDemand(distributor: DistributorId): Int = when (distributor) {
        DistributorId.A -> demandA
        DistributorId.B -> demandB
        DistributorId.C -> demandC
    }

    fun networkDailyDemand(): Int = demandA + demandB + demandC
}

enum class DistributorId(
    val code: String,
    val displayName: String,
    val hubLabel: String,
    val cashBudgetQar: Double,
    val slotCapacity: Int
) {
    A("A", "Dist. A", "Al-Doha Staples", 105000.0, 420),
    B("B", "Dist. B", "Lusail Logistics", 92000.0, 380),
    C("C", "Dist. C", "Al-Wakrah Wholesale", 116000.0, 460)
}

enum class PolicyType(val label: String, val shortLabel: String, val description: String) {
    NO_SHARING(
        label = "No Sharing (B1)",
        shortLabel = "No Sharing",
        description = "Same-state adaptive procurement; zero inter-company transfers."
    ),
    PHYSICAL(
        label = "Physical Ni'mah",
        shortLabel = "Physical",
        description = "Eligible long-life transfers with donor reserves, rights, and cash limits."
    ),
    GUARDED(
        label = "Guarded Cooperation",
        shortLabel = "Guarded",
        description = "Physical sharing plus forecast service & capped zero-sum financial guard."
    )
}

enum class DisruptionFamily(
    val label: String,
    val planningWeightPct: Int,
    val sampleN: Int,
    val g5SavingsQar: Double,
    val g5EbciGainPp: Double,
    val g5ShortageChangePp: Double,
    val summary: String
) {
    NORMAL(
        label = "Normal",
        planningWeightPct = 20,
        sampleN = 92,
        g5SavingsQar = 518.70,
        g5EbciGainPp = 1.794,
        g5ShortageChangePp = -0.267,
        summary = "Baseline deliveries and steady demand across all 3 hubs."
    ),
    LOCALIZED(
        label = "Localized",
        planningWeightPct = 20,
        sampleN = 67,
        g5SavingsQar = 3360.05,
        g5EbciGainPp = 5.813,
        g5ShortageChangePp = -1.619,
        summary = "Single-distributor port/supplier delay while peers hold surplus."
    ),
    TEMPORARY(
        label = "Temporary",
        planningWeightPct = 20,
        sampleN = 72,
        g5SavingsQar = 31.35,
        g5EbciGainPp = 1.785,
        g5ShortageChangePp = -0.354,
        summary = "Short multi-day lead-time spike before normal replenishment."
    ),
    PROLONGED(
        label = "Prolonged",
        planningWeightPct = 15,
        sampleN = 66,
        g5SavingsQar = -161.54,
        g5EbciGainPp = 1.073,
        g5ShortageChangePp = 0.168,
        summary = "Extended supplier constraint; sharing smooths worst day but adds cost."
    ),
    DEMAND_SURGE(
        label = "Demand Surge",
        planningWeightPct = 15,
        sampleN = 65,
        g5SavingsQar = 311.04,
        g5EbciGainPp = 2.149,
        g5ShortageChangePp = -0.539,
        summary = "Asymmetric regional demand spike across essential baskets."
    ),
    MARKET_WIDE(
        label = "Market-Wide",
        planningWeightPct = 10,
        sampleN = 38,
        g5SavingsQar = -164.25,
        g5EbciGainPp = 1.046,
        g5ShortageChangePp = 0.099,
        summary = "Systemic multi-supplier shock; redistribution cannot create missing supply."
    )
}

enum class ProposalStatus {
    PENDING,
    AUTHORIZED,
    REJECTED_FALLBACK
}

enum class ProposalKind {
    NIMAH_TRANSFER,
    EMERGENCY_PROCUREMENT
}

data class DecisionProposal(
    val id: String,
    val day: Int,
    val kind: ProposalKind,
    val commodity: CommodityId,
    val fromDistributor: DistributorId?,
    val toDistributor: DistributorId,
    val quantity: Int,
    val costOrTransferQar: Double,
    val compensationCapQar: Double,
    val donorReserveDaysAfter: Double,
    val batchRemainingLifeDays: Int,
    val projectedEbciGainPp: Double,
    val rationale: String,
    val status: ProposalStatus = ProposalStatus.PENDING
)

data class ExpiryCohort(
    val batchId: String,
    val quantity: Int,
    val remainingDays: Int,
    val isTransferEligible: Boolean
)

data class CommodityInventoryState(
    val commodity: CommodityId,
    val distributor: DistributorId,
    val onHandQty: Int,
    val pendingPipelineQty: Int,
    val reserveTargetQty: Int,
    val dailyDemand: Int,
    val cohorts: List<ExpiryCohort>
) {
    val coverageDays: Double
        get() = if (dailyDemand > 0) onHandQty.toDouble() / dailyDemand else 0.0
    val reserveRatio: Double
        get() = if (reserveTargetQty > 0) onHandQty.toDouble() / reserveTargetQty else 1.0
}

data class TransferArcState(
    val from: DistributorId,
    val to: DistributorId,
    val transitDays: Int,
    val activeFlowQty: Int,
    val activeCommodity: CommodityId?,
    val slotUtilizationPct: Int,
    val rightsActive: Boolean
)

data class PresetScenario(
    val id: String,
    val code: String,
    val title: String,
    val family: DisruptionFamily,
    val activeDay: Int,
    val affectedDistributor: DistributorId?,
    val narrative: String
)

data class SimulationDayPoint(
    val day: Int,
    val noShareEbci: Double,
    val physicalEbci: Double,
    val guardedEbci: Double,
    val noShareShortagePct: Double,
    val guardedShortagePct: Double
)

data class SimulationRunSummary(
    val family: DisruptionFamily,
    val lookaheadDays: Int,
    val reserveMultiplier: Double,
    val shockSeverity: Double,
    val noShareCostQar: Double,
    val physicalCostQar: Double,
    val guardedCostQar: Double,
    val noShareEbci: Double,
    val physicalEbci: Double,
    val guardedEbci: Double,
    val noShareShortagePct: Double,
    val guardedShortagePct: Double,
    val totalTransferredUnits: Int,
    val guardPassRatePct: Double,
    val trajectory: List<SimulationDayPoint>
)

data class ArchitectureLayerStatus(
    val index: String,
    val name: String,
    val detail: String,
    val statusText: String
)

data class G5PolicyMetric(
    val policy: PolicyType,
    val economicCostQar: Double,
    val cashQar: Double,
    val meanDailyEbci: Double,
    val normalizedShortagePct: Double,
    val cvar90Pct: Double,
    val cvar95Pct: Double
)

data class PairedBootstrapEffect(
    val label: String,
    val unit: String,
    val meanDiff: Double,
    val ciLow: Double,
    val ciHigh: Double,
    val isFavorable: Boolean
)

data class PortfolioBenchmarkRow(
    val method: String,
    val solverCalls: Int,
    val wallTimeSec: Double,
    val exactMatch: String,
    val note: String
)
