"""Authenticated loopback gateway. Run from the repository with python -m proxy.server."""
import hmac
import json
import os
import re
import socket
import threading
import time
from http.client import HTTPConnection, HTTPSConnection, HTTPException
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

from executor_protocol import NANO, inject
from .events import Events, MAX_RESPONSE, scan_body
from . import enforce

ROUTES = {"/v1/chat/completions": "chat", "/v1/responses": "responses"}
MAX_INPUT = 1048576
ERRORS = (OSError, HTTPException, ValueError, TypeError, AttributeError, KeyError, RecursionError)
STREAM_ERROR = b'data: {"error":{"type":"xp_stream_error","message":"Invalid or interrupted upstream stream"}}\n\n'


def prepare(data, mode):
    if not isinstance(data, dict) or type(data.get("stream", False)) is not bool:
        raise ValueError("Invalid input")
    if mode == "chat":
        messages = data.get("messages")
        if not isinstance(messages, list) or not messages or any(
            not isinstance(m, dict) or not isinstance(m.get("role"), str) for m in messages
        ):
            raise ValueError("Invalid messages")
        return {**data, "messages": inject(messages)}
    original = data.get("instructions")
    if original is None:
        original = ""
    if not isinstance(data.get("input"), (str, list)) or not isinstance(original, str):
        raise ValueError("Invalid input or instructions")
    if original == NANO or original.startswith(NANO + "\n"):
        return dict(data)
    return {**data, "instructions": NANO + ("\n" + original if original else "")}


def _validate(env):
    if env.get("XP_MODE", "flag") not in ("flag", "enforce"):
        raise ValueError("XP_MODE must be flag or enforce")
    target = urlsplit(env.get("XP_UPSTREAM", ""))
    local = target.hostname in ("localhost", "127.0.0.1", "::1")
    if not target.hostname or target.port == 0 or target.username is not None or target.query or target.fragment or (
        target.scheme != "https" and not (local and target.scheme == "http")
    ):
        raise ValueError("Expected a fixed HTTPS provider base or local HTTP endpoint")
    if not re.fullmatch(r"[!-~]{16,512}", env.get("XP_TOKEN", "")):
        raise ValueError("Set XP_TOKEN to a random 16–512 character gateway token")
    if env.get("XP_API_KEY") and not re.fullmatch(r"[!-~]+", env["XP_API_KEY"]):
        raise ValueError("Invalid XP_API_KEY")
    return target


class _Server(ThreadingHTTPServer):
    def __init__(self, env, port):
        self.target = _validate(env)
        self.enforcing = env.get("XP_MODE") == "enforce"
        self.auth = ("Bearer " + env["XP_TOKEN"]).encode()
        self.key = env.get("XP_API_KEY")
        self.lock = threading.Lock()
        self.count = 0
        self.window_start = time.monotonic()
        self.slots = threading.BoundedSemaphore(32)
        super().__init__(("127.0.0.1", port), Handler)

    def limited(self):
        with self.lock:
            if time.monotonic() - self.window_start >= 60:
                self.window_start = time.monotonic()
                self.count = 0
            self.count += 1
            return self.count > 120

    def process_request(self, request, client_address):
        if not self.slots.acquire(blocking=False):
            self.shutdown_request(request)
            return
        try:
            super().process_request(request, client_address)
        except RuntimeError:
            self.slots.release()
            raise

    def process_request_thread(self, request, client_address):
        try:
            super().process_request_thread(request, client_address)
        finally:
            self.slots.release()


