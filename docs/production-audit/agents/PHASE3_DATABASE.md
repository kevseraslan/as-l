# Phase 3 — Database & Data Integrity

## Safety review

- Existing repeat-stage CAS implementation remains in place and covers owner, question ID, expected stage, and incomplete state in one conditional update.
- Phase 2 tests revealed that test modules independently set `REVISE_DATABASE_URI`; this was unsafe when a module imported the app first. The regression is now corrected.
- `tests/test_bootstrap.py` sets `REVISE_ENV=test` and a dedicated temporary SQLite `REVISE_TEST_DATABASE_URI` before any test imports `app`; it removes `REVISE_DATABASE_URI` from the test process.
- App startup in test mode fails closed if `REVISE_TEST_DATABASE_URI` is absent or equals `REVISE_DATABASE_URI`. A SQL Server test URI additionally requires `REVISE_TEST_SQLSERVER_ACK=ISOLATED_TEST_DATABASE_ONLY`.

## SQLite verification

The repeat-stage suite passed on temporary SQLite: stage advance, duplicate/stale replay, failed-attempt once-only increment, terminal completion, missing stage, and cross-user isolation. Subprocess tests also verify missing or shared test URI is rejected before database access.

## Isolated SQL Server procedure (not run)

1. Create a disposable SQL Server database with a name ending in `_test`; use a dedicated least-privilege test login.
2. Set `REVISE_ENV=test`, `REVISE_TEST_DATABASE_URI` to that database, and `REVISE_TEST_SQLSERVER_ACK=ISOLATED_TEST_DATABASE_ONLY` in the test process only.
3. Confirm the URI database name differs from every non-test `REVISE_DATABASE_URI`; take a pre-test backup and verify the target database banner/name before migrations.
4. Run migrations/CRUD/rollback/concurrency tests only against the disposable database. Restore or drop it after collecting results.
5. Never place production credentials in test environment variables or use a production backup as a writable test target.

No SQL Server migration, backup/restore, or parallel concurrency test was run. Target schema, ODBC driver and an explicitly isolated SQL Server test URI are not provided.

## Readiness decision

SQLite logic and fail-closed test configuration: PASS. SQL Server integration: BLOCKED. Existing academic result files and user data: not modified by this group.
