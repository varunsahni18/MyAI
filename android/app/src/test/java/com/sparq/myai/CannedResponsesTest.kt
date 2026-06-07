package com.sparq.myai

import org.junit.Assert.*
import org.junit.Test

class CannedResponsesTest {

    @Test
    fun `appointment keyword returns calendar response`() {
        val resp = CannedResponses.get("What are my upcoming appointments?")
        assertTrue(resp.contains("appointment", ignoreCase = true) || resp.contains("Thursday", ignoreCase = true))
    }

    @Test
    fun `coffee keyword returns preference response`() {
        val resp = CannedResponses.get("What is my usual coffee order?")
        assertTrue(resp.contains("oat milk", ignoreCase = true) || resp.contains("flat white", ignoreCase = true))
    }

    @Test
    fun `privacy keyword returns privacy status`() {
        val resp = CannedResponses.get("Show me my privacy status")
        assertTrue(resp.contains("Internet", ignoreCase = true) || resp.contains("bytes", ignoreCase = true))
    }

    @Test
    fun `dream cycle keyword returns MobileFineTuner details`() {
        val resp = CannedResponses.get("Tell me about the dream cycle")
        assertTrue(resp.contains("LoRA", ignoreCase = true) || resp.contains("MobileFineTuner", ignoreCase = true))
    }

    @Test
    fun `unknown query returns generic fallback with privacy note`() {
        val resp = CannedResponses.get("xyzzy incomprehensible query")
        assertTrue(resp.contains("on-device") || resp.contains("device"))
    }

    @Test
    fun `response is always non-empty`() {
        listOf("", "a", "hello world test", "12345", "!@#$%").forEach { q ->
            assertTrue("Empty response for: $q", CannedResponses.get(q).isNotEmpty())
        }
    }
}
