#!/usr/bin/env python3
"""
Offline Unit & Mock-HTTP Tests for scripts/audit_cross_vendor.py, scripts/start.py,
.agents/skills/start/SKILL.md, and notebooks/colab_cross_vendor_audit.ipynb.
Zero live network calls. Compatible with both `python3 -m unittest` and `pytest`.
"""

from __future__ import annotations

import io
import json
import os
import sys
import tempfile
import threading
import unittest
from contextlib import redirect_stderr, redirect_stdout
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
NOTEBOOK_PATH = REPO_ROOT / "notebooks" / "colab_cross_vendor_audit.ipynb"
START_SKILL_PATH = REPO_ROOT / ".agents" / "skills" / "start" / "SKILL.md"

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import audit_cross_vendor as acv  # noqa: E402
import start as start_cli  # noqa: E402


class _MockOpenAIHandler(BaseHTTPRequestHandler):
    response_content = "## Verdict\nAUDIT_VERDICT: PASS\n\n## BLOCKER List\nNone\n"
    last_auth_header = ""
    last_model = ""

    def do_POST(self) -> None:  # noqa: N802
        length = int(self.headers.get("Content-Length", "0"))
        body = json.loads(self.rfile.read(length).decode("utf-8"))
        type(self).last_auth_header = self.headers.get("Authorization", "")
        type(self).last_model = str(body.get("model") or "")
        payload = {
            "id": "chatcmpl-mock-001",
            "object": "chat.completion",
            "choices": [
                {
                    "index": 0,
                    "message": {"role": "assistant", "content": type(self).response_content},
                    "finish_reason": "stop",
                }
            ],
            "usage": {"prompt_tokens": 1200, "completion_tokens": 180, "total_tokens": 1380},
        }
        raw = json.dumps(payload).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def log_message(self, format: str, *args: object) -> None:  # noqa: A002
        return


