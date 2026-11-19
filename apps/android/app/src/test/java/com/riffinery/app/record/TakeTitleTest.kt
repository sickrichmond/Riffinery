package com.riffinery.app.record

import org.junit.Assert.assertEquals
import org.junit.Test

class TakeTitleTest {
    @Test fun titleMatchesFileTimestamp() =
        assertEquals("Take 19 Nov, 17:35:10", takeTitle("take_20261119_173510.wav"))

    @Test fun collisionSuffixIsShown() =
        assertEquals("Take 1 Jan, 09:05:00 (2)", takeTitle("take_20270101_090500_2.wav"))

    @Test fun unknownNameFallsBackToFileName() =
        assertEquals("imported", takeTitle("imported.wav"))
}
