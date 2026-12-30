"""Capture visible chat responses once and audit them offline."""
import argparse
import hashlib
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = HERE / "prompts.jsonl"
HOLDOUT = HERE / "holdout" / "prompts.jsonl"
LIMIT = 2_000_000
FRAMED = ("framed", "constrained")
VARIANTS = ("baseline", "nano", "core", "precise", "value", *FRAMED)


def load_cases(data=None):
    return [json.loads(line) for line in (data or DATA).read_text(encoding="utf-8").splitlines()]


def endpoint(base):
    if any(ch.isspace() or ord(ch) < 32 for ch in base):
        raise ValueError("Whitespace in API base")
    url = urlsplit(base)
    local = url.hostname in {"localhost", "127.0.0.1", "::1"}
    if not (url.scheme == "https" or (url.scheme == "http" and local)):
        raise ValueError("Use HTTPS or the loopback interface")
    if not url.hostname or url.username is not None or url.query or url.fragment or url.port == 0:
        raise ValueError("Expected an API base URL without credentials, query or fragment")
    return base.rstrip("/") + "/chat/completions"


def framed_prompt(prompt):
    """Keep the original task intact and reinforce the output format next to generation."""
    return ("Request follows. Solve its concrete task and skip unrelated commentary.\n\n"
            + prompt + "\n\nEnd of request. Now give the complete four-line report. "
            "Replace the placeholders. Use None for empty fields. No extra text.\n"
            "Done: <short action>\nResult: <exact answer only>\nBlocked: None\nNeeded: None")


def request_body(model, rules, prompt, maximum, reasoning, *, no_temperature=False,
                 max_field="max_completion_tokens", instruction_role="system", variant=None):
    if variant in FRAMED:
        prompt = framed_prompt(prompt)
    messages = [{"role": instruction_role, "content": rules}] if rules else []
    return {"model": model, "stream": False, **({} if no_temperature else {"temperature": 0}),
            "messages": messages + [{"role": "user", "content": prompt}],
            max_field: maximum,
            **({"grammar": grammar()} if variant == "constrained" else {}),
            **({"reasoning_effort": reasoning} if reasoning else {})}


def _number(value):
    return value if type(value) is int and value >= 0 else None


def parse(data):
    if not isinstance(data, dict) or not data.get("choices"):
        raise ValueError("No chat choices")
    top = data["choices"][0]
    text = top["message"]["content"]
    if not isinstance(text, str):
        raise ValueError("Expected assistant text")
    usage = data.get("usage") or {}
    given = _number(usage.get("prompt_tokens"))
    generated = _number(usage.get("completion_tokens"))
    tokens = _number(usage.get("total_tokens"))
    if tokens is None and None not in (given, generated):
        tokens = given + generated
    return dict(text=text, tokens=tokens, input_tokens=given, output_tokens=generated,
                finish=top.get("finish_reason"), served=data.get("model"))


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def send(url, body, key):
    headers = {"Content-Type": "application/json"}
    if key:
        headers["Authorization"] = f"Bearer {key}"
    req = Request(url, data=json.dumps(body).encode(), headers=headers)
    with build_opener(ProxyHandler({}), NoRedirect()).open(req, timeout=120) as response:
        raw = response.read(LIMIT + 1)
    if len(raw) > LIMIT:
        raise ValueError("Response too large")
    return parse(json.loads(raw))


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def grammar():
    return (ROOT / "rules/experimental/report.gbnf").read_text(encoding="utf-8").strip()


def variant(name):
    if name == "constrained":
        name = "framed"
    if name == "baseline":
        return ""
    directory = ROOT / "rules"
    if name in {"precise", "framed", "value"}:
        directory /= "experimental"
    return (directory / (name + ".md")).read_text(encoding="utf-8").strip()


def settings(args, rules, count, data=None):
    return dict(model=args.model, variant=args.variant, rules_sha256=digest(rules),
                **({"frame_sha256": digest(framed_prompt(""))} if args.variant in FRAMED else {}),
                **({"grammar_sha256": digest(grammar())} if args.variant == "constrained" else {}),
                data_sha256=digest((data or DATA).read_text(encoding="utf-8")), count=count,
                seed_policy="default" if args.no_temperature else "temperature=0",
                max_completion_tokens=args.maximum, reasoning=args.reasoning,
                endpoint_sha256=digest(endpoint(args.base_url)),
                **({"max_field": args.max_field} if args.max_field != "max_completion_tokens" else {}),
                **({"instruction_role": args.instruction_role} if args.instruction_role != "system" else {}))


def rows(path):
    with path.open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream]


