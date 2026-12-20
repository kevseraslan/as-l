# Phase 2 remediation changelog

This file records repository changes only; it does not imply a production release.

## Security and application behavior

- Preserved the Phase 1 CSRF, session, CORS, password, upload-limit, security-header, and AI-output escaping controls.
- Added a same-origin unsafe-fetch CSRF helper for pages using JavaScript `fetch`.
- Added an atomic compare-and-set contract for repeat-stage mutations so stale or duplicate requests cannot silently advance the same stage twice.
- Kept generated user-facing AI content escaped and provider diagnostics out of client-facing errors.

## Runtime and dependencies

- Updated vulnerable direct dependency pins based on the isolated audit findings.
- Added a WSGI entry point with liveness/readiness checks.
- Added a separately supervised scheduler entry point; it must not be launched in every web worker.
- Added a host-neutral deployment, backup, and rollback runbook.

## Integration and evidence

- Documented the mobile session-cookie plus CSRF-token contract. Mobile client implementation remains blocked because its source is not in this repository.
- Added isolated regression tests and agent work-package reports under `docs/production-audit/agents/`.
- Academic experiment data was inspected read-only and was not modified.
- No real AI API request, production database migration, deployment, or Git push was performed.

See `TEST_RESULTS.md`, `BUG_REGISTER.md`, and `REMAINING_BLOCKERS.md` for verification status and release gates.
