package com.sparq.myai.tools

/**
 * Drives the tool-use loop against an LLM generate function.
 *
 *  1. Ask the model (system prompt advertises the tools).
 *  2. If the model emits a ```tool block, run it locally, append the result, ask again.
 *  3. Otherwise return the model's prose as the final answer.
 *
 * Capped at [maxIterations] tool calls to bound latency. Pure JVM — the model is
 * injected as a function so the loop is unit-testable with a mock.
 */
class AgentLoop(
    private val registry: ToolRegistry,
    private val maxIterations: Int = 2
) {
    /** generate(prompt, systemPrompt) -> full text, or null on error. */
    fun interface Generator {
        fun generate(prompt: String, systemPrompt: String): String?
    }

    data class Outcome(val text: String, val invocations: List<ToolInvocation>)

    fun run(userPrompt: String, baseSystemPrompt: String, generate: Generator): Outcome {
        val invocations = mutableListOf<ToolInvocation>()
        val system = baseSystemPrompt + "\n\n" + registry.systemPromptBlock()
        var prompt = userPrompt
        var lastToolDisplay = ""

        var iterations = 0
        while (iterations < maxIterations) {
            iterations++
            val raw = generate.generate(prompt, system)
                ?: return Outcome(lastToolDisplay, invocations)

            val call = registry.parse(raw) ?: return Outcome(stripFence(raw), invocations)

            val result = registry.execute(call)
            invocations.add(ToolInvocation(call.name, call.args, result.usedNetwork))
            lastToolDisplay = result.display

            if (!result.ok) {
                prompt = "$userPrompt\n\n[tool ${call.name} error: ${result.forModel}]"
                continue
            }

            prompt = buildString {
                append(userPrompt)
                append("\n\n[tool ${call.name} returned: ${result.forModel}]\n")
                append("Now give the user a short, direct answer using that result. Do not call another tool unless necessary.")
            }
        }
        // Hit the iteration cap — return the last tool's display as the answer.
        return Outcome(lastToolDisplay, invocations)
    }

    private fun stripFence(s: String): String =
        s.replace(Regex("""```tool.*?```""", setOf(RegexOption.DOT_MATCHES_ALL, RegexOption.IGNORE_CASE)), "").trim()
}
