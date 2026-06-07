package com.sparq.myai

import org.junit.Assert.*
import org.junit.Test

/** Minimal fake that doesn't need Android Context */
class FakeLearningCache(private val answers: Map<String, String> = emptyMap()) : LearningCacheInterface {
    val learnedPairs = mutableMapOf<String, String>()
    override fun lookup(prompt: String): String? = answers[prompt.trim().lowercase()]
    override fun learn(prompt: String, response: String) {
        learnedPairs[prompt.trim().lowercase()] = response
    }
    override fun size(): Int = answers.size
}

class TierRouterTest {

    private fun makeRouter(
        keywords: Map<String, String> = emptyMap(),
        cachedAnswers: Map<String, String> = emptyMap(),
        genieAvailable: Boolean = false
    ): Pair<TierRouter, FakeLearningCache> {
        val trie = KeywordTrie(keywords)
        val cache = FakeLearningCache(cachedAnswers)
        val genie: TierRouter.GenieCallback? = if (genieAvailable) {
            object : TierRouter.GenieCallback {
                override fun generate(prompt: String, systemPrompt: String) =
                    "Genie response for: $prompt"
            }
        } else null
        return Pair(TierRouter(trie, cache, genie), cache)
    }

    @Test
    fun `keyword match returns tier 0`() {
        val (router, _) = makeRouter(keywords = mapOf("hello" to "Hi there!"))
        var response = ""
        val result = router.route("hello") { response = it }
        assertEquals(0, result.tier)
        assertEquals(TierResult.Source.KEYWORD, result.source)
        assertEquals("Hi there!", response)
    }

    @Test
    fun `cached response returns tier 1`() {
        val (router, _) = makeRouter(
            cachedAnswers = mapOf("what is my coffee order" to "Oat milk flat white")
        )
        var response = ""
        val result = router.route("What is my coffee order") { response = it }
        assertEquals(1, result.tier)
        assertEquals(TierResult.Source.CACHE, result.source)
        assertEquals("Oat milk flat white", response)
    }

    @Test
    fun `keyword takes priority over cache`() {
        val (router, _) = makeRouter(
            keywords = mapOf("hello" to "Keyword hello"),
            cachedAnswers = mapOf("hello" to "Cached hello")
        )
        var response = ""
        val result = router.route("hello") { response = it }
        assertEquals(0, result.tier)
        assertEquals("Keyword hello", response)
    }

    @Test
    fun `genie callback used when available and no keyword or cache`() {
        val (router, _) = makeRouter(genieAvailable = true)
        var response = ""
        val result = router.route("complex question about philosophy") { response = it }
        assertEquals(TierResult.Source.GENIE, result.source)
        assertTrue(response.contains("Genie response"))
    }

    @Test
    fun `canned fallback when no genie and no match`() {
        val (router, _) = makeRouter()
        var response = ""
        val result = router.route("xyzzy unknown query abc") { response = it }
        assertEquals(3, result.tier)
        assertEquals(TierResult.Source.CANNED, result.source)
        assertTrue(response.isNotEmpty())
    }

    @Test
    fun `latency is non-negative`() {
        val (router, _) = makeRouter(keywords = mapOf("test" to "response"))
        val result = router.route("test query") { }
        assertTrue(result.latencyMs >= 0)
    }

    @Test
    fun `short query routes to tier 2 via genie`() {
        val (router, _) = makeRouter(genieAvailable = true)
        val result = router.route("who are you") { }
        assertEquals(2, result.tier)  // ≤5 words → T2
    }

    @Test
    fun `long query routes to tier 3 via genie`() {
        val (router, _) = makeRouter(genieAvailable = true)
        val result = router.route("Can you help me draft a professional email to my boss about a meeting?") { }
        assertEquals(3, result.tier)
    }

    @Test
    fun `response is accumulated and passed to callback`() {
        val (router, _) = makeRouter(keywords = mapOf("ping" to "pong"))
        val tokens = mutableListOf<String>()
        router.route("ping") { tokens.add(it) }
        assertEquals(1, tokens.size)
        assertEquals("pong", tokens[0])
    }
}
