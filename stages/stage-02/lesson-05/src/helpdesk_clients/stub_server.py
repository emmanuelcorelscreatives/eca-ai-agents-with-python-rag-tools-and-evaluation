"""A tiny local stand-in for a model server that speaks /v1/chat/completions.

It lets every Lesson 5 demo and test run offline, with no API key and no cost,
while still producing real HTTP behaviour: slow answers, temporary 503 errors,
rate limits, rejected keys and a silently changed model version.

Scenarios:
  ok         answer normally with the requested model
  slow       wait 3 seconds before answering
  flaky      answer HTTP 503 twice, then succeed
  ratelimit  answer HTTP 429 once with Retry-After: 1, then succeed
  always503  answer HTTP 503 every time
  auth       answer HTTP 401 every time
  latest     answer normally, but report model helpdesk-mini:2027-06
"""

from __future__ import annotations

import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ANSWER = "Use the current 2027 VPN policy: install the approved client and keep MFA on."


class _Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):  # keep the terminal clean
        pass

    def _send(self, status: int, body: dict, headers: dict | None = None) -> None:
        data = json.dumps(body).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        for key, value in (headers or {}).items():
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        try:
            self._handle_post()
        except (BrokenPipeError, ConnectionResetError):
            pass  # the client gave up (for example after its read timeout)

    def _handle_post(self):
        length = int(self.headers.get("Content-Length", "0"))
        request = json.loads(self.rfile.read(length) or b"{}")
        server = self.server
        server.calls += 1
        scenario = server.scenario
        model = request.get("model", "")

        if scenario == "slow":
            time.sleep(3.0)
        elif scenario == "flaky" and server.calls <= 2:
            return self._send(503, {"error": "model server overloaded"})
        elif scenario == "ratelimit" and server.calls <= 1:
            return self._send(429, {"error": "rate limit exceeded"}, {"Retry-After": "1"})
        elif scenario == "always503":
            return self._send(503, {"error": "model server overloaded"})
        elif scenario == "auth":
            return self._send(401, {"error": "invalid API key"})

        moved = scenario == "latest" or model.strip().lower() in {"latest", "default"} or model.endswith(":latest")
        answered_model = "helpdesk-mini:2027-06" if moved else model
        self._send(200, {
            "model": answered_model,
            "choices": [{"message": {"role": "assistant", "content": ANSWER}, "finish_reason": "stop"}],
            "usage": {"prompt_tokens": 9, "completion_tokens": 17},
        })


class StubServer:
    """Run the stub on 127.0.0.1 on a free port, in a background thread."""

    def __init__(self, scenario: str = "ok") -> None:
        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        self.httpd.daemon_threads = True
        self.httpd.scenario = scenario
        self.httpd.calls = 0
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)

    @property
    def base_url(self) -> str:
        host, port = self.httpd.server_address[:2]
        return f"http://{host}:{port}/v1"

    @property
    def calls(self) -> int:
        return self.httpd.calls

    def __enter__(self) -> "StubServer":
        self.thread.start()
        return self

    def __exit__(self, *exc) -> None:
        self.httpd.shutdown()
        self.httpd.server_close()
