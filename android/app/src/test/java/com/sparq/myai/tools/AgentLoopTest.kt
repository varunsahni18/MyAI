package com.sparq.myai.tools

import org.junit.Assert.*
import org.junit.Test

class AgentLoopTest {
    private val registry = ToolRegistry(listOf(CalculatorTool()))
    private val loop = AgentLoop(registry, maxIterations = 2)

    @Test fun `no tool call returns prose directly`() {
        val out = loop.run("hello", "sys") { _, _ -> "Hi there, on-device." }
        assertEquals("Hi there, on-device.", out.text)
        assertTrue(out.invocations.isEmpty())
    }

    @Test fun `tool call is executed then final answer returned`() {
        var turn = 0
        val out = loop.run("what is 2+2", "sys") { _, _ ->
            turn++
            if (turn == 1) "```tool\n{\"name\":\"calculator\",\"args\":{\"expression\":\"2+2\"}}\n```"
            else "It's 4."
        }
        assertEquals("It's 4.", out.text)
        assertEquals(1, out.invocations.size)
        assertEquals("calculator", out.invocations[0].name)
        assertFalse(out.invocations[0].usedNetwork)
    }

    @Test fun `iteration cap falls back to last tool display`() {
        // Model keeps calling tools forever; loop must stop and surface the tool result.
        val out = loop.run("loop", "sys") { _, _ ->
            "```tool\n{\"name\":\"calculator\",\"args\":{\"expression\":\"1+1\"}}\n```"
        }
        assertEquals(2, out.invocations.size) // capped at maxIterations
        assertTrue(out.text.contains("1+1 = 2"))
    }

    @Test fun `null generation returns empty without crashing`() {
        val out = loop.run("x", "sys") { _, _ -> null }
        assertEquals("", out.text)
        assertTrue(out.invocations.isEmpty())
    }

    @Test fun `tool error is fed back and loop continues`() {
        var turn = 0
        val out = loop.run("divide", "sys") { _, _ ->
            turn++
            if (turn == 1) "```tool\n{\"name\":\"calculator\",\"args\":{\"expression\":\"5/0\"}}\n```"
            else "Sorry, can't divide by zero."
        }
        assertEquals("Sorry, can't divide by zero.", out.text)
        assertEquals(1, out.invocations.size)
    }
}
