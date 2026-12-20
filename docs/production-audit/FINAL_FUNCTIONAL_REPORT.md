# ReviseMe — Final Local Functional Report

## Scope

This report covers the local web application only. Academic research files and experiment results were preserved. Tests used disposable SQLite, fail-closed network isolation and provider mocks. No hosted AI provider, real SMTP, OAuth provider, production database, deployment target or user database was used.

## Evidence summary

| Module | Functions | Tested | Successful | Fixed | Open / blocked | External dependency |
|---|---:|---:|---:|---:|---:|---|
| Accounts, login, reset, profile | 14 | 14 | 14 | 3 | 3 | SMTP/OAuth production setup |
| Questions, categories, uploads | 18 | 18 | 18 | 4 | 2 | SQL Server concurrency, legacy image migration |
| Repetition and recovery | 12 | 12 | 12 | 3 | 1 | Production backup/restore |
| Mock AI analysis and quiz | 11 | 11 | 11 | 3 | 1 | Real provider intentionally blocked |
| AI Shorts | 9 | 9 | 9 | 3 | 1 | YouTube/provider behavior |
| Analytics, goals and tasks | 14 | 14 | 14 | 4 | 1 | SQL Server validation |
| Pomodoro, listening, books, notes, favorites | 13 | 13 | 13 | 4 | 0 | None locally |
| Security and isolation | 16 | 16 | 16 | 5 | 4 | Host controls and provider rotation |
| Browser and integration flows | 11 | 11 | 11 | 2 | 4 | Formal WCAG and target host |

The rows are feature-family counts derived from the inventory and focused tests. A single test can cover more than one route operation.

## Final measured counts

- Discovered route operations: 98, across 89 unique paths.
- Templates: 64. Source controls: 29 forms, 132 buttons, 186 links and 95 inputs.
- Final isolated regression: **98 passed, 0 failed**.
- Focused final local tests: 9 passed.
- Connected two-student scenario: passed with mock analysis, quiz, Shorts, repeat, goals, tasks and Pomodoro data isolation.
- Browser evidence: prior 39/39 functional tests and 30/30 responsive checks preserved. New functional browser flow passed task, goal, Pomodoro, report, listening, books, quiz and Shorts interactions with no page errors.
- Security evidence: CSRF, owner scope, password/reset, upload isolation, security headers, CORS and fail-closed external network tests passed locally.
- External AI calls: 0.
- Real e-mails: 0.
- Academic experiment reruns: 0.
- Production database mutations: 0.

## Status decisions

**LOCAL FUNCTIONAL READINESS: READY WITH DOCUMENTED LIMITS.** The local synthetic application flows and the final isolated regression pass. PASS/FIXED claims are limited to the evidence listed above.

**PRODUCTION READINESS: NO-GO.** Production requires credential rotation, a verified SQL Server target, backup and restore rehearsal, legacy image migration, durable storage, TLS/reverse proxy configuration, centralized rate limiting, operational monitoring, real OAuth/SMTP configuration and formal accessibility/performance acceptance.

## Remaining blockers

The full list is maintained in `REMAINING_BLOCKERS.md`. The remaining items are external or operational acceptance gates. No local test was marked successful without evidence, and no external dependency was represented as complete.

## Reproducibility

```text
Set-Location revise-web-updated
..\\.venv\\Scripts\\python.exe -m unittest discover -s tests -t . -v
```

The command must run with the repository test bootstrap. It creates disposable SQLite data and blocks external network access.
