# Deploy Doctor

**Reads a failed build log and names the cause, not the symptom.**

A CI failure is four thousand lines of output with one line that matters. Deploy Doctor reads the log, classifies the failure and prints the line that caused it — so the fix starts in seconds instead of after a scroll.

[**Live demo**](https://fishraposo.github.io/deploy-doctor/)

## What you get

- Cause classes for dependency, environment, build and runtime failures
- The exact evidence line behind the diagnosis
- Exit code you can gate a pipeline on, and a JSON mode for tooling
- Runs offline: no network, no credentials

---
Reads a failed GitHub Actions or Vercel build log and reports the **failing step**, the **cause class**, the **evidence lines** and **where to look**. A CLI and a GitHub Action; it explains — it never edits code or redeploys.

![Deploy Doctor — diagnosis of a real failed CI run](docs/images/portfolio/cover.png)

## 30 seconds

```sh
python -m deploy_doctor fixtures/logs/gha-llm-gateway-40131233212-docker-gyp.log
```

```
cause class:   missing_build_tool
confidence:    high
evidence:
  L410: #9 2.855 npm error gyp ERR! find Python
  ...
```

Python 3.11+, standard library only. No keys, no network, no Docker.

## 2 minutes

```sh
python -m deploy_doctor <your-log>                    # text report
python -m deploy_doctor <your-log> --format json      # stable JSON schema
python -m deploy_doctor <your-log> --format github-summary   # markdown for job summaries
python -m deploy_doctor - < build.log                 # stdin
```

Save a GitHub Actions log with `gh run view --log <run-id> > build.log` or paste a Vercel build log. When no rule matches, the tool reports `unknown` with the last error lines — never a guess.

## 30 minutes

- `docs/ARCHITECTURE.md` — parser → rules → diagnosis data flow.
- `docs/RULES.md` — the eight cause classes, their evidence patterns and fixtures.
- `fixtures/` — nine real failed-run logs fetched from the owner's public repos on 2026-11-19 (`fixtures/sources.json` has run ids, revisions and provenance), plus four labelled format excerpts.
- `docs/CASE_STUDY.md` — the real llm-gateway docker-build failure this tool diagnoses and the commit that fixed it.
- `tests/` — 19 unittest tests, no network.

Verify everything: `python scripts/verify.py`

## Cause classes

`missing_env_var` · `dep_mismatch` · `version_mismatch` · `missing_build_tool` · `type_lint` · `test_failure` · `build_fetch` · `oom_timeout` · `unknown`

## What it does not do

- Never changes code, redeploys or uploads a log anywhere.
- GitHub Actions and Vercel logs; Next.js and Python/FastAPI signals. Other platforms may parse but are not promised.
- It explains a failure; the fix is still yours.

## Part of the stack

[Client Portal](https://github.com/FishRaposo/client-portal) · [Docs Answer](https://github.com/FishRaposo/docs-answer) · [Rescue Scanner](https://github.com/FishRaposo/rescue-scanner) · [Triage Agent](https://github.com/FishRaposo/triage-agent) · [Fix Bench](https://github.com/FishRaposo/fix-bench)

Two flagships and four supporting pieces. Client Portal and Docs Answer carry the deepest work; Deploy Doctor explains the build failure before Rescue Scanner audits the app, Triage Agent is the approval-gated workflow, and Fix Bench turns each real defect into a scored task.

## License

MIT © Vinícius Raposo — see `docs/CASE_STUDY.md` for the real failure it explains.
---

Built by [Vinícius Raposo](https://fishraposo.github.io) — more work, and contact for fixed-price engagements.
