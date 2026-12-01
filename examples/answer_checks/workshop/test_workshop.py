import contextlib
import hashlib
import io
import json
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import cards
import workshop


class WorkshopTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = {c["id"]: (c, s) for c, s in cards.all_exercises()}

    def test_catalogue(self):
        self.assertEqual(len(self.cases), 1000)
        self.assertEqual(len(cards.load_scenarios()), 25)
        self.assertEqual(set(cards.BASE_SOURCES), {s["id"] for s in cards.load_scenarios()})
        for scenario in cards.load_scenarios():
            self.assertNotEqual(scenario["answer"], scenario["changed_answer"])
            self.assertNotEqual(scenario["answer"], scenario["unsupported"])
            ids = [c for c in self.cases if c.startswith(scenario["id"] + "/")]
            self.assertEqual(len(ids), 40)
            for case_id in ids:
                card, solution = self.cases[case_id]
                keys = solution["answers"]
                self.assertEqual(card["decisions"]["initial"]["choices"][keys["initial"]], scenario["answer"])
                self.assertEqual(card["decisions"]["updated"]["choices"][keys["updated"]], scenario["changed_answer"])
                self.assertNotIn("answers", card)
                self.assertNotIn("worked", card)
                self.assertNotIn("R3", keys["initial_sources"])

    def test_roles_and_methods_change_the_work(self):
        ids = self.cases
        for role, field in [("builder", "next_state"), ("reviewer", "claim_to_score"),
                            ("writer", "worked_copy"), ("owner", "decision_on_evidence")]:
            artifact = ids["null-price/" + role + "/contrast"][1]["worked"]["initial_finding"]
            self.assertIn(field, artifact)
        for method, field in {"prompt": "prompt", "contrast": "replacement_observation",
                              "citations": "audited_claims", "authority": "decision_table", "handoff": "open_check",
                              "mismatch": "challenge", "budget": "hypothetical_replay", "compatibility": "checklist",
                              "dialogue": "reader_followup", "study": "independent_participant_observations_in_packet"}.items():
            self.assertIn(field, ids["null-price/builder/" + method][1]["worked"])

    def test_independent_examples(self):
        card, sol = self.cases["null-price/writer/citations"]
        rows = sol["worked"]["audited_claims"]
        self.assertIn("unknown", rows[0]["claim"])
        self.assertIn("1.88", rows[2]["claim"])
        self.assertIn("price null", rows[0]["basis"][0])
        self.assertIn("1.93", rows[1]["claim"])
        self.assertEqual(rows[1]["decision"], "unsupported")
        self.assertEqual(sol["answers"]["initial_sources"], ["R1"])
        case = self.cases["observed-run/owner/study"][1]["worked"]
        self.assertEqual(case["independent_participant_observations_in_packet"], 0)
        self.assertIsNone(case["participant_success_rate"])
        self.assertIn("three completed", case["controlled_expected_observations"][1]["reference_result"]["decision_on_evidence"])

    def test_budgets(self):
        for role, polls, cap in [("builder", [0, 5], 4), ("reviewer", [0, 5, 10], 3),
                                 ("writer", [0, 4, 8], 6), ("owner", [0, 2, 4], 6)]:
            artifact = self.cases["poll-budget/" + role + "/budget"][1]["worked"]
            b = artifact["hypothetical_replay"]
            self.assertEqual(b["poll_minutes"], polls)
            self.assertEqual(b["request_cap"], cap)
            self.assertEqual(b["retry_budget"], 0)
            self.assertIsNone(b["credit_cost_per_page"])
            self.assertIsNone(b["account_entitlement"])

    def test_each_wrong_choice_and_invalid_citation_fails(self):
        for _, s in self.cases.values():
            key = s["answers"]
            self.assertTrue(all(workshop.grade(key, key).values()))
            for field in ("initial", "updated", "role", "method"):
                submitted = dict(key, **{field: "B" if key[field] == "A" else "A"})
                self.assertFalse(workshop.grade(key, submitted)[field])
            for wrong in ([], ["R3"], key["initial_sources"] * 2):
                self.assertFalse(workshop.grade(key, dict(key, initial_sources=wrong))["initial_sources"])
            self.assertFalse(workshop.grade(key, dict(key, new_source="R1"))["new_source"])

    def test_initial_view_hides_update_and_answers(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), patch.object(socket, "socket", side_effect=AssertionError("network")):
            self.assertEqual(workshop.main(["show", "null-price/writer/citations", "--initial-only"]), 0)
        card = json.loads(buf.getvalue())
        self.assertNotIn("update", card)
        self.assertNotIn("updated", card["decisions"])
        self.assertNotIn("1.88", buf.getvalue())
        self.assertEqual(card["initial"]["R1"].split()[-1], "null.")

    def test_cli_grades_real_file_and_reports_invalid_submissions(self):
        case_id = "error-or-empty/reviewer/contrast"
        c, s = self.cases[case_id]
        def pick(field, fragment):
            return next(k for k, v in c["decisions"][field]["choices"].items() if fragment in v)
        answer = dict(initial=pick("initial", "failed request"), updated=pick("updated", "zero returned"),
                      role=pick("role", "supporting observation"), method=pick("method", "affected by"),
                      initial_sources=["R1"], new_source="R3")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "answers.json"
            for data, status in [(json.dumps(answer), 0), (json.dumps(dict(answer, new_source="R2")), 1),
                                 ('{"initial":"A","initial":"B"}', 2), ("[]", 2), ("{", 2)]:
                path.write_text(data)
                result = subprocess.run([sys.executable, str(cards.HERE / "workshop.py"), "grade", case_id, str(path)],
                                        capture_output=True, text=True)
                self.assertEqual(result.returncode, status, result.stderr)

    def test_portable_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            a, b = root / "a.zip", root / "b.zip"
            with patch.object(socket, "socket", side_effect=AssertionError("network")):
                self.assertEqual(workshop.write_archive(a), 1000)
                workshop.write_archive(b)
            self.assertEqual(a.read_bytes(), b.read_bytes())
            with ZipFile(a) as archive:
                self.assertIsNone(archive.testzip())
                self.assertEqual(len(archive.namelist()), len(set(archive.namelist())))
                for line in archive.read("SHA256SUMS").decode().splitlines():
                    checksum, path = line.split("  ", 1)
                    self.assertEqual(hashlib.sha256(archive.read(path)).hexdigest(), checksum)
                for item in json.loads(archive.read("index.json")):
                    card, sol = (json.loads(archive.read(item[k])) for k in ("exercise", "solution"))
                    self.assertEqual((card, sol), self.cases[item["id"]])
                archive.extractall(root / "download")
            result = subprocess.run([sys.executable, "workshop.py", "list", "--method", "dialogue"],
                                    cwd=root / "download", capture_output=True, text=True, check=True)
            self.assertEqual(len(result.stdout.splitlines()), 100)


if __name__ == "__main__":
    unittest.main()
