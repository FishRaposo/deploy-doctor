# Contributing

This is a personal portfolio piece. The most useful contribution is a real failed
log the cause-class rules get wrong — that is exactly how the rules were built.

## Run it

```sh
python -m deploy_doctor fixtures/logs/gha-llm-gateway-40131233212-docker-gyp.log
```

Python 3.11+ and the standard library only. No install step, no keys, no network.

## Before opening a pull request

```sh
python scripts/verify.py
```

That runs the unittest suite, including the fixture expectations. A new cause
class needs: a rule, at least one real or labelled-format fixture, an expected
class in `fixtures/sources.json`, and a test.

## Conventions

- Conventional commit subjects (`fix:`, `feat:`, `docs:`, `test:`, `chore:`).
- A new fixture from a real failed run should record its run id, revision and
  provenance in `fixtures/sources.json`; an authored excerpt must be labelled as
  one.
- When no rule fits, the tool must keep reporting `unknown` with the last error
  lines. A guess is a regression.

## Reporting a security issue

Use [SECURITY.md](SECURITY.md), not a public issue.
