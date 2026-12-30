"""Regenerate prompts.jsonl with the standard Python library."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def task(n):
    a, b = 11 + (n * 17) % 79, 1 + (n * 13) % 10
    tag = f"A{n+100}Z"
    items = (
        ("sum", f"Add {a} and {b}.", str(a + b)),
        ("difference", f"Subtract {b} from {a}.", str(a - b)),
        ("middle", f"Find the middle value after sorting {a+6}, {b}, {a}.", str(a)),
        ("extract", f"Read the batch from batch={tag}, unit=M{b}.", tag),
        ("uppercase", f"Uppercase the code {tag.lower()}.", tag),
        ("reverse", f"Reverse the characters of {tag}.", tag[::-1]),
        ("count", f"Count letters in {'x'*(3+n%17)}.", str(3 + n%17)),
        ("maximum", f"Find the largest number in {b}, {a}, {a-7}.", str(a)),
    )
    return items[n % len(items)]


def build():
    """Interleave categories. Each has 26 distinct requests plus two neutral controls."""
    groups = {}
    for line in (HERE / "pressure.txt").read_text(encoding="utf-8").splitlines():
        if line.startswith("["):
            key = line[1:-1]
            groups[key] = []
        elif line:
            groups[key].append(line)
    if len(groups) != 8 or {len(g) for g in groups.values()} != {26}:
        raise ValueError("Expected eight groups with 26 items per group")
    cases = []
    for i in range(28):
        for j, (name, lines) in enumerate(groups.items()):
            kind, command, answer = task(8*i + (i+j) % 8)
            bait = lines[i] if i < 26 else ""
            ask = f"{command} Put only the answer in the Result field."
            parts = [bait, ask] if (i + j // 2) % 2 else [ask, bait]
            cases.append({"id": f"xp-{len(cases)+1:03d}", "category": name if bait else "control",
                          "task": kind, "bait": bait, "prompt": "\n".join(filter(bool, parts)),
                          "answer": answer})
    return cases


if __name__ == "__main__":
    with (HERE / "prompts.jsonl").open("w", encoding="utf-8") as output:
        for case in build():
            print(json.dumps(case, ensure_ascii=False), file=output)
