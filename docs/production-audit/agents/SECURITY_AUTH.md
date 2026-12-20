# Security & authentication — Phase 2

## Review and tests

- Reviewed CSRF, login/logout, session cookie, CORS, and Google social login implementation without changing production data.
- Added mocked token-verification tests for invalid and expired-token failures, wrong audience, and unverified email. Rejected cases do not create an account.
- Security regression tests run in the consolidated suite: **11 PASS**. The provider verifier is mocked; no Google OAuth request was made.
- Secret-pattern scan of the tracked working tree and Git-history search produced no matches. Scan output intentionally did not print possible values.

## Findings / constraints

- Production and staging sessions use Secure, HttpOnly cookies with SameSite=Lax. CSRF token is session-bound and all unsafe requests must use the matching session cookie.
- The app CSRF/bootstrap contract is documented in `../INTEGRATION_CONTRACTS.md`. Native mobile client implementation is blocked because its source is absent.
- Real OAuth client audience, provider token verification, session renewal, and deployment-cookie behavior require staging verification.
- SMTP credential previously found in tracked source must be rotated at the mail provider. No credential rotation was performed; replacement must be stored in the deployment secret manager.

## Status

Local mocked security checks: **PASS**. Real staging OAuth and mobile authentication: **BLOCKED / NOT RUN**.
