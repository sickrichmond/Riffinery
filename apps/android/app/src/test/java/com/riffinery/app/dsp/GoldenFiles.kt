package com.riffinery.app.dsp

import com.riffinery.app.audio.WavFloat32Reader
import org.json.JSONObject
import java.io.File
import java.security.MessageDigest

/**
 * Locates `tests/golden/` at the repo root and reads it in place (no copies in the Android tree).
 * Override with the system property `riffinery.goldenDir` or env `RIFFINERY_GOLDEN_DIR`; otherwise it
 * walks up from the working directory (the Gradle test JVM runs in apps/android/app) until it finds
 * `tests/golden/manifest.json`.
 */
internal object GoldenFiles {
    val dir: File by lazy {
        (System.getProperty("riffinery.goldenDir") ?: System.getenv("RIFFINERY_GOLDEN_DIR"))?.let { return@lazy File(it) }
        var d: File? = File(System.getProperty("user.dir") ?: ".").absoluteFile
        while (d != null) {
            val c = File(d, "tests/golden")
            if (File(c, "manifest.json").isFile) return@lazy c
            d = d.parentFile
        }
        throw IllegalStateException("tests/golden/manifest.json not found above ${System.getProperty("user.dir")}")
    }

    fun json(rel: String) = JSONObject(File(dir, rel).readText())

    /** A file relative to tests/golden (e.g. "../golden_a5/level_match.json"). */
    fun jsonAt(rel: String) = JSONObject(File(dir, rel).canonicalFile.readText())
    fun repoFile(rel: String): File = File(dir.parentFile.parentFile, rel)

    fun samples(rel: String): Pair<Int, FloatArray> = WavFloat32Reader.read(File(dir, rel)).let { it.sampleRate to it.samples }

    fun sha256(rel: String): String =
        MessageDigest.getInstance("SHA-256").digest(File(dir, rel).readBytes()).joinToString("") { "%02x".format(it) }

    fun params(o: JSONObject): ChainParams =
        ChainParams.fromMap(o.keySet().associateWith { k -> o.get(k).let { v -> if (v is Number && v !is Int && v !is Long) v.toDouble() else v } })
}
