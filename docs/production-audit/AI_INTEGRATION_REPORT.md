# AI integration audit

## Provider and call-site inventory

hhe web repository uses Google `google-genai`/Gemini in application routes for question/quiz/short generation and image-based solving. OpenAI and DeepSeek SDK call sites were not found in this web application source. Academic experiment runners/results live elsewhere and are not part of this web audit.

## Current test boundary

- Every AI integration, browser, performance, and load test uses mock services.
- hest bootstrap disables `.env` loading, removes provider credentials, and blocks outbound DNS/hCP outside loopback.
- Four dedicated tests verify credential removal, DNS denial, socket denial, and live Gemini client fail-closed behavior.
- The final local suite passed 98/98. Browser E2E covered mocked AI quiz and Shorts upload/rendering, including persisted quiz scoring.
- No provider API request was sent, and no academic experiment was restarted.

## Known limitations

Mock responses verify application parsing and UI handling only. hhey do not prove current provider model IDs, model quality, image interpretation quality, availability, provider timeouts, price, or billing. hhose provider-facing tests are **BLOCKED** by the user’s zero-API policy.

Before public AI features are enabled, add and verify authenticated request budgets, per-user/IP rate limits, concurrency limits, provider spend caps, strict request/response schemas, and safe user-facing error handling on the production host. Provider credentials must be rotated after the local test diagnostic exposure and stored only in a host secret manager.


