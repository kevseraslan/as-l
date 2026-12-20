# Deployment assessment

Current preview is a local Flask app, not a production deployment. The local server used for earlier checks is on 127.0.0.1:5018. Target host, production database, storage, DNS/TLS and monitoring are unspecified and not tested.

## Configuration remediated

- `SECRET_KEY`, `REVISE_DATABASE_URI`, and explicit HTTPS `REVISE_CORS_ORIGINS` are required in staging/production. Secure cookies and HSTS are enabled in these modes.
- The fixed SQL Server URI is only a development fallback. Production will fail on startup without an explicit DB URI.
- `Flask-Cors` and `google-genai` were added to requirements. A fresh temporary environment installed the manifest; import checks passed.
- Scheduler no longer starts automatically at import; configure a single controlled scheduler process only if needed.
- Uploads are limited and normalized, but storage remains local. Multi-worker/serverless production still requires durable shared object storage.

## Blocked

Phase 2 added a generic WSGI entry point and disposable SQLite liveness/readiness checks; no production WSGI process or reverse proxy was exercised. Persistent storage, migration, monitoring alerts, backup/restore, rollback drill, and host compatibility remain unverified. The deprecated `google-generativeai` use was removed and the replacement SDK paths were mock-tested. No external AI request was sent in this audit.
