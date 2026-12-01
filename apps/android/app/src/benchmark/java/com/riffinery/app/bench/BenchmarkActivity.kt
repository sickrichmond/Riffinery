package com.riffinery.app.bench

import android.content.ClipData
import android.content.ClipboardManager
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.os.BatteryManager
import android.os.Build
import android.os.Bundle
import android.os.PowerManager
import android.view.WindowManager
import android.widget.Toast
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawing
import androidx.compose.foundation.layout.windowInsetsPadding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.Text
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.riffinery.app.ui.theme.RiffineryTheme
import java.util.Locale

class BenchmarkActivity : ComponentActivity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            RiffineryTheme {
                val context = LocalContext.current
                var running by remember { mutableStateOf(false) }
                var status by remember {
                    mutableStateOf(
                        "Tap Run. Keep the screen on and the phone unplugged. " +
                            "${BenchKit.totalRuns} renders."
                    )
                }
                var report by remember { mutableStateOf<String?>(null) }

                Column(
                    modifier = Modifier
                        .fillMaxSize()
                        .windowInsetsPadding(WindowInsets.safeDrawing)
                        .verticalScroll(rememberScrollState())
                        .padding(16.dp),
                    verticalArrangement = Arrangement.spacedBy(12.dp),
                ) {
                    Text("Riffinery DSP benchmark (A4c0)")

                    Button(
                        onClick = {
                            running = true
                            report = null
                            status = "running 0/${BenchKit.totalRuns}"
                            window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
                            Thread({
                                val start = System.currentTimeMillis()
                                try {
                                    val result = BenchKit.run(
                                        onProgress = { n, m ->
                                            runOnUiThread { status = "running $n/$m" }
                                        },
                                        env = ::envLine,
                                    )
                                    val seconds = (System.currentTimeMillis() - start) / 1000.0
                                    runOnUiThread {
                                        report = result
                                        status = String.format(Locale.US, "done in %.2f s", seconds)
                                        running = false
                                        window.clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
                                    }
                                } catch (t: Throwable) {
                                    runOnUiThread {
                                        status = "failed: ${t.message}"
                                        running = false
                                        window.clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
                                    }
                                }
                            }, "riffinery-bench").apply {
                                priority = Thread.NORM_PRIORITY
                                start()
                            }
                        },
                        enabled = !running,
                    ) {
                        Text("Run")
                    }

                    Text(status)

                    Button(
                        onClick = {
                            report?.let { text ->
                                val clipboard =
                                    context.getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager
                                clipboard.setPrimaryClip(
                                    ClipData.newPlainText("Riffinery benchmark", text)
                                )
                                Toast.makeText(context, "Copied", Toast.LENGTH_SHORT).show()
                            }
                        },
                        enabled = report != null,
                    ) {
                        Text("Copy results")
                    }
                    Text(
                        text = report ?: "",
                        fontFamily = FontFamily.Monospace,
                        fontSize = 11.sp,
                        modifier = Modifier.testTag("report"),
                    )

                }
            }
        }
    }

    private fun envLine(): String {
        val power = getSystemService(Context.POWER_SERVICE) as PowerManager
        val thermal = if (Build.VERSION.SDK_INT >= 29) {
            when (power.currentThermalStatus) {
                PowerManager.THERMAL_STATUS_NONE -> "NONE"
                PowerManager.THERMAL_STATUS_LIGHT -> "LIGHT"
                PowerManager.THERMAL_STATUS_MODERATE -> "MODERATE"
                PowerManager.THERMAL_STATUS_SEVERE -> "SEVERE"
                PowerManager.THERMAL_STATUS_CRITICAL -> "CRITICAL"
                PowerManager.THERMAL_STATUS_EMERGENCY -> "EMERGENCY"
                PowerManager.THERMAL_STATUS_SHUTDOWN -> "SHUTDOWN"
                else -> "UNKNOWN"
            }
        } else {
            "n/a (sdk<29)"
        }

        val filter = IntentFilter(Intent.ACTION_BATTERY_CHANGED)
        val battery = if (Build.VERSION.SDK_INT >= 33) {
            registerReceiver(null, filter, Context.RECEIVER_NOT_EXPORTED)
        } else {
            registerReceiver(null, filter)
        }
        val plugged =
            if ((battery?.getIntExtra(BatteryManager.EXTRA_PLUGGED, 0) ?: 0) != 0) "yes" else "no"
        val level = battery?.getIntExtra(BatteryManager.EXTRA_LEVEL, 0) ?: 0
        val scale = battery?.getIntExtra(BatteryManager.EXTRA_SCALE, 0) ?: 0
        val percent = if (scale > 0) level * 100 / scale else 0

        return "device=${Build.MANUFACTURER} ${Build.MODEL} " +
            "android=${Build.VERSION.RELEASE} (sdk ${Build.VERSION.SDK_INT}) " +
            "abi=${Build.SUPPORTED_ABIS.joinToString("/")} " +
            "cores=${Runtime.getRuntime().availableProcessors()} " +
            "thermal=$thermal batterySaver=${power.isPowerSaveMode} " +
            "charging=$plugged battery=$percent%"
    }
}
