"""Fixture tests: every committed log produces its expected diagnosis.

Expectations come from fixtures/sources.json — real logs assert their
expected_class; format fixtures assert theirs. A real failed build that the
tool got wrong becomes a new fixture here (docs/ISSUE_REGISTER.md).
"""

import json
import unittest
from pathlib import Path

from deploy_doctor.analyzer import analyze
from deploy_doctor.parsers import parse

ROOT = Path(__file__).resolve().parent.parent
LOGS = ROOT / "fixtures" / "logs"
SOURCES = json.loads((ROOT / "fixtures" / "sources.json").read_text(encoding="utf-8"))


class FixtureDiagnosisTests(unittest.TestCase):
    def test_every_log_has_a_source_record(self):
        for log in sorted(LOGS.glob("*.log")):
            self.assertIn(log.name, SOURCES["logs"], f"{log.name} missing from sources.json")

    def test_expected_classes(self):
        for name, meta in SOURCES["logs"].items():
            with self.subTest(log=name):
                text = (LOGS / name).read_text(encoding="utf-8")
                diag = analyze(parse(text), source=name)
                self.assertEqual(meta["expected_class"], diag.cause_class)
                self.assertNotEqual("(none found)", diag.failing_step)
                if meta["expected_class"] != "unknown":
                    self.assertTrue(diag.evidence, f"{name}: expected evidence lines")
                    self.assertTrue(diag.where_to_look)
                    self.assertIsNone(diag.unknown_reason)

    def test_unknown_reports_last_error_lines(self):
        text = (LOGS / "fmt-unknown.log").read_text(encoding="utf-8")
        diag = analyze(parse(text), source="fmt-unknown.log")
        self.assertEqual("unknown", diag.cause_class)
        self.assertIsNotNone(diag.unknown_reason)
        self.assertTrue(diag.evidence)

    def test_no_failure_means_no_diagnosis(self):
        diag = analyze(parse("step ok\nall green\n"), source="x")
        self.assertEqual("unknown", diag.cause_class)
        self.assertIn("no error-signature", diag.unknown_reason)


if __name__ == "__main__":
    unittest.main()
