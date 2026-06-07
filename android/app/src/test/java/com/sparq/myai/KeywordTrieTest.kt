package com.sparq.myai

import org.junit.Assert.*
import org.junit.Before
import org.junit.Test

class KeywordTrieTest {

    private lateinit var trie: KeywordTrie

    @Before
    fun setUp() {
        trie = KeywordTrie(
            mapOf(
                "hello" to "Hello response",
                "time" to "Time response",
                "thank you" to "Welcome response",
                "date" to "Date response"
            )
        )
    }

    @Test
    fun `exact word match returns result`() {
        val result = trie.match("hello there")
        assertNotNull(result)
        assertEquals("hello", result!!.keyword)
        assertEquals("Hello response", result.response)
    }

    @Test
    fun `case insensitive match`() {
        val result = trie.match("HELLO world")
        assertNotNull(result)
        assertEquals("hello", result!!.keyword)
    }

    @Test
    fun `multi-word keyword matches as substring`() {
        val result = trie.match("thank you very much")
        assertNotNull(result)
        assertEquals("thank you", result!!.keyword)
    }

    @Test
    fun `no match returns null`() {
        val result = trie.match("unknown xyz query")
        assertNull(result)
    }

    @Test
    fun `single word in question matches`() {
        val result = trie.match("what time is it?")
        assertNotNull(result)
        assertEquals("time", result!!.keyword)
    }

    @Test
    fun `empty input returns null`() {
        val result = trie.match("")
        assertNull(result)
    }
}
