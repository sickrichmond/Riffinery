plugins {
    alias(libs.plugins.android.application)
    alias(libs.plugins.kotlin.android)
    alias(libs.plugins.kotlin.compose)
}

android {
    namespace = "com.riffinery.app"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.riffinery.app"
        // minSdk 26 (Android 8.0): AAudio is available from API 26, which Oboe and the A3 recorder rely on.
        minSdk = 26
        targetSdk = 35
        versionCode = 2
        versionName = "0.0.2-a2"
        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            buildConfigField("boolean", "SHOW_DROPOUTS", "false")
        }
        debug {
            buildConfigField("boolean", "SHOW_DROPOUTS", "true")
        }
        // A4c: the full app as it runs for users (not debuggable, so ART runs at full speed), signed with
        // the standard debug key (outside the repo) so it can be sideloaded beside the debug build. Shows
        // the dropout counter on Tone, like every non-release build.
        create("preview") {
            initWith(getByName("release"))
            isDebuggable = false
            isMinifyEnabled = false
            applicationIdSuffix = ".preview"
            versionNameSuffix = "-preview"
            signingConfig = signingConfigs.getByName("debug")
            matchingFallbacks += listOf("release")
            buildConfigField("boolean", "SHOW_DROPOUTS", "true")
        }
        // A4c0: real-phone DSP benchmark. Not debuggable (debuggable builds slow ART down), signed with
        // the standard debug key (~/.android/debug.keystore, outside the repo) so it can be sideloaded,
        // own applicationId so it installs beside the normal app. Its only screen is in src/benchmark.
        create("benchmark") {
            isDebuggable = false
            isMinifyEnabled = false
            applicationIdSuffix = ".bench"
            versionNameSuffix = "-bench"
            signingConfig = signingConfigs.getByName("debug")
            buildConfigField("boolean", "SHOW_DROPOUTS", "true")
        }
    }
    sourceSets {
        // Benchmark core (pure Kotlin): in the benchmark app, and in debug so JVM unit tests check it.
        getByName("debug").java.srcDir("src/benchkit/java")
        getByName("benchmark").java.srcDir("src/benchkit/java")
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions {
        jvmTarget = "17"
    }
    buildFeatures {
        compose = true
        buildConfig = true
    }
}

dependencies {
    implementation(platform(libs.androidx.compose.bom))
    implementation(libs.androidx.activity.compose)
    implementation(libs.androidx.ui)
    implementation(libs.androidx.ui.tooling.preview)
    implementation(libs.androidx.material3)
    debugImplementation(libs.androidx.ui.tooling)
    debugImplementation(libs.androidx.ui.test.manifest)

    testImplementation(libs.junit)
    testImplementation(libs.json)

    androidTestImplementation(platform(libs.androidx.compose.bom))
    androidTestImplementation(libs.androidx.ui.test.junit4)
    androidTestImplementation(libs.androidx.test.junit)
    androidTestImplementation(libs.androidx.espresso.core)
}
