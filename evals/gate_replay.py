"""Send recorded answers through the actual command in a separate process."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from . import benchmark as b


def attempt(row, answer):
    if row["finish"] != "stop":
        return "interrupted"
    result = subprocess.run([b.ROOT / "xp", "enforce"], input=row["text"].encode(),
                            capture_output=True, timeout=20, cwd=b.ROOT)
    if result.returncode == 1 and not result.stdout:
        return "withheld"
    if result.returncode != 0 or not result.stdout:
        raise RuntimeError("Unexpected checker result or leaked bytes")
    text = result.stdout.decode()
    if text != row["text"].replace("\r\n","\n").removesuffix("\n") + "\n":
        raise RuntimeError("Unexpected report substitution")
    exact = b.correct(text, answer)
    with TemporaryDirectory() as directory:
        verified = Path(directory)/"answer.txt"
        verified.write_text(answer+"\n", encoding="utf-8")
        checked = subprocess.run([b.ROOT/"xp","enforce","--expect-result",verified],
                                 input=row["text"].encode(),capture_output=True,
                                 timeout=20,cwd=b.ROOT)
    if (checked.returncode,checked.stdout) != ((0,result.stdout) if exact else (1,b"")):
        raise RuntimeError("Independent answer and observed output disagree")
    return "exact" if exact else "miss"


def measure(file, pool):
    cases = b.load_cases()
    raw = b.rows(file)
    config = b.validate(raw, cases)
    counts = Counter(pool.map(attempt, raw, [c["answer"] for c in cases]))
    if sum(counts.values()) != len(cases):
        raise ValueError("Full runs required")
    return (b._cell(config["model"]),config["variant"],counts)


def render():
    lines = [
        "# What would reach the operator?",
        "",
        "A host discards any answer missing a normal stop. The remaining replies pass through",
        "the actual `./xp enforce` command. Every withholding must return exit 1 and zero",
        "report bytes. Accepted text must match the candidate apart from line endings.",
        "",
        "| Model | Rules | Stopped early | Withheld | Released on format and wording | Released after exact check | Additional holds |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    with ThreadPoolExecutor(max_workers=4) as pool:
        for file in sorted((b.HERE/"runs").glob("*.jsonl")):
            model,variant,c = measure(file,pool)
            lines.append(f"| {model} | {variant} | {c['interrupted']} | {c['withheld']} | "
                         f"{c['exact']+c['miss']} | {c['exact']} | {c['miss']} |")
    lines.extend([
        "",
        "Each row covers 224 recorded requests. The last two columns divide the initial releases by the second check.",
        "The independent [answer key](prompts.jsonl) supplies the host value for a second pass through",
        "`./xp enforce --expect-result`. The run stops if the second pass releases a mismatch.",
        "A nonexact Result includes extra explanation as well as a wrong value. This check",
        "cannot grade every statement in Done. A language and format check alone leaves",
        "task errors. Enforce a [trusted record](../docs/enforcement.md) for consequential claims.",
        "",
        "Reproduce from the checkout with `python3 -m evals.gate_replay`. No inference or network access is needed.",
    ])
    return "\n".join(lines)


if __name__ == "__main__":
    print(render())
