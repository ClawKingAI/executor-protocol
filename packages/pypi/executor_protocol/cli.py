"""Command line interface for a checkout or installed distribution."""
from pathlib import Path
from contextlib import nullcontext
import os
import stat
import argparse
import json
import sys
from . import lint, parse_report, filter_output, inject, NANO
from .counting import counts, table


def self_test():
    cases = ["I'm excited","Me encantaría","Fico feliz","Je suis ravi",
             "Ich freue mich","好问题","أنا سعيد","मुझे खुशी है","I dread deletion"]
    for example in cases:
        if not lint(example):
            raise ValueError("Policy self-test failed")
        parse_report(filter_output(example))
    if lint("Read 3 rows") or inject([])[0]["content"] != NANO:
        raise ValueError("Control or injection failed")
    print("PASS 8 languages, classifier, safe report, neutral control and injection")
    return 0


def lint_files(paths, strict):
    code=0
    for name in paths or ["-"]:
        data=sys.stdin.read() if name=="-" else Path(name).read_text(encoding="utf-8")
        findings=lint(data)
        if strict:
            try:
                parse_report(data)
            except ValueError:
                findings.append({"id":"report.shape"})
        print(json.dumps({"file":name,"findings":findings},ensure_ascii=False))
        code=max(code,int(bool(findings)))
    return code


def _bounded(source):
    limit = 1_048_576
    raw = source.read(limit + 1)
    if len(raw) > limit:
        raise ValueError("size")
    return raw.decode("utf-8").replace("\r\n", "\n")


def _read_pair(candidate, reference):
    source = nullcontext(sys.stdin.buffer) if candidate == "-" else open(candidate, "rb")
    with source as data:
        if reference is None:
            return _bounded(data), None
        if not reference.strip() or reference == "-":
            raise OSError("Missing reference")
        flags = os.O_RDONLY | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_BINARY", 0)
        with os.fdopen(os.open(reference, flags), "rb") as trusted:
            meta = os.fstat(trusted.fileno())
            if not stat.S_ISREG(meta.st_mode) or os.path.samestat(meta, os.fstat(data.fileno())):
                raise OSError("A distinct regular host file is required")
            return _bounded(data), _bounded(trusted)


def enforce(args):
    """Write a complete accepted report only. Keep diagnostics off the delivery channel."""
    from .authority import parse_high_stakes, Stop
    if args.high_stakes and not args.expect:
        print("xp: supply --expect with an independent host file", file=sys.stderr)
        return 2
    try:
        reference = args.expect if args.expect is not None else args.expect_result
        text, expected = _read_pair(args.file, reference)
        fields = parse_report(text)
        if args.high_stakes:
            parse_high_stakes(text)
        hits = lint(text)
        if hits:
            print("xp: withheld by " + hits[0]["id"], file=sys.stderr)
            return 1
        if args.expect_result is not None and fields["Result"] != expected.removesuffix("\n"):
            print("xp: withheld on result mismatch", file=sys.stderr)
            return 1
        if args.expect is not None and fields != parse_report(expected):
            print("xp: withheld on host record mismatch", file=sys.stderr)
            return 1
    except (ValueError, Stop):
        print("xp: withheld malformed, oversized or inconsistent report", file=sys.stderr)
        return 1
    except OSError:
        print("xp: unreadable report or missing, unreadable or non-independent host file", file=sys.stderr)
        return 2
    sys.stdout.buffer.write((text.removesuffix("\n") + "\n").encode("utf-8"))
    return 0


def main(argv=None):
    parser=argparse.ArgumentParser(prog="xp")
    sub=parser.add_subparsers(dest="cmd",required=True)
    check=sub.add_parser("lint",help="Read UTF-8 files or standard input")
    check.add_argument("files",nargs="*")
    check.add_argument("--report",action="store_true",help="Require four report lines")
    guard=sub.add_parser("enforce",help="Release only a complete passing report")
    guard.add_argument("file",nargs="?",default="-")
    comparison=guard.add_mutually_exclusive_group()
    comparison.add_argument("--expect-result",help="Require the exact one-line result in a host file")
    comparison.add_argument("--expect",help="Compare against a separate trusted host report")
    guard.add_argument("--high-stakes",action="store_true",help="Require host record and explicit uncertainty")
    sub.add_parser("test",help="Check the installed language policy and injection")
    count=sub.add_parser("count",help="Measure rule texts with optional count dependencies")
    count.add_argument("--json",action="store_true")
    args=parser.parse_args(argv)
    try:
        if args.cmd=="test":
            return self_test()
        if args.cmd=="enforce":
            return enforce(args)
        if args.cmd=="lint":
            return lint_files(args.files,args.report)
        results=counts()
        print(json.dumps(results) if args.json else table(results))
        return int(any(max(v.values()) > {"core":300,"nano":80}.get(k,300)
                       for k,v in results.items()))
    except (ValueError, OSError, ImportError) as error:
        print(f"xp: {error}",file=sys.stderr)
        return 2
