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
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.AccountTree
import androidx.compose.material.icons.filled.Inventory2
import androidx.compose.material3.FilterChip
import androidx.compose.material3.FilterChipDefaults
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.PathEffect
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.drawText
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.rememberTextMeasurer
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.example.model.CommodityInventoryState
import com.example.model.DistributorId
import com.example.model.TransferArcState
import com.example.ui.components.PrototypeNoticeBanner
import com.example.ui.components.SectionHeader
import com.example.ui.components.StatusPill
import com.example.ui.theme.AlertCrimson
import com.example.ui.theme.AmberGold
import com.example.ui.theme.AmberReserve
import com.example.ui.theme.QatarMaroon
import com.example.ui.theme.ResilienceTeal
import com.example.viewmodel.ZadUiState
import java.util.Locale
import kotlin.math.atan2
import kotlin.math.cos
import kotlin.math.sin

@Composable
fun DigitalTwinScreen(
    uiState: ZadUiState,
    onSelectDistributor: (DistributorId?) -> Unit,
    modifier: Modifier = Modifier
) {
    val filteredInventories = if (uiState.selectedDistributorFilter == null) {
        uiState.inventories
    } else {
        uiState.inventories.filter { it.distributor == uiState.selectedDistributorFilter }
    }

    Box(modifier = modifier.fillMaxSize(), contentAlignment = Alignment.TopCenter) {
        LazyColumn(
            modifier = Modifier
                .fillMaxSize()
                .widthIn(max = 780.dp),
            contentPadding = PaddingValues(horizontal = 16.dp, vertical = 14.dp),
            verticalArrangement = Arrangement.spacedBy(14.dp)
        ) {
            item {
                PrototypeNoticeBanner(
                    text = "ThermoReserve Digital Twin: Ambient FEFO age-and-expiry accounting (not a deployed thermal-control system). Earlier-expiring cohorts are excluded from transfers."
                )
            }

            // Network Transfer Arc Topology Diagram
            item {
                SectionHeader(
                    title = "3-Hub Directed Transfer Network",
                    tag = "6 ARCS • 30 RIGHTS",
                    icon = Icons.Default.AccountTree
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
                        NetworkTopologyCanvas(
                            arcs = uiState.transferArcs,
                            affectedDistributor = uiState.selectedScenario.affectedDistributor,
                            modifier = Modifier
                                .fillMaxWidth()
                                .height(190.dp)
                        )
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            horizontalArrangement = Arrangement.SpaceBetween
                        ) {
                            DistributorId.entries.forEach { dist ->
                                val isAlert = uiState.selectedScenario.affectedDistributor == dist
                                Column(
                                    modifier = Modifier.weight(1f),
                                    horizontalAlignment = Alignment.CenterHorizontally
                                ) {
                                    Text(
                                        text = "${dist.displayName} (${dist.code})",
                                        style = MaterialTheme.typography.titleSmall,
                                        color = if (isAlert) AlertCrimson else MaterialTheme.colorScheme.onSurface
                                    )
                                    Text(
                                        text = dist.hubLabel,
                                        style = MaterialTheme.typography.labelSmall,
                                        color = MaterialTheme.colorScheme.onSurfaceVariant
                                    )
                                    Text(
                                        text = "Budget QAR ${(dist.cashBudgetQar / 1000).toInt()}k",
                                        style = MaterialTheme.typography.labelSmall,
                                        color = ResilienceTeal
                                    )
                                }
                            }
                        }
                    }
                }
            }

            // Distributor Filter Chips
            item {
                SectionHeader(
                    title = "ThermoReserve FEFO Batch Ledger",
                    tag = "5 FROZEN SKUs",
                    icon = Icons.Default.Inventory2
                )
                Spacer(modifier = Modifier.height(8.dp))
                Row(
                    modifier = Modifier.horizontalScroll(rememberScrollState()),
                    horizontalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    FilterChip(
                        selected = uiState.selectedDistributorFilter == null,
                        onClick = { onSelectDistributor(null) },
                        label = { Text("All Hubs (15 pairs)") },
                        colors = FilterChipDefaults.filterChipColors(
                            selectedContainerColor = MaterialTheme.colorScheme.primaryContainer
                        ),
                        modifier = Modifier.testTag("filter_dist_all")
                    )
                    DistributorId.entries.forEach { dist ->
                        FilterChip(
                            selected = uiState.selectedDistributorFilter == dist,
                            onClick = { onSelectDistributor(dist) },
                            label = { Text("${dist.displayName} • ${dist.hubLabel}") },
                            colors = FilterChipDefaults.filterChipColors(
                                selectedContainerColor = MaterialTheme.colorScheme.primaryContainer
                            ),
                            modifier = Modifier.testTag("filter_dist_${dist.code.lowercase()}")
                        )
                    }
                }
            }

            items(
                items = filteredInventories,
                key = { "${it.distributor.code}_${it.commodity.name}" }
            ) { state ->
                InventoryCohortCard(state = state)
            }
        }
    }
}

