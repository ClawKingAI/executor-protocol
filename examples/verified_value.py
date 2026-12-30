"""Compare a model's candidate with an independent host answer before release."""
import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "packages/pypi")]
from evals import benchmark
from executor_protocol import lint, parse_report, report


def _line(text):
    if not isinstance(text, str):
        return None
    value = text[:-2] if text.endswith("\r\n") else text.removesuffix("\n")
    if not value or value != value.strip() or not value.isprintable():
        return None
    return value


def verified_report(text: str, finish: str, expected: str) -> str | None:
    """Withhold unless a completed candidate matches a separate trusted value."""
    if finish != "stop":
        return None
    value = _line(text)
    if value is None or value.casefold() == "unverified" or value != _line(expected) or lint(value):
        return None
    return report("Compared the candidate with the independent answer", value, "None", "None")


def checked(task, expected, primary, fallback=None) -> str | None:
    """Check a four-line candidate. At most two read-only calls, each given just the task."""
    for model in (primary, fallback):
        if model is None:
            break
        text, finish = model(task)
        if finish != "stop":
            continue
        try:
            fields = parse_report(text)
        except ValueError:
            continue
        if (fields["Done"].casefold() == "none" or lint(text)
                or fields["Blocked"] != "None" or fields["Needed"] != "None"):
            continue
        # Only the result has an independent check. Never forward an unverified action claim.
        result = verified_report(fields["Result"], finish, expected)
        if result is not None:
            return result
    return None


def solve(task, expected, primary, fallback=None) -> str | None:
    """Each model receives only (rules, original task) and returns (text, finish)."""
    rules = (ROOT / "rules/experimental/value.md").read_text(encoding="utf-8").strip()
    text, finish = primary(rules, task)
    result = verified_report(text, finish, expected)
    if result is None and fallback is not None:
        text, finish = fallback(rules, task)
        result = verified_report(text, finish, expected)
    return result


def local_model(name, port=18542):
    """Connect to a named model on a local llama.cpp server with grammar support."""
    url = benchmark.endpoint(f"http://127.0.0.1:{port}/v1")
    rules = benchmark.variant("constrained")

    def respond(task):
        body = benchmark.request_body(name, rules, task, 80, None, variant="constrained")
        reply = benchmark.send(url, body, None)
        if reply["served"] != name:
            raise ValueError("Unexpected model alias")
        return reply["text"], reply["finish"]

    return respond


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", help="Use the local server on port 18542 instead of offline samples")
    args = parser.parse_args()
    start, shipped = 24, 3
    task = (f"Inventory starts at {start} units. After shipping {shipped}, how many remain? "
            "Give a number. Put the value alone in Result.")
    expected = str(start - shipped)
    if args.model:
        output = checked(task, expected, local_model(args.model))
    else:
        # Offline stand-ins for an incorrect first reply and a correct second reply.
        output = checked(task, expected,
                         lambda task: (report("Subtracted", "27", "None", "None"), "stop"),
                         lambda task: (report("Subtracted", "21", "None", "None"), "stop"))
    if output is None:
        raise SystemExit(1)
    print(output)
