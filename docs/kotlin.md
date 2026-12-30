# Kotlin library for Android

Use the source files under `packages/kotlin/src/main/kotlin` in the app's Kotlin source set. Alternatively, compile a Java archive with the [Kotlin compiler](https://kotlinlang.org/docs/command-line.html) and include it along with the matching Kotlin standard library.

```sh
kotlinc packages/kotlin/src/main/kotlin -d executor-protocol.jar
```

```kotlin
import org.executorprotocol.ExecutorProtocol

suspend fun loadReport(
    command: String,
    run: suspend (List<ExecutorProtocol.Message>) -> String
): String = ExecutorProtocol.review(run(ExecutorProtocol.request(command)))
```

The request supplies the nano system rules and the command as separate messages. The library performs no network calls. Catch a rejected report and clear the display. Keep raw failed output out of crash logs. Require server-side approval for any irreversible action.

Run `sh adapters/kotlin/run.sh`, `sh packages/kotlin/test.sh` and `python3 scripts/sync_mobile.py --check`. The first two commands require a Java development kit and Kotlin compiler. The test suite also reads the shared language cases using Python 3. The third compares the embedded rules with the source. Omit `--check` to regenerate both mobile copies after an approved policy change.

Read the [store requirements](app-review.md) and [delivery checks](product-checks.md). A Java runtime test leaves Android device behavior unverified.
