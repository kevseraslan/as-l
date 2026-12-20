# Requirements traceability matrix

This matrix distinguishes recorded evidence from completed acceptance. Status reflects current repository artifacts and reports. `VERIFIED` is used only when there is direct test evidence for the stated requirement. Requirements R21-R31 consolidate related items from the 30-section final master. Route-level test evidence is detailed in `TEST_COVERAGE_MATRIX.md`.

| ID | Source phase/section | Requirement | Owner | Existing evidence | Status | Remaining work | Evidence / bug |
|---|---|---|---|---|---|---|---|
| R01 | Phase 1-3 / audit sequence | Inspect repository, environment, prior findings and preserve work | Lead | Repository and prior audit artifacts inspected; static inventory generated | VERIFIED | Static source inventory plus 98/98 request-level probes are complete. Runtime behavior/acceptance remains differentiated in the test matrix. | FEATURE_INVENTORY.md, TEST_COVERAGE_MATRIX.md |
| R02 | Phase 1-2 / security | Authentication and Google social identity verification | Security | Mock negative identity tests and browser register/login/logout | PARTIAL | Real OAuth audience/session expiry not tested on staging | SEC-01 |
| R03 | Phase 1-2 / security | CSRF, CORS, security headers, secure cookies | Security/Frontend | 39-test evidence and browser missing-token 400 | PARTIAL | Host-origin and proxy behavior need staging verification | SEC-03, SEC-04 |
| R04 | Phase 1-2 / security | Strong password hashing and safe legacy upgrade | Security | Unit/security tests; browser registration | PARTIAL | Production records and reset flow not exercised | SEC-06 |
| R05 | Phase 1-2 / secrets | Remove secrets from source and rotate historical SMTP secret | Security/SRE | Current source uses environment config; old key rotation noted | PARTIAL | Provider-side rotation requires operator | SEC-05 |
| R06 | Phase 1-2 / API | Validate input, errors, retries, timeouts and provider output | Backend/AI | Gemini helper mocks and safety suite | PARTIAL | All endpoint schemas and UI failure paths not audited | DEP-01 |
| R07 | Phase 1-2 / uploads | Validate images, private access, owner isolation and deletion | Backend/Security | Upload test and Chromium owner/other/anonymous/delete flows | PARTIAL | Legacy paths identified; migration not performed | SEC-09 |
| R08 | Phase 1-2 / data | Repeat-stage atomic compare-and-set and user ownership | Backend/DB | SQLite and browser CAS/stale replay tests | PARTIAL | SQL Server concurrency not run | DATA-01 |
| R09 | Phase 2 / test safety | Fail-closed isolated test database before app import | DB | 98/98 final regression uses temporary SQLite bootstrap; subprocess checks | VERIFIED | SQL Server-specific target remains separate | DB-01 |
| R10 | Phase 2 / dependencies | Install supported dependencies and scan vulnerabilities | SRE | pip-audit report says no known vulnerabilities | VERIFIED | Result applies to scan date/environment | DEP-01 |
| R11 | Phase 2 / health | Liveness and readiness report correct DB outage status | SRE | Health tests 200 and synthetic failure 503 | VERIFIED | No host probe configuration run | HEALTH-01 |
| R12 | Phase 2 / scheduler | Scheduler runs independently from web workers | SRE | Dedicated run_scheduler.py entry point | PARTIAL | Timing, restart and production supervisor not tested | INFRA-01 |
| R13 | Phase 3 / responsive | Responsive web at Phase3 required 360/390/768/1024/1440 | Frontend | 30 checks across six routes; 39-test report | VERIFIED | Latest Final Master adds 320 and 1920, which are not in current evidence | UI-02 |
| R14 | Phase 3 / browser | Core register/login/logout/question/upload/repeat/AI mock flows | QA | Playwright artifact and 39-test report | PARTIAL | Many inventory features remain untested; browser suite is sampled | BROWSER-01 |
| R15 | Phase 3 / responsive scope | All current pages and controls are responsive and functional | Frontend/QA | 64 templates and route inventory generated | PARTIAL | Not every template or control has browser coverage | FEATURE_INVENTORY.md |
| R16 | Phase 3 / SQL Server | Isolated SQL Server schema, migration, CRUD, isolation, concurrency, backup/restore | DB | Procedure documented in `agents/PHASE3_DATABASE.md`; no isolated target | BLOCKED | Need disposable SQL Server and ODBC config | agents/PHASE3_DATABASE.md |
| R17 | Phase 3 / storage | Durable single-host or shared multi-host upload storage | SRE | New uploads local private per-user disk | PARTIAL | Host and persistence model unknown; restart/restore unverified | DEPLOYMENT_RUNBOOK.md |
| R18 | Phase 3 / external services | OAuth, SMTP, Gemini provider configuration and failure handling | AI/Security | Mocks; no real service requests; integration report is in `agents/AI_INTEGRATION.md` | PARTIAL | Staging credentials and controlled verification required | agents/AI_INTEGRATION.md |
| R19 | Phase 3 / academic | Preserve and independently validate 1,800 model-condition results | Academic | Read-only validation report and SHA snapshots | PARTIAL | Independent recomputation completed for both recorded token conditions; app page still lacks source-backed chart integration | ACADEMIC_DATA_VALIDATION.md |
| R20 | Phase 3 / deployment | Host, TLS, WSGI, secrets, logs, monitoring, backup and rollback | SRE | Host-neutral runbook | PARTIAL | No target host or operational owner | DEPLOYMENT_RUNBOOK.md |
| R21 | FINAL MASTER 8 / inventory | Inventory every page, route, template, form, button, link and feature | Lead/QA | Static generated inventory: 89 unique route paths, 98 method operations, 64 templates, 29 form tags, 132 button tags, 186 anchors, 95 inputs | PARTIAL | Counts are source occurrences; each rendered control and route still needs behavioral mapping/testing | FEATURE_INVENTORY.md |
| R22 | FINAL MASTER 9-12 / functional | Exercise all features, business rules, errors, ownership and navigation | Functional QA | Sampled browser scenarios only | PARTIAL | Full feature coverage not completed | TEST_RESULTS.md |
| R23 | FINAL MASTER 12 / API | Endpoint request/response/auth/idempotency matrix | Backend | All 98 declared GET/POST method/path operations received a disposable request smoke; 97 returned HTTP and one provider route was blocked by the egress guard, 0 unexpected 5xx | PARTIAL | Smoke used empty POST payloads/placeholders; valid payload schemas, side effects and all failure branches are not proven | evidence/route_smoke_results.json |
| R24 | FINAL MASTER 14 / academic | Independently recalculate academic outputs and compare UI charts | Academic | 1,800 results recalculated; research page shows accuracy table and bars from a summary generated from local metric CSVs | PARTIAL | Full chart integration and automatic summary regeneration remain incomplete | ACADEMIC_DATA_VALIDATION.md, ACADEMIC_CALCULATION_RECHECK.md |
| R25 | FINAL MASTER 15 / AI | Mock end-to-end AI workflows and protect costs/secrets | AI | Provider safety tests and mocked quiz/short flow | PARTIAL | Image solve/chat/timeout/invalid schema browser paths remain untested | AI_PROVIDER_SAFETY.md |
| R26 | FINAL MASTER 16 / frontend | 320,360,390,768,1024,1440,1920 all pages plus browser/a11y | Frontend | Current 30 checks at 5 widths and six routes | PARTIAL | 320 and 1920 not checked; Firefox/WebKit/Lighthouse/axe/manual screenreader not run | PHASE3_BROWSER_RESULTS.json |
| R27 | FINAL MASTER 17 / security | OWASP controls including injection, traversal, rate limiting and abuse | Security | Some security regression, upload ownership, CSRF and secret audit | PARTIAL | ZAP, Bandit, rate limiting, brute-force, SSRF and full role audit evidence absent | SECURITY_REPORT.md |
| R28 | FINAL MASTER 18 / performance | Smoke/load/stress/spike/soak with realistic authenticated flows | Performance | Local authenticated synthetic SQLite load at 1/4/8/16/32 and separate 1/10/25/50 worker runs plus 20-second soak; p50/p95/p99, errors and approximate process sampling recorded | PARTIAL | Not production capacity; no production host, SQL Server, browser Core Web Vitals, production spike target or reliable host-wide resource telemetry | PERFORMANCE_REPORT.md |
| R29 | FINAL MASTER 19 / recovery | Database/provider failure, scheduler restart, backup and restore | SRE/DB | Health DB failure 503, provider mock timeout, disposable SQLite backup/restore fixture; no live provider use | PARTIAL | SQL Server restore and target scheduler/process restart remain blocked by missing isolated target/host | RECOVERY_REPORT.md |
| R30 | FINAL MASTER 20-21 / release | Complete storage, scheduler and target deployment readiness | SRE | Host-neutral runbook; local private storage paths | PARTIAL | Host, persistent volume, migration and rollback evidence absent | FINAL_READINESS_REPORT.md |
| R31 | FINAL MASTER 25-26 / independent final | Independent review and final regression against all requirements | Integration QA | Final local suite 98/98 passed; independent QA review and historical 39/39 and 30 responsive checks preserved | PARTIAL | Complete acceptance remains blocked by target-specific and untested feature rows; responsive suite not repeated | TEST_RESULTS.md |

## Interpretation

Phase 3 evidence proves sampled flows and responsive layouts at five widths. It does not prove every template, endpoint, interaction, SQL Server behavior, provider integration, academic graph, accessibility criterion or production capacity. The Final Master Execution expands the required scope substantially. Those tasks remain partial or untested until direct evidence is added.

Native Android/iOS integration is out of web scope and is not a release blocker.





## Son kapsam notu

Eğitim platformunda hedefli 31/31 test geçti. Bağımsız QA kanıtları inceledi. Tam regresyon ve güvenlik kabulü doğrulanmadığından ilgili maddeler PARTIAL kalır. Ayrıntılar EDUCATION_PLATFORM_FINAL_REPORT.md içindedir.
