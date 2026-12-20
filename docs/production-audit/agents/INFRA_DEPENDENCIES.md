# Infra & dependency agent — Phase 2

## Task/scope

Reviewed package/runtime manifest, available deployment artifacts, WSGI readiness, scheduler lifecycle and file-storage constraints. Did not edit `app.py`, production data, or academic records.

## Changes

- `requirements.txt`: patched four vulnerable pins to the scanner’s listed fixed releases: Flask 3.1.3, python-dotenv 1.2.2, Pillow 13.0.0, Gunicorn 22.0.0. Existing other direct pins/constraints were preserved.
- Added generic WSGI `wsgi.py` with non-sensitive liveness and database readiness checks.
- Added `run_scheduler.py` for a separately launched singleton reminder process; do not set scheduler env flag on multiple web workers.
- Added `docs/production-audit/DEPLOYMENT_RUNBOOK.md`.

## Tests/evidence

- Installed full `requirements.txt` in a disposable temporary venv: PASS.
- `pip-audit -r requirements.txt` before pin fixes found 73 advisory entries (duplicate advisories included) affecting Flask, python-dotenv, Pillow and Gunicorn. After pin fixes: `No known vulnerabilities found` (PASS at scan time).
- Need confirm app startup and health endpoints against disposable SQLite after the parent integrates all concurrent changes.

## Decisions/dependencies

- Host is unknown, so no provider-specific deployment configuration or cloud storage SDK was added.
- Upload storage is still local disk. Multi-instance/serverless durability needs an explicitly selected object-storage adapter.
- Scheduler requires exactly one independently supervised process/replica; a lock/lease would be needed if the target platform can create multiple scheduler replicas.

## Remaining blockers

- No target host, OS, SQL Server/ODBC details, durable storage, TLS/proxy, secrets manager, monitoring or backup destination supplied.
- No production deployment, DB migration, backup/restore or rollback test was run.
