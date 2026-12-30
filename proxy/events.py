"""Inspect assistant text without rewriting provider events."""
import codecs
import json

from executor_protocol import lint

MAX_RESPONSE = 8 * 1024 * 1024
MAX_EVENT = 262144
WINDOW = 256


def _index(number):
    if type(number) is not int or not 0 <= number < 2**53:
        raise ValueError("Invalid output index")
    return number


def _chat_parts(data, streaming):
    for i, choice in enumerate(data.get("choices") or []):
        message = choice.get("delta" if streaming else "message") or {}
        key = _index(choice.get("index", i))
        for field in ("content", "refusal"):
            text = message.get(field)
            if isinstance(text, str) and text:
                yield f"{key}.{field}", text


def _response_parts(data):
    """Join the visible text in array order within each output message."""
    for i, item in enumerate(data.get("output") or []):
        if item.get("type") != "message":
            continue
        groups = {}
        last = {}
        for j, part in enumerate(item.get("content") or []):
            field = {"output_text": "text", "refusal": "refusal"}.get(part.get("type"))
            if field and isinstance(part.get(field), str) and part[field]:
                groups.setdefault(field, []).append(part[field])
                last[field] = j
        for field, texts in groups.items():
            yield (i, last[field], field), "".join(texts)


def scan_body(data, mode):
    parts = _chat_parts(data, False) if mode == "chat" else _response_parts(data)
    inspected = False
    for _, text in parts:
        if lint(text):
            return "flagged"
        inspected = True
    return "clear" if inspected else "uninspected"


class _Responses:
    """Keep only the beginning and end of each part for out-of-order deltas."""

    def __init__(self):
        self.groups = {}
        self.alerted = set()
        self.count = 0

    def _check(self, i, j, field, text):
        channel = (i, field)
        if channel in self.alerted or not lint(text):
            return ""
        if len(self.alerted) >= 256:
            raise ValueError("Too many text channels")
        self.alerted.add(channel)
        return f": xp-flag {i}.{j}.{field}\n"

    def _append(self, i, j, field, text):
        channel = (i, field)
        if channel in self.alerted:
            return ""
        group = self.groups.setdefault(channel, {})
        if j not in group:
            if self.count >= 256:
                raise ValueError("Too many content parts")
            self.count += 1
        head, tail = group.get(j, ("", ""))
        before = after = ""
        for k in sorted(group):
            if k < j:
                before = (before + group[k][1])[-WINDOW:]
            elif k > j:
                after = (after + group[k][0])[:WINDOW]
                if len(after) == WINDOW:
                    break
        group[j] = ((head + text[:WINDOW])[:WINDOW], (tail + text[-WINDOW:])[-WINDOW:])
        return self._check(i, j, field, (before + tail)[-WINDOW:] + text + after)

    def inspect(self, data):
        kind = data.get("type")
        if kind in ("response.completed", "response.incomplete", "response.failed"):
            # Check the whole snapshot from scratch. Appending it would duplicate the deltas.
            parts = _response_parts(data.get("response") or {})
            return "".join(self._check(*key, text) for key, text in parts)
        fields = {"response.output_text.delta": "text", "response.refusal.delta": "refusal"}
        field = fields.get(kind)
        if not field or not isinstance(data.get("delta"), str) or not data["delta"]:
            return ""
        i = _index(data.get("output_index", 0))
        j = _index(data.get("content_index", 0))
        return self._append(i, j, field, data["delta"])


class Events:
    """One bounded incremental UTF-8 decoder and independent tails per request."""

    def __init__(self, mode):
        self.mode = mode
        self.decoder = codecs.getincrementaldecoder("utf-8-sig")()
        self.pending = ""
        self.after_cr = False
        self.finished = False
        self.size = 0
        self.tails = {}
        self.responses = _Responses() if mode == "responses" else None

    def _flag(self, key, text):
        tail = self.tails.get(key, "")
        if tail is None:
            return ""
        if key not in self.tails and len(self.tails) >= 256:
            raise ValueError("Too many text channels")
        combined = tail + text
        flagged = bool(lint(combined))
        self.tails[key] = None if flagged else combined[-WINDOW:]
        return f": xp-flag {key}\n" if flagged else ""

    def _inspect(self, frame):
        values = [line[5:].removeprefix(" ") for line in frame.split("\n")
                  if line.startswith("data:") or line == "data"]
        if not values:
            return ""
        payload = "\n".join(values)
        if payload.strip() == "[DONE]":
            if self.mode == "chat":
                self.finished = True
            return ""
        data = json.loads(payload)
        if not isinstance(data, dict):
            raise ValueError("Expected a provider event object")
        terminal = ("response.completed", "response.failed", "response.incomplete")
        if data.get("error") or data.get("type") == "error" or (
                self.mode == "responses" and data.get("type") in terminal):
            self.finished = True
        if self.responses is not None:
            return self.responses.inspect(data)
        return "".join(self._flag(key, text) for key, text in _chat_parts(data, True))

    def push(self, chunk):
        self.size += len(chunk)
        if self.size > MAX_RESPONSE:
            raise ValueError("Response too large")
        text = self.decoder.decode(chunk)
        if not text:
            return ""
        if self.after_cr:
            text = text.removeprefix("\n")
        self.after_cr = text.endswith("\r")
        frames = (self.pending + text.replace("\r\n", "\n").replace("\r", "\n")).split("\n\n")
        if any(len(frame) > MAX_EVENT for frame in frames):
            raise ValueError("Event too large")
        self.pending = frames[-1]
        return "".join(self._inspect(frame) + frame + "\n\n" for frame in frames[:-1])

    def finish(self):
        self.decoder.decode(b"", final=True)
        if self.pending.strip() or not self.finished:
            raise ValueError("Incomplete event stream")
        return ""
