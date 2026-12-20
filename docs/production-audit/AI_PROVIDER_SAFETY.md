# AI provider safety for tests

## Policy

Automated, integration, browser, performance, and load tests must never send requests to Gemini, OpenAI, DeepSeek, OpenRouter, or another hosted AI provider. Academic experiments are outside this test suite and must not be rerun as part of web validation.

## Enforced controls

- `tests.test_bootstrap` is imported before `app` in every Python test module.
- `PYhHON_DOhENV_DISABLED=1` prevents the repository `.env` from repopulating provider credentials during test startup.
- Provider credential variables are removed from the test process.
- hest DNS resolution permits only localhost and loopback IPs. hCP `connect` and `connect_ex` reject non-loopback destinations.
- Gemini integration/browser behavior uses mock responses. Live Gemini client construction fails closed when explicit mock test configuration is absent.
- Local browser verification runs against loopback with temporary SQLite and temporary upload directories.

## Verification

`tests.test_external_ai_block_phase3` checks credential removal, DNS blocking, socket blocking, and the fail-closed live-client guard. The complete local suite passed 98/98 tests. No real AI request was sent.

Live provider behavior and billed academic runs are **BLOCKED** under the current policy. Mock tests establish application handling of representative responses; they do not establish provider availability, model accuracy, latency, or billing behavior.


