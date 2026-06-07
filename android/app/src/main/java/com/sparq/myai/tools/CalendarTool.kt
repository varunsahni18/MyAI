package com.sparq.myai.tools

import android.Manifest
import android.content.Context
import android.content.pm.PackageManager
import android.provider.CalendarContract
import androidx.core.content.ContextCompat
import java.text.SimpleDateFormat
import java.util.Calendar
import java.util.Date
import java.util.Locale

/**
 * Reads upcoming events from the on-device calendar (CalendarContract).
 * Guarded by READ_CALENDAR — if not granted, returns a graceful prompt to grant it.
 * Never leaves the device.
 */
class CalendarTool(private val context: Context) : Tool {
    override val name = "calendar"
    override val description = "Look up the user's upcoming calendar events from on-device storage."
    override val paramsSpec = "days: how many days ahead to look (default 7)"

    private val triggers = listOf("calendar", "appointment", "schedule", "meeting", "what's on", "events")

    override fun fastMatch(prompt: String): ToolCall? {
        val p = prompt.lowercase()
        if (triggers.any { p.contains(it) }) {
            val days = when {
                p.contains("today") -> 1
                p.contains("tomorrow") -> 2
                p.contains("week") -> 7
                else -> 7
            }
            return ToolCall(name, mapOf("days" to days.toString()))
        }
        return null
    }

    override fun execute(args: Map<String, String>): ToolResult {
        if (!hasPermission()) {
            return ToolResult(
                "Calendar access isn't granted yet. Tap to allow MyAI to read your calendar — it stays on-device.",
                forModel = "calendar permission not granted",
                ok = false
            )
        }
        val days = args["days"]?.toIntOrNull() ?: 7
        val now = System.currentTimeMillis()
        val end = now + days.toLong() * 24 * 60 * 60 * 1000

        val projection = arrayOf(
            CalendarContract.Events.TITLE,
            CalendarContract.Events.DTSTART
        )
        val selection = "${CalendarContract.Events.DTSTART} BETWEEN ? AND ? AND ${CalendarContract.Events.DELETED} = 0"
        val selArgs = arrayOf(now.toString(), end.toString())

        val events = mutableListOf<Pair<Long, String>>()
        try {
            context.contentResolver.query(
                CalendarContract.Events.CONTENT_URI,
                projection, selection, selArgs,
                "${CalendarContract.Events.DTSTART} ASC"
            )?.use { c ->
                val titleIdx = c.getColumnIndex(CalendarContract.Events.TITLE)
                val startIdx = c.getColumnIndex(CalendarContract.Events.DTSTART)
                while (c.moveToNext() && events.size < 10) {
                    val title = c.getString(titleIdx) ?: "(untitled)"
                    val start = c.getLong(startIdx)
                    events.add(start to title)
                }
            }
        } catch (e: Exception) {
            return ToolResult("Couldn't read the calendar: ${e.message}", ok = false)
        }

        if (events.isEmpty()) {
            return ToolResult("No events in the next $days day(s). (Read locally — 0 bytes sent.)")
        }
        val fmt = SimpleDateFormat("EEE MMM d, h:mm a", Locale.US)
        val lines = events.joinToString("\n") { (start, title) ->
            "• ${fmt.format(Date(start))} — $title"
        }
        return ToolResult(
            display = "Upcoming events (on-device):\n$lines",
            forModel = "calendar events: " + events.joinToString("; ") { "${fmt.format(Date(it.first))} ${it.second}" }
        )
    }

    private fun hasPermission(): Boolean =
        ContextCompat.checkSelfPermission(context, Manifest.permission.READ_CALENDAR) ==
            PackageManager.PERMISSION_GRANTED
}
