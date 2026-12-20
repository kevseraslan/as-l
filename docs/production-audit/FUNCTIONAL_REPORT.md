# Functional route and template audit

## Decision

**Partial functional confidence; not a production sign-off.** The audited routes are in the Flask web application in this repository. Tests used synthetic accounts and a disposable SQLite database. No real AI, mail, OAuth, YouTube, or other external provider was called. Production SQL Server behavior and deployment behavior remain unverified.

## Route inventory and evidence counts

The current Flask application has 87 non-static route rules comprising 96 HTTP method operations (55 GET and 41 POST). The two WSGI health operations bring the inventory to 98 operations.

This pass made request-level probes for 54 of 55 GET operations (the Google OAuth redirect route was left untouched) and 35 of 41 POST operations: 89/96 app method operations were probed at least once. Six provider/input-dependent POST paths were not sent a success-shaped request: `/api/generate_shorts`, `/api/generate`, `/api/shorts/upload`, `/api/social_login`, `/generate_ai_quiz`, and `/send-message`. The two health operations are covered by the prior 39-test record. After the final route smoke sweep, **98/98 method/path operations were attempted**: 97 returned HTTP, one Google OAuth redirect was stopped by the outbound network guard, and no unexpected 5xx was observed. The original functional probes included blank-payload gates; the added smoke still is not success-shaped acceptance for every operation. Focused Phase 5 tests now add task CRUD, books/progress/quotes, favorites, settings and reminder list/delete ownership. Feature-level gaps remain listed below.

The previous Phase 3 suite remains historical evidence at **39/39**. The final combined regression after functional, analytics, migration, recovery and business-route changes is **98/98** (see `TEST_RESULTS.md`). The existing **30 responsive** browser checks were retained and not repeated. Six additional dashboard viewport checks passed at 320/1920 px across Chromium, Firefox and WebKit. New focused suites cover reminders, task completion, books/progress/quotes, favorites, settings, notification scheduling, dashboard/progress, legacy-image migration and SQLite backup/restore.

## Routes, controls, and what the evidence establishes

