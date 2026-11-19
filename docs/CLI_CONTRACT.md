# CLI contract — the three CLI pieces

Applies to **Deploy Doctor**, **Rescue Scanner** and **Fix Bench**. The web apps (Client Portal, Docs Answer, Triage Agent) use [`DEMO_CONTRACT.md`](DEMO_CONTRACT.md), [`NO_INFRA.md`](NO_INFRA.md) and the web scaffold.

## Surface

- There is no app UI. The GitHub Pages page is a **static recorded run**.
- The page shows: the command, a redacted saved input, the output/diagnosis, the run date, the revision, a visible **Recorded run / Sample data** label, and the piece's limits.
- Nothing is analysed in the browser. No backend, no model call, no network on the page.
- Zero requests leave the origin; the console is clean; the page is readable at mobile width.
- The page is the demo; the CLI is the product.

## Local run

- Runtime is the piece's plan (Deploy Doctor: Python 3.11+, standard library only; Rescue Scanner and Fix Bench: their plan's runtime).
- No Docker, WSL, database/Redis server, cloud account or keys on the default path.
- Committed fixture logs/repos and deterministic expected output. No network in the default suite.
- One documented run command and one documented verification command.

## CI and Pages

- `ci.yml`: checkout, install the runtime, run the unit/fixture tests, run the CLI on the fixtures and assert the expected diagnosis; no services and no network; pinned actions.
- `pages.yml`: publish the static recorded-run page on `main` only; no deploy on pull requests; pinned actions.
- **Deploy Doctor's Action:** `action.yml` is a composite Action that runs the same package on a saved log and writes the result to `GITHUB_STEP_SUMMARY`. It is tested on a saved log, not a live failure.
- A failed workflow in a portfolio repo is recorded as an issue in that repo (`D-078`); it is not a reason to re-run the failure.

## Docs and cards

- `README.md`: first screen with the recorded-run link, the 2-minute CLI command and the 30-minute rules/tests.
- `docs/ARCHITECTURE.md`: runtime modes, data flow and the rule boundary.
- `docs/RULES.md` (or `TASK_FORMAT.md`/`SCORING.md` for Fix Bench): the rules, evidence and fixtures.
- `docs/ISSUE_REGISTER.md`, `docs/issues/.gitkeep`, `docs/CASE_STUDY.md`, `docs/verification.md`, `docs/CLI_CONTRACT.md`.
- `docs/verification.md` uses the CLI table below, not the web live-URL table.
- Three 1000×750 cards; the instrument card may be the CLI output. Every card carries its own limit.

## Verification record

| Check | Command / URL | Expected | Date | Result |
|---|---|---|---|---|
| Install | | runtime ready | | |
| Run | | diagnosis on the saved fixture | | |
| Tests | | all fixture tests green | | |
| Recorded page | | command, output and sample label visible | | |
| Off-origin / console | | zero requests, clean console | | |

Environment: OS, runtime version, no Docker/WSL, no keys.

## Acceptance

- CLI runs on a saved input with no network and no keys.
- Every rule has a fixture and an expected result; no rule match reports `unknown`, never a guess.
- The recorded-run page is static, labelled and linked from the README first screen.
- The case study cites a real issue record with a fixed status, failing revision, fix commit and regression test.
- No client, production or accuracy claim.
