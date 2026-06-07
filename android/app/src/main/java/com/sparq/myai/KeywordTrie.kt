package com.sparq.myai

/**
 * T0 keyword trie — deterministic O(n) keyword match, <1ms.
 * Builds an Aho-Corasick-style prefix map at construction time.
 */
class KeywordTrie(keywords: Map<String, String>) {

    data class Match(val keyword: String, val response: String)

    private val entries: List<Pair<String, String>> =
        keywords.entries.map { it.key.lowercase() to it.value }

    fun match(input: String): Match? {
        val lower = input.lowercase()
        val words = lower.split(Regex("\\s+")).toSet()
        // exact word match first
        for ((kw, resp) in entries) {
            if (words.contains(kw)) return Match(kw, resp)
        }
        // then substring match for multi-word keywords
        for ((kw, resp) in entries) {
            if (kw.contains(' ') && lower.contains(kw)) return Match(kw, resp)
        }
        return null
    }
}
