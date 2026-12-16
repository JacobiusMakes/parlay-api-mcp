"""Run with python3 -m unittest discover -s examples -p test_agent_budget.py."""

import contextlib
import io
import itertools
import json
import unittest
from unittest.mock import patch

from agent_budget import main, plan


class BudgetTests(unittest.TestCase):
    def test_published_example(self):
        with patch("socket.socket", side_effect=AssertionError("network")), \
             contextlib.redirect_stdout(io.StringIO()) as out:
            main([])
        text = out.getvalue()
        self.assertIn("Separate: 32,400 calls, 32,400 credits, 12,400 over budget", text)
        self.assertIn("Shared: 10,800 calls, 10,800 credits, 9,200 left", text)
        self.assertIn("Duplicate credits avoided if shared: 21,600", text)
        self.assertTrue(text.strip().endswith("#schedule-v1/nba/1/6/30/1/h2h"))
        self.assertEqual(json.loads(text.splitlines()[1]), {
            "name": "parlayapi_get_odds",
            "arguments": {"sport_key": "basketball_nba", "markets": "h2h",
                          "regions": "us", "odds_format": "decimal"},
        })

    def test_three_markets_and_one_market_differ(self):
        r = plan("nfl", ["totals", "spreads", "h2h"], 5, 4, 4, 2, 576)
        self.assertEqual(r["separate"], {"calls": 384, "credits": 1152, "remaining": -576})
        self.assertEqual(r["shared"], {"calls": 192, "credits": 576, "remaining": 0})
        self.assertEqual(r["example"]["arguments"]["markets"], "h2h,spreads,totals")
        self.assertTrue(r["shared_schedule"].endswith("/nfl/5/4/4/1/h2h-spreads-totals"))

    def test_same_refresh_count_for_one_reader(self):
        for minutes, expected in [(1, 60), (5, 12), (15, 4), (60, 1)]:
            r = plan("nhl", ["spreads"], minutes, 1, 1, 1, 0)
            self.assertEqual(r["shared"], r["separate"])
            self.assertEqual(r["duplicate_credits"], 0)
            self.assertEqual(r["shared"]["remaining"], -expected)

    def test_each_supported_schedule_family(self):
        for size in (1, 2, 3):
            for markets in itertools.combinations(("h2h", "spreads", "totals"), size):
                for league in ("nba", "nfl", "nhl"):
                    r = plan(league, markets, 15, 6, 30, 3, 1000)
                    self.assertEqual(r["shared"]["calls"], 720)
                    self.assertEqual(r["shared"]["credits"], 720 * size)
                    self.assertEqual(r["duplicate_credits"], 1440 * size)

    def test_stop_on_invalid_settings(self):
        args = ["nba", ["h2h"], 1, 6, 30, 3, 20000]
        for i, bad in [(0, "mlb"), (1, []), (1, ["h2h", "h2h"]), (1, ["props"]),
                       (1, "h2h"), (2, 10), (2, True), (3, 25), (4, 32),
                       (5, 0), (5, 1.2), (6, -1)]:
            with self.subTest(field=i, value=bad), self.assertRaises(ValueError):
                plan(*args[:i], bad, *args[i+1:])
