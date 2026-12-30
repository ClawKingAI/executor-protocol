# Check an answer before delivery

A token is a unit of text a model processes. Adding instructions to a model request uses tokens. The local checker, format validator, commit hook and automated checks make no model request. Running local code still uses processor time.

## Enforce before delivery

`xp enforce` reads a single completed report from a file or standard input. It waits for end of input, accepts up to 1,048,576 bytes in UTF-8, the standard text encoding, and normalizes Windows line endings. It writes only the passing report with a final line break. Code 1 means withheld. Code 2 means an input or configuration failure. Both send diagnostics to the separate error channel. Never merge that channel into the displayed answer.

```sh
./xp enforce examples/valid.report.txt
sed 's/2 lines/9 lines/' examples/valid.report.txt | ./xp enforce --expect examples/valid.report.txt
```

The second command must exit 1 without printing a report. The reference file is a fixture for this demonstration. In production, have a separate trusted component create the expected four fields from verified evidence about this specific operation. Restrict its file permissions and lifetime. Never populate the reference with the candidate answer. Empty reference settings, non-regular references and files with the same identity as the input are rejected. This cannot detect a copy of the candidate or establish who wrote the file. Restrict write access to the trusted verifier. The comparison checks all four fields. The optional `--high-stakes` mode also requires an explicit reference and the stricter format.

If the host can verify only the Result, use `--expect-result` with one line of independently observed text. For example, check a command that must return a specific count. This mode compares the entire Result field, including units and spacing. It leaves other statements in Done, Blocked and Needed unverified. Use a complete record for high-stakes operations.

```sh
record=$(mktemp)
printf '%s\n' '2 lines in readback-42' > "$record"
./xp enforce --expect-result "$record" examples/valid.report.txt
rm -f "$record"
```

This Python example accepts a completed response in memory. Pass only the returned value to the user interface. The caller supplies a fixed trusted executable path, an independently generated expected report and candidate bytes. A timeout or any nonzero exit must stop delivery.

```python
import subprocess

def checked_reply(executable, expected_path, candidate):
    checked = subprocess.run(
        [executable, "enforce", "--high-stakes", "--expect", expected_path, "-"],
        input=candidate, capture_output=True, check=True, timeout=5,
    )
    return checked.stdout.decode("utf-8")
```

For live streams, check that the provider finished normally before handing the assembled text to the checker. Silence, tool calls and flag-only gateways cannot establish that an action succeeded. Use the [host journal](../examples/receipt.py) and independent approval at the tool boundary. This command controls only the bytes routed through it. It cannot change a model, a separate chat client or a repository's merge settings.

## Command line

From the checkout, use `./xp`. An installed Python distribution exposes `xp`. Standard input is read when there is no filename, or when the name is a single dash.

```sh
./xp test
./xp lint --report examples/valid.report.txt
printf 'Read three rows.\n' | ./xp lint
./xp lint examples/fixtures/before.txt
```

The last command should exit 1. Exit 0 means the specified check passed. Exit 1 marks a policy finding, invalid report or exceeded token budget. Exit 2 indicates invalid arguments, unavailable dependencies or a file error. Diagnostic output includes the filename and rule IDs. Keep private information out of filenames.

## Detection

A regular expression is a text pattern. The [policy](../packages/pypi/executor_protocol/policy.json) covers English, Spanish, Portuguese, French, German, Chinese, Arabic and Hindi. The checker normalizes Unicode presentation variants, case, whitespace, curly apostrophes and several invisible characters. It reports at most one match per rule.

The second pass checks short English clauses beginning with a first-person pronoun. A small classifier scores words learned from [72 labeled sentences](../packages/pypi/executor_protocol/training.json). The training script adds one to positive and negative example counts and takes the natural logarithm of their ratio. It ignores rare and common structural words. A clause with a score of at least 1.25 and no recognized negation triggers a finding. The weights are inspectable in the distribution. This is a heuristic. It supplies no probability that a speaker has an emotion.

The [shared cases](../tests/cases.json) check regressions in four languages of implementation. They include deliberate matches, harmless statements and quotation cases. They are not an independent estimate of real-world accuracy. Negation, spelling changes, idioms, mixed scripts, quotations and indirect language can defeat or confuse detection. Maintain a separate, labeled sample for each deployed language, review misses and false alarms, and record the policy revision with every score.

`lint` reports findings without editing the original. `filter_output` in Python and `filterOutput` in JavaScript replace a flagged response with a four-line hold. They cannot verify facts, authorize tool use or convert a malformed unflagged answer into a valid report. Enforce structure separately. For streaming, a flag can arrive too late to suppress a word already shown or spoken. Hold the complete answer for sensitive uses.

## Count the actual prompt

```sh
python3 -m pip install './packages/pypi[count]'
xp count
python3 scripts/count_tokens.py --json
```

The [table](token-counts.md) measures plain UTF-8 rule files after trimming exterior whitespace. It excludes role wrappers, chat templates, input and generated text. The high-stakes row measures the addendum alone. The actual request also contains core when using that profile.

The [counter](../packages/pypi/executor_protocol/counting.py) uses tiktoken with cl100k_base and o200k_base and the open [Qwen3 tokenizer](https://huggingface.co/mlx-community/Qwen3-0.6B-4bit/tree/73e3e38d981303bc594367cd910ea6eb48349da8) through Hugging Face Tokenizers. Only the vocabulary is fetched, without model weights or inference. The Qwen file must match the pinned SHA-256 digest, a file fingerprint. For offline use, point XP_TOKENIZER_FILE at that file and prepopulate TIKTOKEN_CACHE_DIR using the same tiktoken version. Release counts used tiktoken 0.14.0 and tokenizers 0.22.2. Report the provider's usage separately when measuring a full conversation.

## Before a commit

Review [the hook](../.githooks/pre-commit), then enable it in this checkout only.

```sh
git config --local core.hooksPath .githooks
python3 scripts/lint_repo.py --staged
```

The hook checks staged Markdown, .mdc and .rules files, instructions.txt and reports ending in .report.txt or .report.json. It examines Python comments and documentation strings, plus comment lines in shell, JavaScript, Kotlin and Swift source. Comments after code on the same line can escape the line-based checks. Existing hooks should be merged deliberately. The corpus and response captures intentionally contain banned phrases. Code fixtures are checked by tests. A developer can bypass local hooks, so the same release checks run in continuous integration, the automated build on a push or pull request.

## Reusable action

The [composite action](../action.yml) runs the isolated Python checker on a UTF-8, four-line report inside the current workspace. It reads no API credential and needs Python 3.10+. The workflow in this repository uses its own checked-out action.

```yaml
- uses: ./
  with:
    report: examples/valid.report.txt
```

In a downstream project, reference the reviewed version of ClawKingAI/executor-protocol by its full commit identifier. Give the workflow read-only access. The action rejects files outside the working tree and files above 1 MiB. Keep report generation in a separate trusted step. No sample file can establish that a live agent follows the protocol.
