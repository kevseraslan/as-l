# ReviseMe: Production Readiness, Remediation & Validation

## Scope and guardrails

Worktree started from `8a1b1e5` on `codex/production-remediation`. Make reversible changes in this branch. Do not deploy or publish. Do not access the desktop source tree or mutate academic raw experiment inputs/results. Use temporary SQLite and synthetic data for local tests. Do not send paid/external AI requests as part of QA.

## Audit sequence

1. Inspect source, environment and prior audit findings.
2. Resolve social identity verification, secret exposure, CSRF, CORS, weak password hashes, XSS, upload input limits and dependency configuration.
3. Validate each change in isolation and update the bug register.
4. Exercise baseline HTTP, configuration fail-closed behavior, functional flows, DB ownership/idempotency/concurrency, mobile and responsive UX.
5. Audit deployment target, backup/restore, observability, error handling, dependency vulnerabilities, and staged load.
6. Independently validate the model experiment records read-only.
7. Issue GO only when production-target checks pass; otherwise retain NO-GO and list concrete release gates.

## Current evidence

Phase 2 consolidated status: 26 local tests pass across security, frontend contract, repeat-stage integrity, and mocked AI; dependency audit and disposable WSGI health checks pass. Integration and production-target steps remain incomplete; decision remains NO-GO. See `FINAL_READINESS_REPORT.md` and `TEST_RESULTS.md` for current evidence.
