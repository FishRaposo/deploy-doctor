# Verification record — deploy-doctor

CLI piece; table per [CLI_CONTRACT](CLI_CONTRACT.md).

## Local, no infrastructure

| Check | Command | Expected | Date | Result |
|---|---|---|---|---|
| Install | none — Python 3.11+ stdlib only | interpreter ready | 2026-11-19 | PASS (Python 3.15.2) |
| Run | `python -m deploy_doctor fixtures/logs/gha-llm-gateway-40131233212-docker-gyp.log` | `missing_build_tool` diagnosis with evidence | 2026-11-19 | PASS |
| Tests | `python -m unittest discover -s tests -v` | all suites green | 2026-11-19 | PASS — 19 tests, 0 failures |
| Verify | `python scripts/verify.py` | unittest suite green | 2026-11-19 | PASS |
| Fixtures | `python -m deploy_doctor <each fixtures/logs/*.log>` | expected class per `sources.json` | 2026-11-19 | PASS — 14/14 |
| Cards | `python scripts/cards.py` | three PNGs at exactly 1000×750 | 2026-11-19 | PASS |
| Recorded page | `python scripts/build_page.py` then open `site/index.html` | command, saved input, output, run date, label visible | 2026-11-19 | PASS — "Recorded run — real CI failure" label |

Environment: Windows, Python 3.15.2, Playwright (cards only), no Docker/WSL, no keys, no network in tests or CLI.

## Live demo (GitHub Pages)

| Check | URL | Expected | Date | Result |
|---|---|---|---|---|
| Recorded run label | `https://fishraposo.github.io/deploy-doctor/` | visible "Recorded run" label | — | unverified — Pages publish is a pending owner action |
| Deep link | same | boots | — | unverified |
| Off-origin requests | same | zero | — | unverified (page is one static file, no JS, no assets) |
| Console | same | clean | — | unverified |

## Notes

- `fmt-gha-missing-env-var.log`, `fmt-gha-oom-timeout.log`, `fmt-vercel-tsc-error.log`, `fmt-unknown.log` are authored format excerpts (labelled in `sources.json`); every other fixture is a real retained failed run fetched 2026-11-19.
- The composite Action (`action.yml`) is exercised via the `github-summary` format on a saved log (`tests/test_cli.py::test_github_summary_is_markdown`); a live failed-workflow run has not happened yet — when one does, its log becomes a fixture.
