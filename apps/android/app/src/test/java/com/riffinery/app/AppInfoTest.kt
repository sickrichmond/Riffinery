package com.riffinery.app

import org.junit.Assert.assertEquals
import org.junit.Test

class AppInfoTest {
    @Test
    fun versionLabel_formatsNameAndCode() {
        assertEquals("Version 0.0.1-a1 (1)", AppInfo.versionLabel("0.0.1-a1", 1))
    }

    @Test(expected = IllegalArgumentException::class)
    fun versionLabel_rejectsNonPositiveCode() {
        AppInfo.versionLabel("0.0.1", 0)
    }
}
