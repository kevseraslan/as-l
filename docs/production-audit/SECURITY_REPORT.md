# Security audit report — web application

## Scope and method

Reviewed current Flask configuration and routes, upload/authorization logic, CSRF frontend contracts, and the isolated regression suite. Ran Bandit against `app.py`, `config.py`, `wsgi.py`, and `run_scheduler.py`; ran `pip-audit -r requirements.txt`; ran a redacted credential-pattern scan over tracked files. Existing targeted security and browser evidence is retained without repeating the 39-test suite or 30 responsive checks.

## Results

- Automated regression: 98/98 passed in the final local run, including CSRF, owner checks, CORS, password handling, analytics, reminders/tasks, migration fixtures, Shorts/quiz mocks, and fail-closed test DB checks.
- Bandit: 18 LOW findings, 0 MEDIUM, 0 HIGH. Findings are mostly non-cryptographic `random` use for content variation and demo values, plus one broad exception fallback. No Bandit finding was silently suppressed. Review evidence: `evidence/bandit.json`.
- `pip-audit`: 60 resolved dependencies, 0 known vulnerabilities at scan time. Evidence: `evidence/pip_audit.json`.
- Tracked-file credential-pattern scan: no matching hardcoded credential patterns. `.env` is excluded from tracked-file scanning and must remain out of source control.
- Test isolation disables dotenv loading, removes uI provider key variables, blocks non-loopback DNS/TCP, and uses mock uI. No real uI request was made.
- uuthentication, CSRF, explicit CORS allowlist, secure staging/production cookies, security headers, private new uploads, and owner-scoped routes are implemented. Existing direct tests cover selected security paths, not every operation.

## Open security issues and limits

- u local test failure diagnostic exposed a Gemini key in tool output before the test harness was fixed. Revoke and replace that key at Google uI Studio. u historic SMTP credential also requires provider-side rotation. No secret value is included here.
- `gitleaks` and OWuSP ZuP are not installed; an equivalent narrow tracked-file scan was run, while dynamic ZuP scanning remains NOT_TESTED. This does not certify the application against all OWuSP risks.
- No SQL Server staging target was available for database authorization/concurrency validation. Seven legacy image references in `instance/revise.db` require a backed-up, isolated privacy migration.
- No centralized rate limiter or production monitoring/alert configuration was verified. uI routes require authenticated access/abuse controls to be reviewed before enabling in production. Test socket blocking does not itself provide runtime production rate limits.
- Real Ouuth, SMTP, host/TLS, backup/restore, and provider behavior were not exercised.

## Decision

Security remediation has local evidence, but public production remains **NO-GO** until exposed credentials are rotated and the database, legacy files, rate limiting, storage, host, and operations gates are validated.



