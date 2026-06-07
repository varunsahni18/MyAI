package com.sparq.myai.tools

import java.util.Calendar
import java.util.Locale

/**
 * On-device date / time. No network. The clock source is injectable so the
 * deterministic logic can be unit-tested on a pure JVM.
 */
class DateTimeTool(private val clock: () -> Calendar = { Calendar.getInstance() }) : Tool {
    override val name = "datetime"
    override val description = "Get the current local date, time, or day of week. On-device clock."
    override val paramsSpec = "field: one of \"time\", \"date\", \"day\" (default \"date\")"

    private val timeWords = listOf("what time", "current time", "the time", "clock")
    private val dateWords = listOf("what day", "what's the date", "what is the date", "today's date", "what date")

    override fun fastMatch(prompt: String): ToolCall? {
        val p = prompt.lowercase()
        if (timeWords.any { p.contains(it) }) return ToolCall(name, mapOf("field" to "time"))
        if (dateWords.any { p.contains(it) }) return ToolCall(name, mapOf("field" to "date"))
        return null
    }

    override fun execute(args: Map<String, String>): ToolResult {
        val cal = clock()
        val text = when (args["field"]) {
            "time" -> {
                val hh = cal.get(Calendar.HOUR_OF_DAY)
                val mm = cal.get(Calendar.MINUTE)
                "It's ${String.format(Locale.US, "%02d:%02d", hh, mm)} (local, on-device clock)."
            }
            "day" -> "Today is ${DAYS[cal.get(Calendar.DAY_OF_WEEK) - 1]}."
            else -> {
                val day = DAYS[cal.get(Calendar.DAY_OF_WEEK) - 1]
                val month = MONTHS[cal.get(Calendar.MONTH)]
                "Today is $day, $month ${cal.get(Calendar.DAY_OF_MONTH)}, ${cal.get(Calendar.YEAR)}."
            }
        }
        return ToolResult(display = text)
    }

    companion object {
        private val DAYS = arrayOf("Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday")
        private val MONTHS = arrayOf(
            "January", "February", "March", "April", "May", "June",
            "July", "August", "September", "October", "November", "December"
        )
    }
}