@Composable
private fun NetworkTopologyCanvas(
    arcs: List<TransferArcState>,
    affectedDistributor: DistributorId?,
    modifier: Modifier = Modifier
) {
    val outlineColor = MaterialTheme.colorScheme.outlineVariant
    val surfaceColor = MaterialTheme.colorScheme.surfaceVariant
    val onSurfaceColor = MaterialTheme.colorScheme.onSurface
    val textMeasurer = rememberTextMeasurer()

    Canvas(modifier = modifier) {
        val w = size.width
        val h = size.height

        val posA = Offset(w * 0.18f, h * 0.72f)
        val posB = Offset(w * 0.50f, h * 0.22f)
        val posC = Offset(w * 0.82f, h * 0.72f)

        fun posOf(d: DistributorId): Offset = when (d) {
            DistributorId.A -> posA
            DistributorId.B -> posB
            DistributorId.C -> posC
        }

        // Draw all 6 directed arcs with active Ni'mah transfers highlighted
        arcs.forEach { arc ->
            val start = posOf(arc.from)
            val end = posOf(arc.to)
            val dx = end.x - start.x
            val dy = end.y - start.y
            val len = kotlin.math.hypot(dx, dy).coerceAtLeast(1f)
            val nx = -dy / len
            val ny = dx / len
            val curveOffset = 14f

            val shiftedStart = Offset(start.x + nx * curveOffset, start.y + ny * curveOffset)
            val shiftedEnd = Offset(end.x + nx * curveOffset, end.y + ny * curveOffset)

            val ux = dx / len
            val uy = dy / len
            val r = 28f
            val p1 = Offset(shiftedStart.x + ux * r, shiftedStart.y + uy * r)
            val p2 = Offset(shiftedEnd.x - ux * r, shiftedEnd.y - uy * r)

            val isActive = arc.activeFlowQty > 0
            val lineColor = if (isActive) ResilienceTeal else outlineColor
            val strokeW = if (isActive) 5f else 2f

            drawLine(
                color = lineColor,
                start = p1,
                end = p2,
                strokeWidth = strokeW,
                cap = StrokeCap.Round,
                pathEffect = if (isActive) null else PathEffect.dashPathEffect(floatArrayOf(8f, 8f))
            )

            if (isActive) {
                val angle = atan2((p2.y - p1.y).toDouble(), (p2.x - p1.x).toDouble())
                val arrowLen = 14f
                val spread = 0.45
                val a1 = Offset(
                    (p2.x - arrowLen * cos(angle - spread)).toFloat(),
                    (p2.y - arrowLen * sin(angle - spread)).toFloat()
                )
                val a2 = Offset(
                    (p2.x - arrowLen * cos(angle + spread)).toFloat(),
                    (p2.y - arrowLen * sin(angle + spread)).toFloat()
                )
                drawLine(color = ResilienceTeal, start = p2, end = a1, strokeWidth = 4f, cap = StrokeCap.Round)
                drawLine(color = ResilienceTeal, start = p2, end = a2, strokeWidth = 4f, cap = StrokeCap.Round)

                val unit = arc.activeCommodity?.unit ?: ""
                val flowLabel = "${arc.activeFlowQty}$unit"
                val measured = textMeasurer.measure(
                    text = flowLabel,
                    style = TextStyle(fontSize = 10.sp, fontWeight = FontWeight.Bold, color = ResilienceTeal)
                )
                val mid = Offset((p1.x + p2.x) / 2f + nx * 10f, (p1.y + p2.y) / 2f + ny * 10f)
                drawText(
                    textLayoutResult = measured,
                    topLeft = Offset(mid.x - measured.size.width / 2f, mid.y - measured.size.height / 2f)
                )
            }
        }

        // Draw 3 Distributor Hub Nodes
        DistributorId.entries.forEach { dist ->
            val center = posOf(dist)
            val isDisrupted = affectedDistributor == dist
            val ringColor = when {
                isDisrupted -> AlertCrimson
                dist == DistributorId.C -> ResilienceTeal
                else -> QatarMaroon
            }

            drawCircle(
                color = surfaceColor,
                radius = 30f,
                center = center
            )
            drawCircle(
                color = ringColor,
                radius = 30f,
                center = center,
                style = Stroke(width = 5f)
            )
            drawCircle(
                color = if (isDisrupted) AlertCrimson.copy(alpha = 0.16f) else AmberGold.copy(alpha = 0.18f),
                radius = 22f,
                center = center
            )

            val nodeText = textMeasurer.measure(
                text = dist.code,
                style = TextStyle(
                    fontSize = 15.sp,
                    fontWeight = FontWeight.Bold,
                    color = if (isDisrupted) AlertCrimson else onSurfaceColor
                )
            )
            drawText(
                textLayoutResult = nodeText,
                topLeft = Offset(
                    center.x - nodeText.size.width / 2f,
                    center.y - nodeText.size.height / 2f
                )
            )
        }
    }
}

