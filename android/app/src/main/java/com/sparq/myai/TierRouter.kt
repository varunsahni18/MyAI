package com.sparq.myai

import com.sparq.myai.tools.AgentLoop
import com.sparq.myai.tools.ToolInvocation
import com.sparq.myai.tools.ToolRegistry

/** Routing decision returned by TierRouter. */
data class TierResult(
    val tier: Int,         // 0..3
    val latencyMs: Long,   // measured elapsed
    val source: Source,
    val toolsUsed: List<ToolInvocation> = emptyList()
) {
    enum class Source { KEYWORD, CACHE, TOOL, GENIE, CANNED }
}

/**
 * 4-tier router — dispatches to the cheapest tier that can answer.
 *
 * T0   KeywordTrie      : <1 ms  (exact/substring keyword)
 * T1   LearningCache    : <10 ms (learned prompt→answer hash)
 * T1.5 Tool fast-path   : <10 ms (deterministic on-device tool — calculator,
 *                          datetime, calendar, timer — runs with NO model, NO network)
 * T2   Genie small LLM  : ~100 ms (classification/short answer, via AgentLoop)
 * T3   Genie full LLM   : ~600 ms (full reply, via AgentLoop — may call tools)
 *
 * Genie is optional; if unavailable the router falls through to T3-canned.
 */
class TierRouter(
    private val keywords: KeywordTrie,
    private val cache: LearningCacheInterface,
    private val genieCallback: GenieCallback?,
    private val tools: ToolRegistry? = null
) {
    interface GenieCallback {
        /** Returns the full generated text, blocking. Returns null on error. */
        fun generate(prompt: String, systemPrompt: String): String?
    }

    private val agent: AgentLoop? = tools?.let { AgentLoop(it) }

    fun route(prompt: String, onToken: (String) -> Unit): TierResult {
        val start = System.currentTimeMillis()

        // T0: keyword match
        val kwMatch = keywords.match(prompt)
        if (kwMatch != null) {
            onToken(kwMatch.response)
            return TierResult(0, System.currentTimeMillis() - start, TierResult.Source.KEYWORD)
        }

        // T1: personal learning cache
        val cached = cache.lookup(prompt)
        if (cached != null) {
            onToken(cached)
            return TierResult(1, System.currentTimeMillis() - start, TierResult.Source.CACHE)
        }

        // T1.5: deterministic tool fast-path — no model, no network needed
        val fast = tools?.fastMatch(prompt)
        if (fast != null) {
            val result = tools.execute(fast)
            onToken(result.display)
            return TierResult(
                1, System.currentTimeMillis() - start, TierResult.Source.TOOL,
                toolsUsed = listOf(ToolInvocation(fast.name, fast.args, result.usedNetwork))
            )
        }

        // T2/T3: Genie — via the agent loop so the model can call tools
        if (genieCallback != null) {
            val tier = if (isShortQuery(prompt)) 2 else 3
            val systemPrompt = buildSystemPrompt(tier)
            if (agent != null) {
                val outcome = agent.run(prompt, systemPrompt) { p, sys ->
                    genieCallback.generate(p, sys)
                }
                if (outcome.text.isNotBlank()) {
                    onToken(outcome.text)
                    return TierResult(tier, System.currentTimeMillis() - start, TierResult.Source.GENIE, outcome.invocations)
                }
            } else {
                val response = genieCallback.generate(prompt, systemPrompt)
                if (response != null) {
                    onToken(response)
                    return TierResult(tier, System.currentTimeMillis() - start, TierResult.Source.GENIE)
                }
            }
        }

        // Fallback: canned on-device response
        val canned = CannedResponses.get(prompt)
        onToken(canned)
        return TierResult(3, System.currentTimeMillis() - start, TierResult.Source.CANNED)
    }

    private fun isShortQuery(prompt: String): Boolean =
        prompt.trim().split(Regex("\\s+")).size <= 5

    private fun buildSystemPrompt(tier: Int): String {
        val base = "You are MyAI, a helpful personal assistant running entirely on-device " +
                "on a Snapdragon phone. All data stays local. No internet is available."
        return if (tier == 2) "$base Answer briefly in 1-2 sentences."
        else base
    }
}
