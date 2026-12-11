import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from archive_write_check import compare, fictional_report, read_report


class ArchiveWriteCheckTests(unittest.TestCase):
    def setUp(self):
        self.before = fictional_report(100000, 18)
        self.after = fictional_report(170000, 88)

    def decision(self, limit=60):
        return compare(self.before, self.after, "harbor", limit)

    def test_transition_and_equality_at_the_limit(self):
        for old, new, expected in ((60, 61, "crossed_above"), (61, 60, "returned_within"),
                                   (70, 80, "stayed_above"), (0, 60, "stayed_within")):
            with self.subTest(old=old, new=new):
                self.before["sources"][0]["price_write_age_s"] = old
                self.after["sources"][0]["price_write_age_s"] = new
                self.assertEqual(self.decision()["decision"], expected)

    def test_missing_or_negative_age_keeps_transition_unknown(self):
        for age, reason in ((None, "write_age_missing"), (-1, "clock_ahead")):
            with self.subTest(age=age):
                self.before["sources"][0]["price_write_age_s"] = age
                result = self.decision()
                self.assertEqual(result["decision"], "unknown")
                self.assertEqual(result["earlier_evidence"], reason)
                self.assertIsNone(result["earlier_write_age_seconds"])
                self.assertEqual(result["later_write_age_seconds"], 88)

    def test_degraded_skipped_and_unrecognized_archive_status(self):
        for status in ("degraded", "skipped_hot", "other", None):
            with self.subTest(status=status):
                self.after["archive_fetch_status"] = status
                self.assertEqual(self.decision()["later_evidence"], "lookup_unconfirmed")
                self.assertEqual(self.decision()["decision"], "unknown")

    def test_absent_source_and_duplicate_source(self):
        with patch.dict(self.after, sources=[], source_count_returned=0):
            self.assertEqual(self.decision()["later_evidence"], "outside_returned_rows")
            self.assertEqual(self.decision()["decision"], "unknown")
        with patch.dict(self.after, sources=self.after["sources"]*2,
                        source_count_total=2, source_count_returned=2):
            with self.assertRaisesRegex(ValueError, "more than once"):
                self.decision()

    def test_report_constraints(self):
        for key, value in (("source_count_returned", 2), ("source_count_total", False),
                           ("window_minutes", 13), ("archive_lookup_minutes", 20),
                           ("generated_at_ms", 100000), ("generated_at_ms", 90000)):
            with self.subTest(key=key, value=value), patch.dict(self.after, {key:value}):
                with self.assertRaises(ValueError):
                    self.decision()
        for age in (True, "88", float("nan")):
            with self.subTest(age=age), patch.dict(self.after["sources"][0], price_write_age_s=age):
                with self.assertRaises(ValueError):
                    self.decision()
        for limit in (-1, float("inf"), float("nan")):
            with self.assertRaises(ValueError):
                self.decision(limit)

    def test_supported_inspector_formats_and_error_reply(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"report.json"
            for envelope in ({"structuredContent": self.before},
                             {"content": [{"type": "text", "text": json.dumps(self.before)}]}):
                path.write_text(json.dumps(envelope))
                self.assertEqual(read_report(path), self.before)
            path.write_text(json.dumps({"isError": True, "structuredContent": self.before}))
            with self.assertRaises(ValueError):
                read_report(path)


if __name__ == "__main__":
    unittest.main()
