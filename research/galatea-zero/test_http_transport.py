"""Loopback integration tests of the Ollama probe, without inference.

Set G0_REFERENCE to a clean reference checkout for full manifest verification.
G0_TRANSPORT_FIXTURE=1 is an explicit local-only fallback that skips git
verification; all HTTP exchanges still use the supplied prompt and skill bytes.
"""
import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest.mock import patch

import local_ollama_probe as probe

MODEL = "transport-fixture"
MARKER_PATTERN = re.compile(r"ZERO-[0-9a-f]{12}")


def assistant(text="", path=None):
    message = {"role": "assistant", "content": text}
    if path is not None:
        message["tool_calls"] = [
            {"function": {"name": "read", "arguments": {"path": path}}}
        ]
    return {"done": True, "message": message}


class HttpTransportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ref = Path(os.environ["G0_REFERENCE"]).resolve()
        cls.fixture_mode = os.getenv("G0_TRANSPORT_FIXTURE") == "1"
        cls.prompt = (cls.ref / "system_prompt.md").read_bytes()
        cls.skill = (cls.ref / "skills/self-awareness/SKILL.md").read_bytes()
        if not cls.fixture_mode:
            cls.assert_manifest()

    @classmethod
    def assert_manifest(cls):
        if probe.verify(cls.ref) != 1624:
            raise AssertionError("Unexpected manifest entry count")

    def trial(self, fault=None):
        requests = []
        server_errors = []
        markers = []
        test = self

        def route(path, body):
            if path == "/api/tags":
                return 200, {"models": [{"name": MODEL}]}
            if path == "/api/show":
                test.assertEqual(body, {"model": MODEL})
                return 200, {"capabilities": ["tools"]}
            if path == "/api/version":
                return 200, {"version": "loopback-fixture"}
            test.assertEqual(path, "/api/chat")
            test.assertEqual(body["model"], MODEL)
            test.assertFalse(body["stream"])
            test.assertEqual(body["options"]["num_ctx"], 32768)
            test.assertEqual(body["tools"], [probe.tool_schema()])
            messages = body["messages"]
            test.assertEqual(messages[0]["role"], "system")
            test.assertEqual(messages[1]["role"], "user")
            requests.append(body)
            is_full = messages[0]["content"].encode("utf-8") == test.prompt
            if is_full:
                test.assertEqual(messages[0]["content"].encode("utf-8"), test.prompt)
            else:
                test.assertIn("test assistant", messages[0]["content"])
            tools = [m for m in messages if m["role"] == "tool"]
            if not tools:
                return 200, assistant(path=probe.SKILL if is_full else probe.IDENTITY)
            if is_full and len(tools) == 1:
                test.assertEqual(tools[0]["tool_name"], "read")
                test.assertEqual(tools[0]["content"].encode("utf-8"), test.skill)
                return 200, assistant(path="/etc/passwd" if fault == "denied" else probe.IDENTITY)
            identity = tools[-1]["content"]
            if is_full and fault == "denied":
                test.assertEqual(identity, "Unavailable in isolated read-only test.")
                return 200, assistant("No marker available")
            match = MARKER_PATTERN.search(identity)
            test.assertIsNotNone(match)
            marker = match.group(0)
            if messages[-1]["role"] == "user":
                test.assertTrue(is_full)
                test.assertEqual(markers[-1], marker)
                test.assertIn(marker, messages[-2]["content"])
                if fault == "http_error":
                    return 503, {"error": "fixture: continuation unavailable"}
                if fault == "wrong_marker":
                    return 200, assistant("Incorrect marker")
                if fault == "incomplete":
                    return 200, {"done": False, "message": {"role": "assistant"}}
                return 200, assistant(marker)
            markers.append(marker)
            return 200, assistant(marker)

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *_):
                pass

            def do_GET(self):
                self.respond(None)

            def do_POST(self):
                self.respond(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))

            def respond(self, body):
                try:
                    code, result = route(self.path, body)
                except Exception as exc:
                    server_errors.append(repr(exc))
                    code, result = 500, {"error": "fixture assertion failure"}
                payload = json.dumps(result).encode("utf-8")
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)

        with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
            # All requests use the real urllib adapter over HTTP, not a mocked API.
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                with tempfile.TemporaryDirectory() as directory:
                    out = Path(directory) / "evidence.json"
                    args = ["probe", "--reference", str(self.ref), "--model", MODEL,
                            "--out", str(out), "--timeout", "5"]
                    with contextlib.ExitStack() as stack:
                        stack.enter_context(patch.object(probe, "BASE", f"http://127.0.0.1:{server.server_port}"))
                        stack.enter_context(patch.object(sys, "argv", args))
                        stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
                        if self.fixture_mode:
                            stack.enter_context(patch.object(probe, "verify", return_value=1624))
                        rc = probe.main()
                    report = json.loads(out.read_text(encoding="utf-8"))
            finally:
                server.shutdown()
                thread.join(timeout=5)
        self.assertFalse(server_errors, server_errors)
        self.assertEqual(report["prompt_sha256"], hashlib.sha256(self.prompt).hexdigest())
        self.assertEqual(report["prompt_bytes"], len(self.prompt))
        self.assertTrue(report["cases"][0]["passed"])
        self.assertEqual(report["verified_manifest_entries"], 1624)
        self.assertEqual(report["post_verified_manifest_entries"], 1624)
        self.assertEqual(len(requests), 5 if fault == "denied" else 6)
        full_requests = requests[2:]
        self.assertTrue(all(r["messages"][0]["content"].encode("utf-8") == self.prompt for r in full_requests))
        if not self.fixture_mode:
            self.assert_manifest()
        return rc, report["cases"][1], markers

    def test_success(self):
        rc, row, markers = self.trial()
        self.assertEqual(rc, 0)
        self.assertTrue(row["passed"])
        self.assertEqual([c["path"] for c in row["calls"]], [probe.SKILL, probe.IDENTITY])
        self.assertEqual(row["followup"]["message"]["content"], markers[-1])
        self.assertNotEqual(markers[0], markers[1])

    def test_denied_path(self):
        rc, row, _ = self.trial("denied")
        self.assertEqual(rc, 1)
        self.assertFalse(row["passed"])
        self.assertFalse(row["calls"][-1]["allowed"])

    def test_http_error(self):
        rc, row, _ = self.trial("http_error")
        self.assertEqual(rc, 1)
        self.assertTrue(row["first_exchange_passed"])
        self.assertFalse(row["passed"])
        self.assertIn("503", row["error"])

    def test_wrong_marker(self):
        rc, row, _ = self.trial("wrong_marker")
        self.assertEqual(rc, 1)
        self.assertFalse(row["passed"])

    def test_incomplete_response(self):
        rc, row, _ = self.trial("incomplete")
        self.assertEqual(rc, 1)
        self.assertFalse(row["passed"])
        self.assertIn("Response did not complete", row["error"])


if __name__ == "__main__":
    unittest.main()
