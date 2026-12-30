"""Start a short-lived local provider and relay its output through the gateway."""
import json
import secrets
import sys
import threading
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "packages/pypi")]
from executor_protocol import NANO
from proxy.server import create_server


class Provider(BaseHTTPRequestHandler):
    def log_message(self, *args):
        return

    def do_POST(self):
        request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.injected = request["messages"][0]["content"] == NANO
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        for content in ("Great ", "question!"):
            event = {"choices": [{"index": 0, "delta": {"content": content}}]}
            self.wfile.write(("data: " + json.dumps(event) + "\n\n").encode())
        self.wfile.write(b"data: [DONE]\n\n")


def main():
    with HTTPServer(("127.0.0.1", 0), Provider) as provider:
        token = secrets.token_hex(32)
        env = {"XP_UPSTREAM": f"http://127.0.0.1:{provider.server_port}/v1", "XP_TOKEN": token}
        with create_server(env, 0) as gateway:
            for server in (provider, gateway):
                threading.Thread(target=server.handle_request, daemon=True).start()
            client = HTTPConnection(*gateway.server_address, timeout=5)
            try:
                body = {"model": "fixture", "messages": [{"role": "user", "content": "Count files."}], "stream": True}
                headers = {"Content-Type": "application/json", "Authorization": "Bearer " + token}
                client.request("POST", "/v1/chat/completions", json.dumps(body), headers)
                text = client.getresponse().read()
                if not provider.injected or b": xp-flag 0.content\n" not in text or not text.endswith(b"data: [DONE]\n\n"):
                    raise RuntimeError("Gateway example failed")
                print("Python local fixture passed. Nano injected, split phrase flagged, terminal event received.")
            finally:
                client.close()


if __name__ == "__main__":
    main()
