package com.example.simulation

import com.example.model.DisruptionFamily
import com.example.model.SimulationDayPoint
import com.example.model.SimulationRunSummary
import kotlin.math.abs
import kotlin.math.cos
import kotlin.math.max
import kotlin.math.min
import kotlin.math.sin

object MpcSimulator {

    /**
     * Deterministic synthetic rolling-horizon evaluator calibrated to the G5/G6 empirical findings
     * (Tables 7, 8, 10 & Fig. 4 development sensitivity) for interactive exploration in the mockup.
     */
    fun run30DaySimulation(
        family: DisruptionFamily,
        lookaheadDays: Int,
        reserveMultiplier: Double,
        shockSeverity: Double
    ): SimulationRunSummary {
        val severityFactor = shockSeverity.coerceIn(0.25, 1.0)
        val horizonFactor = when {
            lookaheadDays <= 7 -> 0.88
            lookaheadDays >= 21 -> 1.06
            else -> 1.0
        }
        val reservePenaltyFactor = when {
            reserveMultiplier < 0.8 -> 1.12 // Half reserve frees more donor stock -> higher EBCI
            reserveMultiplier > 1.5 -> 0.72 // Double reserve restricts donor sharing
            else -> 1.0
        }

        val trajectory = (1..30).map { day ->
            val shockWave = computeShockWave(family, day, severityFactor)
            val baseEbci = (97.2 - shockWave * 28.0 + sin(day * 0.45) * 1.1)
                .coerceIn(32.0, 99.6)

            val transferLift = when (family) {
                DisruptionFamily.LOCALIZED -> (5.8 + shockWave * 6.5) * horizonFactor * reservePenaltyFactor
                DisruptionFamily.DEMAND_SURGE -> (2.2 + shockWave * 3.4) * horizonFactor * reservePenaltyFactor
                DisruptionFamily.NORMAL -> 1.75 * reservePenaltyFactor
                DisruptionFamily.TEMPORARY -> (1.8 + shockWave * 2.2) * reservePenaltyFactor
                DisruptionFamily.PROLONGED -> (1.1 + shockWave * 1.3) * reservePenaltyFactor
                DisruptionFamily.MARKET_WIDE -> (1.05 + shockWave * 0.9) * reservePenaltyFactor
            }

            val physicalEbci = (baseEbci + transferLift * 0.96).coerceIn(34.0, 99.8)
            val guardedEbci = (baseEbci + transferLift).coerceIn(34.0, 99.9)

            val noShareShortage = ((100.0 - baseEbci) * 0.54).coerceIn(0.4, 48.0)
            val guardedShortage = when (family) {
                DisruptionFamily.PROLONGED, DisruptionFamily.MARKET_WIDE ->
                    (noShareShortage + 0.12 * shockWave).coerceIn(0.4, 49.0)
                else ->
                    (noShareShortage - transferLift * 0.24).coerceIn(0.2, 46.0)
            }

            SimulationDayPoint(
                day = day,
                noShareEbci = baseEbci,
                physicalEbci = physicalEbci,
                guardedEbci = guardedEbci,
                noShareShortagePct = noShareShortage,
                guardedShortagePct = guardedShortage
            )
        }

        val meanNoShareEbci = trajectory.map { it.noShareEbci }.average()
        val meanPhysicalEbci = trajectory.map { it.physicalEbci }.average()
        val meanGuardedEbci = trajectory.map { it.guardedEbci }.average()
        val meanNoShareShortage = trajectory.map { it.noShareShortagePct }.average()
        val meanGuardedShortage = trajectory.map { it.guardedShortagePct }.average()

        val baseCost = when (family) {
            DisruptionFamily.NORMAL -> 178420.0
            DisruptionFamily.LOCALIZED -> 189650.0 + severityFactor * 6400.0
            DisruptionFamily.TEMPORARY -> 186900.0 + severityFactor * 5200.0
            DisruptionFamily.PROLONGED -> 208400.0 + severityFactor * 14500.0
            DisruptionFamily.DEMAND_SURGE -> 195300.0 + severityFactor * 9100.0
            DisruptionFamily.MARKET_WIDE -> 224800.0 + severityFactor * 18200.0
        }

        val savings = family.g5SavingsQar * (0.65 + 0.55 * severityFactor) * horizonFactor * reservePenaltyFactor
        val guardedCost = baseCost - savings
        val physicalCost = guardedCost + 0.25

        val transferredUnits = when (family) {
            DisruptionFamily.LOCALIZED -> (1480 * severityFactor * reservePenaltyFactor).toInt()
            DisruptionFamily.DEMAND_SURGE -> (1120 * severityFactor * reservePenaltyFactor).toInt()
            DisruptionFamily.TEMPORARY -> (940 * severityFactor * reservePenaltyFactor).toInt()
            DisruptionFamily.NORMAL -> (680 * reservePenaltyFactor).toInt()
            DisruptionFamily.PROLONGED -> (760 * reservePenaltyFactor).toInt()
            DisruptionFamily.MARKET_WIDE -> (410 * reservePenaltyFactor).toInt()
        }

        val guardPassRate = when (family) {
            DisruptionFamily.LOCALIZED -> 14.5
            DisruptionFamily.NORMAL -> 9.0
            DisruptionFamily.DEMAND_SURGE -> 6.5
            DisruptionFamily.TEMPORARY -> 5.0
            DisruptionFamily.PROLONGED -> 2.0
            DisruptionFamily.MARKET_WIDE -> 1.0
        }

        return SimulationRunSummary(
            family = family,
            lookaheadDays = lookaheadDays,
            reserveMultiplier = reserveMultiplier,
            shockSeverity = shockSeverity,
            noShareCostQar = baseCost,
            physicalCostQar = physicalCost,
            guardedCostQar = guardedCost,
            noShareEbci = meanNoShareEbci,
            physicalEbci = meanPhysicalEbci,
            guardedEbci = meanGuardedEbci,
            noShareShortagePct = meanNoShareShortage,
            guardedShortagePct = meanGuardedShortage,
            totalTransferredUnits = transferredUnits,
            guardPassRatePct = guardPassRate,
            trajectory = trajectory
        )
    }

    private fun computeShockWave(
        family: DisruptionFamily,
        day: Int,
        severity: Double
    ): Double {
        val raw = when (family) {
            DisruptionFamily.NORMAL -> 0.08 + 0.03 * abs(cos(day * 0.3))
            DisruptionFamily.LOCALIZED -> if (day in 6..18) 0.58 * sin((day - 5) / 14.0 * Math.PI) + 0.14 else 0.10
            DisruptionFamily.TEMPORARY -> if (day in 9..15) 0.52 else 0.09
            DisruptionFamily.PROLONGED -> if (day >= 8) 0.48 + 0.14 * min(1.0, (day - 8) / 14.0) else 0.12
            DisruptionFamily.DEMAND_SURGE -> if (day in 10..21) 0.45 + 0.15 * sin((day - 10) / 11.0 * Math.PI) else 0.11
            DisruptionFamily.MARKET_WIDE -> if (day >= 7) 0.68 + 0.18 * sin((day - 7) * 0.25) else 0.18
        }
        return (raw * (0.55 + 0.65 * severity)).coerceIn(0.05, 1.0)
    }
}
