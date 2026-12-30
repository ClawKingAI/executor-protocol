"""Measure decoding, event parsing, text classification and comment generation."""
import json
import platform
import time

from .events import Events


def make(text):
    packet = {"choices": [{"index": 0, "delta": {"content": text}}]}
    return ("data: " + json.dumps(packet, separators=(",", ":")) + "\n\n").encode()


def measure():
    chunks = [make(text) for text in ("Count: 4. ", "Files checked. ", "No changes. ", "Evidence: 17 lines. ")]
    parser = Events("chat")
    timings = []
    for i in range(2200):
        chunk = chunks[i % len(chunks)]
        start = time.perf_counter_ns()
        frame = parser.push(chunk)
        duration = (time.perf_counter_ns() - start) / 1_000_000
        if not frame.startswith("data: "):
            raise ValueError("Unexpected frame")
        if i >= 200:
            timings.append(duration)
    parser.push(make("Great "))
    if not parser.push(make("question!")).startswith(": xp-flag "):
        raise ValueError("Missing flag")
    parser.push(b"data: [DONE]\n\n")
    parser.finish()
    timings.sort()
    return {"runtime": platform.python_version(), "events": len(timings), "unit": "ms/event",
            "median": timings[999], "p95": timings[1899], "max": timings[-1]}


if __name__ == "__main__":
    print(json.dumps(measure()))
