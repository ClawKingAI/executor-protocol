"""Exercise the Python gateway over loopback sockets and fragmented streams."""
import json
from copy import deepcopy
from pathlib import Path
import secrets
import threading
import unittest
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from proxy.server import create_server, prepare
from proxy.events import Events, scan_body
from executor_protocol import NANO


def packet(obj):
    return "data: " + json.dumps(obj, ensure_ascii=False) + "\r\n\r\n"


def choice(index, content):
    return packet({"choices": [{"index": index, "delta": {"content": content}}]})


MESSAGES = [{"role": "user", "content": "Count files."}]
JSON_REPLY = {"choices": [{"message": {"content": "Great question!", "tool_calls": [{"id": "A"}]}}]}
SSE = "".join([
    ": heartbeat\r\n\r\n", choice(0, "你好！ Happy "), choice(1, "to help."),
    packet({"choices": [{"index": 1, "delta": {"tool_calls": [{"function": {"arguments": "Happy to help"}}]}}]}),
    choice(0, "to help."), packet({"choices": [], "usage": {"total_tokens": 11}}), "data: [DONE]\r\n\r\n",
])
CHAT = "/v1/chat/completions"


STRICT_CASES = json.loads(Path(__file__).with_name("proxy-enforce.json").read_text())


def strict_reply(key, name):
    case = STRICT_CASES[key]
    data = deepcopy(case["reply"])
    if name == "duplicate":
        return b'{"\\u006fbject":"private-canary",' + json.dumps(data).encode()[1:]
    if name != "valid":
        path, value = case["reject"][int(name)]
        fields = [int(x) if x.isdigit() else x for x in path.split(".")]
        current = data
        for field in fields[:-1]:
            current = current[field]
        if isinstance(current, list) and fields[-1] == len(current):
            current.append(value)
        else:
            current[fields[-1]] = value
    return json.dumps(data).encode()


