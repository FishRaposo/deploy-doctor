"""Parser tests: platform detection, job/step normalization, BOM and ANSI."""

import unittest
from pathlib import Path

from deploy_doctor.parsers import detect_platform, is_hard_error, parse, strip_ansi

FIXTURES = Path(__file__).resolve().parent.parent / "fixtures" / "logs"


def _load(name: str) -> str:
    return (FIXTURES / name).read_text(encoding="utf-8")


class PlatformDetectionTests(unittest.TestCase):
    def test_gha_combined_log(self):
        text = _load("gha-llm-gateway-40131233212-docker-gyp.log")
        self.assertEqual("github-actions", detect_platform(text))

    def test_gha_log_with_midline_bom(self):
        text = _load("gha-wcp-43038794387-apt-fetch-failure.log")
        self.assertEqual("github-actions", detect_platform(text))
        parsed = parse(text)
        self.assertIn("Chromium portfolio smoke", [j.name for j in parsed.jobs])

    def test_vercel_log(self):
        text = _load("fmt-vercel-tsc-error.log")
        self.assertEqual("vercel", detect_platform(text))

    def test_vercel_step_named_after_running_command(self):
        parsed = parse(_load("fmt-vercel-tsc-error.log"))
        job = parsed.jobs[0]
        self.assertIn("npm run build", [s.name for s in job.steps])


class GhaParseTests(unittest.TestCase):
    def test_jobs_and_steps_split(self):
        parsed = parse(_load("gha-llm-gateway-40130564832-module-engine-failures.log"))
        self.assertIn("lint", [j.name for j in parsed.jobs])
        self.assertIn("docker-build", [j.name for j in parsed.jobs])

    def test_failing_jobs_only_hard_errors(self):
        """An echo containing the word 'failed' must not mark a step failed."""
        parsed = parse(_load("gha-agenttrace-42471898310-e2e-test-failure.log"))
        found = parsed.first_failing_step()
        self.assertIsNotNone(found)
        job, step = found
        self.assertEqual("Connected dashboard against real collector", job.name)
        self.assertNotIn("mkdir", step.name)

    def test_ansi_stripped(self):
        self.assertEqual("plain", strip_ansi("\x1b[32mplain\x1b[39m"))

    def test_echo_failed_is_not_a_hard_error(self):
        self.assertFalse(is_hard_error('echo "collector failed to start"'))
        self.assertTrue(is_hard_error("##[error]Process completed with exit code 1."))


class UnknownInputTests(unittest.TestCase):
    def test_garbage_parses_as_unknown(self):
        parsed = parse("hello\nworld\n")
        self.assertEqual("unknown", parsed.platform)
        self.assertIsNone(parsed.first_failing_step())


if __name__ == "__main__":
    unittest.main()
