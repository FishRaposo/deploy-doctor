# AGENTS.md — Deploy Doctor

## What this repo is

A command-line tool and GitHub Action that reads a failed build or deploy log and reports the failing step, the cause class, the log lines that are the evidence and where to look.

Type: CLI + GitHub Action (supporting). Portfolio piece of Fish (Vinícius Raposo), Full-Stack & AI Engineer. First working version 2026-11-19 (analyzer, 9 real fixtures, Action, recorded page).

## Read first

- `README.md` — what the piece does and the 30-second / 2-minute / 30-minute path.
- `docs/ARCHITECTURE.md` — runtime modes, data flow, the decision boundary.
- `docs/ISSUE_REGISTER.md` — the issue-register rule and record format (summarised below).
- `docs/NO_INFRA.md`, `docs/CLI_CONTRACT.md`, `docs/CASE_STUDY.md`, `docs/verification.md`.
- `docs/RULES.md` (each cause class, its evidence pattern, its fixture log).

## Register every issue you find

This is a standing instruction for every agent and person working in this repo. The records are the data for Fix Bench and for this repo's case study.

1. **When you find an issue, register it before you fix it.** An issue is any real defect: a misclassified log, a rule that matches the wrong line, a log format the parser cannot read, a failed build of this repo itself; also any failed build or CI run, failing or flaky test, tool or review finding, security gap, or doc that caused a wrong action. Issues you caused yourself count.
2. **Write one file:** `docs/issues/<YYYY-MM-DD>-<short-slug>.json`, in the format in `docs/ISSUE_REGISTER.md`. Start with `"repo": "deploy-doctor"`, `"status": "open"`, the symptom, the exact commands that reproduce it, and `failing_revision` (commit the failing state first if it is not committed).
3. **Fix it with a regression test** that fails before the fix and passes after.
4. **Update the same file:** `fix_commit`, `regression_test`, `root_cause`, `"status": "fixed"`, and `bench_candidate` (`yes` only if a test decides pass or fail, the failing revision is committed, and the fix is one bounded change).
5. **Never delete a record** and never stage an issue to have one. A mistaken record is marked `not-a-bug` with the reason.
6. **No secrets, keys, personal data, client names or client code** in a record.
7. **Say it in your report:** every hand-back lists the issue ids you registered or updated, or says "no issues found".

The hub collects these files into its central register with `python scripts/collect_issues.py` (run from the hub root). This repo's file is the source; correct it here.

## Rules for this piece

- It explains a failure. It never changes code, never redeploys, never uploads a log anywhere.
- Deterministic rules over log text: no model call, no key, no network on the default path. Python 3.11+, standard library only.
- When no rule matches, report `unknown` with the last error lines. Never guess a cause.
- Every rule has a fixture log and an expected diagnosis. A real failed build that the tool got wrong becomes a new fixture. Fixture logs come only from real runs in the owner's repos, new or earlier and public (`D-081`), redacted before commit; never reintroduce or re-run a failure to get one.
- When the Action reports a failed build in any portfolio repo, that failure is an issue: register it in the repo where it happened.

## Rules for every piece

- **Real, not staged.** No fake broken state, no synthetic rescue, no invented result. The case study names a real issue from `docs/issues/`.
- **No-infra local run.** Use the piece's runtime only: Deploy Doctor is Python 3.11+ and the standard library, with no Node/npm. No Docker, WSL, database server, cloud account or key on the default path. Real adapters are optional and behind an explicit flag.
- **No claims.** Nothing in the repo says it has users, clients, payments or production use, and no metric appears without the dated run that produced it.
- **Run a real check before reporting done:** the repo's verification command, or the tests that exercise the change. A syntax check does not count. If a check could not run, say which and why.
- **Keep the docs current:** a change to behaviour updates the README, the affected `docs/` file and this file in the same change.
- **Owner-only actions:** pushing, opening the repo to the public, releases, Pages deploys, pins, spending money on a model or service, and any message or pull request outside this repo are Fish's. Commit locally; prepare the rest and name what is left for him.
- **English**, plain and factual.

## Commands

```sh
# install: none — Python 3.11+ standard library only (Playwright only for cards)
python -m deploy_doctor fixtures/logs/gha-llm-gateway-40131233212-docker-gyp.log   # run
python -m deploy_doctor <log> --format json                                       # stable JSON
python scripts/verify.py                                                        # verify (unittest)
python scripts/build_page.py                                                    # build site/
python scripts/cards.py                                                         # render cards (needs playwright)
```
