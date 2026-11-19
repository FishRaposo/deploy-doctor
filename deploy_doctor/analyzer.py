"""Diagnosis orchestration: parsed log -> failing step -> rule -> Diagnosis."""

from __future__ import annotations

from .models import Diagnosis, Evidence, ParsedLog
from .parsers import is_error_line
from .rules import LOOK_UNKNOWN, classify

UNKNOWN_TAIL_LINES = 5       # error lines echoed when nothing matched


def analyze(parsed: ParsedLog, *, source: str = "") -> Diagnosis:
    meta = {"input": source or None, "jobs_seen": len(parsed.jobs)}
    found = parsed.first_failing_step()
    if found is None:
        return Diagnosis(
            platform=parsed.platform,
            failing_step="(none found)",
            cause_class="unknown",
            confidence="low",
            evidence=_tail_evidence(parsed),
            where_to_look=list(LOOK_UNKNOWN),
            unknown_reason="no error-signature lines found in the log",
            source_meta=meta,
        )

    job, step = found
    rule, evidence = classify(step.lines)

    also_failed = [j.name for j in parsed.failing_jobs() if j.name != job.name]
    failing_step = f"{job.name} / {step.name}"

    if rule is None:
        return Diagnosis(
            platform=parsed.platform,
            failing_step=failing_step,
            cause_class="unknown",
            confidence="low",
            evidence=_last_errors(step.lines),
            where_to_look=list(LOOK_UNKNOWN),
            unknown_reason="no cause-class rule matched the error region",
            also_failed=also_failed,
            source_meta=meta,
        )

    return Diagnosis(
        platform=parsed.platform,
        failing_step=failing_step,
        cause_class=rule.cause_class,
        confidence=rule.confidence,
        evidence=evidence,
        where_to_look=list(rule.where_to_look),
        also_failed=also_failed,
        source_meta=meta,
    )


def _tail_evidence(parsed: ParsedLog) -> list[Evidence]:
    tail = []
    for job in parsed.jobs:
        for step in job.steps:
            tail.extend(step.lines[-3:])
    return [Evidence(line=l.no, text=l.text.strip()) for l in tail[-UNKNOWN_TAIL_LINES:]]


def _last_errors(lines) -> list[Evidence]:
    errs = [l for l in lines if is_error_line(l.raw)]
    return [Evidence(line=l.no, text=l.text.strip()) for l in errs[-UNKNOWN_TAIL_LINES:]]
