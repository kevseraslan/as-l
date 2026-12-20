# Architecture and validation decisions

| ID | Decision | Reason and evidence | Consequence/status |
|---|---|---|---|
| ADR-01 | Keep Flask and current ORM; do not rewrite the application. | Existing user-facing product is built on Flask/SQLAlchemy; local SQLite tests exist. | Retain stack. SQL Server production behavior still needs an isolated target. |
| ADR-02 | Tests require a dedicated temporary SQLite URI before importing `app`. | Prior test run could inherit a local SQL Server URI. Test bootstrap now fails closed and existing tests use a temporary database. | 39/39 suite passed before latest focused route additions. |
| ADR-03 | Test startup disables dotenv, removes AI credentials, and blocks non-loopback DNS/TCP. | User’s zero external AI API policy. Four dedicated tests verify the controls. | Mock integration only. Live AI compatibility/latency/accuracy is BLOCKED. |
| ADR-04 | Store new user uploads outside the static tree under per-user paths and serve after ownership checks. | Prevent public access and path-based disclosure. | New upload flow is locally tested. Seven old image references need isolated migration before production. |
| ADR-05 | Keep scheduler in a separate process entry point. | Avoid duplicate scheduler starts per web worker. | Local process design reviewed; production supervisor behavior is unverified. |
| ADR-06 | Do not choose production storage/database/host without operator inputs. | No production host, SQL Server, ODBC profile, storage contract, or secret manager was supplied. | Keep local proof separate from production claims; final decision remains NO-GO. |
| ADR-07 | Do not infer answer correctness from repeat completion state. | The Question model tracks repeat stages and failed attempts; it does not persist a reliable per-attempt answer outcome. | Dashboard “success rate” semantics require product clarification; document current proxy rather than invent an algorithm. |
