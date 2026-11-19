"""CLI: `python -m deploy_doctor <logfile> [--format text|json|github-summary]`.

Reads a saved log (file or `-` for stdin), prints or writes the diagnosis.
Exit codes: 0 = diagnosis produced (including `unknown`); 2 = input/usage error.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .analyzer import analyze
from .models import Diagnosis
from .parsers import parse

FORMATS = ("text", "json", "github-summary")


def _read_input(path_arg: str) -> str:
    if path_arg == "-":
        return sys.stdin.read()
    return Path(path_arg).read_text(encoding="utf-8", errors="replace")


def _text(d: Diagnosis) -> str:
    lines = [
        "Deploy Doctor — diagnosis",
        f"platform:      {d.platform}",
        f"failing step:  {d.failing_step}",
        f"cause class:   {d.cause_class}",
        f"confidence:    {d.confidence}",
    ]
    if d.unknown_reason:
        lines.append(f"unknown:       {d.unknown_reason}")
    lines.append("evidence:")
    if d.evidence:
        lines += [f"  L{e.line}: {e.text}" for e in d.evidence]
    else:
        lines.append("  (none)")
    lines.append("where to look:")
    lines += [f"  - {w}" for w in d.where_to_look]
    if d.also_failed:
        lines.append(f"also failed:   {', '.join(d.also_failed)}")
    return "\n".join(lines)


def _summary(d: Diagnosis) -> str:
    ev = "\n".join(f"- `L{e.line}` {e.text}" for e in d.evidence) or "- (none)"
    look = "\n".join(f"- {w}" for w in d.where_to_look)
    also = f"\n**Also failed:** {', '.join(d.also_failed)}\n" if d.also_failed else ""
    unknown = f"\n> {d.unknown_reason}\n" if d.unknown_reason else ""
    return (
        f"## Deploy Doctor — `{d.cause_class}`\n\n"
        f"**Platform:** {d.platform} · **Failing step:** `{d.failing_step}` · "
        f"**Confidence:** {d.confidence}{unknown}{also}\n"
        f"### Evidence\n{ev}\n\n### Where to look\n{look}\n"
    )


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        prog="deploy_doctor",
        description="Explain a failed build/deploy log: failing step, cause class, evidence, where to look.",
    )
    ap.add_argument("logfile", help="saved log path, or '-' for stdin")
    ap.add_argument("--format", choices=FORMATS, default="text")
    ap.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    args = ap.parse_args(argv)

    try:
        text = _read_input(args.logfile)
    except OSError as exc:
        print(f"deploy_doctor: cannot read {args.logfile}: {exc}", file=sys.stderr)
        return 2

    diag = analyze(parse(text), source="<stdin>" if args.logfile == "-" else args.logfile)

    if args.format == "json":
        print(diag.to_json())
    elif args.format == "github-summary":
        print(_summary(diag))
    else:
        print(_text(diag))
    return 0


if __name__ == "__main__":
    sys.exit(main())
