package com.riffinery.app

import androidx.compose.material3.MaterialTheme
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onNodeWithText
import androidx.test.ext.junit.runners.AndroidJUnit4
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class HomeScreenTest {
    @get:Rule
    val composeRule = createComposeRule()

    @Test
    fun showsAppNameAndVersion() {
        composeRule.setContent { MaterialTheme { HomeScreen("Version 0.0.1-a1 (1)") } }
        composeRule.onNodeWithText("Riffinery").assertIsDisplayed()
        composeRule.onNodeWithText("Version 0.0.1-a1 (1)").assertIsDisplayed()
    }
}
