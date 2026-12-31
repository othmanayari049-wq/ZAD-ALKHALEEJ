package com.example.ui.screens

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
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
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Assessment
import androidx.compose.material.icons.filled.Balance
import androidx.compose.material.icons.filled.FactCheck
import androidx.compose.material.icons.filled.Warning
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.example.model.CommodityId
import com.example.model.DisruptionFamily
import com.example.model.PairedBootstrapEffect
import com.example.model.ZadBenchmarkData
import com.example.ui.components.PrototypeNoticeBanner
import com.example.ui.components.SectionHeader
import com.example.ui.components.StatusPill
import com.example.ui.theme.AlertCrimson
import com.example.ui.theme.AmberReserve
import com.example.ui.theme.ResilienceTeal
import java.util.Locale
import kotlin.math.abs

@Composable
fun EvidenceScreen(
    modifier: Modifier = Modifier
) {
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
                    text = "G5 Frozen Held-Out Evidence (400 Synthetic Paths • 1,200 Policy Runs • 36,000 Verified Network-Days). Average continuity gains do not establish reduced tail risk or automatic commercial protection."
                )
            }

            // Table 7: Complete 400-Path Policy Comparison
            item {
                SectionHeader(
                    title = "400-Path Frozen Evaluation (Table 7)",
                    tag = "n = 400 PATHS",
                    icon = Icons.Default.Assessment
                )
                Spacer(modifier = Modifier.height(8.dp))
                Surface(
                    color = MaterialTheme.colorScheme.surface,
                    shape = MaterialTheme.shapes.medium,
                    border = BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant)
                ) {
                    Column(
                        modifier = Modifier.padding(14.dp),
                        verticalArrangement = Arrangement.spacedBy(8.dp)
                    ) {
                        Row(modifier = Modifier.fillMaxWidth()) {
                            Text("Metric", style = MaterialTheme.typography.labelSmall, modifier = Modifier.weight(1.4f), color = MaterialTheme.colorScheme.onSurfaceVariant)
                            Text("No Share", style = MaterialTheme.typography.labelSmall, modifier = Modifier.weight(1f), color = MaterialTheme.colorScheme.onSurfaceVariant)
                            Text("Physical", style = MaterialTheme.typography.labelSmall, modifier = Modifier.weight(1f), color = MaterialTheme.colorScheme.onSurfaceVariant)
                            Text("Guarded", style = MaterialTheme.typography.labelSmall, modifier = Modifier.weight(1f), color = ResilienceTeal)
                        }
                        HorizontalDivider(color = MaterialTheme.colorScheme.outlineVariant)
                        val rows = listOf(
                            listOf("Econ Cost (QAR)", "196,596", "195,900", "195,900"),
                            listOf("Cash (QAR)", "149,690", "150,887", "150,965"),
                            listOf("Daily EBCI (%)", "83.33%", "85.59%", "85.67%"),
                            listOf("Shortage (%)", "8.86%", "8.43%", "8.41%"),
                            listOf("CVaR90 (%)", "37.47%", "37.69%", "37.67%"),
                            listOf("CVaR95 (%)", "47.35%", "47.52%", "47.51%")
                        )
                        rows.forEachIndexed { idx, row ->
                            if (idx > 0) HorizontalDivider(color = MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.5f))
                            Row(
                                modifier = Modifier.fillMaxWidth(),
                                verticalAlignment = Alignment.CenterVertically
                            ) {
                                Text(row[0], style = MaterialTheme.typography.bodySmall, fontWeight = FontWeight.Medium, modifier = Modifier.weight(1.4f))
                                Text(row[1], style = MaterialTheme.typography.labelMedium, modifier = Modifier.weight(1f))
                                Text(row[2], style = MaterialTheme.typography.labelMedium, modifier = Modifier.weight(1f))
                                Text(row[3], style = MaterialTheme.typography.labelMedium, fontWeight = FontWeight.Bold, color = ResilienceTeal, modifier = Modifier.weight(1f))
                            }
                        }
                    }
                }
            }

            // Table 8 / Figure 2: Paired Bootstrap Effects (95% CI Forest Plot)
            item {
                SectionHeader(
                    title = "Paired Policy Effects (95% Bootstrap CI)",
                    tag = "10,000 RESAMPLES",
                    icon = Icons.Default.Balance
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
                            text = "Guarded cooperation minus No Sharing. Cost & EBCI intervals exclude zero favorably; CVaR90 tail loss worsens by +0.209 pp.",
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                        ZadBenchmarkData.pairedEffects.forEach { effect ->
                            BootstrapEffectRow(effect = effect)
                        }
                    }
                }
            }

            // Table 10: Exploratory Effects by Disruption Family
            item {
                SectionHeader(
                    title = "Disruption Family Effects (Table 10)",
                    tag = "SUBGROUP AUDIT",
                    icon = Icons.Default.Warning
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
                        DisruptionFamily.entries.forEach { fam ->
                            val isPositiveSavings = fam.g5SavingsQar >= 0
                            val barFraction = (abs(fam.g5SavingsQar) / 3400.0).toFloat().coerceIn(0.04f, 1f)
                            Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
                                Row(
                                    modifier = Modifier.fillMaxWidth(),
                                    horizontalArrangement = Arrangement.SpaceBetween,
                                    verticalAlignment = Alignment.CenterVertically
                                ) {
                                    Text(
                                        text = "${fam.label} (n=${fam.sampleN})",
                                        style = MaterialTheme.typography.titleSmall
                                    )
                                    Text(
                                        text = "${if (isPositiveSavings) "+" else "-"}QAR ${String.format(Locale.US, "%,.0f", abs(fam.g5SavingsQar))} • +${String.format(Locale.US, "%.2f", fam.g5EbciGainPp)} pp EBCI",
                                        style = MaterialTheme.typography.labelMedium,
                                        color = if (isPositiveSavings) ResilienceTeal else AlertCrimson
                                    )
                                }
                                Box(
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .height(6.dp)
                                        .clip(RoundedCornerShape(4.dp))
                                        .background(MaterialTheme.colorScheme.surfaceVariant)
                                ) {
                                    Box(
                                        modifier = Modifier
                                            .fillMaxWidth(barFraction)
                                            .height(6.dp)
                                            .clip(RoundedCornerShape(4.dp))
                                            .background(if (isPositiveSavings) ResilienceTeal else AlertCrimson)
                                    )
                                }
                            }
                        }
                    }
                }
            }

            // Table 9: Commodity-Level Fulfillment & Transfers
            item {
                SectionHeader(
                    title = "Commodity Fulfillment (Table 9)",
                    tag = "30-DAY MEANS",
                    icon = Icons.Default.FactCheck
                )
                Spacer(modifier = Modifier.height(8.dp))
                Surface(
                    color = MaterialTheme.colorScheme.surface,
                    shape = MaterialTheme.shapes.medium,
                    border = BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant)
                ) {
                    Column(
                        modifier = Modifier.padding(14.dp),
                        verticalArrangement = Arrangement.spacedBy(8.dp)
                    ) {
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
                                        text = "Shortage: ${String.format(Locale.US, "%.0f", sku.g5NoShareShortage)} → ${String.format(Locale.US, "%.0f", sku.g5GuardedShortage)} ${sku.unit}",
                                        style = MaterialTheme.typography.labelSmall,
                                        color = MaterialTheme.colorScheme.onSurfaceVariant
                                    )
                                }
                                Column(horizontalAlignment = Alignment.End) {
                                    Text(
                                        text = "+${String.format(Locale.US, "%.3f", sku.g5FillGainPp)} pp fill",
                                        style = MaterialTheme.typography.labelMedium,
                                        color = ResilienceTeal,
                                        fontWeight = FontWeight.Bold
                                    )
                                    Text(
                                        text = "${String.format(Locale.US, "%.1f", sku.g5GuardedTransfer)} ${sku.unit} transferred",
                                        style = MaterialTheme.typography.labelSmall,
                                        color = MaterialTheme.colorScheme.onSurfaceVariant
                                    )
                                }
                            }
                        }
                    }
                }
            }

            // Table 11: Realized Participation & Honest Limitations
            item {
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
                            horizontalArrangement = Arrangement.SpaceBetween,
                            verticalAlignment = Alignment.CenterVertically
                        ) {
                            Text(
                                text = "Realized Participation Guard (Table 11)",
                                style = MaterialTheme.typography.titleMedium
                            )
                            StatusPill(
                                text = "5.0% JOINT PASS",
                                containerColor = MaterialTheme.colorScheme.errorContainer,
                                contentColor = MaterialTheme.colorScheme.onErrorContainer
                            )
                        }
                        Text(
                            text = "• Capped zero-sum compensation feasible: 272 / 400 (68.0%)\n" +
                                "• All 15 company–SKU services no worse: 22 / 400 (5.5% Guarded vs 3.5% Physical)\n" +
                                "• Both realized conditions satisfied: 20 / 400 (5.0%, CI 3.0–7.25%)\n" +
                                "• EBCI improved in 388 / 400 paths (97%); zero-service worst days dropped 242 → 202.",
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                        HorizontalDivider(color = MaterialTheme.colorScheme.outlineVariant)
                        Text(
                            text = "ZAD ALKHALEEJ Research Working Paper (5 Dec 2026) • Andrea Tancio, Mezna Gawas, Mohamed Ayari, Mohammed Ali • Independent ledger verified 36,000 network-days & 22 frozen SHA-256 hashes.",
                            style = MaterialTheme.typography.labelSmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                    }
                }
            }
        }
    }
}