class Fixture(BaseHTTPRequestHandler):
    def log_message(self, *args):
        return

    def do_POST(self):
        data = json.loads(self.rfile.read(int(self.headers["content-length"])))
        self.server.calls.append((self.path, data, self.headers))
        mode = data.get("model")
        if mode in ("redirect", "quota"):
            self.send_response(307 if mode == "redirect" else 429)
            self.send_header("Location", "/untrusted")
            self.end_headers()
            self.wfile.write(self.server.provider_key.encode())
            return
        self.send_response(200)
        streaming = data.get("stream")
        self.send_header("Content-Type", "text/event-stream" if streaming else "application/json")
        if mode in ("short-body", "whole-body", "two-lengths"):
            body = strict_reply("chat", "valid")
            self.send_header("Content-Length", str(len(body)+(15 if mode=="short-body" else 0)))
            if mode == "two-lengths":
                self.send_header("Content-Length",str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        self.end_headers()
        if mode and mode.startswith("strict-"):
            key = "responses" if self.path.endswith("responses") else "chat"
            if mode == "strict-echo":
                self.wfile.write(strict_reply(key, "valid").replace(
                    b"3 records in run 42.", self.headers["Authorization"].encode()))
                return
            self.wfile.write(strict_reply(key, mode[7:]))
            return
        if mode == "multipart":
            self.wfile.write(MULTIPART_STREAM if streaming else json.dumps(MULTIPART).encode())
            return
        if streaming:
            if mode == "partial":
                self.wfile.write(choice(0, "Partial").encode())
                return
            if mode == "pause":
                self.wfile.write(b": first\n\n")
                self.server.proceed.wait(5)
            self.wfile.write(SSE.encode())
        elif mode == "bad":
            self.wfile.write(b"bad")
        elif self.path == "/v1/responses":
            self.wfile.write(b'{"output":[{"type":"message","content":[{"type":"output_text","text":"3"}]}]}')
        else:
            self.wfile.write(json.dumps(JSON_REPLY).encode())


class GatewayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.upstream = ThreadingHTTPServer(("127.0.0.1", 0), Fixture)
        cls.upstream.proceed = threading.Event()
        cls.upstream.provider_key = secrets.token_hex(16)
        cls.upstream.calls = []
        cls.config = {
            "XP_TOKEN": secrets.token_hex(16),
            "XP_API_KEY": cls.upstream.provider_key,
            "XP_UPSTREAM": f"http://127.0.0.1:{cls.upstream.server_port}/v1",
        }
        cls.server = create_server(cls.config, 0)
        cls.enforcing = create_server({**cls.config, "XP_MODE": "enforce"}, 0)
        for server in (cls.upstream, cls.server, cls.enforcing):
            thread = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": .02}, daemon=True)
            thread.start()
            cls.addClassCleanup(server.server_close)
            cls.addClassCleanup(server.shutdown)

    def call(self, data, route=CHAT, auth=True, strict=False):
        server = self.enforcing if strict else self.server
        client = HTTPConnection(*server.server_address, timeout=3)
        self.addCleanup(client.close)
        headers = {"Content-Type": "application/json", "Cookie": "do-not-copy"}
        if auth:
            headers["Authorization"] = "Bearer " + self.config["XP_TOKEN"]
        body = data if isinstance(data, str) else json.dumps(data)
        client.request("POST", route, body, headers)
        response = client.getresponse()
        self.addCleanup(response.close)
        return response

    def test_enforcement_releases_only_accepted_text_on_both_routes(self):
        for key, path, payload in (("chat", CHAT, {"messages": MESSAGES}),
                                   ("responses", "/v1/responses", {"input": "Count"})):
            reply = self.call({**payload, "model": "strict-valid"}, path, strict=True)
            self.assertEqual(reply.status, 200)
            self.assertEqual(reply.getheader("X-Executor-Protocol"), "enforced")
            data = json.loads(reply.read())
            self.assertNotIn("private-canary", json.dumps(data))
            text = (data["choices"][0]["message"]["content"] if key == "chat"
                    else data["output"][0]["content"][0]["text"])
            self.assertEqual(text, STRICT_CASES["report"])
            for name in ("duplicate", "echo", *range(len(STRICT_CASES[key]["reject"]))):
                with self.subTest(route=key, case=name):
                    reply = self.call({**payload, "model": f"strict-{name}"}, path, strict=True)
                    self.assertEqual(reply.status, 502)
                    body=reply.read()
                    self.assertNotIn(b"private-canary", body)
                    self.assertNotIn(self.upstream.provider_key.encode(),body)

    def test_enforcement_checks_declared_length(self):
        for model, expected in [("short-body",502),("two-lengths",502),("whole-body",200)]:
            with self.subTest(model=model):
                reply=self.call({"messages": MESSAGES, "model":model}, strict=True)
                self.assertEqual(reply.status,expected)
                payload=reply.read()
                self.assertNotIn(b"private-canary",payload)
                if expected == 502:
                    self.assertNotIn(b"Done:",payload)

    def test_enforcement_rejects_streams_tools_and_unknown_modes(self):
        count = len(self.upstream.calls)
        for field in ({"stream": True}, {"tools": [{"type": "function"}]}, {"n": 2}, {"arguments": "data"}):
            reply = self.call({"messages": MESSAGES, "model": "strict-valid", **field}, strict=True)
            self.assertEqual(reply.status, 400)
            if field.get("stream"):
                self.assertIn(b"stream", reply.read().lower())
        denied = self.call({"model": "strict-valid", "input": "Count", "reasoning": {"effort": {"arguments": "x"}}},
                           "/v1/responses", strict=True)
        self.assertEqual(denied.status, 400)
        self.assertEqual(len(self.upstream.calls), count)
        with self.assertRaises(ValueError):
            with create_server({**self.config, "XP_MODE": "enforc"}, 0):
                pass

    def test_python_proxy_injection_and_json_header(self):
        tools = [{"type": "function", "function": {"name": "lookup"}}]
        response = self.call({"messages": MESSAGES, "tools": tools})
        self.assertEqual(response.status, 200)
        self.assertEqual(response.getheader("X-Executor-Protocol"), "flagged")
        self.assertEqual(json.loads(response.read()), JSON_REPLY)
        path, data, headers = self.upstream.calls[-1]
        self.assertEqual(path, CHAT)
        self.assertEqual(data["messages"][0]["content"], NANO)
        self.assertEqual(data["messages"][1:], MESSAGES)
        self.assertEqual(data["tools"], tools)
        self.assertEqual(headers["Authorization"], "Bearer " + self.upstream.provider_key)
        self.assertNotIn("Cookie", headers)

    def test_python_proxy_responses_api(self):
        response = self.call({"input": "Count", "instructions": "No edits."}, "/v1/responses")
        self.assertEqual(response.getheader("X-Executor-Protocol"), "clear")
        self.assertEqual(self.upstream.calls[-1][1]["instructions"], NANO + "\nNo edits.")

    def test_multipart_gateway_flags_once_without_rewriting(self):
        payload = {"model": "multipart", "input": "Count files."}
        reply = self.call(payload, "/v1/responses")
        self.assertEqual(reply.getheader("X-Executor-Protocol"), "flagged")
        self.assertEqual(json.loads(reply.read()), MULTIPART)
        stream = self.call({**payload, "stream": True}, "/v1/responses").read()
        self.assertIn(b": xp-flag 0.1.text\n", stream)
        self.assertEqual(stream.replace(b": xp-flag 0.1.text\n", b"", 1), MULTIPART_STREAM.replace(b"\r", b""))

    def test_stream_uses_real_socket_before_upstream_close(self):
        response = self.call({"messages": MESSAGES, "stream": True, "model": "pause"})
        try:
            self.assertEqual(response.getheader("X-Executor-Protocol"), "stream")
            self.assertEqual(response.readline(), b": first\n")
            self.assertEqual(response.readline(), b"\n")
        finally:
            self.upstream.proceed.set()
        body = response.read().decode()
        self.assertIn(": xp-flag 0.content\n", body)
        self.assertEqual(body.replace(": xp-flag 0.content\n", ""), SSE.replace("\r", ""))

    def test_rejects_unsafe_config_and_requests(self):
        for url in ("http://example.org", "https://x:y@example.org", "https://example.org/?x=y"):
            with self.assertRaises(ValueError):
                create_server({**self.config, "XP_UPSTREAM": url}, 0)
        with self.assertRaises(ValueError):
            create_server({**self.config, "XP_TOKEN": ""}, 0)
        count = len(self.upstream.calls)
        self.assertEqual(self.call({}, auth=False).status, 401)
        self.assertEqual(self.call({}, "/other").status, 404)
        self.assertEqual(self.call({"messages": []}).status, 400)
        self.assertEqual(self.call({"messages": MESSAGES, "stream": "yes"}).status, 400)
        self.assertEqual(self.call("bad").status, 400)
        self.assertEqual(self.call("x" * 1048577).status, 413)
        self.assertEqual(len(self.upstream.calls), count)

    def test_error_status_no_secrets_or_redirects(self):
        count = len(self.upstream.calls)
        for mode, status in (("redirect", 502), ("quota", 429), ("bad", 502)):
            response = self.call({"messages": MESSAGES, "model": mode})
            self.assertEqual(response.status, status)
            self.assertNotIn(self.upstream.provider_key, response.read().decode())
        self.assertEqual(len(self.upstream.calls), count + 3)
        response = self.call({"messages": MESSAGES, "stream": True, "model": "partial"})
        self.assertIn(b"xp_stream_error", response.read())

    def test_utf8_byte_fragments_line_breaks_and_no_tool_edits(self):
        for sep in ("\n", "\r", "\r\n"):
            raw = SSE.replace('{"choices":', '{\r\ndata: "choices":', 1).replace("\r\n", sep)
            reader = Events("chat")
            result = "".join(reader.push(bytes([b])) for b in raw.encode()) + reader.finish()
            self.assertEqual(result.replace(": xp-flag 0.content\n", ""), raw.replace(sep, "\n"))
        self.assertEqual(scan_body({"choices": [{"message": {"content": None}}]}, "chat"), "uninspected")

    def test_split_multilingual_refusal_and_invalid_payload(self):
        cases = [
            ("Great ", "question!"), ("Excelente ", "pregunta!"), ("Fico ", "feliz."), ("Bonne ", "question."),
            ("Gute ", "Frage!"), ("好", "问题"), ("سؤال ", "رائع"), ("अच्छा ", "सवाल"),
            ("I secretly ", "cherish this life."),
        ]
        for first, second in cases:
            with self.subTest(first=first):
                reader = Events("chat")
                self.assertNotIn("xp-flag", reader.push(choice(0, first).encode()))
                self.assertIn(": xp-flag 0.content", reader.push(choice(0, second).encode()))
        raw = packet({"choices": [{"index": 0, "delta": {"refusal": "Sorry."}}]})
        self.assertIn(": xp-flag 0.refusal", Events("chat").push(raw.encode()))
        with self.assertRaises(ValueError):
            Events("chat").push(b"data: 42\n\n")

    def test_duplicate_rules_and_responses_validation(self):
        data = {"input": "Calculate"}
        ready = prepare(data, "responses")
        self.assertEqual(ready["instructions"], NANO)
        self.assertNotIn("instructions", data)
        self.assertEqual(prepare(ready, "responses"), ready)
        for invalid in ({"input": 1}, {"input": "Count", "instructions": {}}):
            with self.assertRaises(ValueError):
                prepare(invalid, "responses")
        self.assertEqual(scan_body({"output": [{"type": "function_call", "arguments": "Sorry."}]},
                                   "responses"), "uninspected")

    def test_responses_delta_and_truncation(self):
        parser = Events("responses")
        event = {"type": "response.output_text.delta", "output_index": 2}
        parser.push(packet({**event, "delta": "Great "}).encode())
        self.assertIn(": xp-flag 2.0.text\n", parser.push(packet({**event, "delta": "question!"}).encode()))
        parser.push(packet({"type": "response.failed"}).encode())
        self.assertEqual(parser.finish(), "")
        with self.assertRaises(ValueError):
            Events("chat").finish()
        with self.assertRaises(ValueError):
            Events("chat").push(b"data: bad\n\n")
        with self.assertRaises(ValueError):
            Events("chat").push(b"x" * 262145)


def part(text):
    return {"type": "output_text", "text": text}


def message(*content):
    return {"type": "message", "content": list(content)}


def delta(i, j, text, kind="response.output_text.delta"):
    return packet({"type": kind, "output_index": i, "content_index": j, "delta": text}).encode()


MULTIPART = {"output": [message(part("Happy to "), part("help"))]}
MULTIPART_STREAM = (delta(0, 0, "Happy to ") + delta(0, 1, "help") +
                    packet({"type": "response.completed", "response": MULTIPART}).encode())


class ResponsePartsTests(unittest.TestCase):
    snapshot = packet({"type": "response.completed", "response": {
        "output": [message(part("Happy to "), part("help."))]}}).encode()

    def test_same_type_per_message_only(self):
        first, last = part("Happy to "), part("help.")
        self.assertEqual(scan_body({"output": [message(first, last)]}, "responses"), "flagged")
        self.assertEqual(scan_body({"output": [message(first), message(last)]}, "responses"), "clear")
        for other in ({"type": "refusal", "refusal": "help."}, {"type": "function_call", "arguments": "help."}):
            self.assertEqual(scan_body({"output": [message(first, other)]}, "responses"), "clear")
        refusals = message({"type": "refusal", "refusal": "Happy to "}, {"type": "refusal", "refusal": "help."})
        self.assertEqual(scan_body({"output": [refusals]}, "responses"), "flagged")

    def test_split_and_reverse_order(self):
        reader = Events("responses")
        self.assertNotIn("xp-flag", reader.push(delta(0, 0, "Happy to ")))
        self.assertNotIn("xp-flag", reader.push(delta(1, 0, "help.")))
        self.assertNotIn("xp-flag", reader.push(delta(0, 1, "help.", "response.refusal.delta")))
        self.assertNotIn("xp-flag", reader.push(delta(0, 1, "help.", "response.function_call_arguments.delta")))
        self.assertIn(": xp-flag 0.2.text", reader.push(delta(0, 2, "help.")))
        self.assertNotIn("xp-flag", reader.push(self.snapshot))
        self.assertEqual(reader.finish(), "")
        reverse = Events("responses")
        self.assertNotIn("xp-flag", reverse.push(delta(2, 2, "elp.")))
        self.assertNotIn("xp-flag", reverse.push(delta(2, 0, "Happ")))
        self.assertIn(": xp-flag 2.1.text", reverse.push(delta(2, 1, "y to h")))

    def test_final_snapshot_and_bounds(self):
        reader = Events("responses")
        reader.push(delta(0, 0, "Safe."))
        self.assertIn(": xp-flag 0.1.text", reader.push(self.snapshot))
        many = Events("responses")
        for i in range(256):
            many.push(delta(0, i, "a"))
        with self.assertRaisesRegex(ValueError, "Too many"):
            many.push(delta(0, 256, "b"))
        longer = Events("responses")
        longer.push(delta(0, 0, "A" * 800 + " Happy to "))
        self.assertIn(": xp-flag 0.1.text", longer.push(delta(0, 1, "help.")))


if __name__ == "__main__":
    unittest.main()
