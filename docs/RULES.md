# Rules — cause classes, evidence, fixtures

Rules live in `deploy_doctor/rules.py`, ordered most-specific first. The first rule whose pattern matches a line inside the failing step wins. Every class has a committed fixture log with an expected diagnosis (`fixtures/sources.json`).

| # | Class | What it catches | Evidence signature (examples) | Fixture |
|---|-------|-----------------|-------------------------------|---------|
| 1 | `missing_build_tool` | a native build can't find its toolchain (Python, make, g++) | `gyp ERR! find Python`, `node-gyp rebuild` fail, `You need to install ... Python`, `cl/gcc: not found` | `gha-llm-gateway-40131233212-docker-gyp.log` (real, case study) + `...40131074061` |
| 2 | `missing_env_var` | required env var unset | `environment variable X is required`, `env var X not set`, `KeyError: 'X'` | `fmt-gha-missing-env-var.log` (format; no retained real log yet) |
| 3 | `dep_mismatch` | missing package, peer/lockfile or dependabot conflict | `ERR_MODULE_NOT_FOUND`, `Cannot find module`, `ERESOLVE`, `ModuleNotFoundError`, `blocking_dependencies` | `gha-llm-gateway-40130564832-...log`, `...42517156274-dependabot-...` (both real) |
| 4 | `version_mismatch` | runtime floor vs runner | `EBADENGINE`, `Unsupported engine`, `requires node/python X`, `engine "node" is incompatible` | evidence inside `gha-llm-gateway-40130564832-...log` (real, secondary job) |
| 5 | `type_lint` | typecheck/lint failure | `error TS\d+`, `Failed to type check`, `Type error:`, `Failed to compile`, eslint/ruff/mypy errors | `gha-aria-agent-40907401248-tsc-error.log` (real) + `fmt-vercel-tsc-error.log` |
| 6 | `test_failure` | test suites fail (pytest, vitest, jest, playwright, unittest) | `FAILED tests/...`, `N failed, M passed`, `Failed Suites`, `expect(...).to* failed`, `vitest-pool` worker fail | `gha-agenttrace-42471898310-...`, `gha-evalforge-40917370319-...`, `gha-entrega-clara-42531873292-...`, `gha-policydesk-40636947697-...` (all real) |
| 7 | `build_fetch` | a network fetch the build needed failed | `E: Failed to fetch`, `Could not resolve host`, `ENOTFOUND`, `ECONNREFUSED/RESET/TIMEDOUT`, `Failed to download` | `gha-wcp-43038794387-apt-fetch-failure.log` (real) |
| 8 | `oom_timeout` | memory ceiling or timeout | `JavaScript heap out of memory`, `ENOMEM`, `exit code 137`, `Killed ... memory`, `The operation was canceled` | `fmt-gha-oom-timeout.log` (format; no retained real log yet) |
| 9 | `unknown` | no rule matched — honest fallback | last hard/soft error lines echoed, `unknown_reason` set | `fmt-unknown.log` (format) |

## Rule contract

Each rule: `id`, `cause_class`, `patterns`, `where_to_look`, `confidence`, `max_evidence`. Wrong diagnoses are bugs: the real log is committed as a fixture and recorded in `docs/issues/` before the rule is fixed.

## Fixture provenance

Real logs were fetched 2026-11-19 with `gh run view --log` from the owner's public repos (`fixtures/sources.json` records run id, repo, revision and workflow). `fmt-*` files are authored excerpts that pin a format or a class with no retained real log — they are labelled, never presented as real failures. Two classes (`missing_env_var`, `oom_timeout`) have format fixtures only; the README and this page say so.

## Adding a rule

1. Commit a real log (redacted) as a fixture, or a labelled `fmt-*` excerpt if no real source exists.
2. Write the expected diagnosis in `fixtures/sources.json`.
3. Add the rule above the `unknown` fallback in specificity order.
4. `python -m unittest discover -s tests -v` must stay green.