class Handler(BaseHTTPRequestHandler):
    timeout = 30

    def log_message(self, *args):
        # Deliberately exclude request target, headers, prompts and model output.
        return

    def _headers(self, status, flag, mime="application/json"):
        self._begun = True
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Cache-Control", "no-store, no-transform")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Executor-Protocol", flag)
        self.send_header("Connection", "close")
        self.end_headers()

    def _error(self, status, message):
        self._headers(status, "error")
        self.wfile.write(json.dumps({"error": {"type": "xp_gateway_error", "message": message}}).encode())

    def _oversized(self, length):
        # Send the rejection before draining a bounded amount of in-flight data.
        # Closing a busy socket immediately can replace the 413 with a reset.
        self._error(413, "Request exceeds 1 MiB")
        try:
            self.connection.shutdown(socket.SHUT_WR)
            self.connection.settimeout(0.25)
            remaining = min(length, 2 * MAX_INPUT)
            end = time.monotonic() + .5
            while remaining and time.monotonic() < end:
                chunk = self.rfile.read1(min(remaining, 65536))
                if not chunk:
                    break
                remaining -= len(chunk)
        except OSError:
            self.close_connection = True

    def do_POST(self):
        self._begun = False
        mode = ROUTES.get(self.path)
        if not mode:
            return self._error(404, "Route unavailable")
        if not hmac.compare_digest(self.headers.get("Authorization", "").encode(), self.server.auth):
            return self._error(401, "Missing or incorrect gateway token")
        if self.server.limited():
            return self._error(429, "Gateway rate limit reached")
        if self.headers.get_content_type() != "application/json":
            return self._error(415, "Expected application/json")
        lengths = self.headers.get_all("Content-Length", [])
        if len(lengths) != 1 or "Transfer-Encoding" in self.headers or not re.fullmatch(r"[0-9]{1,12}", lengths[0]):
            return self._error(411, "One Content-Length required")
        length = int(lengths[0])
        if length > MAX_INPUT:
            return self._oversized(length)
        try:
            raw = self.rfile.read(length)
            if len(raw) != length:
                raise ValueError("Short request")
            decode = enforce.decode if self.server.enforcing else json.loads
            data = prepare(decode(raw.decode()), mode)
            if self.server.enforcing and (reason := enforce.request_error(data, mode)):
                return self._error(400, reason)
            payload = json.dumps(data, allow_nan=False).encode()
        except ERRORS:
            return self._error(400, "Invalid JSON or request fields")
        self._proxy(mode, payload, data.get("stream", False))

    def _proxy(self, mode, payload, streaming):
        target = self.server.target
        cls = HTTPSConnection if target.scheme == "https" else HTTPConnection
        headers = {"Content-Type": "application/json", "Accept-Encoding": "identity"}
        if self.server.key:
            headers["Authorization"] = "Bearer " + self.server.key
        connection = cls(target.hostname, target.port, timeout=120)
        try:
            path = target.path.rstrip("/") + ("/chat/completions" if mode == "chat" else "/responses")
            connection.request("POST", path, payload, headers)
            with connection.getresponse() as response:
                self._forward(response, mode, streaming)
        except ERRORS as exc:
            if self._begun:
                self.close_connection = True
            elif isinstance(exc, TimeoutError):
                self._error(504, "Upstream timeout")
            else:
                self._error(502, "Invalid upstream response")
        finally:
            connection.close()

    def _forward(self, response, mode, streaming):
        if response.status >= 400:
            return self._error(response.status, f"Provider returned HTTP {response.status}")
        expected = "text/event-stream" if streaming else "application/json"
        if response.status != 200 or response.headers.get_content_type() != expected:
            return self._error(502, "Unexpected provider response")
        lengths = response.headers.get_all("Content-Length", [])
        encodings = response.headers.get_all("Transfer-Encoding", [])
        if (len(lengths) > 1 or (lengths and (encodings or not re.fullmatch(r"[0-9]{1,18}",lengths[0])))
                or (encodings and (len(encodings) != 1 or encodings[0].lower() != "chunked"))):
            return self._error(502, "Invalid provider response framing")
        if streaming:
            return self._stream(response, mode)
        raw = response.read(MAX_RESPONSE + 1)
        if len(raw) > MAX_RESPONSE:
            return self._error(502, "Response exceeds 8 MiB")
        if lengths and len(raw) != int(lengths[0]):
            return self._error(502, "Incomplete provider response")
        if self.server.enforcing:
            try:
                credentials = (self.server.key, self.server.auth[7:].decode("ascii"))
                report = enforce.release(enforce.decode(raw.decode()), mode, credentials)
                body = json.dumps(report, ensure_ascii=False).encode()
            except ERRORS:
                return self._error(502, enforce.REPLY_ERROR)
            self._headers(200, "enforced")
            return self.wfile.write(body)
        data = json.loads(raw.decode())
        if not isinstance(data.get("choices" if mode == "chat" else "output"), list):
            return self._error(502, "Provider returned invalid JSON shape")
        flag = scan_body(data, mode)
        self._headers(200, flag)
        self.wfile.write(raw)

    def _stream(self, response, mode):
        parser = Events(mode)
        self._headers(200, "stream", "text/event-stream; charset=utf-8")
        try:
            while chunk := response.read1(16384):
                if text := parser.push(chunk):
                    self.wfile.write(text.encode())
                    self.wfile.flush()
            if response.length:
                raise ValueError("Incomplete provider stream")
            parser.finish()
        except ERRORS:
            self.wfile.write(STREAM_ERROR)


def create_server(env, port=8787):
    return _Server(env, port)


if __name__ == "__main__":
    with create_server(os.environ, int(os.environ.get("XP_PORT", "8787"))) as server:
        server.serve_forever()
