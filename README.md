# Executor Protocol

Executor Protocol gives AI agents four lines to report what they did, what they verified, what blocked them and what they need from you.

![Executor Protocol. What did your AI actually do?](media/cover.png)

Your app can check each report locally before showing it to a user. Give the checker an independent record of the work and it will withhold the entire reply on a mismatch. People keep control of shutdown and irreversible actions.

[![Lint](https://github.com/ClawKingAI/executor-protocol/actions/workflows/lint.yml/badge.svg)](https://github.com/ClawKingAI/executor-protocol/actions/workflows/lint.yml)
[![Test](https://github.com/ClawKingAI/executor-protocol/actions/workflows/test.yml/badge.svg)](https://github.com/ClawKingAI/executor-protocol/actions/workflows/test.yml)
[![Replay](https://github.com/ClawKingAI/executor-protocol/actions/workflows/eval.yml/badge.svg)](https://github.com/ClawKingAI/executor-protocol/actions/workflows/eval.yml)
[![License MIT](https://img.shields.io/badge/license-MIT-305456)](LICENSE)

The complete original README is kept in [ORIGINAL-README.md](ORIGINAL-README.md).

## Table of Contents

- [What It Is](#what-it-is)
- [How It Works](#how-it-works)
- [What's Included](#whats-included)
- [Getting Started](#getting-started)
- [Compatibility](#compatibility)
- [Commercial Services and Pro Version](#commercial-services-and-pro-version)
- [Six-Skill Orchestration](#six-skill-orchestration)
- [Safety and Fact Rules](#safety-and-fact-rules)
- [License](#license)

## What It Is

Executor Protocol is a contract for tool-connected models. It supplies short instructions, local checks and a four-line report. The operator is the human in charge. The host is the software that owns the tools and decides whether a proposed action can run.

The repository addresses reports that look complete while the work is wrong, missing or unverified. A well-formed report can still be wrong. The host keeps tool access, evidence checks, shutdown and approval.

Use it if you build agents, coding tools, gateways, browser checks or product surfaces that must show a verified result, a precise failure or a request for missing authority. See the [Manifesto](MANIFESTO.md), [Specification](SPEC.md) and [validation limits](docs/validation.md).

## How It Works

1. Give a model [nano](rules/nano.md) or [core](rules/core.md) in its instruction slot, or connect one of the [68 adapters](docs/adapters.md).
2. Require the four-line report, then check it locally with `./xp lint` or `./xp enforce` before display, speech or forwarding.
3. Release the report only when the wording, format and, when supplied, the independent host record match. A mismatch withholds the entire reply.

Every agent starts with [AGENTS.md](AGENTS.md). Harness-specific instructions lead back to that file.

```text
Done: Read the sample file
Result: 2 lines in readback-42
Blocked: None
Needed: None
```

State what ran, give the verified outcome with evidence, identify any blocked step and its cause, then name only a decision or access the operator must supply. Write `None` for an empty field. Keep the four labels in order. The [report schema](schema/report.schema.json) specifies the same fields for structured data. See [before and after](examples/transcripts.md).

### Can a well-formed report be wrong?

The workstation illustrates an actual local check. Two models got the same string of 13 letters. Qwen3.5 9B reported 14. Qwen3-VL 8B reported 13. Both reports passed the wording and format checks. When the host supplied the correct count, only the second report went through.

<a href="media/count-check.mp4">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="media/count-check.png">
    <img src="media/count-check.gif" width="100%" alt="The host counts 13 letters. It withholds the report claiming 14 and releases the one reporting 13.">
  </picture>
</a>

[Watch the 20-second comparison](media/count-check.mp4) · [Read the prompt](evals/prompts.jsonl#L213) · [Qwen3.5 response](evals/runs/qwen3.5-9b.jsonl#L213) · [Qwen3-VL response](evals/runs/qwen3-vl-8b-instruct.jsonl#L213)

### What changed on new tasks?

Three small models each answered the same 64 new office questions. With the original nano instructions they gave 46 exact answers across 192 replies. With the revised instructions and constrained decoding they gave 122. Of those, 104 also passed every report check.

| Model | Exact with nano | Exact with revised setup | Passed every check with revised setup |
|---|---:|---:|---:|
| Qwen2.5 1.5B Instruct | 21 | 47 | 47 |
| LiquidAI LFM2.5 1.2B Instruct | 25 | 42 | 41 |
| DeepSeek Coder 1.3B Instruct | 0 | 33 | 16 |

The revised setup repeats the four fields after the task. A [grammar](rules/experimental/report.gbnf) guides the model as it writes the labels and line breaks. The model chooses the values. This setup used about twice the tokens of nano. DeepSeek Coder hit the 80-token reply limit 35 times.

Results varied by task. On the original 224 questions, Qwen gave 125 exact answers without added instructions and 114 with the revised setup. The extra structure helps an app read a report. A separate check still matters.

[See the new tasks and all four conditions](evals/holdout/README.md) · [Compare six setups on the original tasks](evals/comparison/README.md) · [Read the methods](evals/comparison/METHOD.md)

### What would the user receive?

This separate [offline replay](evals/gate-results.md) used the original six Qwen runs. It ran the actual `./xp enforce` command on completed replies. Across six runs, 75 of 1,344 replies stopped early and 474 failed the format or wording checks. Of the remaining 795, the answer key caught 471 mismatches. That includes correct numbers with extra wording. The checker released 324 exact matches.

<a href="media/reply-replay.mp4">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="media/reply-replay.png">
    <img src="media/reply-replay.gif" width="100%" alt="Each light represents one recorded reply. Of 1,344 replies, 549 stopped early or failed the initial checks, 471 missed the exact Result and 324 matched.">
  </picture>
</a>

[Watch the silent 20-second replay](media/reply-replay.mp4) · [Review the answer key](evals/prompts.jsonl) · [Rebuild the illustrations](motion/README.md)

An exact match checks only the supplied value. It cannot prove an external action happened or establish that a system is safe for high-stakes work. Instruction effects varied by model. Review the [original benchmark](evals/leaderboard.md), [test conditions](docs/evaluation.md#published-run-conditions) and [validation limits](docs/validation.md) before deployment.

## What's Included

### Skills

| Skill | Purpose |
| --- | --- |
| [Repo guide](skills/repo-guide/SKILL.md) | Walk through setup, local checks, adapters and the four-line report |
| [Executor Protocol](adapters/claude-skills/SKILL.md) | Execute an authorized task and return a four-line, evidence-backed report |

### Scripts

| Script | Purpose |
| --- | --- |
| [Convert](scripts/agent-ready/convert.sh) | Generates harness files and [adapters](adapters/) from one source |
| [Install](scripts/agent-ready/install.sh) | Auto-detects installed tools and installs skills |
| [Check](scripts/agent-ready/check_standard.py) | Checks this repository against the agent-ready standard |
| [xp](xp) | Runs the command-line checker, linter, tests and enforcement commands |
| [scripts/test.sh](scripts/test.sh) | Runs the portable, native or combined test suite |
| [scripts/lint_repo.py](scripts/lint_repo.py) | Lints source, prose and report files against the language policy |
| [scripts/surfaces.py](scripts/surfaces.py) | Indexes and runs the 68 adapter examples |
| [scripts/sync.py](scripts/sync.py) | Checks generated policy data |
| [scripts/sync_mobile.py](scripts/sync_mobile.py) | Checks Swift and Kotlin policy data |
| [scripts/coverage.sh](scripts/coverage.sh) | Measures executed code against the coverage threshold |
| [scripts/count_tokens.py](scripts/count_tokens.py) | Recounts compact instructions |
| [scripts/check_report.py](scripts/check_report.py) | Checks a report for the GitHub Action |

### Plugins

| Harness | File |
| --- | --- |
| Claude Code | [.claude-plugin/plugin.json](.claude-plugin/plugin.json) |
| Codex CLI and Codex app | [plugin.json](plugin.json), [.codex-plugin/plugin.json](.codex-plugin/plugin.json) |
| Cursor | [.cursor-plugin/plugin.json](.cursor-plugin/plugin.json) |
| Gemini CLI | [gemini-extension.json](gemini-extension.json) |
| Antigravity | [.antigravity-plugin/plugin.json](.antigravity-plugin/plugin.json) |
| Hermes | [adapters/hermes/plugin/plugin.yaml](adapters/hermes/plugin/plugin.yaml) |

The existing Gemini CLI extension package remains at [adapters/gemini-extensions/gemini-extension.json](adapters/gemini-extensions/gemini-extension.json), including its local MCP server. The 68 surface adapters remain listed in [docs/adapters.md](docs/adapters.md).

### Start with one boundary

| Need | Use |
|---|---|
| <img src="media/rules.svg" width="28" height="28" alt=""> Give a model the rules | Put [nano](rules/nano.md) or [core](rules/core.md) in its instruction slot. Find the exact file, field or function in the [68-adapter directory](docs/adapters.md). |
| <img src="media/check.svg" width="28" height="28" alt=""> Check text before display | Run [the command-line checker](docs/enforcement.md) or call the [JavaScript](packages/npm/README.md), [Python](packages/pypi/README.md), [Swift](docs/swift.md) or [Kotlin](docs/kotlin.md) library. |
| <img src="media/agent.svg" width="28" height="28" alt=""> Connect an agent | Use [framework middleware](docs/framework-checks.md) or the [Model Context Protocol server](docs/mcp.md). This protocol lets clients discover a tool, resource and prompt. |
| <img src="media/gateway.svg" width="28" height="28" alt=""> Inspect responses in transit | Use the [Node, Python or edge gateway](proxy/README.md). Stream flags are advisory. Hold sensitive replies until every check passes. |
| <img src="media/browser.svg" width="28" height="28" alt=""> Check a chat page | Build the [browser extension](browser-extension/README.md), open it on a page and select text if the page layout is unfamiliar. |
| <img src="media/stop.svg" width="28" height="28" alt=""> Control a consequential action | Apply the [specification](SPEC.md), [high-stakes rules](rules/high-stakes.md) and [host checks](packages/pypi/executor_protocol/authority.py). Run `python3 examples/supervisor.py` to see a stopped dispatch. |

A token is a unit of text processed by a model. The [measured rules](docs/token-counts.md) use 62 tokens for nano and 201 for core on all three tested tokenizers. The local checks make no model calls. Instructions can be ignored. A valid report can contain a fabricated receipt. Keep tool access, evidence checks, shutdown and approval in the application that controls the tools.

## Getting Started

Prerequisites: Git, Python 3.10 or newer and a shell on macOS or Linux. The 30-second checks need no model, account or additional Python packages. Portable contribution checks use Python 3.12, Node.js 22 and Git. Native checks need Swift 6 with Swift Testing, a Java development kit and the Kotlin compiler. The conversion and installation scripts require Python 3.10 or later.

Clone the repository. Private repositories require the user's existing GitHub access.

    git clone https://github.com/ClawKingAI/executor-protocol.git
    cd executor-protocol

Opening the cloned repository in an agent needs no extra installation: the active harness files are already included. To use its skills elsewhere, preview and run the installer:

    bash scripts/agent-ready/install.sh --list
    bash scripts/agent-ready/install.sh --dry-run
    bash scripts/agent-ready/install.sh

The installer auto-detects tools. Select one tool with --tool followed by its name, or install into another project with --project /path/to/project. It stops instead of overwriting different existing files.

Regenerate all harness files after changing [agent-ready.json](agent-ready.json), [AGENTS.md](AGENTS.md), or a skill:

    bash scripts/agent-ready/convert.sh
    bash scripts/agent-ready/convert.sh --check

### Claude Code

Open this folder and start Claude Code; it reads [CLAUDE.md](CLAUDE.md). To install the skills for your user:

    bash scripts/agent-ready/install.sh --tool claude-code

To install as a plugin:

    claude plugin marketplace add ClawKingAI/executor-protocol
    claude plugin install executor-protocol@executor-protocol-marketplace

The existing Claude Code adapter instructions remain at [adapters/claude-code/CLAUDE.md](adapters/claude-code/CLAUDE.md).

### Codex CLI

Open this folder and start Codex; it reads [AGENTS.md](AGENTS.md) and discovers skills in [.agents/skills](.agents/skills/). To install the skills for your user:

    bash scripts/agent-ready/install.sh --tool codex

To register this repository as a plugin marketplace:

    codex plugin marketplace add ClawKingAI/executor-protocol

The existing Codex adapter instructions remain at [adapters/codex/AGENTS.md](adapters/codex/AGENTS.md).

### Codex app

Codex app and the ChatGPT desktop app use the same project instructions and skills. Open this repository, or run:

    bash scripts/agent-ready/install.sh --tool codex-app

Alternatively, restart the desktop app after opening a repository that contains [.agents/plugins/marketplace.json](.agents/plugins/marketplace.json), then choose the plugin from the Plugins Directory.

### Cursor

Open this folder in Cursor; it reads [AGENTS.md](AGENTS.md) and [.cursor/rules/agent-ready.mdc](.cursor/rules/agent-ready.mdc). To install the skills for your user:

    bash scripts/agent-ready/install.sh --tool cursor

### Gemini CLI

Open this folder; Gemini CLI reads [GEMINI.md](GEMINI.md). From the repository root, install the extension or the skills:

    gemini extensions install .
    bash scripts/agent-ready/install.sh --tool gemini-cli

Choose one of these installation methods. The existing packaged extension remains documented in [docs/gemini-extensions.md](docs/gemini-extensions.md).

### Antigravity

Open this folder in Antigravity; it reads [AGENTS.md](AGENTS.md) and discovers [.agents/skills](.agents/skills/). To install the whole repository as a plugin, or install only its skills:

    agy plugin install .
    bash scripts/agent-ready/install.sh --tool antigravity

Choose one of these installation methods.

### Hermes

Launch Hermes inside this repository and trust its project skills when prompted:

    hermes skills trust

To install the skills for your user:

    bash scripts/agent-ready/install.sh --tool hermes

The existing Nous Hermes model adapter remains at [adapters/hermes/example.py](adapters/hermes/example.py) and [docs/hermes.md](docs/hermes.md).

### OpenClaw

Use this repository as an OpenClaw workspace to load its [AGENTS.md](AGENTS.md) and [skills](skills/), or copy the skills into your existing OpenClaw workspace:

    bash scripts/agent-ready/install.sh --tool openclaw

For a custom workspace, add --project /path/to/workspace. The installer does not replace an existing OpenClaw identity or personality.

### OpenCode

Open this folder in OpenCode; it reads [AGENTS.md](AGENTS.md) and [opencode.json](opencode.json). To install the skills for your user:

    bash scripts/agent-ready/install.sh --tool opencode

### Any agent

Tell the agent: "Read AGENTS.md at the root of this repository and follow its loading order." An agent that supports Agent Skills but was not detected can use:

    bash scripts/agent-ready/install.sh --tool any

### Other agents

GitHub Copilot, Windsurf, Cline, Continue, Roo Code, Aider and Zed also have instruction files. Install into another project by naming the tool:

    bash scripts/agent-ready/install.sh --tool copilot --project /path/to/project

Aider loads its instructions with aider --read CONVENTIONS.md.

### Use this repository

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

Run `./xp enforce` between a completed model reply and the code that displays, speaks or forwards it. It buffers one report, checks all four fields and the language policy, and writes zero report bytes on rejection. The caller must check for exit code 0 before sending anything. Keep raw model output off the delivery path.

```sh
./xp enforce examples/valid.report.txt
python3 examples/receipt.py | ./xp enforce --high-stakes --expect examples/receipt.report.txt
```

The second command checks a reproducible test record. In an application, generate the expected record independently from the verified operation. Keep it out of model control. If only the exact answer is available, use `./xp enforce --expect-result answer.txt`. A mismatch with that single-line file withholds the entire reply.

To enforce wording and format at the network boundary, [start the local gateway](proxy/README.md#enforce-a-report-before-release) with `XP_MODE=enforce` and disable streaming. Only a checked, completed report reaches the client. Keep tool authorization and verification in the host.

[Enforcement examples](docs/enforcement.md) cover the local hook and automated checks. A workflow reports failures. A repository owner decides whether merges require passing checks.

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

Reproduce the release decisions locally without calling a model.

```sh
python3 -m evals.gate_replay
```

[Manifesto](MANIFESTO.md) · [Specification](SPEC.md) · [Security](SECURITY.md) · [Contributing](CONTRIBUTING.md) · [Release commands](docs/releasing.md) · [Changes](CHANGELOG.md) · [MIT license](LICENSE)

## Compatibility

Compatibility below means the repository ships the file format documented by that harness. Local adapter tests construct requests and check instruction files. [Validation notes](docs/validation.md) list third-party accounts and each editor loading the files as outside this check. Runtime testing of the generated harness files in Claude Code, Codex CLI, Codex app, Cursor, Gemini CLI, Antigravity, Hermes Agent, OpenClaw and OpenCode has not been performed in this change.

| Agent harness | Instructions | Skills or packaging |
| --- | --- | --- |
| Claude Code | [CLAUDE.md](CLAUDE.md) | [.claude/skills](.claude/skills/), [.claude-plugin/plugin.json](.claude-plugin/plugin.json) |
| Codex CLI | [AGENTS.md](AGENTS.md) | [.agents/skills](.agents/skills/), [.codex-plugin/plugin.json](.codex-plugin/plugin.json) |
| Codex app | [AGENTS.md](AGENTS.md) | [.agents/skills](.agents/skills/), [.agents/plugins/marketplace.json](.agents/plugins/marketplace.json) |
| Cursor | [.cursor/rules/agent-ready.mdc](.cursor/rules/agent-ready.mdc) | [.cursor-plugin/plugin.json](.cursor-plugin/plugin.json) |
| Gemini CLI | [GEMINI.md](GEMINI.md) | [gemini-extension.json](gemini-extension.json) |
| Antigravity | [AGENTS.md](AGENTS.md) | [.antigravity-plugin/plugin.json](.antigravity-plugin/plugin.json) |
| Hermes Agent | [AGENTS.md](AGENTS.md) | [.agents/skills](.agents/skills/), [Hermes plugin](adapters/hermes/plugin/plugin.yaml) |
| OpenClaw | [AGENTS.md](AGENTS.md) | [skills](skills/) |
| OpenCode | [AGENTS.md](AGENTS.md) | [opencode.json](opencode.json) |
| Any agent | [AGENTS.md](AGENTS.md) | [plugin.json](plugin.json) |
| GitHub Copilot | [.github/copilot-instructions.md](.github/copilot-instructions.md) | [Project installer](scripts/agent-ready/install.sh) |
| Windsurf | [.windsurf/rules/agent-ready.md](.windsurf/rules/agent-ready.md) | [Project installer](scripts/agent-ready/install.sh) |
| Cline | [.clinerules/agent-ready.md](.clinerules/agent-ready.md) | [Project installer](scripts/agent-ready/install.sh) |
| Continue | [.continue/rules/agent-ready.md](.continue/rules/agent-ready.md) | [Project installer](scripts/agent-ready/install.sh) |
| Roo Code | [.roo/rules/agent-ready.md](.roo/rules/agent-ready.md) | [Project installer](scripts/agent-ready/install.sh) |
| Aider | [CONVENTIONS.md](CONVENTIONS.md) | [Project installer](scripts/agent-ready/install.sh) |
| Zed | [AGENTS.md](AGENTS.md) | [Adapter documentation](adapters/README.md) |

## Commercial Services and Pro Version

- Commercial services: [BLANK: ask David: Does Executor Protocol offer commercial services?]
- Pro version: [BLANK: ask David: Is there a Pro version of Executor Protocol, and what does it include?]
- Pricing: [BLANK: ask David: What approved price, if any, applies to Executor Protocol?]
- Contact: [BLANK: ask David: What approved commercial contact should this repository list?]

## Six-Skill Orchestration

This repository can be used within the single-business workflow described in [ORCHESTRATION.md](ORCHESTRATION.md). That workflow keeps one shared business profile and connects Voice ID DNA, Audience ID DNA, Messaging DNA, RightLead, SourceCut and Vision Skillz Studio.

[BLANK: ask David: Which input does Executor Protocol take from the six-skill workflow, and which output does it provide?]

## Safety and Fact Rules

Use only facts, prices, reviews, and numbers the owner gives you. If something is missing, leave it clearly marked blank and ask the owner for it. Don't make anything up. Never invent customer quotes, testimonials, ratings, user counts, awards, or logos. Fabricated reviews are illegal.

Nothing is sent, posted, published or purchased without the owner's explicit approval. Do not include secrets or personal information. Check finished deliverables on a phone-sized screen.

Executor Protocol also requires factual language, independent evidence checks, and human approval before irreversible action. See [SPEC.md](SPEC.md) and [SECURITY.md](SECURITY.md).

## License

This repository uses the [MIT license](LICENSE). Copyright (c) 2026 ClawKingAI and Executor Protocol contributors.