@Composable
private fun InventoryCohortCard(state: CommodityInventoryState) {
    val coverage = state.coverageDays
    val (statusLabel, statusBg, statusFg) = when {
        coverage < 2.0 -> Triple("BELOW 2d RESERVE", MaterialTheme.colorScheme.errorContainer, MaterialTheme.colorScheme.onErrorContainer)
        coverage < 3.5 -> Triple("WATCH BUFFER", MaterialTheme.colorScheme.tertiaryContainer, MaterialTheme.colorScheme.onTertiaryContainer)
        else -> Triple("DONOR ELIGIBLE", MaterialTheme.colorScheme.secondaryContainer, MaterialTheme.colorScheme.onSecondaryContainer)
    }

    val barColor = when {
        coverage < 2.0 -> AlertCrimson
        coverage < 3.5 -> AmberReserve
        else -> ResilienceTeal
    }

    Surface(
        color = MaterialTheme.colorScheme.surface,
        shape = MaterialTheme.shapes.medium,
        border = BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant)
    ) {
        Column(
            modifier = Modifier.padding(14.dp),
            verticalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Column(modifier = Modifier.weight(1f)) {
                    Row(
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(8.dp)
                    ) {
                        Text(
                            text = "${state.distributor.displayName} • ${state.commodity.title}",
                            style = MaterialTheme.typography.titleSmall
                        )
                        Text(
                            text = state.commodity.arabicName,
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.primary
                        )
                    }
                    Text(
                        text = "HS ${state.commodity.hsCode} • Demand ${state.dailyDemand} ${state.commodity.unit}/day • Reserve target ${state.reserveTargetQty} ${state.commodity.unit}",
                        style = MaterialTheme.typography.labelSmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                }
                StatusPill(text = statusLabel, containerColor = statusBg, contentColor = statusFg)
            }

            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(
                    text = "On hand: ${state.onHandQty} ${state.commodity.unit} (${String.format(Locale.US, "%.1f", coverage)}d)",
                    style = MaterialTheme.typography.bodyMedium,
                    fontWeight = FontWeight.SemiBold
                )
                Text(
                    text = "Pipeline: +${state.pendingPipelineQty} ${state.commodity.unit}",
                    style = MaterialTheme.typography.labelMedium,
                    color = ResilienceTeal
                )
            }

            LinearProgressIndicator(
                progress = { (coverage / 8.0).toFloat().coerceIn(0.05f, 1f) },
                modifier = Modifier
                    .fillMaxWidth()
                    .height(6.dp)
                    .clip(RoundedCornerShape(4.dp)),
                color = barColor,
                trackColor = MaterialTheme.colorScheme.surfaceVariant
            )

            // FEFO Cohorts
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                state.cohorts.forEach { cohort ->
                    Box(
                        modifier = Modifier
                            .weight(1f)
                            .clip(RoundedCornerShape(8.dp))
                            .background(MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.55f))
                            .padding(8.dp)
                    ) {
                        Column(verticalArrangement = Arrangement.spacedBy(2.dp)) {
                            Text(
                                text = cohort.batchId,
                                style = MaterialTheme.typography.labelMedium,
                                fontWeight = FontWeight.Bold
                            )
                            Text(
                                text = "${cohort.quantity} ${state.commodity.unit} • ${cohort.remainingDays}d life",
                                style = MaterialTheme.typography.labelSmall,
                                color = MaterialTheme.colorScheme.onSurfaceVariant
                            )
                            Text(
                                text = if (cohort.isTransferEligible) "Ni'mah Eligible" else "FEFO Local Only",
                                style = MaterialTheme.typography.labelSmall,
                                color = if (cohort.isTransferEligible) ResilienceTeal else AmberReserve
                            )
                        }
                    }
                }
            }
        }
    }
}
