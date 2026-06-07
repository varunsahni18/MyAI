package com.sparq.myai.tools

/** A single tool the agent can invoke. */
data class ToolCall(val name: String, val args: Map<String, String>)

/**
 * Result of running a tool.
 *
 * [display] is shown to the user; [forModel] is fed back into the LLM when the
 * agent loop continues. [usedNetwork] is the privacy flag surfaced in the UI —
 * every on-device tool reports false.
 */
data class ToolResult(
    val display: String,
    val forModel: String = display,
    val usedNetwork: Boolean = false,
    val ok: Boolean = true
)

/** A record of one tool invocation, surfaced to the UI for the "tools used" chip. */
data class ToolInvocation(
    val name: String,
    val args: Map<String, String>,
    val usedNetwork: Boolean
)

/**
 * A tool the on-device agent can call.
 *
 * Two entry points:
 *  - [fastMatch] runs before any model — a deterministic matcher that lets obvious
 *    requests ("18% tip on $47.50", "what time is it") skip the LLM entirely. This
 *    is what makes the agent work with no model loaded and no network.
 *  - [execute] runs the tool for a resolved [ToolCall], whether it came from
 *    fastMatch or from the LLM emitting a tool-call block.
 */
interface Tool {
    val name: String
    val description: String

    /** Human-readable arg spec rendered into the LLM system prompt, e.g. "expression: a math expression". */
    val paramsSpec: String

    /** On-device tools are false. A cloud tool (only in :app-plus) would be true. */
    val touchesNetwork: Boolean get() = false

    /** Deterministic pre-model match. Return a ToolCall to short-circuit, or null. */
    fun fastMatch(prompt: String): ToolCall? = null

    fun execute(args: Map<String, String>): ToolResult
}
