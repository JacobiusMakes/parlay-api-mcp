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

    def test_one_shared_refresh_can_cross_the_monthly_limit(self):
        for checks, calls, left in [(0, 32400, -12400), (206, 20040, -40),
                                    (207, 19980, 20), (360, 10800, 9200)]:
            with self.subTest(checks=checks):
                r = plan("nba", ["h2h"], 1, 6, 30, 3, 20000, shared_checks=checks)
                self.assertEqual(r["mixed"], {"calls": calls, "credits": calls, "remaining": left})
                self.assertEqual(r["minimum_shared_checks"], 207)

    def test_zero_required_and_impossible_cases(self):
        for readers, budget, needed in [(1, 720, 0), (1, 719, None), (3, 2160, 0),
                                        (3, 1000, 20), (3, 719, None), (3, 720, 24)]:
            with self.subTest(readers=readers, budget=budget):
                r = plan("nhl", ["totals"], 15, 6, 30, readers, budget, shared_checks=20)
                self.assertEqual(r["minimum_shared_checks"], needed)
                if readers == 1:
                    self.assertEqual(r["mixed"], r["separate"])

    def test_multiple_markets_and_partial_days(self):
        # Four days of four hourly checks. One shared and three pairs per day.
        r = plan("nfl", ["spreads", "totals", "h2h"], 60, 4, 4, 2, 83, shared_checks=1)
        self.assertEqual(r["mixed"], {"calls": 28, "credits": 84, "remaining": -1})
        self.assertEqual(r["minimum_shared_checks"], 2)
        for bad in (True, -1, 5, 1.5, "1"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                plan("nba", ["h2h"], 60, 4, 4, 3, 500, shared_checks=bad)

    def test_mixed_cli_is_offline_and_keeps_the_calculator_scope_clear(self):
        with patch("socket.socket", side_effect=AssertionError("network")), \
             contextlib.redirect_stdout(io.StringIO()) as out:
            main(["--shared-checks", "206"])
        self.assertIn("Mixed: 20,040 calls, 20,040 credits, 40 over budget", out.getvalue())
        self.assertIn("Credits saved by this mix versus separate calls: 12,360", out.getvalue())
        self.assertIn("207 of 360", out.getvalue())
        self.assertIn("fully shared", out.getvalue())
        self.assertIn("#when-only-some-checks-are-shared", out.getvalue())
        with contextlib.redirect_stdout(io.StringIO()) as out:
            main(["--shared-checks", "360", "--budget", "0"])
        self.assertIn("Even full sharing", out.getvalue())

    def test_props_pages_are_counted_once_per_period(self):
        for pages, left, minimum in [(2160, 2720, 315), (3066, 2, 360),
                                      (3067, -1, None), (3240, -520, None)]:
            with self.subTest(pages=pages):
                r = plan("nba", ["h2h"], 1, 6, 30, 3, 20000, props_pages=pages)
                self.assertEqual(r["shared"]["remaining"], left)
                self.assertEqual(r["shared"]["calls"], 10800 + pages)
                self.assertEqual(r["minimum_shared_checks"], minimum)
                self.assertEqual(r["duplicate_credits"], 21600)

    def test_mixed_job_distinguishes_props_from_game_markets(self):
        # Five hourly checks, two shared, three with two requests each.
        r = plan("nba", ["spreads", "h2h"], 60, 5, 1, 2, 25,
                 shared_checks=2, props_pages=3)
        self.assertEqual(r["mixed"], {"calls": 11, "credits": 25, "remaining": 0})
        self.assertEqual(r["minimum_shared_checks"], 2)
        for pages in (False, -1, 2.1, "2"):
            with self.subTest(pages=pages), self.assertRaises(ValueError):
                plan("nba", ["h2h"], 1, 6, 30, 1, 0, props_pages=pages)

    def test_combined_guide_cli_and_scope(self):
        with patch("socket.socket", side_effect=AssertionError("network")), \
             contextlib.redirect_stdout(io.StringIO()) as out:
            main(["--minutes", "15", "--props-pages", "90", "--budget", "1000"])
        text = out.getvalue()
        self.assertIn("90 props pages", text)
        self.assertIn("Shared: 810 calls, 990 credits, 10 left", text)
        self.assertIn("3 more props pages", text)
        self.assertIn("excludes props", text)
        self.assertIn("#how-many-player-props-pages-fit", text)

    def test_stop_on_invalid_settings(self):
        args = ["nba", ["h2h"], 1, 6, 30, 3, 20000]
        for i, bad in [(0, "mlb"), (1, []), (1, ["h2h", "h2h"]), (1, ["props"]),
                       (1, "h2h"), (2, 10), (2, True), (3, 25), (4, 32),
                       (5, 0), (5, 1.2), (6, -1)]:
            with self.subTest(field=i, value=bad), self.assertRaises(ValueError):
                plan(*args[:i], bad, *args[i+1:])
