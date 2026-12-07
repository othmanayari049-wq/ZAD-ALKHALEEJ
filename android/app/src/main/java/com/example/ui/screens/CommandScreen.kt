package com.example.ui.screens

import androidx.compose.animation.AnimatedVisibility
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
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
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowForward
import androidx.compose.material.icons.filled.CheckCircle
import androidx.compose.material.icons.filled.Close
import androidx.compose.material.icons.filled.ExpandLess
import androidx.compose.material.icons.filled.ExpandMore
import androidx.compose.material.icons.filled.Hub
import androidx.compose.material.icons.filled.Policy
import androidx.compose.material.icons.filled.Schedule
import androidx.compose.material.icons.filled.Shield
import androidx.compose.material.icons.filled.SwapHoriz
import androidx.compose.material.icons.filled.VerifiedUser
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.FilterChip
import androidx.compose.material3.FilterChipDefaults
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.SegmentedButton
import androidx.compose.material3.SegmentedButtonDefaults
import androidx.compose.material3.SingleChoiceSegmentedButtonRow
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import com.example.model.DecisionProposal
import com.example.model.PolicyType
import com.example.model.PresetScenario
import com.example.model.ProposalKind
import com.example.model.ProposalStatus
import com.example.model.ZadBenchmarkData
import com.example.ui.components.MetricTile
import com.example.ui.components.PrototypeNoticeBanner
import com.example.ui.components.SectionHeader
import com.example.ui.components.StatusPill
import com.example.ui.theme.AlertCrimson
import com.example.ui.theme.AmberReserve
import com.example.ui.theme.ResilienceTeal
import com.example.viewmodel.ZadUiState
import java.util.Locale

