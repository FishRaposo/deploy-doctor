# Case study — Deploy Doctor

**Offer:** `L3`/`G3` emergency bug-fix and broken-deploy rescue
**Live demo:** <https://fishraposo.github.io/deploy-doctor/> *(publish pending — owner action)*
**Source:** <https://github.com/FishRaposo/deploy-doctor> *(remote pending — owner action)*

## The problem

A failed build produces a wall of log. The person staring at it needs the failing step, the likely cause class and the evidence before touching code or redeploying — not a generic "check your config" or a bot that guesses.

## What was built

A Python 3.11+ standard-library CLI and composite GitHub Action that parses a saved GitHub Actions or Vercel log into jobs/steps/lines, finds the step that actually failed, applies eight ordered cause-class rules, and prints the diagnosis with evidence line numbers — or says `unknown` and shows the last error lines instead of guessing.

## What it proves — a real failed build, diagnosed and fixed

**Failing run:** [`FishRaposo/llm-gateway` run `40131233212`](https://github.com/FishRaposo/llm-gateway/actions/runs/40131233212) (CI, revision `9c0cc9f8`, 2026-10-29 — log retained in `fixtures/logs/`).

The run's `docker-build` job failed inside `npm ci`: `better-sqlite3` runs `node-gyp rebuild`, which needs a Python interpreter and build toolchain the `node:22-slim` image does not have.

Deploy Doctor's actual output on the saved log:

```
failing step:  docker-build / Run docker build .
cause class:   missing_build_tool
confidence:    high
evidence:
  L410: #9 2.855 npm error gyp ERR! find Python
  L411: #9 2.855 npm error gyp ERR! find Python Python is not set from command line or npm configuration
```

**The real fix:** commit `aee8c800` in llm-gateway — *"Dockerfile: build toolchain in builder stage for better-sqlite3"* — merged in PR #13. The diagnosis points exactly there: "the build stage/image that compiles native modules (Dockerfile toolchain)". The same failure had already burned two earlier runs on `f9e75797` and `a14aa8d0` before the fix landed — exactly the situation this tool shortens.

**Regression fixture:** the saved log is committed under `fixtures/logs/`; `tests/test_fixtures.py` asserts `missing_build_tool` on it on every run.

## What it does not prove

- It explains failures; it does not fix them or prove incident-response work.
- Fixtures cover GitHub Actions from real runs plus two format-only classes (`missing_env_var`, `oom_timeout`) and one Vercel format fixture — Vercel coverage is format-pinned, not real-run proven.
- Nine real logs is evidence the rules work on these failures, not coverage of every deploy shape.

## What went wrong

Building the analyzer against the real logs surfaced a real defect, registered as [`docs/issues/2026-11-19-error-attribution-region.json`](issues/2026-11-19-error-attribution-region.json): one loose error predicate both picked the failing step and bounded the evidence region, so an `echo "collector failed to start"` line marked a `mkdir` step as failed and three real logs reported `unknown`. The fix split error detection into hard markers (step failure) and soft lines (evidence); the regression test is `test_failing_jobs_only_hard_errors`. A second record, [`2026-11-19-bom-midline-gha-parse.json`](issues/2026-11-19-bom-midline-gha-parse.json), covers a mid-line BOM that dropped job/step parsing to the generic path.

## What I would change

Classify per failing *job* rather than reporting only the first — multi-job runs already surface `also_failed`, but a per-job diagnosis list is the honest next step.

## 60-second explanation

Deploy Doctor reads a failed CI log the way a senior engineer does: find the step that actually failed, match the error signature against known cause classes, and show the evidence lines. When it doesn't recognize the failure it says `unknown` instead of guessing. Its proof is a real llm-gateway CI run whose docker build died on a missing Python toolchain — the tool names that class in one command, and the commit that fixed the repo did exactly what the diagnosis pointed at.
