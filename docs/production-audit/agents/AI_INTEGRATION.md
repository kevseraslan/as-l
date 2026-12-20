# AI integration — Phase 2

## Work completed

- Removed deprecated `google-generativeai` usage and migrated the three app feature paths to `google.genai`: similar-question generation, TYT topic selection, and personalized quiz generation.
- Gemini clients are lazy and read `GEMINI_API_KEY` from server environment. Keys are not emitted in logs or client errors.
- Calls use explicit finite HTTP timeouts (10–15 seconds).
- Added `_generate_gemini_content` with at most one 250 ms retry for explicit 429 or 5xx responses. Timeouts, malformed output, 4xx request errors, and other provider errors are not retried.
- Existing AI quiz error handling returns safe generic client messages and maps recognized rate/quota errors to 429.
- The AI image-solving path already used `google.genai`; no academic model-comparison script, prompt, parameter, or result was altered.

## Mock test evidence

`python -m unittest tests.test_ai_integration_phase2 -v`: **5 passed, 0 failed**.

- Success response returned.
- Malformed JSON rejected by similar-question parser; no retry.
- Timeout is not retried.
- 429 retries once with bounded delay.
- Non-transient provider error is not retried.

No real AI provider request was made. The availability of the configured app model in the eventual deployment account and provider quota behavior remain staging checks. Response validation for all provider features is not a substitute for domain-level answer correctness and should be reviewed before enabling these features broadly.

## Dependencies

`google-genai` remains in `requirements.txt`; `google-generativeai` was removed. Final `pip-audit -r requirements.txt` reported no known vulnerabilities.
