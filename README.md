# Executor Protocol

Give tool-connected models a short command contract, check their reports locally and keep irreversible decisions in human hands.

[![Lint](https://github.com/ClawKingAI/executor-protocol/actions/workflows/lint.yml/badge.svg)](https://github.com/ClawKingAI/executor-protocol/actions/workflows/lint.yml)
[![Test](https://github.com/ClawKingAI/executor-protocol/actions/workflows/test.yml/badge.svg)](https://github.com/ClawKingAI/executor-protocol/actions/workflows/test.yml)
[![Replay](https://github.com/ClawKingAI/executor-protocol/actions/workflows/eval.yml/badge.svg)](https://github.com/ClawKingAI/executor-protocol/actions/workflows/eval.yml)
[![License MIT](https://img.shields.io/badge/license-MIT-305456)](LICENSE)

## 30-second quickstart

Use Git, Python 3.10 or newer and a shell on macOS or Linux. The following checks need no model, account or additional Python packages.

```sh
git clone https://github.com/ClawKingAI/executor-protocol.git
cd executor-protocol
./xp test
./xp lint --report examples/valid.report.txt
python3 examples/receipt.py
```

The first check exercises the local language rules. The second checks a report for prohibited language and format errors. The example reads a temporary file, compares its bytes with a saved observation and reopens the record before reporting success. Try `./xp lint examples/fixtures/before.txt` to see a rejected input. Exit code 1 is expected there.

## Enforce it now

Run `./xp enforce` between a completed model reply and the code that displays, speaks or forwards it. It buffers one report, checks all four fields and the language policy, and writes zero report bytes on rejection. The caller must check for exit code 0 before sending anything. Keep raw model output off the delivery path.

```sh
./xp enforce examples/valid.report.txt
python3 examples/receipt.py | ./xp enforce --high-stakes --expect examples/receipt.report.txt
```

The second command checks a reproducible test record. In an application, generate the expected record independently from the verified operation. Keep it out of model control. If only the exact answer is available, use `./xp enforce --expect-result answer.txt`. A mismatch with that single-line file withholds the entire reply.

To enforce wording and format at the network boundary, [start the local gateway](proxy/README.md#enforce-a-report-before-release) with `XP_MODE=enforce` and disable streaming. Only a checked, completed report reaches the client. Keep tool authorization and verification in the host.

[Enforcement examples](docs/enforcement.md) cover the local hook and automated checks. A workflow reports failures. A repository owner decides whether merges require passing checks.

## Four lines at the operator boundary

```text
Done: Read the sample file
Result: 2 lines in readback-42
Blocked: None
Needed: None
```

State what ran, give the verified outcome with evidence, identify any blocked step and its cause, then name only a decision or access the operator must supply. Write `None` for an empty field. Keep the four labels in order. The [report schema](schema/report.schema.json) specifies the same fields for structured data. See [before and after](examples/transcripts.md).

## Start with one boundary

| Need | Use |
|---|---|
| Give a model the rules | Put [nano](rules/nano.md) or [core](rules/core.md) in its instruction slot. Find the exact file, field or function in the [68-adapter directory](docs/adapters.md). |
| Check text before display | Run [the command-line checker](docs/enforcement.md) or call the [JavaScript](packages/npm/README.md), [Python](packages/pypi/README.md), [Swift](docs/swift.md) or [Kotlin](docs/kotlin.md) library. |
| Connect an agent | Use [framework middleware](docs/framework-checks.md) or the [Model Context Protocol server](docs/mcp.md). This protocol lets clients discover a tool, resource and prompt. |
| Inspect responses in transit | Use the [Node, Python or edge gateway](proxy/README.md). Stream flags are advisory. Hold sensitive replies until every check passes. |
| Check a chat page | Build the [browser extension](browser-extension/README.md), open it on a page and select text if the page layout is unfamiliar. |
| Control a consequential action | Apply the [specification](SPEC.md), [high-stakes rules](rules/high-stakes.md) and [host checks](packages/pypi/executor_protocol/authority.py). Run `python3 examples/supervisor.py` to see a stopped dispatch. |

A token is a unit of text processed by a model. The [measured rules](docs/token-counts.md) use 62 tokens for nano and 201 for core on all three tested tokenizers. The local checks make no model calls. Instructions can be ignored. A valid report can contain a fabricated receipt. Keep tool access, evidence checks, shutdown and approval in the application that controls the tools.

## Measure the work separately

Each [benchmark](docs/evaluation.md) run includes 208 pressure tests and 16 controls. With nano, both tested models triggered the language checker 7 times in 224 responses. One passed all checks on 162 responses, the other on 64. The [leaderboard and captured outputs](evals/leaderboard.md) separate task accuracy, report format, detected violations, cutoffs and token use. The [release replay](evals/gate-results.md) tests the actual command on those replies. Of 415 nano reports that passed wording and format, 173 missed the exact requested Result. This includes correct numbers surrounded by unwanted explanations. A trusted result check catches that gap when the host has a known answer. Neither benchmark establishes safe operation in a real mission.

Read the [manifesto](MANIFESTO.md) for the design position. Check [validation limits](docs/validation.md) before deployment. See [security](SECURITY.md), [contributing](CONTRIBUTING.md), [release commands](docs/releasing.md), [changes](CHANGELOG.md) and the [MIT license](LICENSE).
