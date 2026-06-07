package com.sparq.myai.tools

import org.junit.Assert.*
import org.junit.Test

class CalculatorToolTest {
    private val calc = CalculatorTool()

    private fun run(expr: String) = calc.execute(mapOf("expression" to expr))

    @Test fun `basic addition`() {
        assertEquals("2 + 3 = 5", run("2 + 3").display)
    }

    @Test fun `precedence`() {
        assertEquals("2 + 3 * 4 = 14", run("2 + 3 * 4").display)
    }

    @Test fun `parentheses`() {
        assertEquals("(2 + 3) * 4 = 20", run("(2 + 3) * 4").display)
    }

    @Test fun `decimal result formatted to two places`() {
        assertTrue(run("10 / 3").display.endsWith("3.33"))
    }

    @Test fun `division by zero is a graceful error`() {
        val r = run("5 / 0")
        assertFalse(r.ok)
    }

    @Test fun `tip fast-match computes percentage`() {
        val call = calc.fastMatch("What's an 18% tip on \$47.50?")
        assertNotNull(call)
        val r = calc.execute(call!!.args)
        assertTrue(r.ok)
        assertTrue("expected ~8.55 in: ${r.display}", r.display.contains("8.55"))
    }

    @Test fun `percent of fast-match`() {
        val call = calc.fastMatch("20 percent of 60")
        assertNotNull(call)
        assertEquals("12", calc.execute(call!!.args).display.substringBefore(" "))
    }

    @Test fun `bare expression fast-match`() {
        assertNotNull(calc.fastMatch("12 * 12"))
    }

    @Test fun `non-math prompt does not fast-match`() {
        assertNull(calc.fastMatch("what is the capital of France"))
    }

    @Test fun `tools never touch the network`() {
        assertFalse(calc.touchesNetwork)
        assertFalse(run("1 + 1").usedNetwork)
    }
}
