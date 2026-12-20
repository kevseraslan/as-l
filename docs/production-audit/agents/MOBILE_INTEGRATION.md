# Mobile integration work package

Status: **BLOCKED — no mobile source/client found**.

## Scope checked

- Current web repo source inventory and JS/TS API request search.
- `ReviseMeSon` subdirectory (no files found).
- No mobile API client code was available here to modify or test.

## Decision

The backend CSRF change is not represented as mobile-integrated. No mobile files were edited. The separate desktop project tree was not accessed. Required request/cookie/token contract and test cases are documented in `../INTEGRATION_CONTRACTS.md`.

## Evidence

There are only web templates and `static/js/main.js` API calls in this repository. Those are not a native mobile client. Real login, Google OAuth and upload were not attempted.

## Dependency / next action

Provide or check out the mobile source in the workspace, then implement a persistent cookie jar and CSRF bootstrap/header flow for unsafe HTTP methods. Run the contract tests with mock identity tokens and a disposable backend DB.
