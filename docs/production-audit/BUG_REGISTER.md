# Bug and remediation register — Phase 3 web scope

| ID | Severity | Finding | Remediation / evidence | Status |
|---|---|---|---|---|
| SEC-01 | Critical | Social login accepted insufficiently verified identity claims. | Verify Google token signature, configured audience and `email_verified=True`; negative verifier cases covered by mocks. | Code/test PASS; real staging OAuth BLOCKED. |
| SEC-02 | High | Identity request details could leak in logs. | Removed request-body/email logging; generic user response and sanitized event. | Local review PASS. |
| SEC-03 | High | Unsafe web requests could omit CSRF validation. | CSRF enabled; web forms/fetch add token; missing-token browser request returned 400; logout verified with POST. | Automated and browser PASS. Native clients are out of scope. |
| SEC-04 | Medium | CORS could reflect arbitrary origins. | Explicit allowlist; test verified untrusted origin not reflected. | PASS locally; host origins must still be set. |
| SEC-05 | Critical | SMTP app credential existed in historical tracked source/config. | Removed from runtime source; `MAIL_PASSWORD` comes from environment. | Code PASS; provider-side rotation remains open. |
| SEC-06 | High | Passwords used a fast hash. | PBKDF2-SHA256 at 600,000 rounds for new/updated passwords; successful legacy login upgrades supported. | Mock/local PASS; production DB conversion not run. |
| SEC-07 | High | Runtime/test configuration could use unsafe fallback or shared DB URI. | Production fails closed; test mode requires dedicated URI distinct from runtime URI. | Automated fail-closed PASS. |
| SEC-08 | Medium | Model/user text could be inserted into quiz HTML unsafely. | Dynamic quiz text escaped before insertion. Headless quiz and stored-script checks passed. | Local/browser PASS for sampled flows. |
| SEC-09 | High | New uploaded question/short images were public or unguarded. | Authenticated writes, image decode/re-encode, per-user private paths, owner-only routes, owner-scoped shorts actions and question image cleanup. Browser verified owner 200, cross-user 404, anonymous 302, deletion 404. | New-upload flow PASS. **Legacy public paths remain a release blocker.** |
| SEC-10 | High | Test suite could inherit the local SQL Server URI before app import. | Bootstrap sets test env and temporary SQLite URI before imports; app rejects missing/shared test URI and SQL Server requires explicit isolated-test acknowledgement. | Automated PASS; real SQL Server target absent. |
| SEC-11 | High | A failing test assertion included the process environment in its diagnostic output, which exposed a Gemini key in the local test log. | Disabled dotenv loading in tests; changed the assertion to report only the variable name; provider key must be revoked and replaced. | Test-side fix PASS; provider-side rotation BLOCKED until the user performs it. |
| UI-01 | Medium | Registration validation did not respond consistently to typing automation/input events. | Password matching now listens to `input` and `change`; mismatched and matching submissions browser-tested. | PASS. |
| UI-02 | Medium | Add-question page had a fixed left margin and title/breadcrumb overflow on phone widths. | Responsive main margin/padding, wrapped breadcrumb, stacked title action. Headless widths 360 and 390 passed. | PASS. |
| UI-03 | Low | Header controls overflowed dashboard by 6 px at 768 px. | Reduced modern header padding. Dashboard now fits at 768 px. | PASS. |
| UI-04 | Medium | JavaScript CSRF helper was served as `text/plain`. | Explicit JavaScript MIME registration and regression test. | PASS. |
| UI-05 | Medium | At 320 px, the dashboard had 382 px document width when the remote icon font was unavailable; icon ligature fallback text expanded the header. | Bound `.material-symbols-outlined` to a one-em box with overflow hidden and no wrapping. Authenticated dashboard checks at 320 and 1920 px passed in Chromium, Firefox and WebKit (6/6). | Local viewport regression PASS; only dashboard was checked at these two widths. |
| DATA-01 | High | Repeat counter had replay/race/lost-update risk. | Conditional compare-and-set checks question, owner, expected stage and incomplete state; stale replay 409. Browser and SQLite tests passed. | SQLite PASS; SQL Server concurrency BLOCKED. |
| BIZ-01 | Medium | Foreign reminder deletion returned a success-shaped response despite leaving the row unchanged. | Missing and foreign IDs now return 404; owner deletion, foreign row preservation and CSRF are asserted in Phase 5 tests. | Local temporary SQLite PASS. |
| BIZ-02 | Medium | Task completion could overwrite the original completion timestamp on replay. | Completion handler now preserves first timestamp; focused test asserts idempotence. | Local temporary SQLite PASS. |
| DB-01 | High | SQLite `CAST(datetime AS DATE)` dashboard aggregation raises a date conversion error. | SQLite-specific `date()` expression; SQL Server retains `CAST`. Browser dashboard loaded at five widths. | SQLite browser PASS; SQL Server path unverified. |
| DEP-01 | High | Deprecated Gemini SDK and missing direct dependency. | Pinned supported `google-genai` range and migrated all application call paths. Mocks cover core outcomes. | Code/mocks PASS; live provider NOT RUN. |
| DEP-02 | High | Target SQL Server/ODBC and DB migration not supplied. | Environment-driven URI and host-neutral runbook. | BLOCKED pending isolated target. |
| DEP-03 | High | Scheduler could run in each web worker; local file storage may not persist. | Dedicated `run_scheduler.py`; web WSGI process leaves scheduler flag unset. New file paths are per-instance private; host durability requirements documented. | Process design PASS; live supervisor/shared storage NOT RUN. |

## Current evidence

The automated suite is **98/98 PASS**, including tests that remove AI provider credentials, block external DNS/TCP, and reject live Gemini client creation in test mode. The historical 30 responsive checks remain intact; six new checks cover the authenticated dashboard at 320/1920 px in Chromium, Firefox and WebKit. See `TEST_RESULTS.md`, `PHASE3_BROWSER_RESULTS.json` and `evidence/browser_matrix_320_1920.json`.

## Release blockers

- The read-only local `instance/revise.db` contains 7 legacy question image references that do not use the new private marker and whose files exist in the static path. Do not expose this database on a production host until a backed-up, reviewed migration secures those files.
- Isolated SQL Server migration/concurrency/backup-restore evidence, real OAuth/SMTP setup, secret rotation, durable storage decision and target operations are not complete.
- Full-page non-Chromium browser coverage, manual keyboard/screen-reader review, formal WCAG audit and production authenticated load testing remain open.

Native Android/iOS implementation and integration are outside the web release scope and are not blockers. No production deployment, commit, or push was done.



