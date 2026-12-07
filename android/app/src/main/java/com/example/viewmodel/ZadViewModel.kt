package com.example.viewmodel

import androidx.lifecycle.ViewModel
import com.example.model.CommodityInventoryState
import com.example.model.DashboardTab
import com.example.model.DecisionProposal
import com.example.model.DisruptionFamily
import com.example.model.DistributorId
import com.example.model.PolicyType
import com.example.model.PresetScenario
import com.example.model.ProposalKind
import com.example.model.ProposalStatus
import com.example.model.SimulationRunSummary
import com.example.model.TransferArcState
import com.example.model.ZadBenchmarkData
import com.example.simulation.MpcSimulator
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update

data class ZadUiState(
    val selectedTab: DashboardTab = DashboardTab.COMMAND,
    val selectedScenario: PresetScenario = ZadBenchmarkData.presetScenarios[1], // P04 Localized Port Delay
    val currentDay: Int = 11,
    val activePolicy: PolicyType = PolicyType.GUARDED,
    val selectedDistributorFilter: DistributorId? = null,
    val selectedLayerIndex: Int = 3, // Layer 04 ACAFCO 2.0 Engine
    val inventories: List<CommodityInventoryState> = emptyList(),
    val proposals: List<DecisionProposal> = emptyList(),
    val transferArcs: List<TransferArcState> = emptyList(),
    val auditLog: List<String> = emptyList(),
    val liveEbci: Double = 85.67,
    val liveEconomicCostQar: Double = 195900.25,
    val liveCashQar: Double = 150964.50,
    val liveShortagePct: Double = 8.41,
    val liveCvar90Pct: Double = 37.67,
    val labFamily: DisruptionFamily = DisruptionFamily.LOCALIZED,
    val labLookaheadDays: Int = 14,
    val labReserveMultiplier: Double = 1.0,
    val labShockSeverity: Double = 0.70,
    val simulationResult: SimulationRunSummary = MpcSimulator.run30DaySimulation(
        family = DisruptionFamily.LOCALIZED,
        lookaheadDays = 14,
        reserveMultiplier = 1.0,
        shockSeverity = 0.70
    )
)

class ZadViewModel : ViewModel() {

    private val _uiState = MutableStateFlow(ZadUiState())
    val uiState: StateFlow<ZadUiState> = _uiState.asStateFlow()

    init {
        refreshCommandSnapshot(
            scenario = _uiState.value.selectedScenario,
            day = _uiState.value.currentDay,
            policy = _uiState.value.activePolicy,
            keepAudit = false
        )
    }

    fun selectTab(tab: DashboardTab) {
        _uiState.update { it.copy(selectedTab = tab) }
    }

    fun selectScenario(scenario: PresetScenario) {
        refreshCommandSnapshot(
            scenario = scenario,
            day = scenario.activeDay,
            policy = _uiState.value.activePolicy,
            keepAudit = true,
            newAuditEntry = "Loaded preset ${scenario.code} (${scenario.title}) at Day ${scenario.activeDay}."
        )
    }

    fun stepDay(delta: Int) {
        val current = _uiState.value
        val nextDay = (current.currentDay + delta).coerceIn(1, 30)
        if (nextDay == current.currentDay) return
        refreshCommandSnapshot(
            scenario = current.selectedScenario,
            day = nextDay,
            policy = current.activePolicy,
            keepAudit = true,
            newAuditEntry = "MPC rolling window shifted to Day $nextDay (H=${minOf(14, 30 - nextDay + 1)}d)."
        )
    }

    fun selectPolicy(policy: PolicyType) {
        val current = _uiState.value
        if (policy == current.activePolicy) return
        refreshCommandSnapshot(
            scenario = current.selectedScenario,
            day = current.currentDay,
            policy = policy,
            keepAudit = true,
            newAuditEntry = "Switched matched policy to ${policy.label}."
        )
    }

    fun selectDistributorFilter(distributorId: DistributorId?) {
        _uiState.update { it.copy(selectedDistributorFilter = distributorId) }
    }

    fun selectLayer(index: Int) {
        _uiState.update { it.copy(selectedLayerIndex = index) }
    }

