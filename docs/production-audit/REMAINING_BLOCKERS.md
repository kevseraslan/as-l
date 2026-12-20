# Remaining release gates — web application

Decision remains **NO-GO for public production** until target-specific items below are verified. Native Android/iOS source and integration are outside scope and do not block this web release.

## Data and image privacy

- The actual local `instance/revise.db` was opened read-only. It has 7 question image references using legacy non-private paths; each corresponding local file exists. Existing rows/files were not changed.
- Before release, take and verify a backup, migrate those seven image references/files through a reviewed one-time job, verify owner-only access and deletion, and test rollback. Do not rely on the legacy static URL fallback for user images.

## Database and storage

- No isolated SQL Server/ODBC target was supplied. Schema/migration, CRUD, two-user isolation, concurrent repeat updates, transaction rollback, backup and restore remain unverified against SQL Server.
- New uploads are stored on local per-instance disk. The selected host must provide durable disk and backups for a single-host release. Ephemeral or multi-instance hosting requires shared object storage plus cross-worker access/deletion tests.
- Scheduler must be one separately supervised process; multi-replica operation needs a distributed lease.

## Credentials, services and operations

- Rotate the previously exposed SMTP app credential at the provider; supply new secrets through the host secret manager.
- Revoke and replace the Gemini API key that appeared in a local test failure diagnostic. Test diagnostics have been corrected to avoid printing environment contents.
- Configure the target OAuth client/audience, CORS origins, mail settings and only the AI providers enabled for users. Local browser AI tests use mocks; no paid or real provider request was made.
- Select host, TLS/reverse proxy, WSGI runtime/process limits, alerting/log destination, backup destination, RPO/RTO and rollback owner.

## Quality evidence

- Core web routes, registration/login/logout, dashboard, question add/upload/delete, repeat CAS, mocked AI quiz/shorts, CSRF and sampled cross-user access passed headless Chromium on the five required widths.
- Formal keyboard/screen-reader and WCAG/axe review, Lighthouse/Core Web Vitals, and target-host load testing are still open. Local Chromium/Firefox/WebKit dashboard checks and authenticated synthetic load evidence are recorded.

## Out of scope

Native Android/iOS app implementation, source search, native CSRF integration and native app QA are not part of this release gate.
