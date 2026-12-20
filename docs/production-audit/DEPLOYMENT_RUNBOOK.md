# Web deployment runbook — host-neutral preparation

## Status

Preparation only. The host, database target and storage type are not selected. Do not deploy the current tree against the existing user database until legacy question image paths are migrated and the SQL Server target is validated. No credentials or production endpoints belong in this document.

## Before release

1. Select a staging host, supported Python runtime, WSGI server, SQL Server version and ODBC driver.
2. Create a disposable staging/test database and least-privilege users. Confirm the DB name and backup target before migration. Never run tests/migrations against the user database.
3. Back up the actual database and verify restore. Review/migrate the 7 legacy question image references identified read-only in Phase 3; confirm static URLs no longer expose user uploads.
4. Choose durable local disk for one host or a shared object store for multi-instance/ephemeral hosting. Test owner access, delete, backup, restore and restart/worker behavior.
5. Rotate the old SMTP application credential and the Gemini key exposed in a local test diagnostic. Store replacements and all other secrets in the host secret manager.
6. Configure real OAuth audience, HTTPS CORS allowlist, mail and only those AI providers enabled. Do not use real paid AI calls for app smoke tests unless separately approved.

## Runtime configuration

Set values in host-managed secrets/configuration, never in committed files:

- `REVISE_ENV=production`
- `SECRET_KEY` (unique cryptographically random value)
- `REVISE_DATABASE_URI` (SQL Server URI with least-privilege credentials)
- `REVISE_CORS_ORIGINS` (explicit HTTPS web origins)
- `GOOGLE_ID_TOKEN_AUDIENCES` / `GOOGLE_CLIENT_ID` for enabled OAuth
- `MAIL_PASSWORD` and any enabled provider secrets
- `REVISE_RUN_REMINDER_SCHEDULER` unset for every web worker

## Build and start

1. Build from a reviewed commit; install `requirements.txt` in a clean virtual environment.
2. Run `python -m pip_audit -r requirements.txt`, `python -m py_compile app.py config.py wsgi.py run_scheduler.py`, and the test suite.
3. Run migrations once through a controlled release job after verifying the target database identity and backup.
4. Start the WSGI server with `wsgi:application`, TLS/reverse proxy and process timeouts configured for the selected host.
5. Configure `/health/live` for liveness and `/health/ready` for readiness. Readiness returns 503 if `SELECT 1` fails and exposes no internal details.
6. Start exactly one supervised `run_scheduler.py` process if reminders are enabled. Do not set the scheduler flag in web workers. Add a distributed lease before more than one scheduler replica.

## Staging smoke and release gate

- Run automated suite with the dedicated test URI; confirm it differs from all runtime URIs.
- Exercise browser registration/login/logout, dashboard, question add/read/delete, CSRF denial, repeat CAS/replay, AI mocks and two-user isolation.
- Test real OAuth with approved staging identities; test mail delivery only to controlled addresses.
- Verify migrations, SQL Server CRUD/concurrency, logs/alerts, upload persistence and a restore/rollback drill.
- Review responsive web at 360, 390, 768, 1024 and 1440 px, then complete keyboard/screen-reader and target browser checks.
- Monitor 4xx/5xx/latency, DB, mail and provider metrics. Keep rollback compatible with the database schema.

## Storage and legacy user images

New images are saved outside the static root and require an authenticated owner route. Legacy image fields may still point into static paths. The local database read-only review found 7 such references; user database writes were not made. Migrate them from a verified backup before exposing that database to a production web process.

## Still host-specific

Domain/DNS, TLS, WSGI choice and process counts, SQL Server/ODBC, secrets manager, storage, monitoring, alert recipients, backup/RPO/RTO, migration owner and rollback owner must be supplied by the operator. No production deployment or Git push has been performed.
