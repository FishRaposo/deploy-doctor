"""Data model: normalized log, diagnosis result, JSON envelope."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any

SCHEMA_VERSION = 1

CONFIDENCE_ORDER = ("high", "medium", "low")


@dataclass
class LogLine:
    no: int          # 1-based line number in the input
    text: str        # message text, ANSI-clean, timestamp stripped
    raw: str         # original line text minus ANSI escapes
    ts: str = ""     # timestamp string when present


@dataclass
class Step:
    name: str
    lines: list[LogLine] = field(default_factory=list)

    @property
    def error_index(self) -> int | None:
        """Index into self.lines of the first hard error marker, if any."""
        from .parsers import is_hard_error  # local import, no cycle at runtime

        for i, line in enumerate(self.lines):
            if is_hard_error(line.raw):
                return i
        return None


@dataclass
class Job:
    name: str
    steps: list[Step] = field(default_factory=list)

    def failing_steps(self) -> list[Step]:
        return [s for s in self.steps if s.error_index is not None]


@dataclass
class ParsedLog:
    platform: str              # "github-actions" | "vercel" | "unknown"
    jobs: list[Job]
    line_count: int

    def failing_jobs(self) -> list[Job]:
        return [j for j in self.jobs if j.failing_steps()]

    def first_failing_step(self) -> tuple[Job, Step] | None:
        for job in self.jobs:
            steps = job.failing_steps()
            if steps:
                return job, steps[0]
        return None


@dataclass
class Evidence:
    line: int
    text: str

    def to_dict(self) -> dict[str, Any]:
        return {"line": self.line, "text": self.text}


@dataclass
class Diagnosis:
    platform: str
    failing_step: str
    cause_class: str
    confidence: str
    evidence: list[Evidence]
    where_to_look: list[str]
    unknown_reason: str | None = None
    also_failed: list[str] = field(default_factory=list)
    source_meta: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "version": SCHEMA_VERSION,
            "platform": self.platform,
            "failing_step": self.failing_step,
            "cause_class": self.cause_class,
            "confidence": self.confidence,
            "evidence": [e.to_dict() for e in self.evidence],
            "where_to_look": self.where_to_look,
            "unknown_reason": self.unknown_reason,
            "also_failed": self.also_failed,
            "source_meta": self.source_meta,
        }

    def to_json(self, *, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, ensure_ascii=False)