@Composable
private fun BootstrapEffectRow(effect: PairedBootstrapEffect) {
    val accent = if (effect.isFavorable) ResilienceTeal else AlertCrimson
    val outlineColor = MaterialTheme.colorScheme.outlineVariant
    val sign = if (effect.meanDiff >= 0) "+" else ""

    Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.SpaceBetween
        ) {
            Text(effect.label, style = MaterialTheme.typography.titleSmall)
            Text(
                text = "$sign${String.format(Locale.US, "%.2f", effect.meanDiff)} ${effect.unit} [${String.format(Locale.US, "%.2f", effect.ciLow)}, ${String.format(Locale.US, "%.2f", effect.ciHigh)}]",
                style = MaterialTheme.typography.labelMedium,
                color = accent,
                fontWeight = FontWeight.Bold
            )
        }

        // Forest / interval canvas bar centered around 0
        Canvas(
            modifier = Modifier
                .fillMaxWidth()
                .height(18.dp)
        ) {
            val w = size.width
            val midY = size.height / 2f
            val maxAbs = maxOf(abs(effect.ciLow), abs(effect.ciHigh), 1.0) * 1.15
            fun xOf(v: Double): Float {
                val norm = (v / maxAbs).coerceIn(-1.0, 1.0)
                return (w * 0.5f + norm.toFloat() * (w * 0.45f))
            }

            // Zero baseline
            drawLine(
                color = outlineColor,
                start = Offset(w * 0.5f, 0f),
                end = Offset(w * 0.5f, size.height),
                strokeWidth = 2f
            )
            val xLow = xOf(effect.ciLow)
            val xHigh = xOf(effect.ciHigh)
            val xMean = xOf(effect.meanDiff)

            drawLine(
                color = accent,
                start = Offset(xLow, midY),
                end = Offset(xHigh, midY),
                strokeWidth = 4f,
                cap = StrokeCap.Round
            )
            drawCircle(
                color = accent,
                radius = 6f,
                center = Offset(xMean, midY)
            )
        }
    }
}
