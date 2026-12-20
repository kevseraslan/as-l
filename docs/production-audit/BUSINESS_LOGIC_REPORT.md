# Business logic and data ownership review

## Scope

This review covers Flask question/repetition, task, reminder, notification, book, and AI route behavior in `app.py` plus connected templates. It used only the repository’s temporary SQLite test bootstrap and synthetic users/records. No user database or external AI/mail/OAuth/YouTube service was accessed.

## Invariants reviewed

| Domain | Expected invariant | Evidence/status |
|---|---|---|
| Question ownership | Private question data and mutations must be scoped to the signed-in owner. | Existing E2E evidence confirms private image owner-only access and deletion cleanup. Existing repeat-stage tests confirm another user cannot advance a question. New reminder/task tests confirm owner checks. Not every question mutation has a dedicated cross-user test. |
| Repeat scheduling | A stale/replayed request must not advance the same stage twice. | Existing CAS suite records first transition success and stale replay 409; failed attempts increment once; stage transition requires an expected count. |
| Reminder ownership and input | A reminder must refer to a question owned by the current user; allowed frequency and time need validation; same active tuple must not be duplicated. | Corrected handler enforces these invariants and 4 focused tests cover them. Current duplicate check is application-level only: simultaneous requests can still race without a DB uniqueness constraint. |
| Reminder delivery | A due active reminder should create a notification linked to its question and respect its configured period. | Scheduler now writes an unread notification with `QuestionId`. A frozen-clock test calls the scheduler twice and sees one row. The scheduler thread is not started in tests. No production scheduling/worker coordination is proven. |
| Notification privacy/read state | Only the owner may mark a notification read; repeating the action should be harmless. | Corrected route filters by `NotificationId` and `UserId`, returns 404 for foreign/missing IDs, persists `IsRead=True`, and returns idempotent success. Focused tests cover all cases plus CSRF. |
| Task ownership | A user may read/change/delete only their own task; template path must call the registered endpoint. | Focused tests confirm add/read/edit/delete persistence, foreign read/delete 404 with rows preserved, invalid create-date rejection, and missing-CSRF rejection. The active `gorevlerim.html` URL matches `/complete_task/<id>`; completion ownership/idempotence is separately covered. |
| AI learning data | Generated or analyzed content should be validated and persisted only under the user’s scope. | Browser evidence covers a mock quiz render and synthetic shorts image upload/owner read. This does not prove generated answer quality, live-provider reliability, or full solve-save flow. |

## Implemented business-logic fixes

### Reminder creation

`POST /set_reminder/<question_id>` now:

- requires authentication and a CSRF-valid mutation;
- looks up the question under `current_user.UserId` and returns 404 when absent or foreign;
- accepts `frequency` only from `daily`, `weekly`, `monthly`;
- requires a 24-hour time string matching `HH:MM` (including leading zero);
- returns the existing active reminder for the same user/question/frequency/time tuple rather than inserting another;
- persists a new active `Reminder` and returns JSON for JSON requests or flashes/redirects for form requests.

The deduplication is not concurrency-safe yet. If simultaneous reminder creation becomes an expected workload, add a DB-supported uniqueness strategy (or serialize the insert) after reviewing SQL Server and SQLite behavior.

### Reminder deletion

`POST /delete_reminder/<reminder_id>` now queries by both reminder ID and `current_user.UserId`, returning 404 for a missing or foreign reminder. Focused tests assert owner deletion, foreign/missing 404, missing-CSRF 400, and preservation of a foreign row. This avoids returning HTTP 200 for a rejected mutation.

### Additional business-route checks

`tests.test_business_routes_phase5` also covers owner-scoped favorite toggle, task CRUD, book creation/progress/quotes, and settings persistence. Task and book checks use synthetic records and assert relevant database side effects. They are route-level functional checks, not production SQL Server or browser-wide workflow proof.

### Task completion

The active task list now posts to `/complete_task/<task_id>`, the existing owner-scoped route. It returns 404 for a missing or non-owned task. Repeated owner completion remains successful and preserves the first `CompletedAt`; the regression test now asserts timestamp idempotency.

### Notifications

`Notification` now includes `IsRead` (non-null, default false) and nullable `QuestionId`. The read endpoint only selects a row matching both notification and current user; setting an already-read row is a no-op success. Scheduler-created reminder notifications store the associated `QuestionId` and leave the read flag false.

The Alembic migration `notif_isread_20261220` follows repository merge revision `7772713f46a6`. It adds `IsRead` with server default `0`, nullable `QuestionId`, and a foreign key to `Questions.QuestionId`. **The migration has not been run.** Actual production schema and current deployed revision must be inspected before any rollout; this work does not establish SQL Server upgrade or rollback safety.

## Findings not changed in this pass

- Other question mutation endpoints should receive consistent cross-user/missing-resource tests (edit, delete, hide, favorite, note, repeat, complete). Existing evidence is strongest for private images and repeat CAS, not all mutations.
- Reminder duplicate prevention is vulnerable to a race between query and insert; no database uniqueness constraint exists yet.
- Calendar/task date handling depends on valid due dates. The add-task handler requires one, but malformed/direct database records can cause list template ordering/display errors; validate date invariants on all write/update paths.
- Some report/dashboard queries embed SQL Server-style `CAST([Table].[Column] AS DATE)` and a `Questions.CompletedAt` name that is absent from the current ORM declaration. These endpoints failed under portions of the synthetic SQLite sweep. Production SQL Server execution is unverified; review schema and dialect behavior before claiming those business metrics are reliable.
- The repository model has no mail/notification delivery audit or attempt status. A successful database insert does not prove that a user received a reminder; the current scheduler creates an in-app notification only.

## Test evidence and limits

Command run after these changes:

```text
..\.venv\Scripts\python.exe -m unittest tests.test_reminders_phase3 -v
Ran 14 tests
OK
```

The test database is temporary SQLite. The suite did not run a scheduler thread, real SQL Server, live provider, or production migration. It verifies local state transitions and route responses only.

Additional targeted suite:

```text
..\.venv\Scripts\python.exe -m unittest tests.test_business_routes_phase5 -v
Ran 9 tests
OK
```

The combined full suite was not rerun after adding these tests; the coordinator owns the final run.

