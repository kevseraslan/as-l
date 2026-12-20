# Final integration and regression report

## Preserved evidence

- Historical Phase 3: **39/39 automated tests** and **30/30 responsive checks** across six routes and five widths. The old responsive checks were not repeated.
- The later baseline and targeted tests were preserved. Final discovery now contains 98 tests.

## Current evidence

- Combined `unittest` discovery: **98 passed, 0 failed**. This is the latest full run documented in `TEST_RESULTS.md`.
- Existing route/viewport evidence remains intact. New browser check: authenticated dashboard at 320 and 1920 px, Chromium/Firefox/WebKit, **6/6 passed**. The run found and verified a fix for 320 px overflow.
- All 98 declared method/path operations were attempted against disposable SQLite: 97 returned HTTP; one Google OAuth route was blocked by the external-network guard; zero unexpected 5xx.
- The 98-operation request sweep uses empty POST JSON and placeholder IDs. It measures routing and error containment, not acceptance of all valid business flows.
- Focused results retained: 9/9 Phase 5 route tests, 3/3 migration fixture tests, 1/1 recovery fixture test, and prior targeted analytics/reminder/scheduler evidence.
- Independent QA review was completed against the source, evidence and focused boundary tests. It confirmed the date-window correction and recorded the remaining external gates in `agents/AGENT_14_FINAL.md`.

## Isolation and exclusions

Tests use the fail-closed test bootstrap and temporary SQLite. Provider secrets are removed, dotenv loading is disabled and non-loopback DNS/TCP are blocked. No real AI API, academic rerun, production DB mutation, deployment, commit or push occurred.

## Final status

Local test evidence passes, but feature-level acceptance remains partial. SQL Server, real-data migration, provider console actions, production host operations and manual accessibility remain release gates. Decision: **NO-GO for public production**.
