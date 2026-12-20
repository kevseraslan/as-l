# Test results — REVISE final completion

## Preserved results

- Historical Phase 3 regression: **39/39 passed**.
- Historical Phase 3 responsive checks: **30/30 passed**, six routes × five widths (360, 390, 768, 1024, 1440 px). Preserved without rerun.
- Later combined baseline: 60 tests. Nine Phase 5 business-route tests were added after that baseline.

## Final combined local regression

Latest full run:

```text
..\.venv\Scripts\python.exe -m unittest discover -s tests -v
Ran 98 tests
OK
```

**Result: 98 passed, 0 failed.** The suite runs with the fail-closed temporary SQLite bootstrap. It removes provider credentials, disables dotenv and blocks non-loopback DNS/TCP. No real AI provider or academic experiment was called. The latest evidence is `scratch/full_final.log`.

After that full run, two focused research tests passed. They check the six displayed accuracy values, the chart and both output limits, and summary generation from local CSVs. The full suite was not repeated for this page change.

Warnings in prior run output included SQLAlchemy legacy `Query.get()` and `datetime.utcnow()` deprecations, plus a static-test resource warning. They did not fail the suite and should remain maintenance items.

## Browser and route evidence

- Preserved responsive evidence: 30/30 historical checks; not rerun.
- New cross-engine viewport evidence: **6/6** checks, authenticated dashboard at 320 and 1920 px in Chromium, Firefox and WebKit. Evidence: `evidence/browser_matrix_320_1920.json`.
- The new check detected and then verified a fix for icon-font fallback overflow at 320 px.
- Route smoke: **98/98 operations attempted**, 97 returned HTTP, one Google OAuth route was stopped by the egress guard, zero unexpected 5xx. Statuses: 31×200, 26×302, 4×400, 32×401, 4×404. Empty POST bodies/placeholders mean this is not full valid-flow acceptance.
- Static accessibility-name scan: 64 templates, 112 controls, 25 images; zero basic missing-name/alt findings. This is not a formal WCAG audit.

## Other retained local evidence

- Mock-only AI integration and error handling; zero external AI calls.
- Disposable migration fixture: 3/3; disposable SQLite recovery fixture: 1/1.
- Authenticated synthetic local load at 1/4/8/16/32 and separate 1/10/25/50 workers, plus a 20-second soak. See `PERFORMANCE_REPORT.md`. These results are not production capacity evidence; host-wide CPU/RAM telemetry was not reliable.
- Read-only academic data recheck in temporary copies; no academic source files or result data changed.

## Blocked or incomplete

| Check | Status | Reason |
|---|---|---|
| SQL Server migration/CRUD/concurrency/backup restore | BLOCKED | No disposable SQL Server/ODBC target supplied. |
| Live Google OAuth, SMTP or AI provider integration | BLOCKED by policy | No external service request is allowed; mocks only. |
| Migration of actual legacy user-image rows/files | BLOCKED | Requires a verified backup, isolated target and explicit user-data operation. |
| Every-page 320/1920 and full cross-browser/device matrix | PARTIAL | New 320/1920 evidence is for dashboard only; historical six-route evidence is preserved. |
| Formal WCAG/axe, full keyboard and screen-reader audit | NOT TESTED | Static name scan is not equivalent. |
| Production load, Core Web Vitals and host recovery | BLOCKED | No target host, telemetry or operational acceptance targets. |
| Independent final-review agent | PASS (local evidence review) | Source, focused boundary tests and prior browser evidence reviewed in `agents/AGENT_14_FINAL.md`; target-host acceptance remains external. |

No deploy, commit, push, live AI request or user database mutation was performed.
