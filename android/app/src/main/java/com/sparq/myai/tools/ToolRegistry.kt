package com.sparq.myai.tools

/**
 * Holds the agent's tools and bridges them to the LLM.
 *
 *  - [systemPromptBlock] renders the tool catalogue + calling convention into the
 *    system prompt so the model knows what it can call.
 *  - [parse] extracts a tool-call from raw model output (a ```tool fenced block).
 *  - [fastMatch] runs each tool's deterministic matcher before any model is invoked.
 *
 * No Android dependencies — pure JVM, unit-testable.
 */
class ToolRegistry(private val tools: List<Tool>) {

    fun all(): List<Tool> = tools

    fun byName(name: String): Tool? = tools.firstOrNull { it.name == name }

    /** Deterministic pre-model match across all tools, in registration order. */
    fun fastMatch(prompt: String): ToolCall? {
        for (t in tools) t.fastMatch(prompt)?.let { return it }
        return null
    }

    fun execute(call: ToolCall): ToolResult =
        byName(call.name)?.execute(call.args)
            ?: ToolResult("Unknown tool: ${call.name}", ok = false)

    fun systemPromptBlock(): String {
        if (tools.isEmpty()) return ""
        val sb = StringBuilder()
        sb.append("You can call on-device tools. All tools run locally — no internet. ")
        sb.append("To call one, reply with EXACTLY one fenced block and nothing else:\n")
        sb.append("```tool\n{\"name\":\"<tool>\",\"args\":{...}}\n```\n")
        sb.append("After you receive the tool result, give the user a short final answer in plain text.\n")
        sb.append("If no tool is needed, just answer directly. Available tools:\n")
        for (t in tools) {
            sb.append("- ${t.name}: ${t.description} Args — ${t.paramsSpec}\n")
        }
        return sb.toString()
    }

    /** Extract the first ```tool block from model output. Lenient. Returns null if none/garbage. */
    fun parse(modelOutput: String): ToolCall? {
        val block = TOOL_BLOCK.find(modelOutput)?.groupValues?.get(1)?.trim()
            ?: inlineJson(modelOutput)
            ?: return null
        val name = STR_FIELD("name").find(block)?.groupValues?.get(1) ?: return null
        if (byName(name) == null) return null
        val args = mutableMapOf<String, String>()
        val argsObj = ARGS_OBJ.find(block)?.groupValues?.get(1)
        if (argsObj != null) {
            for (m in KV.findAll(argsObj)) {
                args[m.groupValues[1]] = m.groupValues[2]
            }
        }
        return ToolCall(name, args)
    }

    private fun inlineJson(s: String): String? {
        // Accept a raw {"name":...} object even without the fence: scan to the matching brace.
        val start = s.indexOf("{\"name\"")
        if (start < 0) return null
        var depth = 0
        for (i in start until s.length) {
            when (s[i]) {
                '{' -> depth++
                '}' -> {
                    depth--
                    if (depth == 0) return s.substring(start, i + 1)
                }
            }
        }
        return null
    }

    companion object {
        private val TOOL_BLOCK = Regex("""```tool\s*(.+?)```""", setOf(RegexOption.DOT_MATCHES_ALL, RegexOption.IGNORE_CASE))
        private val ARGS_OBJ = Regex("""\"args\"\s*:\s*\{(.*?)\}""", RegexOption.DOT_MATCHES_ALL)
        private val KV = Regex("""\"([^\"]+)\"\s*:\s*\"([^\"]*)\"""")
        private fun STR_FIELD(key: String) = Regex("\"$key\"\\s*:\\s*\"([^\"]+)\"")
    }
}
