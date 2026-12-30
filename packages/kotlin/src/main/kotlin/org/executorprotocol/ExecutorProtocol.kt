package org.executorprotocol

import java.text.Normalizer

object ExecutorProtocol {
    data class Message(val role: String, val content: String)

    const val nano = Policy.nano
    private val labels = listOf("Done: ", "Result: ", "Blocked: ", "Needed: ")
    private val patterns = Policy.rules.map { (id, pattern) -> id to Regex(pattern) }
    private val controls = Regex("[\\x00-\\x09\\x0B-\\x1F\\x7F-\\x9F\\u00ad\\u200B-\\u200F\\u2028-\\u202E\\u2060-\\u2069\\uFEFF\\uD800-\\uDFFF\\uFFFE\\uFFFF]")
    private val apostrophes = Regex("[‘’ʼ]")
    private val invisible = Regex("[\\u200B-\\u200F\\u202A-\\u202E\\u2060-\\u2069\\uFEFF\\u00AD]")
    private val spaces = Regex("\\s+")

    private val subject = Regex("\\bi(?:'m|'d)? ((?:[a-z'-]+ ){0,4}[a-z'-]+)")
    private val negations = setOf("not", "never", "no", "don't", "cannot")

    private fun classify(text: String) = subject.findAll(text).any { match ->
        val words = match.groupValues[1].split(' ').toSet()
        words.none { it in negations } && words.sumOf { Policy.weights[it] ?: 0.0 } >= Policy.threshold
    }

    fun request(command: String): List<Message> {
        require(command.length <= 65536 && command.isNotBlank() && '\u0000' !in command) {
            "Invalid command"
        }
        return listOf(Message("system", nano), Message("user", command))
    }

    fun lint(text: String): List<String> {
        if (text.length > 16384) return listOf("report-length")
        val normalized = Normalizer.normalize(text, Normalizer.Form.NFKC)
            .lowercase().replace(apostrophes, "'").replace(invisible, "").replace(spaces, " ")
        val hits = patterns.filter { (_, rule) -> rule.containsMatchIn(normalized) }.map { it.first }
        if (hits.none { it.startsWith("en.") } && classify(normalized)) return hits + "en.classifier"
        return hits
    }

    fun review(text: String): String {
        require(text.length <= 16384) { "Invalid report length" }
        val report = text.replace("\r\n", "\n").removeSuffix("\n")
        val lines = report.split('\n')
        require(lines.size == labels.size && !controls.containsMatchIn(report)) { "Invalid report" }
        labels.zip(lines).forEach { (label, line) ->
            val value = line.drop(label.length)
            require(line.startsWith(label) && value.isNotBlank() && value == value.trim()) {
                "Invalid report field"
            }
        }
        require(lint(report).isEmpty()) { "Response rejected by language policy" }
        return report
    }
}