| User-facing area | Route/template mapping | Evidence | Status and limits |
|---|---|---|---|
| Public landing and account access | `/welcome`, `/register`, `/login`, `/logout`; `welcome_new.html`, `register.html`, `login.html`, shared navbar | Existing browser evidence: registration validation, synthetic registration/login/logout; route smoke confirms public/auth boundary and CSRF behavior | **PARTIALLY TESTED.** Google OAuth, account recovery and profile changes are not end-to-end tested. |
| Question capture and review | `/add_question`, `/edit_question/<id>`, `/view_question/<id>`, `/view_today_question/<id>`, `/delete_question/<id>`; add/edit/view templates | Existing browser evidence covers question create with image upload, private owner read, stored-XSS non-execution and delete/file cleanup. | **PARTIALLY TESTED.** Full edit, note, favorite, category filter, hide, and wrong-user operations are not all covered by browser evidence. |
| Spaced repetition | `/update_repeat_count/<id>`, `/mark_failed/<id>`, `/mark_completed/<id>`, `/next_question/<id>`; question view templates | Existing isolated evidence covers atomic stage advance, stale replay 409, and owner isolation. | **PARTIALLY TESTED.** Stage transitions have targeted regression evidence; all UI states and later-stage schedules need broader E2E coverage. |
| Reminders | `/reminders`, `/set_reminder/<question_id>`, `/get_reminders`, `/delete_reminder/<id>`; `reminders.html` | New tests cover reminder create, strict frequency/time validation, duplicate idempotence, missing/foreign question privacy, and CSRF. Scheduler test confirms one notification and frequency suppression on immediate repeat. | **PARTIALLY TESTED.** Creation and scheduler behavior are tested with synthetic SQLite. No real background thread or production DB run. Duplicate prevention is a read-before-insert check and is not protected by a database uniqueness constraint against concurrent requests. |
| Tasks and planner | `/gorevlerim`, `/add_task`, `/edit_task/<id>`, `/delete_task`, `/get_task/<id>`, `/edit_task_modal`, `/complete_task/<id>`; `gorevlerim.html` | New tests verify rendered active template uses the real completion route, owner completion persists, foreign task remains unchanged, and missing CSRF is rejected. | **PARTIALLY TESTED.** Full add/edit/delete and calendar interactions are not tested as a complete browser flow. |
| Books, listening and daily report | `/kitaplarim`, `/add_book`, `/update_book_progress/<id>`, `/add_quote/<id>`, `/listening`, `/mark_listening_watched`, `/report`; child templates of `hedefleyici.html` | New tests assert authenticated GET and empty-state/page-specific content for books, listening and report. | **PARTIALLY TESTED.** Read/render paths work in synthetic SQLite after the template block correction. Book CRUD and external YouTube embeds are not verified. |
| Dashboard, categories and progress | `/`, `/hedefleyici`, `/api/dashboard`, `/api/categories`, `/api/category_questions/<id>`, `/progress`, `/progress_report` | Empty and populated synthetic SQLite analytics tests, dashboard browser viewport evidence, route probes and final-repeat timestamp tests. | **PARTIALLY TESTED locally.** SQLite date grouping and empty-data handling were fixed and pass local tests. `Questions.CompletedAt` is represented by a model/migration change. SQL Server migration/schema compatibility and broader metric correctness remain unverified because no staging SQL Server was supplied. |
| Notifications | `/api/notifications`, `/mark_notification_read/<id>`; notification/header components | Existing notification read list was probed; new tests cover owner read, idempotent repeat, foreign/missing 404, and CSRF. Scheduler creates a `QuestionId`-linked unread notification under a frozen clock. | **PARTIALLY TESTED.** This introduces schema changes; see migration gate below. |
| AI study features | `/api/generate`, `/generate_ai_quiz`, `/api/solve-image`, `/api/save-solved-question`, `/api/generate_shorts`, `/api/shorts/upload`, `/api/save_short_to_pool`, `/api/shorts_feed` | Existing browser evidence covers a mocked AI quiz render and mocked shorts image upload/owner read. Existing unit tests mock Gemini helper behavior. | **PARTIALLY TESTED.** Do not claim live provider reliability or cost behavior. Other provider-backed success routes need mock tests and failure-shape coverage before release. |
| Security-sensitive private files | `/private/question-images/<user>/<filename>`, `/private/shorts-images/<user>/<filename>` | Existing evidence: owner gets 200, another user gets 404, anonymous request redirects, deletion removes inaccessible file. | **TESTED LOCALLY** for the synthetic local filesystem path. Shared-host storage and multiple worker behavior remain unverified. |

## Defects found and corrected in this pass

1. **Reminder route was bound to the dashboard handler.** The route decorator for `/set_reminder/<question_id>` sat directly above `index()`, so a valid request raised `TypeError: index() got an unexpected keyword argument 'question_id'`. It now has a dedicated authenticated handler. It requires a question owned by the current user, accepts only `daily`, `weekly`, or `monthly`, requires a strict `HH:MM`, returns 404 for missing/foreign questions, and returns the existing row for a duplicate active combination instead of adding another.
2. **Active task completion URL did not match the Flask route.** `gorevlerim.html` called `/complete-task/<id>` while the handler is `/complete_task/<id>`. The active template now calls the registered underscore path. The route scopes task lookup to the authenticated user; the focused test confirms an owner update succeeds and a foreign task remains unchanged (404).
3. **Three inherited pages crashed in the dashboard parent template.** `kitaplarim.html`, `listening.html`, and `report.html` define `hedefleyici_content`, but the parent did not define that block and rendered dashboard-only variables unconditionally. The dashboard main section now uses the matching block, allowing each child page to render its own content and empty state.
4. **Notification read handler was a stub.** It now sets an owner-scoped read flag, returns 404 for missing or foreign IDs, and is idempotent. The model/migration also adds a question association so scheduled reminders can be identified. The scheduler no longer passes the nonexistent `TaskId` constructor argument.
5. **Analytics failed for empty data and SQLite date expressions.** Dashboard aggregation now uses dialect-specific date grouping, `/progress` safely initializes an empty dataframe, and `/progress_report` uses a nullable `Questions.CompletedAt` field. The final repetition transition records that timestamp. Three isolated tests cover empty and populated cases. A schema migration is present but has not been applied to any real database.

