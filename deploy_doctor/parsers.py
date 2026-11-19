"""Log parsers: normalize GitHub Actions and Vercel logs into ParsedLog.

Supported shapes:
- `gh run view --log` combined output: `job<TAB>step<TAB><rfc3339> <msg>`.
- Raw GitHub job logs: `<rfc3339> <msg>` (##[command]/##[group] markers kept).
- Vercel build logs: `[hh:mm:ss.mmm] <msg>` plus untimestamped lines.
- Anything else: platform "unknown", one job/step, lines kept verbatim.

Two error tiers: HARD marks a step as failed (##[error], exit codes, tool
signatures). SOFT only marks evidence/context (the word "failed" inside an
echo does not make a step a failure).
"""

from __future__ import annotations

import re

from .models import Job, LogLine, ParsedLog, Step

ANSI_RE = re.compile(r"\x1b\[[0-9;?]*[a-zA-Z]|\x1b\][^\x07]*\x07|\x1b[()][0-2]")
RFC3339_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d+Z?")
VERCEL_TS_RE = re.compile(r"^\[\d{2}:\d{2}:\d{2}\.\d{3}\]")
VERCEL_RUN_RE = re.compile(r'^Running "([^"]+)"')

HARD_ERROR_RES = [
    re.compile(r"##\[error\]", re.I),
    re.compile(r"\bnpm error\b", re.I),
    re.compile(r"\bERR_\w+\b"),
    re.compile(r"\bFATAL ERROR\b", re.I),
    re.compile(r"\bFAILED\b"),
    re.compile(r"exit code[: ]+[1-9]\d*", re.I),
    re.compile(r"exited with [1-9]\d*", re.I),
    re.compile(r"did not complete successfully", re.I),
    re.compile(r"Failed to (?:compile|build|type ?check)\b", re.I),
    re.compile(r"^E:\s"),
    re.compile(r"\bAssertionError\b"),
    re.compile(r"\bTraceback\b"),
    re.compile(r"\bpanic\b"),
]

SOFT_ERROR_RES = [
    re.compile(r"\bfailed\b", re.I),
    re.compile(r"\bError\b"),
    re.compile(r"\berror TS\d+", re.I),
    re.compile(r"\berror:\s", re.I),
    re.compile(r"expect\(.*\)\.to\w+", re.I),
]

GROUP_OPEN_RE = re.compile(r"##\[group\](.*)")


def strip_ansi(text: str) -> str:
    return ANSI_RE.sub("", text)


def is_hard_error(raw: str) -> bool:
    return any(p.search(raw) for p in HARD_ERROR_RES)


def is_soft_error(raw: str) -> bool:
    return any(p.search(raw) for p in SOFT_ERROR_RES)


def is_error_line(raw: str) -> bool:
    return is_hard_error(raw) or is_soft_error(raw)


def detect_platform(text: str) -> str:
    """Pick the platform by the dominant timestamp/row shape, not keywords."""
    gha = vercel = 0
    for line in text.splitlines()[:400]:
        clean = line.replace("﻿", "")
        parts = clean.split("\t")
        if len(parts) >= 3 and RFC3339_RE.match(parts[2].strip()):
            gha += 1
        elif VERCEL_TS_RE.match(clean):
            vercel += 1
    if gha or ("##[" in text or "Process completed with exit code" in text):
        return "github-actions"
    if vercel or "Running build in" in text:
        return "vercel"
    return "unknown"


def parse(text: str) -> ParsedLog:
    platform = detect_platform(text)
    if platform == "github-actions":
        jobs = _parse_gha(text)
    else:
        jobs = _parse_generic(text, split_on_run=platform == "vercel")
    return ParsedLog(platform=platform, jobs=jobs, line_count=text.count("\n") + bool(text))


def _group_name(raw: str) -> str | None:
    m = GROUP_OPEN_RE.search(raw)
    return m.group(1).strip() if m else None


def _parse_gha(text: str) -> list[Job]:
    jobs: list[Job] = []
    job_map: dict[str, Job] = {}
    cur_job: Job | None = None
    cur_step: Step | None = None
    cur_group = ""

    def step_for(job: Job, name: str) -> Step:
        nonlocal cur_step
        if cur_step is None or cur_step.name != name:
            cur_step = Step(name=name)
            job.steps.append(cur_step)
        return cur_step

    for i, raw_line in enumerate(text.splitlines(), start=1):
        line = strip_ansi(raw_line).replace("﻿", "")
        parts = line.split("\t")
        ts = ""
        if len(parts) >= 3 and RFC3339_RE.match(parts[2].strip()):
            job_name, step_name = parts[0].strip(), parts[1].strip()
            rest = "\t".join(parts[2:]).strip()
            ts, _, msg = rest.partition(" ")
        else:
            job_name = cur_job.name if cur_job else "(log)"
            step_name = ""
            msg = line.strip()
            if not job_name:
                job_name = "(log)"

        job = job_map.get(job_name)
        if job is None:
            job = Job(name=job_name)
            job_map[job_name] = job
            jobs.append(job)
        cur_job = job

        group = _group_name(msg) or _group_name(line)
        if group:
            cur_group = group

        if step_name and step_name != "UNKNOWN STEP":
            name = step_name
        elif cur_group:
            name = cur_group
        else:
            name = "(output)"

        step_for(job, name).lines.append(LogLine(no=i, text=msg, raw=line, ts=ts))
    return jobs


def _parse_generic(text: str, *, split_on_run: bool = False) -> list[Job]:
    job = Job(name="(log)")
    step = Step(name="(output)")
    job.steps.append(step)
    for i, raw_line in enumerate(text.splitlines(), start=1):
        line = strip_ansi(raw_line).replace("﻿", "")
        body = VERCEL_TS_RE.sub("", line).strip()
        if RFC3339_RE.match(body):
            body = body.split(" ", 1)[-1]
        if split_on_run:
            m = VERCEL_RUN_RE.match(body)
            if m:
                step = Step(name=m.group(1))
                job.steps.append(step)
                continue
        step.lines.append(LogLine(no=i, text=body, raw=line))
    return [job]
