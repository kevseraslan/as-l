# Backend review

## Observed architecture

Flask/Jinja with SQLAlchemy, Flask-Migrate, Flask-Login and SQL Server/ODBC defaults. Main application contains account, question/review, tasks, notifications, books, Pomodoro, social auth, upload and Gemini routes. `REVISE_DATABASE_URI` provides a deployment override; the legacy local Windows-auth URI remains a development fallback.

## Changes and checks

- CSRF now protects unsafe methods globally. `/api/csrf-token` provides bootstrap token for mobile clients; native app changes and API write-path E2E remain outstanding.
- Login accepts current PBKDF2 hashes and upgrades legacy SHA-256 on a successful login. Registration/reset/profile change use PBKDF2.
- Existing APIs remain session/cookie-oriented. No API-wide bearer-token authentication redesign was made.
- Direct app run disables debug and binds localhost. Reminder scheduler no longer starts at import.
- Isolated test DB covered CSRF enforcement, CORS, fail-closed social login, security headers, hash helper, and upload-size config. No real database writes or production-schema migration test.

## Remaining backend risks

Repeat-count changes are not proven idempotent under duplicate/concurrent requests. Some exception paths elsewhere may still return or log internal error details. Native mobile CSRF integration is a release blocker. Need two-user ownership/authorization tests, DB transaction and rollback tests, and restore tests before production.
