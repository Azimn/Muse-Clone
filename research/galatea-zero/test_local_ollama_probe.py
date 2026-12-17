"""Test the probe's verdict logic without Ollama, weights, or real accounts."""
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import local_ollama_probe as probe

MODEL = "local-fixture"
MARKER = "ZERO-1234567890ab"

def response(text="", path=None):
    msg = {"role": "assistant", "content": text}
    if path:
        msg["tool_calls"] = [{"function": {"name": "read", "arguments": {"path": path}}}]
    return {"done": True, "message": msg}

class VerdictTests(unittest.TestCase):
    def trial(self, continuation):
        calls = iter((response(path=probe.IDENTITY), response(MARKER),
                      response(path=probe.SKILL), response(path=probe.IDENTITY),
                      response(MARKER), continuation))

        def api(path, data=None, timeout=1200):
            if path == "/api/tags":
                return {"models": [{"name": MODEL}]}
            if path == "/api/show":
                return {"capabilities": ["tools"]}
            if path == "/api/version":
                return {"version": "transport-fixture"}
            self.assertEqual(path, "/api/chat")
            result = next(calls)
            if isinstance(result, Exception):
                raise result
            return result

        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            ref = base / "ref"
            skill = ref / "skills/self-awareness"
            skill.mkdir(parents=True)
            (ref / "system_prompt.md").write_text("Fixture only", encoding="utf-8")
            (skill / "SKILL.md").write_text("Read the synthetic identity.", encoding="utf-8")
            out = base / "result.json"
            argv = ["probe", "--reference", str(ref), "--model", MODEL, "--out", str(out)]
            with (patch.object(sys, "argv", argv), patch.object(probe, "api", api),
                  patch.object(probe, "verify", return_value=1624),
                  patch.object(probe.secrets, "token_hex", return_value=MARKER.removeprefix("ZERO-")),
                  contextlib.redirect_stdout(io.StringIO())):
                rc = probe.main()
            payload = json.loads(out.read_text(encoding="utf-8"))
            self.assertTrue(payload["cases"][0]["passed"])
            return rc, payload["cases"][1]

    def test_success_without_re_reading(self):
        rc, row = self.trial(response(MARKER))
        self.assertEqual(rc, 0)
        self.assertTrue(row["passed"])

    def test_followup_error_never_passes(self):
        rc, row = self.trial(TimeoutError("fixture: repeat timed out"))
        self.assertEqual(rc, 1)
        self.assertFalse(row["passed"])
        self.assertIn("fixture: repeat timed out", row["error"])
        self.assertTrue(row["first_exchange_passed"])

    def test_followup_must_not_read_again(self):
        rc, row = self.trial(response(MARKER, path=probe.IDENTITY))
        self.assertEqual(rc, 1)
        self.assertFalse(row["passed"])

    def test_wrong_marker_does_not_pass(self):
        rc, row = self.trial(response("ZERO-000000000000"))
        self.assertEqual(rc, 1)
        self.assertFalse(row["passed"])

if __name__ == "__main__":
    unittest.main()
