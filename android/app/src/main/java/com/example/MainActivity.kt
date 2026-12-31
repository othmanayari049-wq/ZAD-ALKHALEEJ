package com.example

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.BackHandler
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Assessment
import androidx.compose.material.icons.filled.Hub
import androidx.compose.material.icons.filled.Science
import androidx.compose.material.icons.filled.VerifiedUser
import androidx.compose.material.icons.outlined.Assessment
import androidx.compose.material.icons.outlined.Hub
import androidx.compose.material.icons.outlined.Science
import androidx.compose.material.icons.outlined.VerifiedUser
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.NavigationBar
import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.NavigationBarItemDefaults
import androidx.compose.material3.NavigationRail
import androidx.compose.material3.NavigationRailItem
import androidx.compose.material3.NavigationRailItemDefaults
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewmodel.compose.viewModel
import com.example.model.DashboardTab
import com.example.ui.components.ZadBrandHeader
import com.example.ui.screens.CommandScreen
import com.example.ui.screens.DigitalTwinScreen
import com.example.ui.screens.EvidenceScreen
import com.example.ui.screens.ScenarioLabScreen
import com.example.ui.theme.ZadTheme
import com.example.viewmodel.ZadUiState
import com.example.viewmodel.ZadViewModel

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent {
            ZadTheme {
                ZadDashboardRoot()
            }
        }
    }
}

@Composable
fun ZadDashboardRoot(
    viewModel: ZadViewModel = viewModel()
) {
    val uiState by viewModel.uiState.collectAsStateWithLifecycle()

    if (uiState.selectedTab != DashboardTab.COMMAND) {
        BackHandler {
            viewModel.selectTab(DashboardTab.COMMAND)
        }
    }

    BoxWithConstraints(modifier = Modifier.fillMaxSize()) {
        val useRail = maxWidth >= 720.dp

        Scaffold(
            modifier = Modifier.fillMaxSize(),
            containerColor = MaterialTheme.colorScheme.background,
            contentWindowInsets = WindowInsets(0, 0, 0, 0),
            bottomBar = {
                if (!useRail) {
                    ZadBottomBar(
                        selectedTab = uiState.selectedTab,
                        onSelectTab = viewModel::selectTab
                    )
                }
            }
        ) { innerPadding ->
            Row(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(innerPadding)
            ) {
                if (useRail) {
                    ZadNavigationRail(
                        selectedTab = uiState.selectedTab,
                        onSelectTab = viewModel::selectTab
                    )
                }

                Column(
                    modifier = Modifier
                        .weight(1f)
                        .fillMaxHeight()
                ) {
                    ZadBrandHeader(
                        currentDay = uiState.currentDay,
                        scenarioCode = uiState.selectedScenario.code
                    )

                    Box(modifier = Modifier.weight(1f)) {
                        ZadTabContent(
                            uiState = uiState,
                            viewModel = viewModel
                        )
                    }
                }
            }
        }
    }
}

@Composable
private fun ZadTabContent(
    uiState: ZadUiState,
    viewModel: ZadViewModel
) {
    when (uiState.selectedTab) {
        DashboardTab.COMMAND -> CommandScreen(
            uiState = uiState,
            onSelectScenario = viewModel::selectScenario,
            onStepDay = viewModel::stepDay,
            onSelectPolicy = viewModel::selectPolicy,
            onSelectLayer = viewModel::selectLayer,
            onDecideProposal = viewModel::decideProposal
        )
        DashboardTab.DIGITAL_TWIN -> DigitalTwinScreen(
            uiState = uiState,
            onSelectDistributor = viewModel::selectDistributorFilter
        )
        DashboardTab.SCENARIO_LAB -> ScenarioLabScreen(
            uiState = uiState,
            onUpdateParameters = viewModel::updateLabParameters
        )
        DashboardTab.EVIDENCE -> EvidenceScreen()
    }
}

private fun tabIcons(tab: DashboardTab): Pair<ImageVector, ImageVector> = when (tab) {
    DashboardTab.COMMAND -> Icons.Filled.VerifiedUser to Icons.Outlined.VerifiedUser
    DashboardTab.DIGITAL_TWIN -> Icons.Filled.Hub to Icons.Outlined.Hub
    DashboardTab.SCENARIO_LAB -> Icons.Filled.Science to Icons.Outlined.Science
    DashboardTab.EVIDENCE -> Icons.Filled.Assessment to Icons.Outlined.Assessment
}

@Composable
private fun ZadBottomBar(
    selectedTab: DashboardTab,
    onSelectTab: (DashboardTab) -> Unit
) {
    NavigationBar(
        containerColor = MaterialTheme.colorScheme.surface,
        tonalElevation = 4.dp,
        modifier = Modifier.navigationBarsPadding()
    ) {
        DashboardTab.entries.forEach { tab ->
            val selected = tab == selectedTab
            val (filledIcon, outlinedIcon) = tabIcons(tab)
            NavigationBarItem(
                selected = selected,
                onClick = { onSelectTab(tab) },
                icon = {
                    Icon(
                        imageVector = if (selected) filledIcon else outlinedIcon,
                        contentDescription = tab.label
                    )
                },
                label = {
                    Text(
                        text = tab.label,
                        style = MaterialTheme.typography.labelSmall,
                        maxLines = 1
                    )
                },
                colors = NavigationBarItemDefaults.colors(
                    selectedIconColor = MaterialTheme.colorScheme.primary,
                    selectedTextColor = MaterialTheme.colorScheme.primary,
                    indicatorColor = MaterialTheme.colorScheme.primaryContainer
                ),
                modifier = Modifier.testTag("nav_tab_${tab.name.lowercase()}")
            )
        }
    }
}

@Composable
private fun ZadNavigationRail(
    selectedTab: DashboardTab,
    onSelectTab: (DashboardTab) -> Unit
) {
    NavigationRail(
        containerColor = MaterialTheme.colorScheme.surface,
        modifier = Modifier
            .fillMaxHeight()
            .statusBarsPadding()
    ) {
        DashboardTab.entries.forEach { tab ->
            val selected = tab == selectedTab
            val (filledIcon, outlinedIcon) = tabIcons(tab)
            NavigationRailItem(
                selected = selected,
                onClick = { onSelectTab(tab) },
                icon = {
                    Icon(
                        imageVector = if (selected) filledIcon else outlinedIcon,
                        contentDescription = tab.label
                    )
                },
                label = {
                    Text(
                        text = tab.label,
                        style = MaterialTheme.typography.labelSmall
                    )
                },
                colors = NavigationRailItemDefaults.colors(
                    selectedIconColor = MaterialTheme.colorScheme.primary,
                    selectedTextColor = MaterialTheme.colorScheme.primary,
                    indicatorColor = MaterialTheme.colorScheme.primaryContainer
                ),
                modifier = Modifier.testTag("rail_tab_${tab.name.lowercase()}")
            )
        }
    }
}
