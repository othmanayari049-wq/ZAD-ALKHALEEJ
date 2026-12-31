package com.example.ui.theme

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Shapes
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp

private val ZadLightColorScheme = lightColorScheme(
    primary = QatarMaroon,
    onPrimary = Color.White,
    primaryContainer = QatarMaroonContainer,
    onPrimaryContainer = OnQatarMaroonContainer,
    secondary = ResilienceTeal,
    onSecondary = Color.White,
    secondaryContainer = ResilienceTealContainer,
    onSecondaryContainer = OnResilienceTealContainer,
    tertiary = AmberReserve,
    onTertiary = Color.White,
    tertiaryContainer = AmberContainer,
    onTertiaryContainer = OnAmberContainer,
    error = AlertCrimson,
    onError = Color.White,
    errorContainer = AlertCrimsonContainer,
    onErrorContainer = OnAlertCrimsonContainer,
    background = AlabasterBg,
    onBackground = CharcoalInk,
    surface = CrispSurface,
    onSurface = CharcoalInk,
    surfaceVariant = SoftStoneSurface,
    onSurfaceVariant = SlateMuted,
    outline = HairlineOutline,
    outlineVariant = HairlineOutline.copy(alpha = 0.6f)
)

private val ZadDarkColorScheme = darkColorScheme(
    primary = Color(0xFFE05279),
    onPrimary = Color(0xFF2D0411),
    primaryContainer = Color(0xFF5A1127),
    onPrimaryContainer = Color(0xFFFFD9E1),
    secondary = ResilienceTealBright,
    onSecondary = Color(0xFF042F2E),
    secondaryContainer = Color(0xFF0F4C46),
    onSecondaryContainer = Color(0xFFCCFBF1),
    tertiary = AmberGold,
    onTertiary = Color(0xFF2B1902),
    tertiaryContainer = Color(0xFF573B0B),
    onTertiaryContainer = Color(0xFFFEF3C7),
    error = Color(0xFFF87171),
    onError = Color(0xFF450A0A),
    errorContainer = Color(0xFF7F1D1D),
    onErrorContainer = Color(0xFFFEE2E2),
    background = DarkObsidianBg,
    onBackground = DarkInk,
    surface = DarkCardSurface,
    onSurface = DarkInk,
    surfaceVariant = DarkElevatedSurface,
    onSurfaceVariant = DarkMutedInk,
    outline = DarkOutline,
    outlineVariant = DarkOutline.copy(alpha = 0.6f)
)

val ZadShapes = Shapes(
    small = RoundedCornerShape(10.dp),
    medium = RoundedCornerShape(16.dp),
    large = RoundedCornerShape(22.dp)
)

@Composable
fun ZadTheme(
    darkTheme: Boolean = isSystemInDarkTheme(),
    content: @Composable () -> Unit
) {
    val colorScheme = if (darkTheme) ZadDarkColorScheme else ZadLightColorScheme

    MaterialTheme(
        colorScheme = colorScheme,
        typography = ZadTypography,
        shapes = ZadShapes,
        content = content
    )
}
