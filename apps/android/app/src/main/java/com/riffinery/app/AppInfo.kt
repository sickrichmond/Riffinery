package com.riffinery.app

/** Pure helper so the version label can be unit-tested on the JVM. */
object AppInfo {
    const val APP_NAME = "Riffinery"

    fun versionLabel(versionName: String, versionCode: Int): String {
        require(versionName.isNotBlank()) { "versionName must not be blank" }
        require(versionCode > 0) { "versionCode must be positive" }
        return "Version $versionName ($versionCode)"
    }
}
