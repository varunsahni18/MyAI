package com.sparq.myai.tools

import android.content.Context
import android.content.Intent
import android.provider.AlarmClock

/**
 * Sets a countdown timer via the system clock app (AlarmClock intent).
 * A real on-device action — no network. SET_ALARM is a normal install-time permission.
 */
class AlarmTool(private val context: Context) : Tool {
    override val name = "timer"
    override val description = "Set a countdown timer on the device for a number of minutes."
    override val paramsSpec = "minutes: how many minutes; message: optional label"

    private val regex = Regex(
        """(?:set|start)\s+(?:a\s+)?(\d+)\s*(?:-?\s*)?(min|minute|minutes|sec|second|seconds|hour|hours)\s*(?:timer|alarm)?""",
        RegexOption.IGNORE_CASE
    )

    override fun fastMatch(prompt: String): ToolCall? {
        val m = regex.find(prompt) ?: return null
        val n = m.groupValues[1].toIntOrNull() ?: return null
        val unit = m.groupValues[2].lowercase()
        val seconds = when {
            unit.startsWith("hour") -> n * 3600
            unit.startsWith("sec") -> n
            else -> n * 60
        }
        return ToolCall(name, mapOf("seconds" to seconds.toString(), "label" to "MyAI timer"))
    }

    override fun execute(args: Map<String, String>): ToolResult {
        val seconds = args["seconds"]?.toIntOrNull()
            ?: args["minutes"]?.toIntOrNull()?.times(60)
            ?: return ToolResult("How long should the timer be?", ok = false)
        val label = args["label"] ?: args["message"] ?: "MyAI timer"
        return try {
            val intent = Intent(AlarmClock.ACTION_SET_TIMER).apply {
                putExtra(AlarmClock.EXTRA_LENGTH, seconds)
                putExtra(AlarmClock.EXTRA_MESSAGE, label)
                putExtra(AlarmClock.EXTRA_SKIP_UI, false)
                addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            }
            context.startActivity(intent)
            val pretty = if (seconds % 60 == 0) "${seconds / 60} minute(s)" else "$seconds second(s)"
            ToolResult("Timer set for $pretty on your device.", forModel = "timer set for $seconds seconds")
        } catch (e: Exception) {
            ToolResult("Couldn't set the timer: ${e.message}", ok = false)
        }
    }
}