## Dormant template/static route references

`tasks.html`, `task_timer.html`, and `static/js/main.js` contain legacy paths (`/complete-task`, `/start-timer`, `/stop-timer`, `/save-task-notes`, `/get-task-notes`, `/question/<id>/...`). Static search found no current route rendering/loading those files/scripts. They are therefore recorded as dormant/orphaned references, not treated as active UI defects. Do not expose them in navigation without either adding matching routes or updating them.

## Focused test result

Focused results: reminder/task/page/notification/scheduler **14/14**, analytics **3/3**, migration **3/3**, and recovery fixture **1/1**. The combined test discovery result is documented in `TEST_RESULTS.md`.

## Remaining NOT_TESTED work

- Full task CRUD plus date/filter/calendar paths; full question edit/note/favorite/hide and reminder list/delete browser workflows.
- Password-reset and security-question success flow, password change/profile settings, and valid Google identity flow.
- Provider-backed AI route success and malformed/timeout/quota handling through isolated mocks for each route; no live provider call is appropriate in QA.
- SQL Server schema, migration, query behavior, concurrency and backup/restore.
- Deployed browser/mobile API compatibility, load, shared storage, SMTP, Google OAuth, accessibility, and operations/monitoring.
- Full browser CRUD, edit/filter/search, account recovery/profile, and all modal/calendar flows remain incomplete; static route probes are not success-path E2E.
- Accessibility has a zero-finding static template scan, but formal WCAG, keyboard and screen-reader review are still incomplete.

**Migration release gate:** `migrations/versions/notif_isread_20261220.py` is based on merge head `7772713f46a6`, adds notification read/question fields and `Questions.CompletedAt`, and was not applied to any database. Before production use, review actual `Notifications`/`Questions` schema and deployed Alembic revision, then test via backup/staging. Deployment compatibility remains **BLOCKED**.

## Phase 5 targeted business-route evidence

Using the existing fail-closed `tests.test_bootstrap` temporary SQLite database, a new focused suite (`tests/test_business_routes_phase5.py`) passed **9/9** targeted tests. No real database or provider was contacted. The suite covers:

- Task create/read/edit/delete persistence, invalid create date, missing-CSRF rejection, and cross-user read/delete isolation.
- Book create, invalid page-count rejection, progress range validation and completion state, quote page validation, and foreign-book isolation.
- Favorite add/remove behavior and foreign-question denial.
- Settings GET initialization and CSRF-protected setting writes, including out-of-range repeat interval behavior.
- Reminder list owner scoping and owner deletion, plus preservation of a foreign reminder.
- Anonymous redirect for the protected settings page.

### Reproducible response-contract issue and fix

`POST /delete_reminder/<id>` initially left a foreign user's reminder unchanged but responded **HTTP 200** with `{"success": false, ...}`. The route now performs an owner-scoped lookup and returns **404** for both missing and foreign IDs, avoiding resource disclosure and a misleading success-class response. The focused regression verifies owner deletion, foreign/missing 404, missing-CSRF 400, and that unauthorized rows remain unchanged.

The route matrix was updated for methods exercised by this suite. The 9/9 result is incremental evidence; the coordinator subsequently ran the combined suite, which passed 98/98. This does not convert request-smoke-only rows into valid-payload acceptance coverage.

