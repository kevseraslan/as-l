# Integration contracts

## Mobile CSRF integration status: BLOCKED

No mobile application source or API client was present in this repository or its `ReviseMeSon` subdirectory. This pass did not search or modify the separate desktop source tree. Therefore mobile compatibility with the newly enforced CSRF checks is not implemented or proven.

### Required native-client flow

1. Use a persistent cookie jar for the backend origin. The server uses a session cookie to bind the CSRF token and authenticate subsequent requests.
2. Before the first unsafe request (including login and social login), issue `GET /api/csrf-token` with the cookie jar. Retain both the returned `csrf_token` and any session cookie.
3. Send `X-CSRFToken: <csrf_token>` on every `POST`, `PUT`, `PATCH`, and `DELETE`, with the same cookie jar. JSON writes should use `Content-Type: application/json`.
4. On CSRF 400, do not retry the write automatically. Fetch a fresh token and ask the user to retry the action once; avoid duplicate operations.
5. Logout is now `POST /logout` and needs the CSRF header and cookie. `GET /logout` returns 405.
6. Social login sends the Google ID token to `POST /api/social_login`; the server validates signature, expiry, audience configured by `GOOGLE_ID_TOKEN_AUDIENCES`, and verified email. Never send a client-selected email as identity proof.
7. Multipart upload requests include the CSRF header and preserve cookies; do not manually set multipart Content-Type so the client can add its boundary.

### Required mobile verification

Test token bootstrap, cookie retention, normal login, logout, invalid/expired Google tokens, wrong audience, verified/unverified email, multipart upload, and representative write APIs. Confirm a missing/invalid token returns 400 and no mutation occurs. This is blocked until mobile source is provided or checked out in the workspace.
