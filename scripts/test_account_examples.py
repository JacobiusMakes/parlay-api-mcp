"""Run both published account examples without real keys or network access."""

import asyncio
import contextlib
import http.client
import io
import os
from pathlib import Path
import re
import sys
import unittest
from unittest.mock import patch

DOCS = Path(__file__).resolve().parents[1] / "docs"
LOCAL = "PARLAYAPI_KEY"
DASHBOARD = "PARLAY_API_KEY"


def snippet(name, marker):
    blocks = re.findall(r"\x60{3}python\n(.*?)\x60{3}", (DOCS / name).read_text(encoding="utf-8"), re.S)
    block, = [s for s in blocks if marker in s]
    return compile(block, name, "exec")


BALANCE = snippet("remaining-credits.md", "def read_usage()")
NBA = snippet("first-board-check.md", '["--account"]')


class ExampleAccounts(unittest.TestCase):
    def run_example(self, example, env, flag=None):
        capture = io.StringIO()
        calls = []

        def no_mcp(task):
            try:
                calls.append(("odds", task.cr_frame.f_locals["key"]))
                return []
            finally:
                task.close()

        with (patch.dict(os.environ, env, clear=True),
              patch.object(sys, "argv", ["example.py"] + ([flag] if flag else [])),
              patch.object(asyncio, "run", no_mcp),
              patch.object(http.client, "HTTPSConnection") as conn,
              contextlib.redirect_stdout(capture), contextlib.redirect_stderr(capture)):
            response = conn.return_value.getresponse.return_value
            response.status = 200
            response.read.return_value = b'{"credits_remaining":100,"email":"hidden@example.invalid"}'
            try:
                exec(example, {})
            except SystemExit as error:
                print(error)
            if conn.called:
                conn.assert_called_once_with("parlay-api.com", timeout=10)
                request = conn.return_value.request
                request.assert_called_once()
                self.assertEqual(request.call_args.args, ("GET", "/v1/usage?by_endpoint=true"))
                calls.append(("usage", request.call_args.kwargs["headers"]["X-API-Key"]))
                conn.return_value.close.assert_called_once()
        for private in ("dummy-one", "dummy-two", "hidden@example.invalid"):
            self.assertNotIn(private, capture.getvalue())
        return calls, capture.getvalue()

    def test_balance_with_either_spelling(self):
        for env in ({LOCAL: "dummy-one"}, {DASHBOARD: "dummy-one"},
                    {LOCAL: " dummy-one ", DASHBOARD: "dummy-one"},
                    {LOCAL: "", DASHBOARD: "dummy-one"}, {LOCAL: "dummy-one", DASHBOARD: ""}):
            with self.subTest(env=env):
                calls, text = self.run_example(BALANCE, env, "--usage")
                self.assertEqual(calls, [("usage", "dummy-one")])
                self.assertIn("Full refreshes after reserve: 10", text)

    def test_ambiguous_and_missing_settings_never_reach_transport(self):
        for example, flag in ((BALANCE, "--usage"), (NBA, "--account")):
            for env in ({}, {LOCAL: "  "}, {LOCAL: "dummy-one", DASHBOARD: "dummy-two"}):
                with self.subTest(env=env, flag=flag):
                    calls, text = self.run_example(example, env, flag)
                    self.assertEqual(calls, [])
                    self.assertIn(LOCAL if env.get(LOCAL) == "dummy-one" else "Set", text)

    def test_paid_call_still_requires_explicit_local_setting(self):
        self.assertEqual(self.run_example(NBA, {DASHBOARD: "dummy-two"}, "--account")[0], [])
        for extra in ({}, {DASHBOARD: ""}, {DASHBOARD: "dummy-one"}):
            calls, _ = self.run_example(NBA, {LOCAL: "dummy-one", **extra}, "--account")
            self.assertEqual(calls, [("odds", "dummy-one")])

    def test_offline_without_flags(self):
        for example in (BALANCE, NBA):
            calls, text = self.run_example(example, {LOCAL: "dummy-one", DASHBOARD: "dummy-two"})
            self.assertEqual(calls, [])
            self.assertIn("demo-17" if example is NBA else "Offline example", text)