    fun decideProposal(proposalId: String, authorize: Boolean) {
        _uiState.update { state ->
            val target = state.proposals.firstOrNull { it.id == proposalId } ?: return@update state
            if (target.status != ProposalStatus.PENDING) return@update state

            val newStatus = if (authorize) ProposalStatus.AUTHORIZED else ProposalStatus.REJECTED_FALLBACK
            val updatedProposals = state.proposals.map {
                if (it.id == proposalId) it.copy(status = newStatus) else it
            }

            // Apply live inventory & KPI reflection when authorized
            val updatedInventories = if (authorize && target.kind == ProposalKind.NIMAH_TRANSFER && target.fromDistributor != null) {
                state.inventories.map { inv ->
                    when {
                        inv.distributor == target.fromDistributor && inv.commodity == target.commodity ->
                            inv.copy(onHandQty = (inv.onHandQty - target.quantity).coerceAtLeast(inv.reserveTargetQty))
                        inv.distributor == target.toDistributor && inv.commodity == target.commodity ->
                            inv.copy(pendingPipelineQty = inv.pendingPipelineQty + target.quantity)
                        else -> inv
                    }
                }
            } else if (authorize && target.kind == ProposalKind.EMERGENCY_PROCUREMENT) {
                state.inventories.map { inv ->
                    if (inv.distributor == target.toDistributor && inv.commodity == target.commodity) {
                        inv.copy(pendingPipelineQty = inv.pendingPipelineQty + target.quantity)
                    } else inv
                }
            } else {
                state.inventories
            }

            val ebciDelta = if (authorize) target.projectedEbciGainPp * 0.35 else -0.40
            val costDelta = if (authorize) -target.projectedEbciGainPp * 110.0 else 185.0
            val cashDelta = if (authorize) target.costOrTransferQar else 0.0
            val actionTag = if (authorize) "AUTHORIZED" else "REJECTED -> FALLBACK"
            val auditLine = "Day ${state.currentDay} [$actionTag] ${target.id}: ${target.quantity} ${target.commodity.unit} ${target.commodity.title} -> ${target.toDistributor.displayName}."

            state.copy(
                proposals = updatedProposals,
                inventories = updatedInventories,
                transferArcs = ZadBenchmarkData.buildTransferArcs(state.selectedScenario, updatedProposals),
                liveEbci = (state.liveEbci + ebciDelta).coerceIn(45.0, 99.8),
                liveEconomicCostQar = (state.liveEconomicCostQar + costDelta).coerceAtLeast(140000.0),
                liveCashQar = state.liveCashQar + cashDelta,
                auditLog = (listOf(auditLine) + state.auditLog).take(10)
            )
        }
    }

    fun updateLabParameters(
        family: DisruptionFamily = _uiState.value.labFamily,
        lookaheadDays: Int = _uiState.value.labLookaheadDays,
        reserveMultiplier: Double = _uiState.value.labReserveMultiplier,
        shockSeverity: Double = _uiState.value.labShockSeverity
    ) {
        val result = MpcSimulator.run30DaySimulation(
            family = family,
            lookaheadDays = lookaheadDays,
            reserveMultiplier = reserveMultiplier,
            shockSeverity = shockSeverity
        )
        _uiState.update {
            it.copy(
                labFamily = family,
                labLookaheadDays = lookaheadDays,
                labReserveMultiplier = reserveMultiplier,
                labShockSeverity = shockSeverity,
                simulationResult = result
            )
        }
    }

    private fun refreshCommandSnapshot(
        scenario: PresetScenario,
        day: Int,
        policy: PolicyType,
        keepAudit: Boolean,
        newAuditEntry: String? = null
    ) {
        val inventories = ZadBenchmarkData.buildInventoryForScenario(scenario, day)
        val proposals = ZadBenchmarkData.buildProposalsForScenario(scenario, day, policy)
        val arcs = ZadBenchmarkData.buildTransferArcs(scenario, proposals)
        val sim = MpcSimulator.run30DaySimulation(
            family = scenario.family,
            lookaheadDays = 14,
            reserveMultiplier = 1.0,
            shockSeverity = 0.70
        )
        val dayPt = sim.trajectory.getOrElse(day - 1) { sim.trajectory.first() }
        val ebci = when (policy) {
            PolicyType.NO_SHARING -> dayPt.noShareEbci
            PolicyType.PHYSICAL -> dayPt.physicalEbci
            PolicyType.GUARDED -> dayPt.guardedEbci
        }
        val cost = when (policy) {
            PolicyType.NO_SHARING -> sim.noShareCostQar
            PolicyType.PHYSICAL -> sim.physicalCostQar
            PolicyType.GUARDED -> sim.guardedCostQar
        }
        val shortage = when (policy) {
            PolicyType.NO_SHARING -> dayPt.noShareShortagePct
            PolicyType.PHYSICAL -> (dayPt.guardedShortagePct + 0.04)
            PolicyType.GUARDED -> dayPt.guardedShortagePct
        }
        val cvar90 = when (policy) {
            PolicyType.NO_SHARING -> 37.465
            PolicyType.PHYSICAL -> 37.689
            PolicyType.GUARDED -> 37.674
        }
        val cash = when (policy) {
            PolicyType.NO_SHARING -> 149690.12
            PolicyType.PHYSICAL -> 150886.79
            PolicyType.GUARDED -> 150964.50
        }

        _uiState.update { prev ->
            val logs = if (!keepAudit) {
                listOf("Initialized ${scenario.code} (${scenario.title}) under ${policy.label}. Actual dispatch requires human sign-off.")
            } else if (newAuditEntry != null) {
                (listOf(newAuditEntry) + prev.auditLog).take(10)
            } else {
                prev.auditLog
            }

            prev.copy(
                selectedScenario = scenario,
                currentDay = day,
                activePolicy = policy,
                inventories = inventories,
                proposals = proposals,
                transferArcs = arcs,
                liveEbci = ebci,
                liveEconomicCostQar = cost,
                liveCashQar = cash,
                liveShortagePct = shortage,
                liveCvar90Pct = cvar90,
                auditLog = logs
            )
        }
    }
}
