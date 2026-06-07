package com.sparq.myai

import android.content.Context
import android.graphics.Bitmap
import android.graphics.Color
import android.graphics.ImageDecoder
import android.net.TrafficStats
import android.net.Uri
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.os.Process
import android.view.Gravity
import android.view.View
import android.widget.Button
import android.widget.EditText
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import androidx.activity.result.contract.ActivityResultContracts
import androidx.appcompat.app.AppCompatActivity
import com.sparq.genie.GenieClient
import com.sparq.genie.GenerationConfig
import com.sparq.myai.tools.AlarmTool
import com.sparq.myai.tools.CalculatorTool
import com.sparq.myai.tools.CalendarTool
import com.sparq.myai.tools.ContactsTool
import com.sparq.myai.tools.DateTimeTool
import com.sparq.myai.tools.ToolRegistry
import java.io.IOException
import java.util.concurrent.atomic.AtomicBoolean

class MainActivity : AppCompatActivity() {

    // region UI references
    private lateinit var rootLayout: android.widget.LinearLayout
    private lateinit var statusText: TextView
    private lateinit var privacyTxText: TextView
    private lateinit var badgeT0: TextView
    private lateinit var badgeT1: TextView
    private lateinit var badgeT2: TextView
    private lateinit var badgeT3: TextView
    private lateinit var chatContainer: LinearLayout
    private lateinit var chatScroll: ScrollView
    private lateinit var promptInput: EditText
    private lateinit var generateButton: Button
    private lateinit var learnButton: Button
    private lateinit var learnToast: TextView
    private lateinit var selectImageButton: Button
    private lateinit var imagePreview: ImageView
    // endregion

    // region State
    private val mainHandler = Handler(Looper.getMainLooper())
    private val isGenerating = AtomicBoolean(false)

    private var genieClient: GenieClient? = null
    private var genieReady = false

    private lateinit var learningCache: LearningCache
    private lateinit var keywordTrie: KeywordTrie
    private lateinit var toolRegistry: ToolRegistry
    private lateinit var tierRouter: TierRouter

    private var lastPrompt: String = ""
    private var lastResponse: String = ""
    private var selectedBitmap: Bitmap? = null

    private var privacyTickRunning = false
    // endregion

    // region Image picker
    private val imagePickerLauncher = registerForActivityResult(
        ActivityResultContracts.GetContent()
    ) { uri: Uri? ->
        if (uri != null) handleImagePicked(uri)
    }
    // endregion

    // region Permissions
    private val permissionLauncher = registerForActivityResult(
        ActivityResultContracts.RequestMultiplePermissions()
    ) { /* result handled lazily — tools re-check at execute time */ }

