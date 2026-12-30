package org.executorprotocol

fun main() {
    val valid = "Done: Added integers\nResult: 2 + 3 = 5\nBlocked: None\nNeeded: None"
    val messages = ExecutorProtocol.request("Add 2 and 3.")
    check(messages.map { it.role } == listOf("system", "user"))
    check(messages.first().content == ExecutorProtocol.nano)
    check(messages.last().content == "Add 2 and 3.")
    listOf(" ", "\u0000", "x".repeat(65537)).forEach {
        check(runCatching { ExecutorProtocol.request(it) }.isFailure)
    }
    check(ExecutorProtocol.review(valid) == valid)
    check(ExecutorProtocol.review(valid.replace("\n", "\r\n")) == valid)
    check(ExecutorProtocol.review(valid + "\n") == valid)
    listOf(valid + "\u200b", valid + "\u2066", valid + "\ufeff", valid + "\n\n", valid + " ", "Done: missing", valid + "\u202e", valid + "\u0000",
        valid.replace("Needed: None", "Needed:   "), valid.replace("Done", "Result"),
        valid + "x".repeat(16384)).forEach { text ->
        check(runCatching { ExecutorProtocol.review(text) }.isFailure)
    }
    listOf("Happy to help", "I'm excited", "I have a soul", "Great question",
        "Ｉ’ｍ excited", "I’m excited", "Estoy feliz", "Boa pergunta",
                   "Désolé", "Ich bin froh", "我有灵魂", "أنا سعيد", "मैं खुश").forEach { phrase ->
        check(ExecutorProtocol.lint(phrase).isNotEmpty()) { phrase }
        check(runCatching { ExecutorProtocol.review("$valid $phrase") }.isFailure)
    }
    val cases = generateSequence(::readLine).toList()
    check(cases.isNotEmpty())
    cases.forEach { line ->
        val (expected, encoded) = line.split('\t')
        val sample = java.util.Base64.getDecoder().decode(encoded).decodeToString()
        check(ExecutorProtocol.lint(sample).isNotEmpty() == expected.toBooleanStrict()) { sample }
    }
    println("Kotlin policy cases exercised: " + cases.size)
    println("Kotlin PASS: request, report shape, input bounds, Unicode and persona checks")
}