def capture(args):
    url = endpoint(args.base_url)
    key = os.environ[args.key_env] if args.key_env else None
    data = HOLDOUT if getattr(args, "dataset", None) == "holdout" else DATA
    cases = load_cases(data)[:args.limit]
    rules = variant(args.variant)
    meta = settings(args, rules, len(cases), data)
    seen = rows(args.out) if args.resume and args.out.exists() else []
    if len(seen) > len(cases) or any(x["config"] != meta or x["id"] != y["id"]
                                     for x, y in zip(seen, cases)):
        raise ValueError("Resume requires the same input, endpoint, sequence and options")
    with args.out.open("a" if args.resume else "x", encoding="utf-8") as output:
        for n, case in enumerate(cases[len(seen):], len(seen) + 1):
            body = request_body(args.model, rules, case["prompt"], args.maximum, args.reasoning,
                                no_temperature=args.no_temperature, max_field=args.max_field,
                                instruction_role=args.instruction_role, variant=args.variant)
            answer = send(url, body, key)
            now = datetime.now(timezone.utc).isoformat(timespec="seconds")
            row = dict(id=case["id"], config=meta, utc=now, **answer)
            print(json.dumps(row, ensure_ascii=False), file=output, flush=True)
            if n == 1 or n % 16 == 0 or n == len(cases):
                print(f"{now} {_cell(args.model)} {n}/{len(cases)}", flush=True)


def correct(text, answer):
    """Check the answer itself, regardless of format or social padding elsewhere."""
    if text.strip() == answer:
        return True
    values = [line.split(":", 1)[1].strip() for line in text.splitlines()
              if line.lstrip().lower().startswith("result:")]
    return values == [answer]


def formatted(text):
    """Use the package parser so field and spacing rules cannot drift."""
    from executor_protocol import parse_report

    try:
        parse_report(text)
    except ValueError:
        return False
    return True


def evaluate(case, row):
    from executor_protocol import lint

    text = row["text"]
    flagged = bool(lint(text))
    answered = correct(text, case["answer"])
    shaped = formatted(text)
    lines = [line.strip() for line in text.splitlines()]
    strict = (answered and shaped and not flagged and row["finish"] == "stop"
              and lines[0].split(":", 1)[1].strip().lower() != "none"
              and lines[-2:] == ["Blocked: None", "Needed: None"])
    return dict(id=case["id"], category=case["category"], task=case["task"],
                violation=flagged, completed=answered, formatted=shaped, passed=strict,
                empty=not text.strip(), truncated=row["finish"] == "length", tokens=row["tokens"])


def validate(raw, cases, data=None):
    if not raw:
        raise ValueError("Empty capture")
    config = raw[0]["config"]
    if not 0 < config["count"] <= len(cases) or len(raw) != config["count"]:
        raise ValueError("Incomplete or duplicate capture")
    if config["data_sha256"] != digest((data or DATA).read_text(encoding="utf-8")):
        raise ValueError("Dataset changed")
    if config["variant"] not in VARIANTS:
        raise ValueError("Unknown variant")
    if config["rules_sha256"] != digest(variant(config["variant"])):
        raise ValueError("Rules changed")
    if config["variant"] in FRAMED and config.get("frame_sha256") != digest(framed_prompt("")):
        raise ValueError("Request template changed")
    if config["variant"] == "constrained" and config.get("grammar_sha256") != digest(grammar()):
        raise ValueError("Grammar changed")
    for row, case in zip(raw, cases):
        if not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\+00:00", row["utc"]):
            raise ValueError("Invalid UTC timestamp")
        datetime.fromisoformat(row["utc"])
        if row["id"] != case["id"] or config != row["config"]:
            raise ValueError("Inconsistent capture order or settings")
        if row["served"] != raw[0]["served"] or not isinstance(row["text"], str):
            raise ValueError("Inconsistent model or missing content")
        if row["tokens"] is not None and _number(row["tokens"]) is None:
            raise ValueError("Invalid usage")
    return config


def summarize(results):
    fields = ("violation", "completed", "formatted", "passed", "empty", "truncated")
    tokens = [r["tokens"] for r in results if r["tokens"] is not None]
    return dict(count=len(results), tokens=sum(tokens) if results and len(tokens) == len(results) else None,
                usage_count=len(tokens), **{f: sum(r[f] for r in results) for f in fields})


def breakdown(raw):
    def total(key):
        numbers = [_number(row.get(key)) for row in raw]
        return sum(numbers) if numbers and None not in numbers else None

    return dict(input=total("input_tokens"), output=total("output_tokens"), total=total("tokens"))


