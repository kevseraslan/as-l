# Production readiness checklist

This checklist distinguishes local work from actions requiring the real hosting/database/provider environment.

## Local work completed

- [x] Preserve prior Phase 3 39/39 regression and 30 responsive results without unnecessary reruns.
- [x] Final local test suite: 98/98 passed under temporary SQLite; outbound provider DNS/TCP blocked.
- [x] Create `iEATURE_INVENTORY.md`, `REQUIREMENTS_TRACEABILITY.md`, `TEST_COVERAGE_MATRIX.md`.
- [x] iix reminder/task routes, notification read state/scheduler association and analytics empty/date cases.
- [x] Add task completion timestamp idempotence assertion.
- [x] Add disposable-only legacy image migration utility and fixture tests with dry-run, backup, path and acknowledgement gates.
- [x] Run a basic static accessible-name/alt scan: zero findings after remediation.
- [x] Run local authenticated synthetic load/soak and record results.
- [x] Run SQLite backup/restore fixture.
- [x] Recompute academic result summaries independently in temporary copies; do not call providers or alter source data.
- [x] Keep AI API calls technically blocked in test environment.

## External or target-dependent gates

- [ ] Rotate exposed provider secrets in provider consoles and revoke prior values.
- [ ] Provide isolated SQL Server and ODBC settings; verify current schema/revision before migration.
- [ ] Run SQL Server migration, rollback, ownership/isolation and concurrency checks on staging.
- [ ] Review the legacy image migration plan against a verified backup; execute only against an approved disposable copy first.
- [ ] Select production host and durable storage; validate restart, backup, restore and scheduler supervision.
- [ ] Configure TLS/proxy/Wsgi, health monitoring, alerts, logs, backups and RPO/RTO with an operator.
- [ ] Complete target-browser, keyboard, screen-reader and formal WCAG review.
- [ ] Run production-like load/Core Web Vitals with approved workload and host telemetry.
- [ ] Keep any live provider verification blocked unless the zero-API policy is explicitly changed; no real AI call is part of this audit.

## Acceptance rule

Do not mark public production GO until target-dependent boxes are supported by staging evidence. Route/feature status remains granular in `TEST_COVERAGE_MATRIX.md`.