class TestCrossVendorAuditor(unittest.TestCase):
    def _make_workspace(self, tmpdir: str) -> Path:
        ws = Path(tmpdir) / "AAPL"
        ws.mkdir(parents=True, exist_ok=True)
        (ws / "report_zh_v1.md").write_text("# Sample Report\nVerified metric: 42.00\n", encoding="utf-8")
        (ws / "number_check.md").write_text("# Number Check\n0 BLOCKERs\n", encoding="utf-8")
        (ws / "verified_metrics.json").write_text(json.dumps({"sample_metric": 42.0}), encoding="utf-8")
        return ws

    def test_provider_presets_and_same_vendor_guard(self) -> None:
        ep_qwen = acv.resolve_endpoint("qwen-intl")
        self.assertIn("dashscope-intl.aliyuncs.com/compatible-mode/v1", ep_qwen["base_url"])
        self.assertEqual(ep_qwen["model"], "qwen4-max")

        ep_ds = acv.resolve_endpoint("deepseek")
        self.assertEqual(ep_ds["model"], "deepseek-v4-pro")

        ep_ollama = acv.resolve_endpoint("ollama")
        self.assertEqual(ep_ollama["base_url"], "http://127.0.0.1:11434/v1")
        self.assertFalse(ep_ollama["requires_key"])

        ep_vllm = acv.resolve_endpoint("vllm")
        self.assertEqual(ep_vllm["base_url"], "http://127.0.0.1:8000/v1")

        with self.assertRaises(ValueError):
            acv.resolve_endpoint("custom", base_url_override="https://generativelanguage.googleapis.com/v1beta", model_override="gemini-2.5-pro")

        with self.assertRaises(ValueError):
            acv.resolve_endpoint("qwen-intl", model_override="gemini-flash")

    def test_verdict_parser_fail_closed(self) -> None:
        self.assertEqual(acv.parse_audit_verdict("## Verdict\nAUDIT_VERDICT: PASS\n"), "PASS")
        self.assertEqual(acv.parse_audit_verdict("## Verdict\n**AUDIT_VERDICT: FAIL**\n"), "FAIL")
        self.assertEqual(acv.parse_audit_verdict("## Verdict\nLooks okay maybe"), "UNKNOWN")

    def test_dry_run_never_leaks_api_key(self) -> None:
        fake_secret = "sk-test-super-secret-value-99999"
        old_val = os.environ.get("DASHSCOPE_API_KEY")
        os.environ["DASHSCOPE_API_KEY"] = fake_secret
        try:
            with tempfile.TemporaryDirectory() as td:
                ws = self._make_workspace(td)
                buf = io.StringIO()
                with redirect_stdout(buf):
                    rc = acv.main(["--ticker", "AAPL", "--workspace-dir", str(ws), "--provider", "qwen-intl", "--dry-run"])
                self.assertEqual(rc, 0)
                out = buf.getvalue()
                self.assertNotIn(fake_secret, out)
                parsed = json.loads(out)
                self.assertTrue(parsed["api_key_configured"])
                self.assertGreater(parsed["packet_chars"], 50)
        finally:
            if old_val is None:
                os.environ.pop("DASHSCOPE_API_KEY", None)
            else:
                os.environ["DASHSCOPE_API_KEY"] = old_val

    def test_mock_openai_pass_and_fail_roundtrip_without_secret_leak(self) -> None:
        server = HTTPServer(("127.0.0.1", 0), _MockOpenAIHandler)
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        fake_secret = "sk-qwen-mock-secret-do-not-leak"
        old_val = os.environ.get("DASHSCOPE_API_KEY")
        os.environ["DASHSCOPE_API_KEY"] = fake_secret
        try:
            with tempfile.TemporaryDirectory() as td:
                ws = self._make_workspace(td)
                out_file = ws / "audit_report_cross_vendor.md"

                _MockOpenAIHandler.response_content = "## Verdict\nAUDIT_VERDICT: PASS\n\n## BLOCKER List\nNone\n"
                stdout_buf, stderr_buf = io.StringIO(), io.StringIO()
                with redirect_stdout(stdout_buf), redirect_stderr(stderr_buf):
                    rc = acv.main([
                        "--ticker", "AAPL",
                        "--workspace-dir", str(ws),
                        "--provider", "qwen-intl",
                        "--base-url", f"http://127.0.0.1:{port}/v1",
                        "--model", "qwen4-max",
                    ])
                self.assertEqual(rc, 0)
                self.assertEqual(_MockOpenAIHandler.last_auth_header, f"Bearer {fake_secret}")
                self.assertEqual(_MockOpenAIHandler.last_model, "qwen4-max")
                report_text = out_file.read_text(encoding="utf-8")
                self.assertIn("True Cross-Vendor Independent Audit", report_text)
                self.assertIn("AUDIT_VERDICT: PASS", report_text)
                self.assertNotIn(fake_secret, report_text)
                self.assertNotIn(fake_secret, stdout_buf.getvalue())
                self.assertNotIn(fake_secret, stderr_buf.getvalue())

                _MockOpenAIHandler.response_content = "## Verdict\nAUDIT_VERDICT: FAIL\n\n## BLOCKER List\n| 1 | 99 | 42 | verified |\n"
                with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                    rc_fail = acv.main([
                        "--ticker", "AAPL",
                        "--workspace-dir", str(ws),
                        "--provider", "ollama",
                        "--base-url", f"http://127.0.0.1:{port}/v1",
                        "--model", "qwen4:35b-a3b",
                    ])
                self.assertEqual(rc_fail, 1)
        finally:
            server.shutdown()
            server.server_close()
            if old_val is None:
                os.environ.pop("DASHSCOPE_API_KEY", None)
            else:
                os.environ["DASHSCOPE_API_KEY"] = old_val

    def test_interactive_start_menu_and_skill(self) -> None:
        self.assertEqual(start_cli.normalize_target("aapl"), "AAPL")
        self.assertTrue(START_SKILL_PATH.is_file(), f"Missing /start skill: {START_SKILL_PATH}")

        with tempfile.TemporaryDirectory() as td:
            ws = self._make_workspace(td)
            # Simulate user entering target, 'q' (Qwen Intl), 'b' (qwen3.8-max), '2' (dry-run)
            answers = iter(["AAPL", "q", "b", "2"])
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = start_cli.run_interactive_menu(input_fn=lambda _: next(answers), workspace_dir_override=ws)
            self.assertEqual(rc, 0)
            out = buf.getvalue()
            self.assertIn("qwen3.8-max", out)
            self.assertIn("qwen-intl", out)

            # Simulate DeepSeek ('d'), 'a' (deepseek-v4-pro), '3' (print command only)
            answers_ds = iter(["AAPL", "d", "a", "3"])
            buf_ds = io.StringIO()
            with redirect_stdout(buf_ds):
                rc_ds = start_cli.run_interactive_menu(input_fn=lambda _: next(answers_ds), workspace_dir_override=ws)
            self.assertEqual(rc_ds, 0)
            self.assertIn("deepseek-v4-pro", buf_ds.getvalue())

    def test_colab_notebook_is_valid_nbformat_v4(self) -> None:
        self.assertTrue(NOTEBOOK_PATH.is_file(), f"Missing Colab notebook: {NOTEBOOK_PATH}")
        nb = json.loads(NOTEBOOK_PATH.read_text(encoding="utf-8"))
        self.assertEqual(nb.get("nbformat"), 4)
        self.assertGreaterEqual(len(nb.get("cells") or []), 5)
        joined = "\n".join("".join(c.get("source") or []) for c in nb["cells"])
        self.assertIn("audit_cross_vendor.py", joined)
        self.assertIn("DASHSCOPE_API_KEY", joined)
        self.assertIn("qwen4-max", joined)
        self.assertIn("deepseek-v4-pro", joined)
        self.assertIn("runtime.unassign()", joined)


if __name__ == "__main__":
    unittest.main()
