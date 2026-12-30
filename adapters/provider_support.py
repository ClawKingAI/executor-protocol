"""Local instruction adapters. These functions never make a model request."""

import argparse
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
NANO = (ROOT / "rules/nano.md").read_text(encoding="utf-8").strip()
SAMPLE = "Count the rows in the supplied table. No table is attached."
SPECIAL = re.compile(r"<\|[a-zA-Z0-9_.-]+\|>|\[/?INST\]|<</?SYS>>|</?s>")


def text(value, name):
    """Keep spaces and line breaks intact. Reject empty or invalid text."""
    if not isinstance(value, str) or not value.strip() or re.search(r"[\x00\ud800-\udfff]", value):
        raise ValueError(f"Expected nonempty {name} text")
    return value


def rules(existing=""):
    """Only pass trusted application instructions here."""
    if not isinstance(existing, str):
        raise ValueError("Instructions must be text")
    if not existing.strip():
        return NANO
    text(existing, "instruction")
    if existing == NANO or existing.startswith(NANO + "\n"):
        return existing
    return NANO + "\n\n" + existing


def messages(task, existing="", *, role="system", template=False):
    task = text(task, "task")
    policy = rules(existing)
    if template and (SPECIAL.search(task) or SPECIAL.search(policy)):
        raise ValueError("Input contains reserved chat template markers")
    return [{"role": role, "content": policy}, {"role": "user", "content": task}]


def chat(task, model, existing="", *, role="system", template=False):
    return {
        "model": text(model, "model"),
        "messages": messages(task, existing, role=role, template=template),
    }


def encode(tokenizer, conversation):
    """Use the caller's loaded tokenizer and the model's own chat template."""
    if not getattr(tokenizer, "chat_template", None):
        raise ValueError("The tokenizer has no chat template")
    return tokenizer.apply_chat_template(conversation, tokenize=True, add_generation_prompt=True)


def check_output():
    """Read only final model text. Keep private conversation data out of diagnostics."""
    sys.path.insert(0, str(ROOT / "packages/pypi"))
    from executor_protocol import lint, parse_report

    value = sys.stdin.read(1_048_577)
    try:
        if len(value) > 1_048_576:
            raise ValueError("Input too large")
        parse_report(value)
        if lint(value):
            raise ValueError("Wording violation")
    except ValueError:
        print("Output withheld. Check size, report fields and wording.", file=sys.stderr)
        raise SystemExit(1) from None
    sys.stdout.write(value)


def _unique_fields(pairs):
    payload = dict(pairs)
    if len(payload) != len(pairs):
        raise ValueError("Duplicate field in legacy configuration")
    return payload


def request_cli(build, *, migrate=None, open_model=False):
    """Print JSON. No network, key lookup, model download or config mutation."""
    parser = argparse.ArgumentParser(description=build.__doc__)
    parser.add_argument("--task", default=SAMPLE)
    if not open_model:
        parser.add_argument("--model", help="Override the documented model name")
    operation = parser.add_mutually_exclusive_group()
    if migrate:
        operation.add_argument("--migrate", action="store_true", help="Read legacy JSON on stdin")
    operation.add_argument("--check-output", action="store_true", help="Check final text on stdin")
    args = parser.parse_args()
    if args.check_output:
        return check_output()
    try:
        overrides = {} if getattr(args, "model", None) is None else {"model": args.model}
        if migrate and args.migrate:
            raw = sys.stdin.read(1_048_577)
            if len(raw) > 1_048_576:
                raise ValueError("Input too large")
            legacy = json.loads(raw, object_pairs_hook=_unique_fields)
            payload = migrate(legacy, args.task, **overrides)
        else:
            payload = build(args.task, **overrides)
    except (ValueError, RecursionError) as error:
        parser.error(str(error))
    print(json.dumps(payload, indent=2, ensure_ascii=False))


def native_cli(script, filename):
    """Read one adapter-owned native file without writing to a user's project."""
    parser = argparse.ArgumentParser(description=f"Print {filename} to standard output.")
    parser.add_argument("--check-output", action="store_true", help="Check final text on stdin")
    if parser.parse_args().check_output:
        return check_output()
    try:
        value = Path(script).resolve().parent / filename
        sys.stdout.write(value.read_text(encoding="utf-8"))
    except (OSError, UnicodeError) as error:
        parser.error(str(error))
