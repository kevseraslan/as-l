"""Authenticated, no-provider request smoke sweep against disposable SQLite."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import tests.test_bootstrap  # noqa: F401 — fail-closed DB + external network guard
import wsgi  # noqa: F401 — register deployed WSGI health blueprint
import app as application


def concrete_path(rule: str) -> str:
    rule = re.sub(r"<int:[^>]+>", "1", rule)
    rule = re.sub(r"<float:[^>]+>", "1.0", rule)
    rule = re.sub(r"<uuid:[^>]+>", "00000000-0000-0000-0000-000000000001", rule)
    rule = re.sub(r"<(?:string:)?([^>]+)>", "smoke-placeholder", rule)
    return rule


def main() -> int:
    application.app.config.update(TESTING=True, WTF_CSRF_ENABLED=True)
    with application.app.app_context():
        application.db.create_all()
        user = application.User.query.filter_by(UserName="route_smoke_user").first()
        if user is None:
            user = application.User(
                UserName="route_smoke_user", PasswordHash="synthetic-only",
                Name="Route", Surname="Smoke",
            )
            application.db.session.add(user)
            application.db.session.flush()
        category = application.Category.query.first()
        if category is None:
            category = application.Category(Name="Route smoke")
            application.db.session.add(category)
            application.db.session.flush()
        if not application.Question.query.filter_by(UserId=user.UserId).first():
            application.db.session.add(application.Question(
                UserId=user.UserId, CategoryId=category.CategoryId,
                content="Synthetic route smoke record", topic="Smoke",
            ))
        application.db.session.commit()
        user_id = user.get_id()

    client = application.app.test_client()
    with client.session_transaction() as session:
        session["_user_id"] = str(user_id)
        session["_fresh"] = True
    csrf_response = client.get("/api/csrf-token")
    csrf_token = csrf_response.get_json()["csrf_token"]

    results = []
    seen = set()
    for rule in application.app.url_map.iter_rules():
        if rule.endpoint == "static":
            continue
        path = concrete_path(rule.rule)
        for method in sorted(set(rule.methods or ()) & {"GET", "POST"}):
            if (method, path) in seen:
                continue
            seen.add((method, path))
            try:
                response = client.open(
                    path, method=method,
                    headers={"X-CSRFToken": csrf_token},
                    json={} if method == "POST" else None,
                )
                results.append({
                    "method": method, "path": path, "endpoint": rule.endpoint,
                    "status": response.status_code,
                    "server_error": response.status_code >= 500,
                })
            except Exception as exc:  # keep sweep going and record exception class only
                provider_blocked = rule.endpoint in {"login_google", "google_authorize"}
                results.append({
                    "method": method, "path": path, "endpoint": rule.endpoint,
                    "status": None, "server_error": not provider_blocked,
                    "blocked_external": provider_blocked,
                    "exception": type(exc).__name__,
                })

    report = {
        "scope": "request-level smoke only; synthetic owner + temporary SQLite; no provider",
        "network": "test bootstrap blocks non-loopback DNS and TCP",
        "operations": len(results),
        "status_counts": {
            str(status): sum(r["status"] == status for r in results)
            for status in sorted({r["status"] for r in results if r["status"] is not None})
        },
        "server_error_count": sum(bool(r["server_error"]) for r in results),
        "blocked_external_count": sum(bool(r.get("blocked_external")) for r in results),
        "results": results,
    }
    output = Path(__file__).resolve().parents[1] / "docs" / "production-audit" / "evidence" / "route_smoke_results.json"
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "results"}, ensure_ascii=False, indent=2))
    if report["server_error_count"]:
        print(json.dumps([r for r in results if r["server_error"]], ensure_ascii=False, indent=2))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
