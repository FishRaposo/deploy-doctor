"""CLI tests: text/json/github-summary output, exit codes, stdin."""

import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from deploy_doctor.cli import main

ROOT = Path(__file__).resolve().parent.parent
LOGS = ROOT / "fixtures" / "logs"
GYP = str(LOGS / "gha-llm-gateway-40131233212-docker-gyp.log")


def run_cli(argv, stdin_text=""):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        if stdin_text:
            with patch("sys.stdin", io.StringIO(stdin_text)):
                code = main(argv)
        else:
            code = main(argv)
    return code, out.getvalue(), err.getvalue()


class CliTests(unittest.TestCase):
    def test_text_output(self):
        code, out, _ = run_cli([GYP])
        self.assertEqual(0, code)
        self.assertIn("cause class:   missing_build_tool", out)
        self.assertIn("failing step:  docker-build", out)
        self.assertIn("where to look:", out)

    def test_json_output_is_stable_schema(self):
        code, out, _ = run_cli([GYP, "--format", "json"])
        self.assertEqual(0, code)
        data = json.loads(out)
        for key in (
            "version", "platform", "failing_step", "cause_class", "confidence",
            "evidence", "where_to_look", "unknown_reason", "also_failed", "source_meta",
        ):
            self.assertIn(key, data)
        self.assertEqual(1, data["version"])
        self.assertEqual("missing_build_tool", data["cause_class"])
        self.assertIsInstance(data["evidence"], list)
        self.assertIn("line", data["evidence"][0])
        self.assertIn("text", data["evidence"][0])

    def test_deterministic_output(self):
        _, out1, _ = run_cli([GYP, "--format", "json"])
        _, out2, _ = run_cli([GYP, "--format", "json"])
        self.assertEqual(out1, out2)

    def test_missing_file_exits_2(self):
        code, _, err = run_cli(["no-such-file.log"])
        self.assertEqual(2, code)
        self.assertIn("cannot read", err)

    def test_stdin_input(self):
        code, out, _ = run_cli(["-"], stdin_text="x ##[error]Process completed with exit code 1.\nnpm error gyp ERR! find Python\n")
        self.assertEqual(0, code)
        self.assertIn("cause class:", out)

    def test_github_summary_is_markdown(self):
        code, out, _ = run_cli([GYP, "--format", "github-summary"])
        self.assertEqual(0, code)
        self.assertIn("## Deploy Doctor", out)
        self.assertIn("### Evidence", out)
        self.assertIn("### Where to look", out)


if __name__ == "__main__":
    unittest.main()
