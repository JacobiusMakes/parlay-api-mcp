"""Offline checks for the public comparison tool and its reader example."""
from contextlib import redirect_stdout
from io import StringIO
import unittest
from unittest.mock import patch

import httpx

from test_checkout_handoff import ROOT, load_server


def book(key, *quotes, market="totals"):
    return {"key": key, "last_update": "2026-01-01T12:00:00Z", "markets": [
        {"key": market, "outcomes": [
            {"name": side, "point": point, "price": price}
            for side, point, price in quotes
        ]}
    ]}


class LineTests(unittest.TestCase):
    def compare(self, *books, market="totals"):
        server = load_server({"PARLAYAPI_KEY": "fixture"})
        client = httpx.Client
        requests = []

        def respond(request):
            requests.append(request)
            return httpx.Response(200, json=[{
                "id": "demo", "home_team": "Owls", "away_team": "Comets",
                "bookmakers": books,
            }])

        with patch.object(server.httpx, "Client", side_effect=lambda **kw:
                          client(**kw, transport=httpx.MockTransport(respond))):
            result = server.parlayapi_best_line("americanfootball_nfl", market)
        self.assertEqual(len(requests), 1)
        self.assertEqual(dict(requests[0].url.params),
                         {"markets": market, "regions": "us", "oddsFormat": "decimal"})
        return result["events"]

    def test_totals_keep_the_more_expensive_different_bet_separate(self):
        event, = self.compare(
            book("a", ("Over", 50.5, 1.91), ("Under", 50.5, 1.90)),
            book("b", ("Over", 50.5, 1.95)),
            book("c", ("Over", 51.5, 2.10), ("Under", 51.5, 1.80)))
        rows = event["best_per_outcome"]
        self.assertEqual({r["point"] for r in rows}, {50.5})
        self.assertEqual({r["name"]: r["bookmaker"] for r in rows},
                         {"Over": "b", "Under": "a"})
        self.assertEqual({r["point"] for r in event["other_points"]}, {51.5})
        self.assertTrue(all(r["last_update"] for r in rows))

    def test_spreads_keep_home_away_signs(self):
        event, = self.compare(
            book("a", ("Owls", -3.5, 1.9), ("Comets", 3.5, 1.91), market="spreads"),
            book("b", ("Comets", -3.5, 2.2), market="spreads"), market="spreads")
        self.assertEqual({r["name"]: r["point"] for r in event["best_per_outcome"]},
                         {"Owls": -3.5, "Comets": 3.5})
        self.assertEqual(event["other_points"][0]["bookmaker"], "b")

    def test_count_books_once_even_if_a_book_repeats(self):
        event, = self.compare(book("a", ("Over", 44, 1.9)),
                              book("b", ("Over", 44, 1.95)),
                              *[book("c", ("Over", 45, 2.3))] * 6)
        self.assertEqual([r["point"] for r in event["best_per_outcome"]], [44])

    def test_two_sides_take_priority_over_a_single_side(self):
        event, = self.compare(book("a", ("Over", 43, 1.9), ("Under", 43, 1.9)),
                              book("b", ("Over", 44, 2)), book("c", ("Over", 44, 2.2)))
        self.assertEqual([r["point"] for r in event["best_per_outcome"]], [43, 43])

    def test_pick_em_is_valid(self):
        event, = self.compare(book("a", ("Owls", 0, 1.9), market="spreads"), market="spreads")
        self.assertEqual([r["point"] for r in event["best_per_outcome"]], [0])
        self.assertFalse(event.get("other_points"))

    def test_bad_quotes_do_not_invent_a_line(self):
        self.assertEqual(self.compare(
            book("a", ("Over", None, 2), ("Over", True, 2), ("Over", 52, 1),
                 ("Over", 51, "NaN"), ("Under", "inf", 2), ("Unknown", 44, 1.8)),
            book("", ("Under", 47, 2))), [])

    def test_unavailable_rows_do_not_hide_a_valid_quote(self):
        incomplete = book("a", ("Over", "50.5", "1.90"))
        incomplete["markets"].append(None)
        incomplete["markets"][0]["outcomes"].insert(0, None)
        event, = self.compare(None, incomplete)
        self.assertEqual(event["best_per_outcome"][0]["price"], 1.9)

    def test_moneyline_stays_unchanged(self):
        event, = self.compare(book("a", ("Owls", None, 1.8), market="h2h"),
                              book("b", ("Owls", None, 1.9), market="h2h"), market="h2h")
        self.assertNotIn("other_points", event)
        self.assertEqual(event["best_per_outcome"], [
            dict(name="Owls", price=1.9, point=None, bookmaker="b",
                 last_update="2026-01-01T12:00:00Z")])

    def test_moneyline_tracks_the_market_clock_of_the_winner(self):
        a = book("a", ("Owls", None, 2.1), ("Comets", None, 1.9), market="h2h")
        b = book("b", ("Owls", None, 2.2), ("Comets", None, 1.8), market="h2h")
        a["markets"][0]["last_update"] = "2026-01-01T11:59:00Z"
        b["markets"][0]["last_update"] = "2026-01-01T11:51:00Z"
        event, = self.compare(a, b, market="h2h")
        rows = {row["name"]: row for row in event["best_per_outcome"]}
        self.assertEqual(rows["Owls"]["market_last_update"], "2026-01-01T11:51:00Z")
        self.assertEqual(rows["Comets"]["market_last_update"], "2026-01-01T11:59:00Z")
        self.assertEqual(rows["Owls"]["last_update"], "2026-01-01T12:00:00Z")

    def test_moneyline_compares_numbers_and_keeps_draw(self):
        event, = self.compare(
            book("a", ("Owls", None, "9.5"), ("Draw", None, 3.1), market="h2h"),
            book("b", (" owls ", None, "10.5"), ("Draw", None, "3"), market="h2h"),
            market="h2h")
        self.assertEqual([(r["name"], r["price"], r["bookmaker"])
                          for r in event["best_per_outcome"]],
                         [("Owls", 10.5, "b"), ("Draw", 3.1, "a")])

    def test_moneyline_skips_bad_rows_and_unidentified_books(self):
        broken = book("a", ("", None, 10), ("Owls", None, True),
                      ("Owls", None, 1), ("Comets", None, "Infinity"),
                      ("Owls", None, None), ("Comets", None, -135),
                      ("Owls", None, "NaN"), ("Owls", -3, 2), market="h2h")
        broken["markets"].append(None)
        broken["markets"][0]["outcomes"].insert(0, None)
        self.assertEqual(self.compare(None, broken,
                         book("  ", ("Owls", None, 3), market="h2h"), market="h2h"), [])

    def test_moneyline_reader_example(self):
        guide = (ROOT / "docs/first-board-check.md").read_text()
        section = guide.split("## How old is the best moneyline?\n", 1)[1]
        blocks = section.split("## Compare prices at the same line", 1)[0].split("```python\n")
        self.assertEqual(len(blocks), 3)
        demo = {}
        output = StringIO()
        with redirect_stdout(output):
            for block in blocks[1:]:
                exec(block.split("```", 1)[0], demo)
        self.assertEqual(output.getvalue().splitlines(),
                         ["Owls 2.2 B 2026-01-01T11:51:00Z",
                          "Comets 1.9 A 2026-01-01T11:59:00Z",
                          "Owls 2.1 A", "Comets 1.9 A"])
        recent = demo["recent"]
        self.assertTrue(recent({"last_update": "2026-01-01T06:58:00-05:00"}))
        for stamp in (None, "bad", "2026-01-01T11:59:00",
                      "2026-01-01T12:00:01Z", "2026-01-01T11:57:59Z"):
            self.assertFalse(recent({"last_update": stamp}))

    def test_reader_example(self):
        guide = (ROOT / "docs/first-board-check.md").read_text()
        section = guide.split("## Compare prices at the same line\n", 1)[1]
        code = section.split("```python\n", 1)[1].split("```", 1)[0]
        output = StringIO()
        with redirect_stdout(output):
            exec(code, {})
        self.assertEqual(output.getvalue().splitlines(),
                         ["Over 50.5 1.95 B", "Over 51.5 2.1 C"])
