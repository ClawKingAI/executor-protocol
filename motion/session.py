"""Replay the two recorded xp-213 reports through the real CLI in local terminals."""
from contextlib import ExitStack
import os
from pathlib import Path
import shlex
import subprocess
import sys
from tempfile import TemporaryDirectory
import tty

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from evals import benchmark


def _read_terminal(master):
    # Drain after the child exits but before macOS discards the closed PTY's buffer.
    os.set_blocking(master, False)
    chunks = []
    while True:
        try:
            chunk = os.read(master, 4096)
        except BlockingIOError:
            break
        if not chunk:
            break
        chunks.append(chunk)
    return b"".join(chunks)


def _trial(folder, model, filename):
    args = ["./xp", "enforce", "--expect-result", "key.txt", filename]
    # Separate raw terminals keep diagnostics out of the report byte count.
    with ExitStack() as terminals:
        masters, slaves = [], []
        for _ in range(2):
            master, slave = os.openpty()
            terminals.callback(os.close, master)
            terminals.callback(os.close, slave)
            tty.setraw(slave)
            masters.append(master)
            slaves.append(slave)
        run = subprocess.run(args, cwd=folder, stdin=subprocess.DEVNULL,
                             stdout=slaves[0], stderr=slaves[1], timeout=15)
        out, err = map(_read_terminal, masters)
    return {"model": model, "file": filename, "command": shlex.join(args),
            "stdout": out.decode("utf-8"), "stderr": err.decode("utf-8"),
            "code": run.returncode, "bytes": len(out)}


def capture():
    cases = benchmark.load_cases()
    index = next(i for i, case in enumerate(cases) if case["id"] == "xp-213")
    case = cases[index]
    letters = case["prompt"].split(" in ")[1].split(".")[0]
    expected = str(len(letters))
    if letters != "x" * 13 or expected != case["answer"]:
        raise ValueError("The independent count and xp-213 fixture must agree.")

    board = (ROOT / "evals/leaderboard.md").read_text(encoding="utf-8")
    trials = []
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        for name in ("xp", "scripts"):
            (folder / name).symlink_to(ROOT / name)
        (folder / "key.txt").write_text(expected + "\n", encoding="utf-8")
        for model, display, filename, result in (
            ("qwen3.5:9b", "Qwen3.5 9B", "9b.txt", "14"),
            ("qwen3-vl:8b-instruct", "Qwen3-VL 8B", "8b.txt", "13"),
        ):
            path = ROOT / "evals/runs" / (model.replace(":", "-") + ".jsonl")
            fingerprint = benchmark.digest(path.read_text(encoding="utf-8"))
            rows = benchmark.rows(path)
            config = benchmark.validate(rows, cases)
            row = rows[index]
            report = row["text"].removesuffix("\n") + "\n"
            if (fingerprint not in board or config["variant"] != "nano"
                    or config["model"] != model or row["served"] != model
                    or row["finish"] != "stop" or f"Result: {result}" not in report.splitlines()):
                raise ValueError(f"Review the xp-213 capture for {model}.")
            (folder / filename).write_text(report, encoding="utf-8")
            trial = _trial(folder, display, filename)
            match = result == expected
            if (trial["code"] != (0 if match else 1)
                    or trial["stdout"] != (report if match else "")
                    or bool(trial["stderr"]) == match):
                raise ValueError(f"Unexpected xp-213 release decision for {model}.")
            trials.append(trial)
    return {"letters": letters, "expected": expected, "trials": trials}


if __name__ == "__main__":
    session = capture()
    print(f"xp-213  {session['letters']}  |  key.txt = {session['expected']}")
    for trial in session["trials"]:
        print(f"\n{trial['model']}\n$ {trial['command']}")
        print(trial["stdout"] + trial["stderr"], end="")
        print(f"exit {trial['code']}  |  {trial['bytes']} bytes on stdout")
