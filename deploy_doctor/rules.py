"""Cause-class rules. Ordered most-specific first; the first rule whose
pattern set matches the failing step's error region wins. `unknown` is an
explicit fallback, never a guess. Evidence lines are taken from the region
between the first error line and the end of the failing step.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from .models import Evidence, LogLine, Step


@dataclass(frozen=True)
class Rule:
    id: str
    cause_class: str
    patterns: tuple[str, ...]
    where_to_look: tuple[str, ...]
    confidence: str = "high"
    max_evidence: int = 5
    _compiled: tuple[re.Pattern[str], ...] = field(init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        object.__setattr__(
            self, "_compiled", tuple(re.compile(p, re.I) for p in self.patterns)
        )

    def match_lines(self, lines: list[LogLine]) -> list[LogLine]:
        return [ln for ln in lines if any(p.search(ln.raw) for p in self._compiled)]

    def evidence(self, lines: list[LogLine]) -> list[Evidence]:
        hits = self.match_lines(lines)
        return [Evidence(line=ln.no, text=ln.text.strip()) for ln in hits[: self.max_evidence]]


RULES: list[Rule] = [
    Rule(
        id="missing-build-tool",
        cause_class="missing_build_tool",
        patterns=(
            r"gyp ERR! find Python",
            r"node-gyp( rebuild)?.*(?:not found|failed)",
            r"\b(?:make|gcc|g\+\+|cc|cl)\b.*(?:not found|no such file)",
            r"You need to install the latest version of Python",
            r"Microsoft Visual C\+\+.*required",
            r"error: can't find '(.+)' executable",
        ),
        where_to_look=(
            "the build stage/image that compiles native modules (Dockerfile toolchain)",
            "packages needing a build toolchain: node-gyp, native gems, C extensions",
        ),
    ),
    Rule(
        id="missing-env-var",
        cause_class="missing_env_var",
        patterns=(
            r"environment variable ['\"]?\w+['\"]? is required",
            r"env(?:ironment)? var(?:iable)? ['\"]?\w+['\"]? (?:was )?not set",
            r"Error: .*\b[A-Z_]{4,}\b.*\b(?:required|missing|not set|undefined)\b",
            r"KeyError: ['\"][A-Z_]+['\"]",
        ),
        where_to_look=(
            "the workflow env:/secrets mapping for the failing step",
            ".env.example versus the variables the failing command requires",
        ),
    ),
    Rule(
        id="dep-mismatch",
        cause_class="dep_mismatch",
        patterns=(
            r"ERR_MODULE_NOT_FOUND.*Cannot find package",
            r"Cannot find module ['\"]",
            r"npm error.*\bERESOLVE\b",
            r"\bpeer dep(?:endencie)?s?\b.*\bconflict",
            r"ModuleNotFoundError: No module named",
            r"blocking_dependencies",
            r"(?:lock ?file|package-lock\.json|poetry\.lock|uv\.lock).*(?:out of sync|differ|stale)",
            r"npm error.*\bEUSAGE\b.*package-lock",
        ),
        where_to_look=(
            "package.json / lockfile consistency (npm ci, pip install -r, uv sync)",
            "the named missing package, blocked dependabot bump or peer conflict",
        ),
    ),
    Rule(
        id="version-mismatch",
        cause_class="version_mismatch",
        patterns=(
            r"EBADENGINE|Unsupported engine",
            r"(?:The engine|engines?) \"?node\"? is incompatible",
            r"requires node(?:\.js)? (?:version )?[><=~^]*\d+",
            r"requires [Pp]ython[ <>=~^0-9.,]*",
            r"(?:expected|wanted) version .{0,30}but (?:got|found|installed)",
            r"version .* is (?:not )?(?:supported|incompatible|required)",
        ),
        where_to_look=(
            "package.json engines, .nvmrc/.node-version and setup-node version",
            "setup-python / requires-python floor versus the runner image",
        ),
    ),
    Rule(
        id="type-lint",
        cause_class="type_lint",
        patterns=(
            r"error TS\d+",
            r"Failed to type ?check",
            r"Type error:",
            r"\beslint\b.*\b\d+ errors?\b",
            r"\bruff\b.*\b[A-Z]{1,2}\d{3,4}\b",
            r"\bmypy\b.*error:",
            r"Failed to compile\.",
        ),
        where_to_look=(
            "the file:line named in the error output",
            "recent dependency bumps that changed types or lint rules",
        ),
    ),
    Rule(
        id="test-failure",
        cause_class="test_failure",
        patterns=(
            r"FAILED (?:tests?/|\S+\.py::)",
            r"\b\d+ failed\b.*\b\d+ passed\b",
            r"Test Files\s+\d+ failed",
            r"Failed Suites?\s+\d+",
            r"\d+ (?:tests?|specs?|files?) (?:failed|failing)",
            r"expect\(.*\)\.to\w+.*failed",
            r"[✗×]|✕.*test",
            r"AssertionError",
            r"vitest-pool.*Failed to start",
        ),
        where_to_look=(
            "the named failing test file/spec",
            "recent changes to the code under test or the test harness itself",
        ),
        confidence="medium",
    ),
    Rule(
        id="build-fetch",
        cause_class="build_fetch",
        patterns=(
            r"(?:E: |Err:?\d* )?Failed to fetch",
            r"Could not resolve host",
            r"getaddrinfo.*ENOTFOUND",
            r"fetch(?:ed)? .*(?:failed|error)",
            r"(?:ECONNRESET|ECONNREFUSED|ETIMEDOUT|socket hang up)",
            r"Failed to download",
            r"network.*(?:timeout|unreachable|error)",
        ),
        where_to_look=(
            "the failing URL/host named in the evidence",
            "package registry, apt mirror or external service availability",
        ),
    ),
    Rule(
        id="oom-timeout",
        cause_class="oom_timeout",
        patterns=(
            r"JavaScript heap out of memory",
            r"\bENOMEM\b",
            r"exit code:? *137\b",
            r"\bKilled\b.*\b(?:oom|memory)\b",
            r"The operation was canceled",
            r"(?:job|step|command|execution) timed? ?out",
            r"timeout-minutes.*exceeded",
        ),
        where_to_look=(
            "job timeout-minutes and runner resource limits",
            "heap flags (NODE_OPTIONS=--max-old-space-size) or memory-hungry steps",
        ),
    ),
]

LOOK_UNKNOWN = (
    "the error lines shown — no rule matched; add a rule or inspect manually",
)


def classify(lines: list[LogLine]) -> tuple[Rule | None, list[Evidence]]:
    """Return (matched rule, evidence) for the failing step's error region."""
    for rule in RULES:
        ev = rule.evidence(lines)
        if ev:
            return rule, ev
    return None, []
