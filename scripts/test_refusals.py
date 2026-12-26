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


class PropsPageTests(unittest.TestCase):
    def fetch(self, headers, body=None, **opts):
        server = load_server({"PARLAYAPI_KEY": "fixture"})
        sent = []
        real_client = httpx.Client

        def respond(req):
            sent.append(req)
            return httpx.Response(200, headers=headers, json=[] if body is None else body)

        with patch.object(server.httpx, "Client", side_effect=lambda **kw:
                          real_client(**kw, transport=httpx.MockTransport(respond))):
            out = server.parlayapi_get_props("basketball_nba", **opts)
        self.assertEqual(len(sent), 1)
        self.assertEqual(sent[0].url.path, "/v1/sports/basketball_nba/odds/props")
        return out, dict(sent[0].url.params)

    def test_degraded_empty_page_is_not_no_listings(self):
        out, params = self.fetch({"X-Result-Degraded": "demo", "X-Result-Truncated": "true",
                                  "X-Result-Has-More": "false", "X-Requests-Last": "3",
                                  "X-Requests-Remaining": "0", "X-Private": "secret"})
        self.assertEqual(params, {})
        self.assertNotIn("out of season", out.get("note", ""))
        self.assertIn("degraded", out["page"]["warnings"])
        self.assertIn("truncated", out["page"]["warnings"])
        self.assertEqual(out["page"]["credits_remaining"], 0)
        self.assertNotIn("secret", str(out))

    def test_scope_and_next_page_without_automatic_fetch(self):
        rows = [{"line": 20.5}, {"line": 21.5}]
        out, params = self.fetch({"X-Result-Has-More": "true", "X-Next-Offset": "4",
                                  "X-Result-Offset": "2", "X-Result-Limit": "2",
                                  "X-Requests-Last": "3", "X-Requests-Remaining": "997"},
                                 rows, event_id="nba-1", markets="player_points",
                                 bookmakers="draftkings", player="Alex", limit=2, offset=2)
        self.assertEqual(params, dict(eventId="nba-1", markets="player_points",
                                      bookmakers="draftkings", player="Alex", limit="2", offset="2"))
        self.assertEqual(out["props"], rows)
        page = out["page"]
        self.assertEqual((page["rows"], page["next_offset"], page["credits_used"],
                          page["credits_remaining"]), (2, 4, 3, 997))
        self.assertIn("more_pages", page["warnings"])

    def test_event_markets_filter(self):
        _, params = self.fetch({}, include_futures=True)
        self.assertEqual(params, {"include_event_markets": "true"})

    def test_unknown_usage_and_stale_board(self):
        out, _ = self.fetch({"X-Parlay-Stale": "props_scan_busy", "X-Requests-Last": "-1",
                             "X-Requests-Remaining": "3.0", "X-Next-Offset": "3",
                             "X-Ignored-Parameters": "untrusted"}, [{"line": 2}])
        self.assertIn("stale", out["page"]["warnings"])
        self.assertIn("ignored_filters", out["page"]["warnings"])
        self.assertNotIn("untrusted", str(out))
        for k in ("has_more", "next_offset", "credits_remaining", "credits_used"):
            self.assertIsNone(out["page"][k])

    def test_offset_limit_and_contradictory_headers(self):
        for cursor in ("12", "0", "-1", "10001", "NaN", "2, 2", "9" * 5000):
            out, _ = self.fetch({"X-Result-Has-More": "true", "X-Next-Offset": cursor,
                                 "X-Result-Limit": "2", "X-Result-Offset": "0"}, [{}, {}], limit=2)
            self.assertIsNone(out["page"]["next_offset"])
        out, _ = self.fetch({"X-Result-Has-More": "false", "X-Next-Offset": "2"})
        self.assertIsNone(out["page"]["next_offset"])

    def test_bad_scope_stops_before_sending(self):
        server = load_server({"PARLAY_API_KEY": "fixture"})
        with patch.object(server.httpx, "Client", side_effect=AssertionError("sent")):
            for opts in ({"limit": 0}, {"limit": 10001}, {"offset": -1},
                         {"offset": 10001}, {"event_id": "  "}, {"limit": True}):
                with self.assertRaises(RuntimeError):
                    server.parlayapi_get_props("basketball_nba", **opts)

    def test_normal_empty_page_is_scoped(self):
        out, _ = self.fetch({"X-Result-Has-More": "false", "X-Requests-Last": "3"})
        self.assertFalse(out["page"]["has_more"])
        self.assertEqual(out["props"], [])
        self.assertIn("this page", out["note"])

    def test_malformed_response_is_not_an_empty_board(self):
        for value in ({"error": "failed"}, [None]):
            with self.assertRaises(RuntimeError):
                self.fetch({}, value)

    def test_offline_guide(self):
        from contextlib import redirect_stdout
        from io import StringIO
        from test_checkout_handoff import ROOT
        guide = (ROOT / "docs/first-board-check.md").read_text()
        section = guide.split("## Did my assistant see every player prop?\n", 1)[1]
        code = section.split("```python\n", 1)[1].split("```", 1)[0]
        buf = StringIO()
        with redirect_stdout(buf):
            exec(code, {})
        self.assertEqual(buf.getvalue().splitlines(), [
            "2 rows, 3 credits used, 997 remaining", "More rows available at offset 2",
            "1 page per check: 900 credits", "2 pages per check: 1800 credits"])


if __name__ == "__main__":
    unittest.main()
