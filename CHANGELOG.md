# Changelog

## [0.1.0] — 2026-11-19

First working version: a CLI and composite GitHub Action that reads a failed
GitHub Actions or Vercel log and reports the failing step, the cause class, the
evidence lines and where to look.

### Added

- Log parsing into jobs, steps and lines for GitHub Actions and Vercel formats,
  including mid-line BOM and ANSI handling.
- Eight ordered cause classes plus a first-class `unknown` that shows the last
  error lines instead of guessing.
- Text, stable JSON and GitHub job-summary output formats, plus stdin input.
- A composite Action (`action.yml`).
- Nine real failed-run fixtures with provenance in `fixtures/sources.json`, and
  four labelled format excerpts.
- A static recorded-run page and `docs/CASE_STUDY.md` (the llm-gateway docker
  build that died on a missing Python toolchain).

### Fixed

- One loose error predicate both picked the failing step and bounded the evidence
  region, so an echoed "failed" string marked the wrong step
  ([`docs/issues/2026-11-19-error-attribution-region`](docs/issues/2026-11-19-error-attribution-region.json)).
- A mid-line BOM dropped job/step parsing to the generic path
  ([`docs/issues/2026-11-19-bom-midline-gha-parse`](docs/issues/2026-11-19-bom-midline-gha-parse.json)).
- The README carried no proof image
  ([`docs/issues/2026-11-19-readme-no-proof-image`](docs/issues/2026-11-19-readme-no-proof-image.json)).
