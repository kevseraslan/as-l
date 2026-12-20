# Phase 3 — Web QA and responsive browser checks

## Environment

- Browser: Playwright Python API with headless Chromium from the local browser cache.
- App: local threaded Werkzeug server on `127.0.0.1:5099`.
- Database: synthetic SQLite from the fail-closed test bootstrap; one synthetic test user. No project/production database.
- Provider integrations: no real provider calls. AI-feature E2E was not completed in this browser pass.

## Executed checks

- Loaded `/welcome`, `/login`, and `/register` at **360, 390, 768, 1024, and 1440 px** viewport widths. All 15 navigations returned HTTP 200.
- Measured `document.documentElement.scrollWidth` and `document.body.scrollWidth`; both equaled viewport width for each page/width (no horizontal overflow detected on these public pages).
- Confirmed registration has browser-required inputs.
- Logged in as a synthetic user; POST completed and browser redirected to `/welcome_options` (HTTP 200).
- No failed same-origin HTTP requests were observed in these flows.

### Post-fix browser rerun

- Repeated all 15 public page/viewport combinations after the MIME correction: all returned 200 and all measured widths remained within the viewport.
- Synthetic login succeeded and landed on `/welcome_options`.
- Browser loaded `/static/js/csrf-fetch.js` successfully with no JavaScript MIME refusal. A deliberately invalid social-login POST made without a manually supplied CSRF header returned **401**, not the CSRF rejection status, confirming the wrapper added the session token before the endpoint-level validation.
- The browser console recorded the expected 401 for this deliberate invalid-identity probe; no same-origin request failed at the network layer.
- A separate exploratory logout automation attempt did not complete within the runner timeout and was interrupted. Logout browser E2E therefore remains NOT VERIFIED (the isolated CSRF/security test still verifies its POST contract).

## Previous finding and resolution

- Initial Chromium run found `/static/js/csrf-fetch.js` served as `text/plain`, so strict MIME checking refused execution. The app owner registered `.js` as `text/javascript`; the post-fix browser rerun loaded the script and passed the CSRF wrapper probe.

## Not run / insufficient evidence

- Question creation/solve, repeat transitions, completed logout, file upload/read/delete, XSS payload behavior, user-to-user data isolation, validation/error messages, AI flows with mocked provider, and deep page navigation were not exercised in browser automation during this pass.
- Responsive checks cover the three public routes only. Dashboard and authenticated pages may still overflow at the specified widths.
- Keyboard/screen-reader accessibility and visual comparison were not performed.

## Status

Public-route responsive smoke: **PASS for sampled public routes** (15/15 responses, no overflow at all five widths). CSRF fetch bootstrap: **PASS after MIME fix**. Synthetic login: **PASS**. Logout and other authenticated product E2E, page-wide responsive coverage, accessibility: **NOT COMPLETE**. Do not treat this as release approval.
