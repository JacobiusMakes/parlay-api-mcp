"""A refused call must say why. Offline, with the fake SDK of the checkout test."""

import json
import unittest
from unittest.mock import patch

import httpx

from test_checkout_handoff import load_server


class RefusalTests(unittest.TestCase):
    def serve(self, status, body, headers=None, key="test-key"):
        server = load_server({"PARLAYAPI_KEY": key})
        real_client = httpx.Client

        def respond(request):
            if isinstance(body, Exception):
                raise body
            return httpx.Response(status, json=body, headers=headers)

        mock = patch.object(
            server.httpx, "Client",
            side_effect=lambda **kw: real_client(**kw, transport=httpx.MockTransport(respond)),
        )
        mock.start()
        self.addCleanup(mock.stop)
        return server

    def refusal(self, call):
        # The fixture's ToolError is RuntimeError.
        with self.assertRaises(RuntimeError) as caught:
            call()
        return str(caught.exception)

    def test_out_of_credits_keeps_message_and_reset_date(self):
        server = self.serve(403, {"detail": {
            "error": "OUT_OF_USAGE_CREDITS", "message": "No credits left.",
            "credits_reset_at": "2027-01-01T00:00:00Z",
            "upgrade_url": "https://parlay-api.com/upgrade", "status": 403}})
        out = json.loads(self.refusal(lambda: server.parlayapi_get_odds("basketball_nba")))
        self.assertEqual(out["error"], "OUT_OF_USAGE_CREDITS")
        self.assertEqual(out["message"], "No credits left.")
        self.assertEqual(out["credits_reset_at"], "2027-01-01T00:00:00Z")

    def test_rate_limit_says_how_long_to_wait(self):
        server = self.serve(429, {"detail": "Too fast."}, {"retry-after": "2"})
        out = json.loads(self.refusal(lambda: server.parlayapi_account_info()))
        self.assertEqual((out["error"], out["retry_after_seconds"]), ("RATE_LIMITED", "2"))

    def test_key_is_never_repeated(self):
        server = self.serve(401, {"detail": {"error": "INVALID_KEY", "message": "Bad test-key"}})
        text = self.refusal(lambda: server.parlayapi_list_sports())
        self.assertNotIn("test-key", text)
        self.assertIn("INVALID_KEY", text)

    def test_unreachable_api_is_explained(self):
        server = self.serve(0, httpx.ConnectError("down"))
        self.assertIn("did not answer", self.refusal(lambda: server.parlayapi_get_pricing()))

    def test_signup_with_a_known_email_is_an_answer(self):
        server = self.serve(409, {"detail": {"error": "EMAIL_ALREADY_REGISTERED"}})
        self.assertEqual(server.parlayapi_signup("a@example.test")["status"], "account_exists")

    def test_empty_board_is_explained(self):
        server = self.serve(200, [])
        out = server.parlayapi_get_odds("baseball_mlb")
        self.assertEqual(out["events"], [])
        self.assertIn("out of season", out["note"])

    def test_book_coverage_fits_an_assistant(self):
        rows = [{"bookmaker": "a", "sport_key": "basketball_nba", "status": "pass"}] * 200
        rows.append({"bookmaker": "b", "sport_key": "icehockey_nhl", "status": "fail"})
        server = self.serve(200, {"summary": {}, "items": rows})
        out = server.parlayapi_book_coverage()
        self.assertEqual((out["returned_rows"], out["total_rows"]), (25, 201))
        self.assertEqual(out["items"][0]["status"], "fail")
        self.assertEqual(server.parlayapi_book_coverage(bookmaker="b")["total_rows"], 1)


if __name__ == "__main__":
    unittest.main()
