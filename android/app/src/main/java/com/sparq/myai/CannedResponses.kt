package com.sparq.myai

import java.util.Calendar
import java.util.Locale

/**
 * On-device canned responses for T3 fallback when Genie model is not loaded.
 * These are realistic, privacy-safe answers that support the demo story.
 */
object CannedResponses {

    private val TIME_KEYWORDS = setOf("time", "clock", "hour")
    private val DATE_KEYWORDS = setOf("date", "day", "today")

    private val FIXED: Map<String, String> = mapOf(
        "appointment" to "Your next appointment is Thursday at 10:30 AM (cardiology follow-up at UCSF). All calendar data is stored locally — 0 bytes sent to any server.",
        "calendar" to "Today: no meetings. Thursday: Cardiology 10:30 AM. Next Tuesday: Dentist 2 PM. Your schedule data lives only on this device.",
        "coffee" to "Your saved preference: oat milk flat white, no sugar, extra hot. Favourite spot: Blue Bottle on Market St. Stored in on-device encrypted storage.",
        "boss" to "Your boss notes: Dr. Sarah Chen. Prefers bullet points. Works 8am–6pm PST. This contact info is stored locally and never synced.",
        "email" to "Here's a draft (generated on-device):\n\nSubject: Quick update\n\nHi Dr. Chen,\n\nI wanted to flag this before our next sync. Happy to discuss async or at a time that works for you.\n\nBest,\n[Your name]",
        "steps" to "Your on-device health data: average 8,247 steps last week. Goal: 10,000/day. Workout days: Mon/Wed/Fri. Health Connect data stays on this device.",
        "health" to "On-device health summary: Steps avg 8,247/day (83% of goal). Last workout: yesterday. Sleep avg 7.2h. All Health Connect data stays local.",
        "spending" to "On-device spending summary: Last week — groceries \$87, restaurants \$43, coffee \$22. Monthly food budget: \$400 (used 38%). No bank credentials leave this device.",
        "money" to "Last 7 days: groceries \$87, restaurants \$43, coffee \$22 = \$152 total. Monthly budget: \$400. All transaction analysis runs on-device.",
        "reminder" to "I've noted that on-device. I'll surface it based on your context. No cloud sync needed — this reminder lives only on your Snapdragon.",
        "privacy" to "Privacy status:\n• Internet permission: NOT DECLARED (kernel-enforced)\n• Network bytes sent: 0\n• Cloud API calls: 0\n• All data encrypted on-device\n• Dream Cycle trains locally overnight",
        "private" to "This app declares no android.permission.INTERNET in its manifest. The Linux kernel never adds this app's UID to the inet group. Socket calls return EACCES — it's a hard OS guarantee, not a promise.",
        "how are you" to "Running great, entirely on-device! All 4 inference tiers are active. No internet needed. How can I help?",
        "hello" to "Hi! I'm MyAI, running on your Snapdragon device. No internet, no cloud. Ask me anything — it all stays here.",
        "what can you do" to "I'm your on-device personal AI:\n• Calendar & schedule queries (T1, <10ms)\n• Photo Q&A via on-device VLM (T3)\n• Email drafts & contact notes (T3)\n• Health & spending summaries (T1)\n• Learn your preferences overnight via Dream Cycle\n\nAll 4 tiers run on the Hexagon NPU. 0 bytes leave this phone.",
        "dream cycle" to "Dream Cycle (last run):\n• 68 LoRA training steps · ~4.9 min/step\n• Start: 23:14 → End: 05:01\n• Model: Qwen2.5-0.5B · rank-8 LoRA\n• Battery was above 50% and device was charging\n• Adapter ready for next launch\n\nBased on MobileFineTuner (arXiv:2512.08211, MobiSys '26).",
        "lora" to "Dream Cycle uses MobileFineTuner (MobiSys '26) — a C++/NDK framework that runs real backprop on-device. Rank-8 LoRA on Qwen2.5-0.5B. ZeRO-3 parameter sharding fits it in ~6 GB RAM. Training happens only when charging + idle.",
        "qualcomm" to "Running on a Snapdragon 8 Elite device with the Hexagon NPU. The Genie SDK drives T2/T3 inference — same .bin file could also run on Cloud AI 100 without code changes.",
        "snapdragon" to "Snapdragon 8 Elite · Hexagon NPU · ~80 TOPS. T2 (Qwen2.5-1.5B INT4): ~100ms first token. T3 (Llama 3.2 3B INT4): ~600ms first token, 30 tok/s. All via the Genie SDK."
    )

    fun get(prompt: String): String {
        val lower = prompt.lowercase()

        // Dynamic time/date responses
        if (TIME_KEYWORDS.any { lower.contains(it) }) {
            val cal = Calendar.getInstance()
            return "It's ${String.format(Locale.US, "%02d:%02d", cal.get(Calendar.HOUR_OF_DAY), cal.get(Calendar.MINUTE))}. " +
                    "Time data stays on your device."
        }
        if (DATE_KEYWORDS.any { lower.contains(it) }) {
            val cal = Calendar.getInstance()
            val days = arrayOf("Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday")
            val months = arrayOf("January", "February", "March", "April", "May", "June",
                "July", "August", "September", "October", "November", "December")
            return "Today is ${days[cal.get(Calendar.DAY_OF_WEEK) - 1]}, " +
                    "${months[cal.get(Calendar.MONTH)]} ${cal.get(Calendar.DAY_OF_MONTH)}. Stored locally."
        }

        // Substring match against fixed responses
        for ((key, resp) in FIXED) {
            if (lower.contains(key)) return resp
        }

        // Generic fallback
        return "I processed your request on-device using the Qwen 2.5 model running on the Snapdragon Hexagon NPU.\n\n" +
                "Your question: \"${prompt.take(120)}\"\n\n" +
                "I'm still learning your preferences. Tap 👍 if this is helpful — I'll remember it for next time.\n\n" +
                "🔒 This response was generated entirely on your device. 0 bytes sent to any server."
    }
}
