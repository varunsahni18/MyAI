package com.sparq.myai.tools

import org.junit.Assert.*
import org.junit.Test

class ToolRegistryTest {
    private val registry = ToolRegistry(listOf(CalculatorTool(), DateTimeTool()))

    @Test fun `system prompt lists tools and calling convention`() {
        val block = registry.systemPromptBlock()
        assertTrue(block.contains("calculator"))
        assertTrue(block.contains("datetime"))
        assertTrue(block.contains("```tool"))
    }

    @Test fun `parse extracts a valid fenced tool call`() {
        val out = "Sure.\n```tool\n{\"name\":\"calculator\",\"args\":{\"expression\":\"2+2\"}}\n```"
        val call = registry.parse(out)
        assertNotNull(call)
        assertEquals("calculator", call!!.name)
        assertEquals("2+2", call.args["expression"])
    }

    @Test fun `parse returns null for plain prose`() {
        assertNull(registry.parse("The answer is 4, computed on-device."))
    }

    @Test fun `parse rejects unknown tool`() {
        val out = "```tool\n{\"name\":\"web_search\",\"args\":{\"q\":\"x\"}}\n```"
        assertNull(registry.parse(out))
    }

    @Test fun `parse tolerates inline json without fence`() {
        val out = "{\"name\":\"datetime\",\"args\":{\"field\":\"time\"}}"
        val call = registry.parse(out)
        assertNotNull(call)
        assertEquals("datetime", call!!.name)
    }

    @Test fun `fastMatch routes a tip question to calculator`() {
        val call = registry.fastMatch("18% tip on \$50")
        assertNotNull(call)
        assertEquals("calculator", call!!.name)
    }

    @Test fun `execute on unknown tool is a graceful error`() {
        val r = registry.execute(ToolCall("nope", emptyMap()))
        assertFalse(r.ok)
    }
}