    private fun ensureAgentPermissions() {
        val needed = arrayOf(
            android.Manifest.permission.READ_CALENDAR,
            android.Manifest.permission.READ_CONTACTS
        ).filter {
            androidx.core.content.ContextCompat.checkSelfPermission(this, it) !=
                android.content.pm.PackageManager.PERMISSION_GRANTED
        }
        if (needed.isNotEmpty()) permissionLauncher.launch(needed.toTypedArray())
    }
    // endregion

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)
        rootLayout = findViewById(R.id.root_layout)

        bindViews()
        setupQuickChips()
        setupImagePicker()
        setupInputListener()

        learningCache = LearningCache(this)
        keywordTrie = buildKeywordTrie()
        toolRegistry = buildToolRegistry()

        updateStatus(getString(R.string.status_initializing))
        initGenie()
    }

    private fun buildToolRegistry(): ToolRegistry = ToolRegistry(
        listOf(
            CalculatorTool(),
            DateTimeTool(),
            CalendarTool(applicationContext),
            ContactsTool(applicationContext),
            AlarmTool(applicationContext)
        )
    )

    private fun bindViews() {
        statusText = findViewById(R.id.status_text)
        privacyTxText = findViewById(R.id.privacy_tx_text)
        badgeT0 = findViewById(R.id.badge_t0)
        badgeT1 = findViewById(R.id.badge_t1)
        badgeT2 = findViewById(R.id.badge_t2)
        badgeT3 = findViewById(R.id.badge_t3)
        chatContainer = findViewById(R.id.chat_container)
        chatScroll = findViewById(R.id.chat_scroll)
        promptInput = findViewById(R.id.prompt_input)
        generateButton = findViewById(R.id.generate_button)
        learnButton = findViewById(R.id.learn_button)
        learnToast = findViewById(R.id.learn_toast)
        selectImageButton = findViewById(R.id.select_image_button)
        imagePreview = findViewById(R.id.image_preview)

        generateButton.setOnClickListener { onGenerateTapped() }
        learnButton.setOnClickListener { onLearnTapped() }
    }

    private fun setupQuickChips() {
        fun chip(id: Int, text: String) {
            findViewById<Button>(id).setOnClickListener {
                promptInput.setText(text)
                onGenerateTapped()
            }
        }
        chip(R.id.chip_calendar, "What's on my calendar this week?")
        chip(R.id.chip_coffee, "What's an 18% tip on $47.50?")
        chip(R.id.chip_email, "Set a 10 minute timer")
        chip(R.id.chip_health, "How many steps did I walk today?")
        chip(R.id.chip_privacy, "Show me my privacy status")
    }

    private fun setupImagePicker() {
        selectImageButton.setOnClickListener {
            imagePickerLauncher.launch("image/*")
        }
    }

    private fun setupInputListener() {
        promptInput.setOnEditorActionListener { _, _, _ ->
            onGenerateTapped()
            true
        }
    }

    // region Genie init
    private fun initGenie() {
        val genie = GenieClient(applicationContext)
        genieClient = genie

        genie.initialize(object : GenieClient.InitListener {
            override fun onSuccess(version: String) {
                genieReady = true
                buildRouter(genieReady)
                updateStatus(getString(R.string.status_ready, version))
                generateButton.isEnabled = true
                startPrivacyTick()
                addWelcomeMessage()
            }

            override fun onFailure(error: Throwable) {
                genieReady = false
                buildRouter(false)
                updateStatus(getString(R.string.status_no_model))
                generateButton.isEnabled = true
                startPrivacyTick()
                addWelcomeMessage()
            }
        })
    }

    private fun buildRouter(withGenie: Boolean) {
        val genieCallback: TierRouter.GenieCallback? = if (withGenie && genieClient != null) {
            object : TierRouter.GenieCallback {
                private val lock = Object()
                private var result: String? = null
                private var done = false

                override fun generate(prompt: String, systemPrompt: String): String? {
                    val sb = StringBuilder()
                    val latch = java.util.concurrent.CountDownLatch(1)
                    var failed = false

                    genieClient!!.generate(
                        prompt,
                        GenerationConfig.builder().temperature(0.5).topK(40).build(),
                        object : GenieClient.StreamListener {
                            override fun onStart() { sb.clear() }
                            override fun onToken(token: String) { sb.append(token) }
                            override fun onComplete() { latch.countDown() }
                            override fun onError(error: Throwable) {
                                failed = true
                                latch.countDown()
                            }
                        }
                    )
                    latch.await()
                    return if (failed) null else sb.toString().trim()
                }
            }
        } else null

        tierRouter = TierRouter(keywordTrie, learningCache, genieCallback, toolRegistry)
    }
    // endregion

    // region Generate flow
    private fun onGenerateTapped() {
        if (isGenerating.get()) return
        val prompt = promptInput.text.toString().trim()
        if (prompt.isEmpty()) return

        maybeRequestPermissionsFor(prompt)

        isGenerating.set(true)
        generateButton.isEnabled = false
        learnButton.visibility = View.GONE
        learnToast.visibility = View.GONE
        promptInput.setText("")

        lastPrompt = prompt
        lastResponse = ""

        addUserBubble(prompt)
        val aiBubble = addAiBubble("", tier = -1)

        updateStatus(getString(R.string.status_generating))
        clearTierBadges()

        Thread {
            val startMs = System.currentTimeMillis()
            val result = tierRouter.route(prompt) { token ->
                lastResponse += token
                mainHandler.post { aiBubble.text = lastResponse }
            }
            val elapsed = System.currentTimeMillis() - startMs

            mainHandler.post {
                updateStatus(getString(R.string.status_done, elapsed))
                lightTierBadge(result.tier)
                aiBubble.text = lastResponse
                addTierLabel(aiBubble, result)
                addToolsChip(aiBubble, result)

                isGenerating.set(false)
                generateButton.isEnabled = true
                learnButton.visibility =
                    if (result.tier >= 2) View.VISIBLE else View.GONE  // only show for T2/T3
                scrollToBottom()
            }
        }.start()
    }

    private fun onLearnTapped() {
        if (lastPrompt.isNotEmpty() && lastResponse.isNotEmpty()) {
            learningCache.learn(lastPrompt, lastResponse)
            learnButton.visibility = View.GONE
            learnToast.visibility = View.VISIBLE
            mainHandler.postDelayed({ learnToast.visibility = View.GONE }, 2500)
        }
    }
    // endregion

    // region Image handling
    private fun handleImagePicked(uri: Uri) {
        try {
            val source = ImageDecoder.createSource(contentResolver, uri)
            val bmp = ImageDecoder.decodeBitmap(source) { decoder, _, _ ->
                decoder.allocator = ImageDecoder.ALLOCATOR_SOFTWARE
                decoder.setMutableRequired(false)
            }
            selectedBitmap = bmp
            imagePreview.setImageBitmap(bmp)
            imagePreview.visibility = View.VISIBLE
            promptInput.setText("What do you see in this image? Describe it.")
            promptInput.requestFocus()
        } catch (e: IOException) {
            updateStatus("Image load failed: ${e.message}")
        }
    }
    // endregion

    // region Privacy ticker
    private fun startPrivacyTick() {
        if (privacyTickRunning) return
        privacyTickRunning = true
        val uid = Process.myUid()
        val tick = object : Runnable {
            override fun run() {
                val tx = TrafficStats.getUidTxBytes(uid)
                val rx = TrafficStats.getUidRxBytes(uid)
                val txStr = if (tx < 0) "0 B" else formatBytes(tx)
                val rxStr = if (rx < 0) "0 B" else formatBytes(rx)
                privacyTxText.text = getString(R.string.privacy_status_format, txStr, rxStr)
                mainHandler.postDelayed(this, 1000)
            }
        }
        mainHandler.post(tick)
    }

    private fun formatBytes(bytes: Long): String = when {
        bytes < 1024 -> "$bytes B"
        bytes < 1024 * 1024 -> "${bytes / 1024} KB"
        else -> "${bytes / (1024 * 1024)} MB"
    }
    // endregion

    // region Chat UI helpers
    private fun addWelcomeMessage() {
        val welcome = "Hi! I'm MyAI — running entirely on your Snapdragon device.\n\n" +
                "No internet connection needed. All processing stays here.\n\n" +
                "Try: 'What are my upcoming appointments?', " +
                "'What is my usual coffee order?', or 'Show me my privacy status'."
        addAiBubble(welcome, tier = 0)
        scrollToBottom()
    }

    private fun addUserBubble(text: String) {
        val params = LinearLayout.LayoutParams(
            LinearLayout.LayoutParams.WRAP_CONTENT,
            LinearLayout.LayoutParams.WRAP_CONTENT
        ).apply {
            gravity = Gravity.END
            setMargins(dpToPx(48), dpToPx(6), 0, dpToPx(2))
        }
        val tv = TextView(this).apply {
            layoutParams = params
            this.text = text
            setTextColor(Color.WHITE)
            textSize = 13f
            setBackgroundResource(R.drawable.bubble_user)
            setPadding(dpToPx(12), dpToPx(8), dpToPx(12), dpToPx(8))
            setTextIsSelectable(true)
        }
        chatContainer.addView(tv)
    }

    private fun addAiBubble(text: String, tier: Int): TextView {
        val container = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            layoutParams = LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT,
                LinearLayout.LayoutParams.WRAP_CONTENT
            ).apply { setMargins(0, dpToPx(6), dpToPx(48), dpToPx(2)) }
        }

        if (tier in 0..3) {
            val tierLabel = TextView(this).apply {
                this.text = tierName(tier)
                setTextColor(tierColor(tier))
                textSize = 10f
                typeface = android.graphics.Typeface.MONOSPACE
                setPadding(dpToPx(12), dpToPx(4), 0, dpToPx(2))
            }
            container.addView(tierLabel)
        }

        val tv = TextView(this).apply {
            this.text = text
            setTextColor(Color.parseColor("#E5E7EB"))
            textSize = 13f
            setBackgroundResource(R.drawable.bubble_ai)
            setPadding(dpToPx(12), dpToPx(10), dpToPx(12), dpToPx(10))
            setTextIsSelectable(true)
        }
        container.addView(tv)
        chatContainer.addView(container)
        return tv
    }

    private fun addTierLabel(bubble: TextView, result: TierResult) {
        val parent = bubble.parent as? LinearLayout ?: return
        val idx = parent.indexOfChild(bubble)
        if (idx > 0) {
            val lbl = parent.getChildAt(idx - 1) as? TextView ?: return
            lbl.text = "${tierName(result.tier)} · ${result.latencyMs}ms · ${result.source.name.lowercase()}"
            lbl.setTextColor(tierColor(result.tier))
        }
    }

    private fun addToolsChip(bubble: TextView, result: TierResult) {
        if (result.toolsUsed.isEmpty()) return
        val parent = bubble.parent as? LinearLayout ?: return
        val names = result.toolsUsed.joinToString(" · ") { it.name }
        val anyNetwork = result.toolsUsed.any { it.usedNetwork }
        val suffix = if (anyNetwork) "cloud" else "local · 0 B"
        val chip = TextView(this).apply {
            text = "🔧 tools: $names ($suffix)"
            setTextColor(if (anyNetwork) Color.parseColor("#F59E0B") else Color.parseColor("#10B981"))
            textSize = 10f
            typeface = android.graphics.Typeface.MONOSPACE
            setPadding(dpToPx(12), dpToPx(2), 0, dpToPx(2))
        }
        parent.addView(chip)
    }

    private fun maybeRequestPermissionsFor(prompt: String) {
        val p = prompt.lowercase()
        val wantsCalendar = listOf("calendar", "appointment", "schedule", "meeting", "event").any { p.contains(it) }
        val wantsContacts = listOf("phone number", "number for", "contact", "call ").any { p.contains(it) }
        if (wantsCalendar || wantsContacts) ensureAgentPermissions()
    }

    private fun tierName(tier: Int) = when (tier) {
        0 -> "T0 KEYWORD"
        1 -> "T1 PERSONAL MLP"
        2 -> "T2 LLM CLASSIFY"
        3 -> "T3 LLM REPLY"
        else -> ""
    }

    private fun tierColor(tier: Int) = when (tier) {
        0 -> Color.parseColor("#EF4444")
        1 -> Color.parseColor("#10B981")
        2 -> Color.parseColor("#F59E0B")
        3 -> Color.parseColor("#EAB308")
        else -> Color.parseColor("#9CA3AF")
    }

    private fun scrollToBottom() {
        chatScroll.post { chatScroll.fullScroll(View.FOCUS_DOWN) }
    }
    // endregion

    // region Tier badge UI
    private val badges by lazy { listOf(badgeT0, badgeT1, badgeT2, badgeT3) }

    private fun clearTierBadges() {
        badges.forEach { it.setTextColor(Color.parseColor("#9CA3AF")) }
    }

    private fun lightTierBadge(tier: Int) {
        clearTierBadges()
        if (tier in 0..3) {
            badges[tier].setTextColor(tierColor(tier))
        }
    }
    // endregion

    // region Status
    private fun updateStatus(msg: String) {
        mainHandler.post { statusText.text = msg }
    }
    // endregion

    // region Keyword table
    private fun buildKeywordTrie(): KeywordTrie {
        val map = mapOf(
            "hello" to "Hi! I'm MyAI, running on-device. How can I help?",
            "hi" to "Hello! All responses are generated on your Snapdragon. No internet needed.",
            "time" to "Let me check the time for you...",
            "date" to "Let me get today's date...",
            "today" to "Let me check today's date...",
            "bye" to "Goodbye! All your data stays safely on your device.",
            "thanks" to "You're welcome! Remember, everything stays on-device.",
            "thank you" to "You're welcome! 0 bytes were sent to process that.",
            "clear" to "Chat cleared. Your learned preferences are still saved on-device.",
            "reset" to "To reset all learned preferences, go to Settings → Clear app data."
        )
        return KeywordTrie(map)
    }
    // endregion

    // region Utils
    private fun dpToPx(dp: Int): Int =
        (dp * resources.displayMetrics.density).toInt()
    // endregion

    override fun onDestroy() {
        super.onDestroy()
        mainHandler.removeCallbacksAndMessages(null)
        genieClient?.close()
    }
}