@Composable
fun CommandScreen(
    uiState: ZadUiState,
    onSelectScenario: (PresetScenario) -> Unit,
    onStepDay: (Int) -> Unit,
    onSelectPolicy: (PolicyType) -> Unit,
    onSelectLayer: (Int) -> Unit,
    onDecideProposal: (String, Boolean) -> Unit,
    modifier: Modifier = Modifier
) {
    var showAuditLog by remember { mutableStateOf(false) }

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
                    text = "Research Decision-Support Mockup (G4-MPC-1.0 • 5 Frozen Commodities). Synthetic observations only; actual dispatch requires human authorization."
                )
            }

            // Scenario & Day Control Card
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
                            Column(modifier = Modifier.weight(1f)) {
                                Text(
                                    text = "ACTIVE SCENARIO & POLICY",
                                    style = MaterialTheme.typography.labelSmall,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant
                                )
                                Text(
                                    text = "${uiState.selectedScenario.code} — ${uiState.selectedScenario.title}",
                                    style = MaterialTheme.typography.titleMedium,
                                    color = MaterialTheme.colorScheme.onSurface
                                )
                            }
                            Row(
                                verticalAlignment = Alignment.CenterVertically,
                                horizontalArrangement = Arrangement.spacedBy(4.dp)
                            ) {
                                OutlinedButton(
                                    onClick = { onStepDay(-1) },
                                    enabled = uiState.currentDay > 1,
                                    contentPadding = PaddingValues(horizontal = 10.dp, vertical = 4.dp),
                                    modifier = Modifier.testTag("prev_day_button")
                                ) {
                                    Text("-1d", style = MaterialTheme.typography.labelMedium)
                                }
                                OutlinedButton(
                                    onClick = { onStepDay(1) },
                                    enabled = uiState.currentDay < 30,
                                    contentPadding = PaddingValues(horizontal = 10.dp, vertical = 4.dp),
                                    modifier = Modifier.testTag("next_day_button")
                                ) {
                                    Text("+1d", style = MaterialTheme.typography.labelMedium)
                                }
                            }
                        }

                        Row(
                            modifier = Modifier.horizontalScroll(rememberScrollState()),
                            horizontalArrangement = Arrangement.spacedBy(8.dp)
                        ) {
                            ZadBenchmarkData.presetScenarios.forEach { preset ->
                                val selected = preset.id == uiState.selectedScenario.id
                                FilterChip(
                                    selected = selected,
                                    onClick = { onSelectScenario(preset) },
                                    label = {
                                        Text(
                                            "${preset.code} ${preset.family.label}",
                                            style = MaterialTheme.typography.labelMedium
                                        )
                                    },
                                    colors = FilterChipDefaults.filterChipColors(
                                        selectedContainerColor = MaterialTheme.colorScheme.primaryContainer,
                                        selectedLabelColor = MaterialTheme.colorScheme.onPrimaryContainer
                                    ),
                                    modifier = Modifier.testTag("scenario_chip_${preset.code.lowercase()}")
                                )
                            }
                        }

                        Text(
                            text = uiState.selectedScenario.narrative,
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )

                        SingleChoiceSegmentedButtonRow(modifier = Modifier.fillMaxWidth()) {
                            PolicyType.entries.forEachIndexed { index, policy ->
                                SegmentedButton(
                                    selected = uiState.activePolicy == policy,
                                    onClick = { onSelectPolicy(policy) },
                                    shape = SegmentedButtonDefaults.itemShape(
                                        index = index,
                                        count = PolicyType.entries.size
                                    ),
                                    modifier = Modifier.testTag("policy_segment_${policy.name.lowercase()}")
                                ) {
                                    Text(
                                        text = policy.shortLabel,
                                        style = MaterialTheme.typography.labelLarge,
                                        maxLines = 1,
                                        overflow = TextOverflow.Ellipsis
                                    )
                                }
                            }
                        }
                    }
                }
            }

            // Live KPI 2x2 Grid
            item {
                SectionHeader(
                    title = "Network Resilience Telemetry",
                    tag = "DAY ${uiState.currentDay} • ${uiState.activePolicy.shortLabel.uppercase()}",
                    icon = Icons.Default.Shield
                )
                Spacer(modifier = Modifier.height(8.dp))
                Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.spacedBy(10.dp)
                    ) {
                        MetricTile(
                            label = "Daily Basket EBCI",
                            value = String.format(Locale.US, "%.2f%%", uiState.liveEbci),
                            deltaText = if (uiState.activePolicy == PolicyType.NO_SHARING) "Baseline B1" else "+2.33 pp G5 mean",
                            deltaColor = if (uiState.activePolicy == PolicyType.NO_SHARING) MaterialTheme.colorScheme.onSurfaceVariant else ResilienceTeal,
                            accentColor = ResilienceTeal,
                            modifier = Modifier.weight(1f)
                        )
                        MetricTile(
                            label = "Modeled Econ Cost",
                            value = "QAR ${String.format(Locale.US, "%,.0f", uiState.liveEconomicCostQar)}",
                            deltaText = if (uiState.activePolicy == PolicyType.NO_SHARING) "30d ref cost" else "-QAR 696.04 G5 mean",
                            deltaColor = if (uiState.activePolicy == PolicyType.NO_SHARING) MaterialTheme.colorScheme.onSurfaceVariant else ResilienceTeal,
                            accentColor = MaterialTheme.colorScheme.primary,
                            modifier = Modifier.weight(1f)
                        )
                    }
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.spacedBy(10.dp)
                    ) {
                        MetricTile(
                            label = "Normalized Shortage",
                            value = String.format(Locale.US, "%.2f%%", uiState.liveShortagePct),
                            deltaText = if (uiState.activePolicy == PolicyType.NO_SHARING) "8.86% G5 mean" else "-0.45 pp vs No-Share",
                            deltaColor = if (uiState.activePolicy == PolicyType.NO_SHARING) MaterialTheme.colorScheme.onSurfaceVariant else ResilienceTeal,
                            accentColor = AmberReserve,
                            modifier = Modifier.weight(1f)
                        )
                        MetricTile(
                            label = "Tail Risk (CVaR90)",
                            value = String.format(Locale.US, "%.2f%%", uiState.liveCvar90Pct),
                            deltaText = if (uiState.activePolicy == PolicyType.NO_SHARING) "Upper-tail ref" else "+0.21 pp unfavorable tail",
                            deltaColor = if (uiState.activePolicy == PolicyType.NO_SHARING) MaterialTheme.colorScheme.onSurfaceVariant else AlertCrimson,
                            accentColor = AlertCrimson,
                            modifier = Modifier.weight(1f)
                        )
                    }
                }
            }

            // 6-Layer Architecture Live Status Strip
            item {
                SectionHeader(
                    title = "6-Layer ACAFCO Cycle",
                    tag = "STAGE 01 → 06",
                    icon = Icons.Default.Hub
                )
                Spacer(modifier = Modifier.height(8.dp))
                Row(
                    modifier = Modifier.horizontalScroll(rememberScrollState()),
                    horizontalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    ZadBenchmarkData.architectureLayers.forEachIndexed { idx, layer ->
                        val isSelected = idx == uiState.selectedLayerIndex
                        Surface(
                            modifier = Modifier
                                .width(154.dp)
                                .clip(RoundedCornerShape(14.dp))
                                .clickable { onSelectLayer(idx) }
                                .testTag("layer_card_${layer.index}"),
                            color = if (isSelected) MaterialTheme.colorScheme.primaryContainer else MaterialTheme.colorScheme.surface,
                            shape = RoundedCornerShape(14.dp),
                            border = BorderStroke(
                                1.dp,
                                if (isSelected) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.outlineVariant
                            )
                        ) {
                            Column(
                                modifier = Modifier.padding(10.dp),
                                verticalArrangement = Arrangement.spacedBy(4.dp)
                            ) {
                                Row(
                                    modifier = Modifier.fillMaxWidth(),
                                    horizontalArrangement = Arrangement.SpaceBetween,
                                    verticalAlignment = Alignment.CenterVertically
                                ) {
                                    Text(
                                        text = "L${layer.index}",
                                        style = MaterialTheme.typography.labelMedium,
                                        color = MaterialTheme.colorScheme.primary,
                                        fontWeight = FontWeight.Bold
                                    )
                                    Text(
                                        text = layer.statusText,
                                        style = MaterialTheme.typography.labelSmall,
                                        color = ResilienceTeal
                                    )
                                }
                                Text(
                                    text = layer.name,
                                    style = MaterialTheme.typography.titleSmall,
                                    maxLines = 1,
                                    overflow = TextOverflow.Ellipsis
                                )
                                Text(
                                    text = layer.detail,
                                    style = MaterialTheme.typography.bodySmall,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                                    maxLines = 2,
                                    overflow = TextOverflow.Ellipsis
                                )
                            }
                        }
                    }
                }
            }

            // Human Authorization Queue
            item {
                val pendingCount = uiState.proposals.count { it.status == ProposalStatus.PENDING }
                SectionHeader(
                    title = "Human Authorization Queue",
                    tag = "$pendingCount PENDING",
                    icon = Icons.Default.VerifiedUser
                )
            }

            items(uiState.proposals, key = { it.id }) { proposal ->
                ProposalAuthorizationCard(
                    proposal = proposal,
                    onAuthorize = { onDecideProposal(proposal.id, true) },
                    onReject = { onDecideProposal(proposal.id, false) }
                )
            }

            // Expandable Decision Ledger / Audit Trail
            item {
                Surface(
                    color = MaterialTheme.colorScheme.surface,
                    shape = MaterialTheme.shapes.medium,
                    border = BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant)
                ) {
                    Column(modifier = Modifier.padding(14.dp)) {
                        Row(
                            modifier = Modifier
                                .fillMaxWidth()
                                .clickable { showAuditLog = !showAuditLog },
                            horizontalArrangement = Arrangement.SpaceBetween,
                            verticalAlignment = Alignment.CenterVertically
                        ) {
                            Row(
                                verticalAlignment = Alignment.CenterVertically,
                                horizontalArrangement = Arrangement.spacedBy(8.dp)
                            ) {
                                Icon(
                                    imageVector = Icons.Default.Policy,
                                    contentDescription = null,
                                    tint = MaterialTheme.colorScheme.primary,
                                    modifier = Modifier.size(18.dp)
                                )
                                Text(
                                    text = "Operator Audit Trail (${uiState.auditLog.size})",
                                    style = MaterialTheme.typography.titleSmall
                                )
                            }
                            IconButton(onClick = { showAuditLog = !showAuditLog }) {
                                Icon(
                                    imageVector = if (showAuditLog) Icons.Default.ExpandLess else Icons.Default.ExpandMore,
                                    contentDescription = "Toggle audit log"
                                )
                            }
                        }
                        AnimatedVisibility(visible = showAuditLog) {
                            Column(
                                modifier = Modifier.padding(top = 8.dp),
                                verticalArrangement = Arrangement.spacedBy(6.dp)
                            ) {
                                uiState.auditLog.forEach { entry ->
                                    Text(
                                        text = "• $entry",
                                        style = MaterialTheme.typography.labelSmall,
                                        color = MaterialTheme.colorScheme.onSurfaceVariant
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
private fun ProposalAuthorizationCard(
    proposal: DecisionProposal,
    onAuthorize: () -> Unit,
    onReject: () -> Unit
) {
    val isNimah = proposal.kind == ProposalKind.NIMAH_TRANSFER
    val statusBadge = when (proposal.status) {
        ProposalStatus.PENDING -> Triple(
            "AWAITING SIGN-OFF",
            MaterialTheme.colorScheme.tertiaryContainer,
            MaterialTheme.colorScheme.onTertiaryContainer
        )
        ProposalStatus.AUTHORIZED -> Triple(
            "AUTHORIZED",
            MaterialTheme.colorScheme.secondaryContainer,
            MaterialTheme.colorScheme.onSecondaryContainer
        )
        ProposalStatus.REJECTED_FALLBACK -> Triple(
            "FALLBACK TO B1",
            MaterialTheme.colorScheme.errorContainer,
            MaterialTheme.colorScheme.onErrorContainer
        )
    }

    Surface(
        color = MaterialTheme.colorScheme.surface,
        shape = MaterialTheme.shapes.medium,
        border = BorderStroke(
            width = 1.dp,
            color = if (proposal.status == ProposalStatus.PENDING) {
                MaterialTheme.colorScheme.primary.copy(alpha = 0.35f)
            } else {
                MaterialTheme.colorScheme.outlineVariant
            }
        ),
        tonalElevation = if (proposal.status == ProposalStatus.PENDING) 2.dp else 0.dp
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
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(8.dp),
                    modifier = Modifier.weight(1f)
                ) {
                    Icon(
                        imageVector = if (isNimah) Icons.Default.SwapHoriz else Icons.Default.Schedule,
                        contentDescription = null,
                        tint = if (isNimah) ResilienceTeal else MaterialTheme.colorScheme.primary,
                        modifier = Modifier.size(20.dp)
                    )
                    Column {
                        Text(
                            text = if (isNimah) "Ni'mah Conditional Transfer" else "Supplier Procurement Order",
                            style = MaterialTheme.typography.titleSmall
                        )
                        Text(
                            text = proposal.id,
                            style = MaterialTheme.typography.labelSmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                    }
                }
                StatusPill(
                    text = statusBadge.first,
                    containerColor = statusBadge.second,
                    contentColor = statusBadge.third
                )
            }

            // Flow route & quantity highlight
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .clip(RoundedCornerShape(10.dp))
                    .background(MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.65f))
                    .padding(horizontal = 12.dp, vertical = 10.dp),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(6.dp)
                ) {
                    Text(
                        text = proposal.fromDistributor?.displayName ?: "Supplier S2",
                        style = MaterialTheme.typography.labelLarge,
                        color = MaterialTheme.colorScheme.onSurface
                    )
                    Icon(
                        imageVector = Icons.AutoMirrored.Filled.ArrowForward,
                        contentDescription = null,
                        modifier = Modifier.size(16.dp),
                        tint = ResilienceTeal
                    )
                    Text(
                        text = proposal.toDistributor.displayName,
                        style = MaterialTheme.typography.labelLarge,
                        color = MaterialTheme.colorScheme.primary
                    )
                }
                Column(horizontalAlignment = Alignment.End) {
                    Text(
                        text = "${proposal.quantity} ${proposal.commodity.unit} ${proposal.commodity.title}",
                        style = MaterialTheme.typography.titleSmall,
                        fontWeight = FontWeight.Bold
                    )
                    Text(
                        text = "${proposal.commodity.arabicName} • +${String.format(Locale.US, "%.2f", proposal.projectedEbciGainPp)} pp EBCI",
                        style = MaterialTheme.typography.labelSmall,
                        color = ResilienceTeal
                    )
                }
            }

            // Safeguards row
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                Surface(
                    color = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.45f),
                    shape = RoundedCornerShape(8.dp),
                    modifier = Modifier.weight(1f)
                ) {
                    Column(modifier = Modifier.padding(8.dp)) {
                        Text(
                            text = "SHELF LIFE",
                            style = MaterialTheme.typography.labelSmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                        Text(
                            text = "${proposal.batchRemainingLifeDays}d remaining",
                            style = MaterialTheme.typography.labelMedium
                        )
                    }
                }
                Surface(
                    color = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.45f),
                    shape = RoundedCornerShape(8.dp),
                    modifier = Modifier.weight(1f)
                ) {
                    Column(modifier = Modifier.padding(8.dp)) {
                        Text(
                            text = if (isNimah) "DONOR RESERVE" else "CASH OUTFLOW",
                            style = MaterialTheme.typography.labelSmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                        Text(
                            text = if (isNimah) {
                                "${String.format(Locale.US, "%.1f", proposal.donorReserveDaysAfter)}d (>2.0d)"
                            } else {
                                "QAR ${String.format(Locale.US, "%,.0f", proposal.costOrTransferQar)}"
                            },
                            style = MaterialTheme.typography.labelMedium
                        )
                    }
                }
                if (proposal.compensationCapQar > 0) {
                    Surface(
                        color = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.45f),
                        shape = RoundedCornerShape(8.dp),
                        modifier = Modifier.weight(1f)
                    ) {
                        Column(modifier = Modifier.padding(8.dp)) {
                            Text(
                                text = "GUARD CAP",
                                style = MaterialTheme.typography.labelSmall,
                                color = MaterialTheme.colorScheme.onSurfaceVariant
                            )
                            Text(
                                text = "QAR ${String.format(Locale.US, "%.0f", proposal.compensationCapQar)}",
                                style = MaterialTheme.typography.labelMedium
                            )
                        }
                    }
                }
            }

            Text(
                text = proposal.rationale,
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant
            )

            if (proposal.status == ProposalStatus.PENDING) {
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(10.dp)
                ) {
                    OutlinedButton(
                        onClick = onReject,
                        modifier = Modifier
                            .weight(1f)
                            .testTag("reject_${proposal.id}"),
                        colors = ButtonDefaults.outlinedButtonColors(
                            contentColor = MaterialTheme.colorScheme.error
                        )
                    ) {
                        Icon(
                            imageVector = Icons.Default.Close,
                            contentDescription = null,
                            modifier = Modifier.size(16.dp)
                        )
                        Spacer(modifier = Modifier.width(6.dp))
                        Text("Reject (Fallback)")
                    }
                    Button(
                        onClick = onAuthorize,
                        modifier = Modifier
                            .weight(1f)
                            .testTag("authorize_${proposal.id}"),
                        colors = ButtonDefaults.buttonColors(
                            containerColor = ResilienceTeal
                        )
                    ) {
                        Icon(
                            imageVector = Icons.Default.CheckCircle,
                            contentDescription = null,
                            modifier = Modifier.size(16.dp)
                        )
                        Spacer(modifier = Modifier.width(6.dp))
                        Text("Authorize")
                    }
                }
            }
        }
    }
}
