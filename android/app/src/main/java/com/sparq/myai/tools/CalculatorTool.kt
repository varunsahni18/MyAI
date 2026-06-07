package com.sparq.myai.tools

import java.util.Locale

/**
 * On-device arithmetic. Pure Kotlin, no dependencies, no network.
 *
 * Handles plain expressions ("47.5 * 0.18 + 3"), tip/percentage phrasing
 * ("18% tip on $47.50", "20 percent of 60"), and basic + - * / ( ) with
 * correct precedence via a shunting-yard evaluator.
 */
class CalculatorTool : Tool {
    override val name = "calculator"
    override val description = "Evaluate arithmetic, percentages, and tips entirely on-device."
    override val paramsSpec = "expression: a math expression, e.g. \"47.50 * 0.18\""

    private val tipRegex =
        Regex("""(\d+(?:\.\d+)?)\s*(?:%|percent)\s*tip\s*(?:on|of)?\s*\$?\s*(\d+(?:\.\d+)?)""", RegexOption.IGNORE_CASE)
    private val percentOfRegex =
        Regex("""(\d+(?:\.\d+)?)\s*(?:%|percent)\s*of\s*\$?\s*(\d+(?:\.\d+)?)""", RegexOption.IGNORE_CASE)
    private val bareExprRegex = Regex("""^[\s0-9.+\-*/()%]+$""")

    override fun fastMatch(prompt: String): ToolCall? {
        val p = prompt.trim()
        tipRegex.find(p)?.let { m ->
            val pct = m.groupValues[1]
            val base = m.groupValues[2]
            return ToolCall(name, mapOf("expression" to "$base * $pct / 100", "_kind" to "tip"))
        }
        percentOfRegex.find(p)?.let { m ->
            val pct = m.groupValues[1]
            val base = m.groupValues[2]
            return ToolCall(name, mapOf("expression" to "$base * $pct / 100", "_kind" to "percent"))
        }
        // Bare expression with at least one operator and one digit.
        if (bareExprRegex.matches(p) && p.any { it.isDigit() } && p.any { it in "+-*/" }) {
            return ToolCall(name, mapOf("expression" to p))
        }
        return null
    }

    override fun execute(args: Map<String, String>): ToolResult {
        val expr = args["expression"]?.trim().orEmpty()
        if (expr.isEmpty()) return ToolResult("No expression to evaluate.", ok = false)
        return try {
            val value = eval(expr)
            val pretty = format(value)
            val display = when (args["_kind"]) {
                "tip" -> "Tip: \$$pretty (computed on-device)"
                "percent" -> "$pretty (computed on-device)"
                else -> "$expr = $pretty"
            }
            ToolResult(display = display, forModel = "$expr = $pretty")
        } catch (e: Exception) {
            ToolResult("I couldn't evaluate \"$expr\": ${e.message}", ok = false)
        }
    }

    private fun format(v: Double): String =
        if (v == v.toLong().toDouble()) v.toLong().toString()
        else String.format(Locale.US, "%.2f", v)

    // ── Shunting-yard: tokenize → RPN → evaluate ──
    private fun eval(expr: String): Double {
        val tokens = tokenize(expr)
        val output = ArrayDeque<String>()
        val ops = ArrayDeque<String>()
        val prec = mapOf("+" to 1, "-" to 1, "*" to 2, "/" to 2)
        for (t in tokens) {
            when {
                t.toDoubleOrNull() != null -> output.addLast(t)
                t in prec -> {
                    while (ops.isNotEmpty() && ops.last() in prec &&
                        prec[ops.last()]!! >= prec[t]!!
                    ) output.addLast(ops.removeLast())
                    ops.addLast(t)
                }
                t == "(" -> ops.addLast(t)
                t == ")" -> {
                    while (ops.isNotEmpty() && ops.last() != "(") output.addLast(ops.removeLast())
                    require(ops.isNotEmpty()) { "mismatched parentheses" }
                    ops.removeLast()
                }
            }
        }
        while (ops.isNotEmpty()) {
            val op = ops.removeLast()
            require(op != "(") { "mismatched parentheses" }
            output.addLast(op)
        }
        val stack = ArrayDeque<Double>()
        for (t in output) {
            val n = t.toDoubleOrNull()
            if (n != null) {
                stack.addLast(n)
            } else {
                require(stack.size >= 2) { "malformed expression" }
                val b = stack.removeLast()
                val a = stack.removeLast()
                stack.addLast(
                    when (t) {
                        "+" -> a + b
                        "-" -> a - b
                        "*" -> a * b
                        "/" -> {
                            require(b != 0.0) { "division by zero" }
                            a / b
                        }
                        else -> throw IllegalArgumentException("unknown operator $t")
                    }
                )
            }
        }
        require(stack.size == 1) { "malformed expression" }
        return stack.last()
    }

    private fun tokenize(expr: String): List<String> {
        val tokens = mutableListOf<String>()
        var i = 0
        val s = expr.replace("%", "") // percent already lowered to */100 by fastMatch
        while (i < s.length) {
            val c = s[i]
            when {
                c.isWhitespace() -> i++
                c in "+-*/()" -> {
                    // unary minus → "0 -"
                    if (c == '-' && (tokens.isEmpty() || tokens.last() == "(" || tokens.last() in setOf("+", "-", "*", "/"))) {
                        tokens.add("0")
                    }
                    tokens.add(c.toString()); i++
                }
                c.isDigit() || c == '.' -> {
                    val sb = StringBuilder()
                    while (i < s.length && (s[i].isDigit() || s[i] == '.')) { sb.append(s[i]); i++ }
                    tokens.add(sb.toString())
                }
                else -> throw IllegalArgumentException("unexpected character '$c'")
            }
        }
        return tokens
    }
}
