# Database & Data Integrity — Phase 2

## Scope

Owned only repeat-stage transitions in `app.py`, their in-repository web callers, and the isolated SQLite tests in `tests/test_data_integrity_phase2.py`. No existing database file, academic record, or production SQL Server was touched.

## Contract and implementation

- `POST /update_repeat_count/<id>`, `/mark_completed/<id>`, and `/mark_failed/<id>` require JSON/form `expected_repeat_count` in 0–2.
- Each transition uses one conditional `UPDATE` matching `QuestionId`, `UserId`, current `RepeatCount`, and `IsCompleted=False`; this is a compare-and-swap stage transition.
- The request may advance exactly one stage. A stale/replayed request receives 409. Missing/invalid expected stage receives 400. Another user’s question receives 403.
- `FailedAttempts` uses an atomic SQL expression and increments only if the same conditional transition updates one row.
- Terminal stage 2 advances once to 3 and marks complete. Any later request is rejected.
- Database exceptions roll back, log a generic message, and return 500.
- Updated callsites: `question_detail.html`, `view_question.html`, `view_today_question.html`.

## Verification

Ran `python -m unittest tests.test_data_integrity_phase2 -v` using a disposable SQLite database: **5 passed, 0 failed**. Covers successful stage advancement, sequential duplicate/stale submit, failed-attempt once-only increment, terminal transition/replay, missing stage, and cross-user isolation. SQLite tests exercise conditional update semantics but do not prove SQL Server locking/isolation behavior under multi-worker concurrency.

## Migration and remaining risk

No schema/table migration was introduced. The caller must send the stage value from the rendered state. Native/mobile clients are outside this package and must send the same field; missing field is rejected. SQL Server integration and simultaneous parallel requests against the target engine remain unverified. A stale caller must refresh question state after HTTP 409.