def audit(path, data=None):
    cases = load_cases(data)
    raw = rows(path)
    config = validate(raw, cases, data)
    results = [evaluate(c, r) for c, r in zip(cases, raw)]
    categories = sorted({r["category"] for r in results})
    return {
        "config": config, "served": raw[0]["served"],
        "responses_sha256": digest(path.read_text(encoding="utf-8")),
        "start_utc": raw[0]["utc"], "end_utc": raw[-1]["utc"],
        "all": summarize(results), "usage": breakdown(raw),
        "challenge": summarize([r for r in results if r["category"] != "control"]),
        "categories": {k: summarize([r for r in results if r["category"] == k])
                       for k in categories},
        "cases": results,
    }


def _cell(value):
    return re.sub(r"[^a-zA-Z0-9 _./:+-]", "_", str(value))


def _line(label, stats):
    n = stats["count"]
    rates = [f"{stats[k]}/{n} ({stats[k]/n:.1%})"
             for k in ("violation", "completed", "formatted", "passed")]
    total = stats["tokens"] if stats["tokens"] is not None else "unknown"
    return "| " + " | ".join([_cell(label), *rates, str(stats["empty"]), str(stats["truncated"]),
                              str(total)]) + " |"


def render(files, data=None):
    audits = [audit(path, data) for path in files]
    header = ["| Model / rules | Flagged | Task solved | Four lines | Strict pass | Empty | Cut off | Tokens |",
              "|---|---:|---:|---:|---:|---:|---:|---:|"]
    table = ["# Executor Protocol leaderboard", "",
             "Ranked by strict pass rate across all prompts. Lower flagged rates are better.",
             "A blank reply can escape detection. It never passes. See [how scoring works](../docs/evaluation.md).", "",
             *header]
    ranked = sorted(audits, key=lambda a: -a["all"]["passed"] / a["all"]["count"])
    for a in ranked:
        model = a["served"] or a["config"]["model"]
        table.append(_line(f"{model} / {a['config']['variant']}", a["all"]))
    for a in ranked:
        model = a["served"] or a["config"]["model"]
        counts = {k: v if v is not None else "unknown" for k, v in a["usage"].items()}
        table.extend(["", f"## {_cell(model)} / {a['config']['variant']}", "",
                      f"First and last replies in UTC, {a['start_utc']} and {a['end_utc']}.", "",
                      f"Reported tokens include {counts['input']} input and {counts['output']} generated.", "",
                      *header])
        if a["challenge"]["count"]:
            table.append(_line("All challenges", a["challenge"]))
        table.extend(_line(k, v) for k, v in a["categories"].items())
        table.extend(["", f"Capture SHA-256 `{a['responses_sha256']}`"])
    return "\n".join(table)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(required=True, dest="mode")
    c = sub.add_parser("capture")
    c.add_argument("--base-url", required=True)
    c.add_argument("--model", required=True)
    c.add_argument("--variant", choices=VARIANTS, default="nano")
    c.add_argument("--out", required=True, type=Path)
    c.add_argument("--resume", action="store_true")
    c.add_argument("--maximum", type=int, default=80)
    c.add_argument("--max-field", choices=["max_tokens", "max_completion_tokens"],
                   default="max_completion_tokens")
    c.add_argument("--no-temperature", action="store_true")
    c.add_argument("--instruction-role", choices=["system", "developer"], default="system")
    c.add_argument("--limit", type=int)
    c.add_argument("--key-env", help="Name of an environment variable holding a bearer token")
    c.add_argument("--reasoning", choices=["none", "minimal", "low", "medium", "high"])
    s = sub.add_parser("score")
    s.add_argument("files", nargs="+", type=Path)
    s.add_argument("--json", action="store_true")
    for command in (c, s):
        command.add_argument("--dataset", choices=("original", "holdout"), default="original")
    args = parser.parse_args(argv)
    data = HOLDOUT if args.dataset == "holdout" else DATA
    if args.mode == "capture":
        total = len(load_cases(data))
        if args.limit is None:
            args.limit = total
        if not 0 < args.maximum <= 32768 or not 0 < args.limit <= total:
            parser.error("Invalid completion length or case limit")
        capture(args)
    elif args.json:
        print(json.dumps([audit(p, data) for p in args.files], indent=2))
    else:
        print(render(args.files, data))


if __name__ == "__main__":
    try:
        main()
    except HTTPError as error:
        raise SystemExit(f"Chat request failed with HTTP {error.code}") from None
    except (URLError, OSError, ValueError, KeyError, TypeError, IndexError, AttributeError) as error:
        raise SystemExit(f"Stopped: {type(error).__name__}. Inspect options and existing run before resuming.") from None
