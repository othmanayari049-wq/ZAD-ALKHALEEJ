package com.example.ui.screens

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Public
import androidx.compose.material.icons.filled.Science
import androidx.compose.material.icons.filled.Speed
import androidx.compose.material.icons.filled.Timeline
import androidx.compose.material3.FilterChip
import androidx.compose.material3.FilterChipDefaults
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Slider
import androidx.compose.material3.SliderDefaults
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.PathEffect
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.StrokeJoin
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.example.model.CommodityId
import com.example.model.DisruptionFamily
import com.example.model.SimulationDayPoint
import com.example.model.ZadBenchmarkData
import com.example.ui.components.MetricTile
import com.example.ui.components.SectionHeader
import com.example.ui.theme.AlertCrimson
import com.example.ui.theme.AmberReserve
import com.example.ui.theme.ResilienceTeal
import com.example.viewmodel.ZadUiState
import java.util.Locale

@Composable
fun ScenarioLabScreen(
    uiState: ZadUiState,
    onUpdateParameters: (
        family: DisruptionFamily,
        lookaheadDays: Int,
        reserveMultiplier: Double,
        shockSeverity: Double
    ) -> Unit,
    modifier: Modifier = Modifier
) {
    val sim = uiState.simulationResult
    val costSavings = sim.noShareCostQar - sim.guardedCostQar
    val ebciDelta = sim.guardedEbci - sim.noShareEbci
    val shortageDelta = sim.guardedShortagePct - sim.noShareShortagePct

    Box(modifier = modifier.fillMaxSize(), contentAlignment = Alignment.TopCenter) {
        LazyColumn(
            modifier = Modifier
                .fillMaxSize()
                .widthIn(max = 780.dp),
            contentPadding = PaddingValues(horizontal = 16.dp, vertical = 14.dp),
            verticalArrangement = Arrangement.spacedBy(14.dp)
        ) {
            // Stress Simulator Configuration Card
            item {
                SectionHeader(
                    title = "Geopolitical Scenario Laboratory",
                    tag = "30-DAY MPC SIMULATOR",
                    icon = Icons.Default.Science
                )
                Spacer(modifier = Modifier.height(8.dp))
                Surface(
                    color = MaterialTheme.colorScheme.surface,
                    shape = MaterialTheme.shapes.medium,
                    border = BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant)
                ) {
                    Column(
                        modifier = Modifier.padding(14.dp),
                        verticalArrangement = Arrangement.spacedBy(12.dp)
                    ) {
                        Text(
                            text = "DISRUPTION FAMILY (PLANNING MIXTURE WEIGHT)",
                            style = MaterialTheme.typography.labelSmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                        Row(
                            modifier = Modifier.horizontalScroll(rememberScrollState()),
                            horizontalArrangement = Arrangement.spacedBy(8.dp)
                        ) {
                            DisruptionFamily.entries.forEach { family ->
                                FilterChip(
                                    selected = uiState.labFamily == family,
                                    onClick = {
                                        onUpdateParameters(
                                            family,
                                            uiState.labLookaheadDays,
                                            uiState.labReserveMultiplier,
                                            uiState.labShockSeverity
                                        )
                                    },
                                    label = { Text("${family.label} (${family.planningWeightPct}%)") },
                                    colors = FilterChipDefaults.filterChipColors(
                                        selectedContainerColor = MaterialTheme.colorScheme.primaryContainer
                                    ),
                                    modifier = Modifier.testTag("lab_family_${family.name.lowercase()}")
                                )
                            }
                        }

                        Text(
                            text = uiState.labFamily.summary,
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )

                        // Lookahead & Donor Reserve Sensitivity Chips (Fig 4 parameters)
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            horizontalArrangement = Arrangement.spacedBy(12.dp)
                        ) {
                            Column(modifier = Modifier.weight(1f)) {
                                Text(
                                    text = "LOOKAHEAD HORIZON",
                                    style = MaterialTheme.typography.labelSmall,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant
                                )
                                Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                                    listOf(7, 14, 21).forEach { days ->
                                        FilterChip(
                                            selected = uiState.labLookaheadDays == days,
                                            onClick = {
                                                onUpdateParameters(
                                                    uiState.labFamily,
                                                    days,
                                                    uiState.labReserveMultiplier,
                                                    uiState.labShockSeverity
                                                )
                                            },
                                            label = { Text("${days}d") },
                                            modifier = Modifier.testTag("lab_horizon_$days")
                                        )
                                    }
                                }
                            }
                            Column(modifier = Modifier.weight(1f)) {
                                Text(
                                    text = "DONOR RESERVE TARGET",
                                    style = MaterialTheme.typography.labelSmall,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant
                                )
                                Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                                    listOf(0.5 to "0.5x", 1.0 to "1x", 2.0 to "2x").forEach { (mult, label) ->
                                        FilterChip(
                                            selected = uiState.labReserveMultiplier == mult,
                                            onClick = {
                                                onUpdateParameters(
                                                    uiState.labFamily,
                                                    uiState.labLookaheadDays,
                                                    mult,
                                                    uiState.labShockSeverity
                                                )
                                            },
                                            label = { Text(label) },
                                            modifier = Modifier.testTag("lab_reserve_$label")
                                        )
                                    }
                                }
                            }
                        }

                        // Shock Severity Slider
                        Column {
                            Row(
                                modifier = Modifier.fillMaxWidth(),
                                horizontalArrangement = Arrangement.SpaceBetween
                            ) {
                                Text(
                                    text = "SYNTHETIC SHOCK SEVERITY",
                                    style = MaterialTheme.typography.labelSmall,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant
                                )
                                Text(
                                    text = "${(uiState.labShockSeverity * 100).toInt()}%",
                                    style = MaterialTheme.typography.labelMedium,
                                    color = MaterialTheme.colorScheme.primary
                                )
                            }
                            Slider(
                                value = uiState.labShockSeverity.toFloat(),
                                onValueChange = { value ->
                                    onUpdateParameters(
                                        uiState.labFamily,
                                        uiState.labLookaheadDays,
                                        uiState.labReserveMultiplier,
                                        value.toDouble()
                                    )
                                },
                                valueRange = 0.25f..1.0f,
                                colors = SliderDefaults.colors(
                                    thumbColor = MaterialTheme.colorScheme.primary,
                                    activeTrackColor = MaterialTheme.colorScheme.primary
                                ),
                                modifier = Modifier.testTag("lab_severity_slider")
                            )
                        }
                    }
                }
            }

            // 30-Day EBCI Trajectory Canvas Chart
            item {
                SectionHeader(
                    title = "30-Day EBCI Continuity Trajectory",
                    tag = "GUARDED vs NO-SHARE",
                    icon = Icons.Default.Timeline
                )
                Spacer(modifier = Modifier.height(8.dp))
                Surface(
                    color = MaterialTheme.colorScheme.surface,
                    shape = MaterialTheme.shapes.medium,
                    border = BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant)
                ) {
                    Column(
                        modifier = Modifier.padding(14.dp),
                        verticalArrangement = Arrangement.spacedBy(10.dp)
                    ) {
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            horizontalArrangement = Arrangement.spacedBy(14.dp)
                        ) {
                            LegendDot(color = ResilienceTeal, label = "Guarded Ni'mah")
                            LegendDot(color = AmberReserve, label = "Physical")
                            LegendDot(color = AlertCrimson, label = "No Sharing (B1)")
                        }
                        TrajectoryLineChart(
                            points = sim.trajectory,
                            modifier = Modifier
                                .fillMaxWidth()
                                .height(180.dp)
                        )
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            horizontalArrangement = Arrangement.SpaceBetween
                        ) {
                            Text("Day 1", style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                            Text("Day 15 (Mid-Horizon)", style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                            Text("Day 30", style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                        }
                    }
                }
            }

            // Simulated 30-Day Policy Comparison Tiles
            item {
                Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.spacedBy(10.dp)
                    ) {
                        MetricTile(
                            label = "Guarded Mean EBCI",
                            value = String.format(Locale.US, "%.2f%%", sim.guardedEbci),
                            deltaText = "+${String.format(Locale.US, "%.2f", ebciDelta)} pp vs No-Share",
                            deltaColor = ResilienceTeal,
                            accentColor = ResilienceTeal,
                            modifier = Modifier.weight(1f)
                        )
                        MetricTile(
                            label = "Economic Savings",
                            value = (if (costSavings >= 0) "+" else "-") + "QAR ${String.format(Locale.US, "%,.0f", kotlin.math.abs(costSavings))}",
                            deltaText = if (costSavings >= 0) "Net cost reduction" else "Cost rises under systemic shock",
                            deltaColor = if (costSavings >= 0) ResilienceTeal else AlertCrimson,
                            accentColor = if (costSavings >= 0) ResilienceTeal else AlertCrimson,
                            modifier = Modifier.weight(1f)
                        )
                    }
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.spacedBy(10.dp)
                    ) {
                        MetricTile(
                            label = "Shortage Change",
                            value = "${if (shortageDelta <= 0) "" else "+"}${String.format(Locale.US, "%.2f", shortageDelta)} pp",
                            deltaText = "Guarded ${String.format(Locale.US, "%.2f", sim.guardedShortagePct)}% avg",
                            deltaColor = if (shortageDelta <= 0) ResilienceTeal else AlertCrimson,
                            accentColor = AmberReserve,
                            modifier = Modifier.weight(1f)
                        )
                        MetricTile(
                            label = "Ni'mah Transfers",
                            value = "${sim.totalTransferredUnits} units",
                            deltaText = "Est. guard pass ~${String.format(Locale.US, "%.1f", sim.guardPassRatePct)}%",
                            deltaColor = MaterialTheme.colorScheme.onSurfaceVariant,
                            accentColor = MaterialTheme.colorScheme.primary,
                            modifier = Modifier.weight(1f)
                        )
                    }
                }
            }

            // Table 6: Portfolio Search Benchmark (CGPO vs Greedy)
            item {
                SectionHeader(
                    title = "Portfolio Search Benchmark (Table 6)",
                    tag = "5 OPERATING STATES",
                    icon = Icons.Default.Speed
                )
                Spacer(modifier = Modifier.height(8.dp))
                Surface(
                    color = MaterialTheme.colorScheme.surface,
                    shape = MaterialTheme.shapes.medium,
                    border = BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant)
                ) {
                    Column(modifier = Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                        Text(
                            text = "Greedy is preferred at the tested 3-firm scale (65 calls vs 106 for CGPO). CGPO is not the source of online cooperative gains.",
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                        ZadBenchmarkData.portfolioBenchmarks.forEachIndexed { idx, row ->
                            if (idx > 0) HorizontalDivider(color = MaterialTheme.colorScheme.outlineVariant)
                            Row(
                                modifier = Modifier.fillMaxWidth(),
                                horizontalArrangement = Arrangement.SpaceBetween,
                                verticalAlignment = Alignment.CenterVertically
                            ) {
                                Column(modifier = Modifier.weight(1f)) {
                                    Text(row.method, style = MaterialTheme.typography.titleSmall)
                                    Text(row.note, style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                                }
                                Column(horizontalAlignment = Alignment.End) {
                                    Text(
                                        text = "${row.solverCalls} calls • ${row.wallTimeSec}s",
                                        style = MaterialTheme.typography.labelMedium,
                                        color = MaterialTheme.colorScheme.primary
                                    )
                                    Text(
                                        text = "Exact ${row.exactMatch}",
                                        style = MaterialTheme.typography.labelSmall,
                                        color = ResilienceTeal
                                    )
                                }
                            }
                        }
                    }
                }
            }

            // Table 1: Qatar 2024 Merchandise Import Context
            item {
                SectionHeader(
                    title = "Qatar 2024 Import Context (Table 1)",
                    tag = "WITS / UN COMTRADE",
                    icon = Icons.Default.Public
                )
                Spacer(modifier = Modifier.height(8.dp))
                Surface(
                    color = MaterialTheme.colorScheme.surface,
                    shape = MaterialTheme.shapes.medium,
                    border = BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant)
                ) {
                    Column(modifier = Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                        Text(
                            text = "Combined 2024 gross import value: ~USD 295.83M across the five essential categories (macro context only; does not establish private demand).",
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                        CommodityId.entries.forEachIndexed { idx, sku ->
                            if (idx > 0) HorizontalDivider(color = MaterialTheme.colorScheme.outlineVariant)
                            Row(
                                modifier = Modifier.fillMaxWidth(),
                                horizontalArrangement = Arrangement.SpaceBetween,
                                verticalAlignment = Alignment.CenterVertically
                            ) {
                                Column(modifier = Modifier.weight(1f)) {
                                    Text(
                                        text = "${sku.title} (${sku.arabicName})",
                                        style = MaterialTheme.typography.titleSmall
                                    )
                                    Text(
                                        text = "HS ${sku.hsCode} • Synthetic price QAR ${String.format(Locale.US, "%.2f", sku.unitPriceQar)}/${sku.unit}",
                                        style = MaterialTheme.typography.labelSmall,
                                        color = MaterialTheme.colorScheme.onSurfaceVariant
                                    )
                                }
                                Column(horizontalAlignment = Alignment.End) {
                                    Text(
                                        text = "${String.format(Locale.US, "%,.0f", sku.qatarImportTonnes)} t",
                                        style = MaterialTheme.typography.labelMedium,
                                        fontWeight = FontWeight.Bold
                                    )
                                    Text(
                                        text = "USD ${String.format(Locale.US, "%.2f", sku.qatarImportUsdM)}M",
                                        style = MaterialTheme.typography.labelSmall,
                                        color = ResilienceTeal
                                    )
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun LegendDot(color: Color, label: String) {
    Row(
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(5.dp)
    ) {
        Box(
            modifier = Modifier
                .size(8.dp)
                .clip(CircleShape)
                .background(color)
        )
        Text(
            text = label,
            style = MaterialTheme.typography.labelSmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant
        )
    }
}

@Composable
private fun TrajectoryLineChart(
    points: List<SimulationDayPoint>,
    modifier: Modifier = Modifier
) {
    val gridColor = MaterialTheme.colorScheme.outlineVariant
    Canvas(modifier = modifier) {
        if (points.size < 2) return@Canvas
        val w = size.width
        val h = size.height
        val padTop = 10f
        val padBottom = 10f
        val chartH = h - padTop - padBottom

        // Horizontal reference lines (40%, 60%, 80%, 100%)
        val minVal = 30.0
        val maxVal = 100.0
        listOf(40.0, 60.0, 80.0, 95.0).forEach { ref ->
            val y = padTop + chartH * (1f - ((ref - minVal) / (maxVal - minVal)).toFloat())
            drawLine(
                color = gridColor,
                start = Offset(0f, y),
                end = Offset(w, y),
                strokeWidth = 1.2f,
                pathEffect = PathEffect.dashPathEffect(floatArrayOf(6f, 6f))
            )
        }

        fun yFor(value: Double): Float {
            val norm = ((value - minVal) / (maxVal - minVal)).coerceIn(0.0, 1.0)
            return padTop + chartH * (1f - norm.toFloat())
        }

        fun buildPath(selector: (SimulationDayPoint) -> Double): Path {
            val p = Path()
            points.forEachIndexed { idx, pt ->
                val x = w * idx.toFloat() / (points.size - 1).toFloat()
                val y = yFor(selector(pt))
                if (idx == 0) p.moveTo(x, y) else p.lineTo(x, y)
            }
            return p
        }

        val noSharePath = buildPath { it.noShareEbci }
        val physicalPath = buildPath { it.physicalEbci }
        val guardedPath = buildPath { it.guardedEbci }

        drawPath(
            path = noSharePath,
            color = AlertCrimson.copy(alpha = 0.85f),
            style = Stroke(width = 3.2f, cap = StrokeCap.Round, join = StrokeJoin.Round)
        )
        drawPath(
            path = physicalPath,
            color = AmberReserve.copy(alpha = 0.85f),
            style = Stroke(
                width = 3f,
                cap = StrokeCap.Round,
                pathEffect = PathEffect.dashPathEffect(floatArrayOf(10f, 6f))
            )
        )
        drawPath(
            path = guardedPath,
            color = ResilienceTeal,
            style = Stroke(width = 4.6f, cap = StrokeCap.Round, join = StrokeJoin.Round)
        )
    }
}
