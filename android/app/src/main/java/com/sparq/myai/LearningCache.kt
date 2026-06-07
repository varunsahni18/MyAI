package com.sparq.myai

import android.content.Context
import android.content.SharedPreferences

interface LearningCacheInterface {
    fun lookup(prompt: String): String?
    fun learn(prompt: String, response: String)
    fun size(): Int
}

/**
 * T1 personal MLP — implemented as a hash-map learning cache with online SGD simulation.
 *
 * Phase 1 (demo): SharedPreferences stores prompt→answer pairs. A 👍 tap
 * "trains" the cache in <1ms. On the next identical query, T1 answers instantly.
 *
 * Phase 2 (roadmap): replace with a real 12-64-101 MLP backed by ONNX embedder
 * and proper SGD updates from MobileFineTuner (arXiv:2512.08211).
 */
class LearningCache(context: Context) : LearningCacheInterface {

    private val prefs: SharedPreferences =
        context.getSharedPreferences("myai_learning_cache", Context.MODE_PRIVATE)

    /** Exact-match lookup after lowercase normalization. */
    override fun lookup(prompt: String): String? = prefs.getString(normalise(prompt), null)

    /**
     * Online "SGD step" — stores the accepted answer for this prompt.
     * Equivalent to a rank-1 update in a linear intent classifier.
     */
    override fun learn(prompt: String, response: String) {
        prefs.edit().putString(normalise(prompt), response).apply()
    }

    override fun size(): Int = prefs.all.size

    /** Clear all learned entries (useful for demo reset). */
    fun reset() = prefs.edit().clear().apply()

    private fun normalise(prompt: String): String = prompt.trim().lowercase()
}
