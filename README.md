<p align="center">
  <img src="docs/showcase/banner.png" width="100%" alt="executor-protocol · See exactly what your AI finished and verified.">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Repository-Public-455564?style=flat-square" alt="Repository · Public">
  <img src="https://img.shields.io/badge/Files-Python-0969da?style=flat-square" alt="Files · Python">
</p>

<p align="center">
  <a href="https://github.com/ClawKingAI/executor-protocol">⭐ Star this repo</a>
  &nbsp; · &nbsp; <a href="https://davidmorgan.pro/">Built by David Morgan</a>
  &nbsp; · &nbsp; <a href="https://davidmorgan.pro/blog">Blog</a>
</p>

<p align="center">
  <img src="media/count-check.gif" width="800" alt="Counting task comparison">
  <br><sub>Counting task comparison</sub>
</p>

<p align="center">
  <img src="https://skillicons.dev/icons?i=py,ts,git" height="38" alt="Python, TypeScript, Git">
</p>

## Table of contents

[How it works](#how-it-works) · [Commercial Services](#commercial-services) · [Getting Started](#getting-started) · [Harness compatibility](#harness-compatibility) · [Project guide](#project-guide) · [More from David Morgan](#more-from-david-morgan)

## How it works

An agent reports the work it performed, the evidence it checked, any blocker and the decision still needed. Local checks help flag unsupported completion claims.

## Commercial Services

[Contact David Morgan](https://davidmorgan.pro/card) about agent reporting and verification.

## Getting Started

Read the [protocol](SPEC.md), then compare a real completion report with the examples below before choosing an adapter.

## Harness compatibility

Use this page as a reading guide. Direct integration has not been verified.

For Claude Code, Codex, Cursor, Gemini/Antigravity, Hermes or OpenClaw, start with the relevant instructions below or supply this README as context. Only use tools and files approved for that environment. A guide alone does not establish a tested integration.

## Project guide

# Executor Protocol

![Executor Protocol. What did your AI actually do?](media/cover.png)

Executor Protocol gives AI agents four lines to report what they did, what they verified, what blocked them and what they need from you.

Your app can check each report locally before showing it to a user. Give the checker an independent record of the work and it will withhold the entire reply on a mismatch. People keep control of shutdown and irreversible actions.

[![Lint](https://github.com/ClawKingAI/executor-protocol/actions/workflows/lint.yml/badge.svg)](https://github.com/ClawKingAI/executor-protocol/actions/workflows/lint.yml)
[![Test](https://github.com/ClawKingAI/executor-protocol/actions/workflows/test.yml/badge.svg)](https://github.com/ClawKingAI/executor-protocol/actions/workflows/test.yml)
[![Replay](https://github.com/ClawKingAI/executor-protocol/actions/workflows/eval.yml/badge.svg)](https://github.com/ClawKingAI/executor-protocol/actions/workflows/eval.yml)
[![License MIT](https://img.shields.io/badge/license-MIT-305456)](LICENSE)

[Try it locally](#30-second-quickstart) · [Watch a real example](#can-a-well-formed-report-be-wrong) · [Compare three models](#what-changed-on-new-tasks) · [Find your adapter](docs/adapters.md)

## 30-second quickstart

Use Git, Python 3.10 or newer and a shell on macOS or Linux. The following checks need no model, account or additional Python packages.

```sh
git clone https://github.com/ClawKingAI/executor-protocol.git
cd executor-protocol
./xp test
./xp lint --report examples/valid.report.txt
python3 examples/receipt.py
```

`./xp test` exercises the language rules. `./xp lint` checks a sample report. The Python example reads a temporary file, compares its bytes with a saved copy and reopens the record before reporting success.

For a rejection, run `./xp lint examples/fixtures/before.txt`. Expect exit code 1.

## Can a well-formed report be wrong?

The workstation illustrates an actual local check. Two models got the same string of 13 letters. Qwen3.5 9B reported 14. Qwen3-VL 8B reported 13. Both reports passed the wording and format checks. When the host supplied the correct count, only the second report went through.

<a href="media/count-check.mp4">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="media/count-check.png">
    <img src="media/count-check.gif" width="100%" alt="The host counts 13 letters. It withholds the report claiming 14 and releases the one reporting 13.">
  </picture>
</a>

[Watch the 20-second comparison](media/count-check.mp4) · [Read the prompt](evals/prompts.jsonl#L213) · [Qwen3.5 response](evals/runs/qwen3.5-9b.jsonl#L213) · [Qwen3-VL response](evals/runs/qwen3-vl-8b-instruct.jsonl#L213)

## Four lines at the operator boundary

```text
Done: Read the sample file
Result: 2 lines in readback-42
Blocked: None
Needed: None
```

State what ran, give the verified outcome with evidence, identify any blocked step and its cause, then name only a decision or access the operator must supply. Write `None` for an empty field. Keep the four labels in order. The [report schema](schema/report.schema.json) specifies the same fields for structured data. See [before and after](examples/transcripts.md).

## Enforce it now

Run `./xp enforce` between a completed model reply and the code that displays, speaks or forwards it. It buffers one report, checks all four fields and the language policy, and writes zero report bytes on rejection. The caller must check for exit code 0 before sending anything. Keep raw model output off the delivery path.

```sh
./xp enforce examples/valid.report.txt
python3 examples/receipt.py | ./xp enforce --high-stakes --expect examples/receipt.report.txt
```

The second command checks a reproducible test record. In an application, generate the expected record independently from the verified operation. Keep it out of model control. If only the exact answer is available, use `./xp enforce --expect-result answer.txt`. A mismatch with that single-line file withholds the entire reply.

To enforce wording and format at the network boundary, [start the local gateway](proxy/README.md#enforce-a-report-before-release) with `XP_MODE=enforce` and disable streaming. Only a checked, completed report reaches the client. Keep tool authorization and verification in the host.

[Enforcement examples](docs/enforcement.md) cover the local hook and automated checks. A workflow reports failures. A repository owner decides whether merges require passing checks.

## Start with one boundary

| Need | Use |
|---|---|
| <img src="media/rules.svg" width="28" height="28" alt=""> Give a model the rules | Put [nano](rules/nano.md) or [core](rules/core.md) in its instruction slot. Find the exact file, field or function in the [68-adapter directory](docs/adapters.md). |
| <img src="media/check.svg" width="28" height="28" alt=""> Check text before display | Run [the command-line checker](docs/enforcement.md) or call the [JavaScript](packages/npm/README.md), [Python](packages/pypi/README.md), [Swift](docs/swift.md) or [Kotlin](docs/kotlin.md) library. |
| <img src="media/agent.svg" width="28" height="28" alt=""> Connect an agent | Use [framework middleware](docs/framework-checks.md) or the [Model Context Protocol server](docs/mcp.md). This protocol lets clients discover a tool, resource and prompt. |
| <img src="media/gateway.svg" width="28" height="28" alt=""> Inspect responses in transit | Use the [Node, Python or edge gateway](proxy/README.md). Stream flags are advisory. Hold sensitive replies until every check passes. |
| <img src="media/browser.svg" width="28" height="28" alt=""> Check a chat page | Build the [browser extension](browser-extension/README.md), open it on a page and select text if the page layout is unfamiliar. |
| <img src="media/stop.svg" width="28" height="28" alt=""> Control a consequential action | Apply the [specification](SPEC.md), [high-stakes rules](rules/high-stakes.md) and [host checks](packages/pypi/executor_protocol/authority.py). Run `python3 examples/supervisor.py` to see a stopped dispatch. |

A token is a unit of text processed by a model. The [measured rules](docs/token-counts.md) use 62 tokens for nano and 201 for core on all three tested tokenizers. The local checks make no model calls. Instructions can be ignored. A valid report can contain a fabricated receipt. Keep tool access, evidence checks, shutdown and approval in the application that controls the tools.

## What changed on new tasks?

Three small models each answered the same 64 new office questions. With the original nano instructions they gave 46 exact answers across 192 replies. With the revised instructions and constrained decoding they gave 122. Of those, 104 also passed every report check.

| Model | Exact with nano | Exact with revised setup | Passed every check with revised setup |
|---|---:|---:|---:|
| Qwen2.5 1.5B Instruct | 21 | 47 | 47 |
| LiquidAI LFM2.5 1.2B Instruct | 25 | 42 | 41 |
| DeepSeek Coder 1.3B Instruct | 0 | 33 | 16 |

The revised setup repeats the four fields after the task. A [grammar](rules/experimental/report.gbnf) guides the model as it writes the labels and line breaks. The model chooses the values. This setup used about twice the tokens of nano. DeepSeek Coder hit the 80-token reply limit 35 times.

Results varied by task. On the original 224 questions, Qwen gave 125 exact answers without added instructions and 114 with the revised setup. The extra structure helps an app read a report. A separate check still matters.

[See the new tasks and all four conditions](evals/holdout/README.md) · [Compare six setups on the original tasks](evals/comparison/README.md) · [Read the methods](evals/comparison/METHOD.md)

### Try the revised setup

Run the [saved comparison](evals/holdout/README.md#reproduce-locally) offline from this checkout.

```sh
python3 -m evals.holdout.report
python3 examples/verified_value.py | ./xp enforce
```

For a model server with grammar support, use the [framed instructions](rules/experimental/framed.md), preserve the request inside the [four-line template](evals/benchmark.py) and send the grammar with the request. The [capture example](evals/holdout/README.md#reproduce-locally) does all three. Existing adapters keep their defaults.

To try one inventory question with the [local Qwen server](evals/comparison/METHOD.md) running, use the following command. The host computes the expected stock count separately. A failed check returns exit code 1 and no report.

```sh
python3 examples/verified_value.py --model qwen2.5-1.5b-instruct-q4_k_m
```

For read-only tasks with a trusted answer, the [host example](examples/verified_value.py) can try a second model after the first report fails. In a replay of the new questions, LiquidAI recovered four of the 17 reports Qwen missed. The host could release 51 of 64 and withheld 13. Keep external actions out of this retry loop.

## What would the user receive?

This separate [offline replay](evals/gate-results.md) used the original six Qwen runs. It ran the actual `./xp enforce` command on completed replies. Across six runs, 75 of 1,344 replies stopped early and 474 failed the format or wording checks. Of the remaining 795, the answer key caught 471 mismatches. That includes correct numbers with extra wording. The checker released 324 exact matches.

<a href="media/reply-replay.mp4">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="media/reply-replay.png">
    <img src="media/reply-replay.gif" width="100%" alt="Each light represents one recorded reply. Of 1,344 replies, 549 stopped early or failed the initial checks, 471 missed the exact Result and 324 matched.">
  </picture>
</a>

[Watch the silent 20-second replay](media/reply-replay.mp4) · [Review the answer key](evals/prompts.jsonl) · [Rebuild the illustrations](motion/README.md)

Reproduce the release decisions locally without calling a model.

```sh
python3 -m evals.gate_replay
```

An exact match checks only the supplied value. It cannot prove an external action happened or establish that a system is safe for high-stakes work. Instruction effects varied by model. Review the [original benchmark](evals/leaderboard.md), [test conditions](docs/evaluation.md#published-run-conditions) and [validation limits](docs/validation.md) before deployment.

## Project resources

[Manifesto](MANIFESTO.md) · [Specification](SPEC.md) · [Security](SECURITY.md) · [Contributing](CONTRIBUTING.md) · [Release commands](docs/releasing.md) · [Changes](CHANGELOG.md) · [MIT license](LICENSE)


## More from David Morgan

<p align="center">
  <a href="https://davidmorgan.pro/">Website</a> &nbsp; · &nbsp;
  <a href="https://davidmorgan.pro/blog">Blog</a> &nbsp; · &nbsp;
  <a href="https://davidmorgan.pro/card">Digital card</a>
</p>

<p align="center">
  <a href="https://x.com/davidmorgan_pro"><img src="https://cdn.simpleicons.org/x/828a95" width="25" height="25" alt="X"></a> &nbsp;
  <a href="https://www.instagram.com/david_morgan_pro"><img src="https://cdn.simpleicons.org/instagram/E4405F" width="25" height="25" alt="Instagram"></a> &nbsp;
  <a href="https://www.linkedin.com/in/david-morgan-05a66b206/"><img src="https://skillicons.dev/icons?i=linkedin" width="25" height="25" alt="LinkedIn"></a> &nbsp;
  <a href="https://www.tiktok.com/@david.morgan.pro"><img src="https://cdn.simpleicons.org/tiktok/828a95" width="25" height="25" alt="TikTok"></a> &nbsp;
  <a href="https://www.youtube.com/@davidmorgan2821"><img src="https://cdn.simpleicons.org/youtube/FF0033" width="25" height="25" alt="YouTube"></a> &nbsp;
  <a href="https://www.facebook.com/david.mo.554585"><img src="https://cdn.simpleicons.org/facebook/1877F2" width="25" height="25" alt="Facebook"></a> &nbsp;
  <a href="https://github.com/ClawKingAI"><img src="https://cdn.simpleicons.org/github/828a95" width="25" height="25" alt="GitHub"></a>
</p>

<p align="center">
  <a href="https://github.com/ClawKingAI/executor-protocol">⭐ Star this repo</a>
</p>
