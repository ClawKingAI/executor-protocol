"""Report a local warning without triggering another model turn."""

import json
import sys

MAX_EVENT = 2_097_152


def inspect_event(raw):
    if len(raw) > MAX_EVENT:
        return {"systemMessage": "Report check unavailable. Event exceeds the size limit."}
    try:
        from executor_protocol import lint, parse_report
    except ImportError:
        return {"systemMessage": "Report check unavailable. Install the Python package."}
    try:
        event = json.loads(raw)
        value = event.get("last_assistant_message") if isinstance(event, dict) else None
        if not isinstance(value, str):
            raise ValueError("Expected final text")
        parse_report(value)
        if lint(value):
            raise ValueError("Wording violation")
    except (ValueError, RecursionError):
        return {"systemMessage": "Check the final response. Expected four fields and factual wording."}
    return {}


if __name__ == "__main__":
    print(json.dumps(inspect_event(sys.stdin.read(MAX_EVENT + 1))))
