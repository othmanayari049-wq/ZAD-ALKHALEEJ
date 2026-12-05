package com.example

import android.content.Context
import androidx.test.core.app.ApplicationProvider
import com.example.model.DisruptionFamily
import com.example.model.ProposalStatus
import com.example.simulation.MpcSimulator
import com.example.viewmodel.ZadViewModel
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config

@RunWith(RobolectricTestRunner::class)
@Config(sdk = [36])
class ExampleRobolectricTest {

    @Test
    fun `app name matches ZAD identity`() {
        val context = ApplicationProvider.getApplicationContext<Context>()
        val appName = context.getString(R.string.app_name)
        assertEquals("ZAD", appName)
    }

    @Test
    fun `mpc simulator shows higher EBCI and savings under localized disruption`() {
        val localized = MpcSimulator.run30DaySimulation(
            family = DisruptionFamily.LOCALIZED,
            lookaheadDays = 14,
            reserveMultiplier = 1.0,
            shockSeverity = 0.70
        )
        assertEquals(30, localized.trajectory.size)
        assertTrue(localized.guardedEbci > localized.noShareEbci)
        assertTrue(localized.guardedCostQar < localized.noShareCostQar)
    }

    @Test
    fun `authorizing proposal updates queue status and audit log`() {
        val vm = ZadViewModel()
        val firstProposal = vm.uiState.value.proposals.first()
        vm.decideProposal(firstProposal.id, authorize = true)
        val updated = vm.uiState.value.proposals.first { it.id == firstProposal.id }
        assertEquals(ProposalStatus.AUTHORIZED, updated.status)
        assertTrue(vm.uiState.value.auditLog.first().contains("AUTHORIZED"))
    }
}
