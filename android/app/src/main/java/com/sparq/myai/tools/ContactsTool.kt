package com.sparq.myai.tools

import android.Manifest
import android.content.Context
import android.content.pm.PackageManager
import android.provider.ContactsContract
import androidx.core.content.ContextCompat

/**
 * Looks up a contact by name from on-device ContactsContract.
 * Guarded by READ_CONTACTS. Never leaves the device.
 */
class ContactsTool(private val context: Context) : Tool {
    override val name = "contacts"
    override val description = "Look up a contact's phone number from the on-device address book."
    override val paramsSpec = "name: the contact's name to search for"

    private val triggers = listOf("phone number", "number for", "call ", "contact ", "email for")

    override fun fastMatch(prompt: String): ToolCall? {
        val p = prompt.lowercase()
        if (triggers.none { p.contains(it) }) return null
        // Pull a probable name: words after the trigger phrase, capitalised in original.
        val name = Regex("""(?:number for|contact|call)\s+([A-Za-z][A-Za-z .'-]{1,40})""", RegexOption.IGNORE_CASE)
            .find(prompt)?.groupValues?.get(1)?.trim()
        return if (!name.isNullOrBlank()) ToolCall(this.name, mapOf("name" to name)) else null
    }

    override fun execute(args: Map<String, String>): ToolResult {
        if (!hasPermission()) {
            return ToolResult(
                "Contacts access isn't granted yet. Tap to allow MyAI to read your contacts — it stays on-device.",
                forModel = "contacts permission not granted",
                ok = false
            )
        }
        val query = args["name"]?.trim().orEmpty()
        if (query.isEmpty()) return ToolResult("No name to look up.", ok = false)

        val projection = arrayOf(
            ContactsContract.CommonDataKinds.Phone.DISPLAY_NAME,
            ContactsContract.CommonDataKinds.Phone.NUMBER
        )
        val selection = "${ContactsContract.CommonDataKinds.Phone.DISPLAY_NAME} LIKE ?"
        val selArgs = arrayOf("%$query%")

        val hits = mutableListOf<Pair<String, String>>()
        try {
            context.contentResolver.query(
                ContactsContract.CommonDataKinds.Phone.CONTENT_URI,
                projection, selection, selArgs, null
            )?.use { c ->
                val nameIdx = c.getColumnIndex(ContactsContract.CommonDataKinds.Phone.DISPLAY_NAME)
                val numIdx = c.getColumnIndex(ContactsContract.CommonDataKinds.Phone.NUMBER)
                while (c.moveToNext() && hits.size < 5) {
                    hits.add((c.getString(nameIdx) ?: query) to (c.getString(numIdx) ?: ""))
                }
            }
        } catch (e: Exception) {
            return ToolResult("Couldn't read contacts: ${e.message}", ok = false)
        }

        if (hits.isEmpty()) {
            return ToolResult("No contact matching \"$query\". (Searched on-device — 0 bytes sent.)")
        }
        val lines = hits.joinToString("\n") { (n, num) -> "• $n — $num" }
        return ToolResult(
            display = "Contacts (on-device):\n$lines",
            forModel = "contacts: " + hits.joinToString("; ") { "${it.first} ${it.second}" }
        )
    }

    private fun hasPermission(): Boolean =
        ContextCompat.checkSelfPermission(context, Manifest.permission.READ_CONTACTS) ==
            PackageManager.PERMISSION_GRANTED
}
