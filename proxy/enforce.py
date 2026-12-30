"""Release one checked text report. All other provider data stays server-side."""
import json
from executor_protocol import lint, parse_report

STREAM_ERROR = "XP_MODE=enforce requires stream=false so the full reply can be checked"
REQUEST_ERROR = "XP_MODE=enforce accepts one text-only request without tools"
REPLY_ERROR = "Provider output withheld. Expected one complete four-line report passing language checks."
FIELDS = {"model", "stream", "temperature", "top_p", "seed", "n", "reasoning_effort"}
ROUTE_FIELDS = {
    "chat": {"messages", "max_tokens", "max_completion_tokens"},
    "responses": {"input", "instructions", "max_output_tokens", "reasoning"},
}
UNSAFE = {"arguments", "function_call", "tool_call", "tool_call_id", "refusal", "incomplete_details",
          "audio", "error", "action", "function", "output_text", "delta"}
LISTS = {"tool_calls", "tools", "functions", "annotations"}


def _require(condition):
    if not condition:
        raise ValueError("Rejected text envelope")


def decode(raw):
    def unique(pairs):
        obj = dict(pairs)
        _require(len(obj) == len(pairs))
        return obj

    def invalid_number(_):
        raise ValueError("Invalid JSON number")

    return json.loads(raw, object_pairs_hook=unique, parse_constant=invalid_number)


def request_error(data, mode):
    if data.get("stream"):
        return STREAM_ERROR
    if (set(data) - FIELDS - ROUTE_FIELDS[mode] or type(data.get("n", 1)) is not int or data.get("n", 1) != 1
            or not isinstance(data.get("model"), str) or not data["model"].strip()):
        return REQUEST_ERROR
    thinking = data.get("reasoning", {})
    if (not isinstance(thinking, dict) or set(thinking) - {"effort"}
            or not isinstance(thinking.get("effort", ""), str)):
        return REQUEST_ERROR
    if any(isinstance(value, (dict, list)) for key, value in data.items() if key not in ("messages", "input", "reasoning")):
        return REQUEST_ERROR
    messages = data["messages"] if mode == "chat" else data["input"]
    if isinstance(messages, str):
        return None if messages.strip() else REQUEST_ERROR
    if not messages:
        return REQUEST_ERROR
    for message in messages:
        if (not isinstance(message, dict) or set(message) != {"role", "content"}
                or message["role"] not in ("user", "system", "developer", "assistant")
                or not isinstance(message["content"], str)):
            return REQUEST_ERROR
    return None


def _plain(obj):
    _require(isinstance(obj, dict))
    _require(all(obj.get(k) is None for k in UNSAFE))
    _require(all(obj.get(k) in (None, []) for k in LISTS))
    _require(obj.get("status", "completed") == "completed")
    return obj


def _one(items):
    _require(isinstance(items, list) and len(items) == 1)
    return _plain(items[0])


def _checked(text, credentials):
    _require(isinstance(text, str))
    _require(not any(key and key in text for key in credentials))
    text.encode("utf-8")
    parse_report(text)
    _require(not lint(text))
    return text


def release(data, mode, credentials=()):
    _plain(data)
    _require("content" not in data and "message" not in data)
    if mode == "chat":
        _require(data.get("object", "chat.completion") == "chat.completion" and "output" not in data)
        choice = _one(data.get("choices"))
        _require(type(choice.get("index")) is int and choice["index"] == 0 and choice.get("finish_reason") == "stop")
        msg = _plain(choice.get("message"))
        _require(msg.get("role") == "assistant")
        message = {"role": "assistant", "content": _checked(msg.get("content"), credentials)}
        return {"object": "chat.completion", "choices": [{"index": 0, "finish_reason": "stop", "message": message}]}
    _require(data.get("object", "response") == "response" and "choices" not in data and data.get("status") == "completed")
    item = _one(data.get("output"))
    _require(item.get("type") == "message" and item.get("role") == "assistant" and item.get("status") == "completed")
    part = _one(item.get("content"))
    _require(part.get("type") == "output_text")
    content = {"type": "output_text", "text": _checked(part.get("text"), credentials), "annotations": []}
    output = {"type": "message", "status": "completed", "role": "assistant", "content": [content]}
    return {"object": "response", "status": "completed", "output": [output]}
