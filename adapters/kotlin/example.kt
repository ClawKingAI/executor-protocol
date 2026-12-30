import org.executorprotocol.ExecutorProtocol

fun main() {
    val messages = ExecutorProtocol.request("Sum 2 and 3.")
    check(messages.first().content == ExecutorProtocol.nano)
    val report = "Done: Added two integers\nResult: 2 + 3 = " + (2 + 3) + "\nBlocked: None\nNeeded: None"
    println(ExecutorProtocol.review(report))
}
