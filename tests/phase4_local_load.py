"""Bounded authenticated synthetic HTTP load; uses only loopback and temporary SQLite."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import logging
import math
import os
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import tests.test_bootstrap  # noqa: F401 — blocks external network and configures disposable DB
import app as application
from werkzeug.serving import make_server
import requests

logging.getLogger('werkzeug').setLevel(logging.ERROR)


def percentile(values, p):
    if not values:
        return None
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, math.ceil(p * len(ordered)) - 1)] * 1000


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--requests-per-worker', type=int, default=20)
    parser.add_argument('--workers', type=int, nargs='+', default=[1, 4, 8, 16])
    parser.add_argument('--soak-seconds', type=int, default=0)
    parser.add_argument('--output', type=Path, default=Path(__file__).resolve().parents[1] /
                        'docs' / 'production-audit' / 'evidence' / 'local_load_results.json')
    args = parser.parse_args()
    if args.requests_per_worker < 1 or any(w < 1 or w > 50 for w in args.workers) or args.soak_seconds > 60:
        raise SystemExit('Bounded profile: positive requests, at most 50 workers, soak at most 60s.')

    with application.app.app_context():
        application.db.create_all()
        category = application.Category.query.first()
        if not category:
            category = application.Category(Name='Synthetic load')
            application.db.session.add(category)
            application.db.session.flush()
        users = []
        for index in range(50):
            username = f'phase4_load_{index}'
            user = application.User.query.filter_by(UserName=username).first()
            if not user:
                user = application.User(UserName=username, PasswordHash='synthetic-only',
                                        Name='Synthetic', Surname=str(index))
                application.db.session.add(user)
                application.db.session.flush()
                for question_num in range(10):
                    application.db.session.add(application.Question(
                        UserId=user.UserId, CategoryId=category.CategoryId,
                        content=f'Synthetic load question {question_num}', topic='Synthetic',
                    ))
            users.append(user)
        application.db.session.commit()
        user_ids = [user.UserId for user in users]

    server = make_server('127.0.0.1', 0, application.app, threaded=True)
    base_url = f'http://127.0.0.1:{server.server_port}'
    server_thread = threading.Thread(target=server.serve_forever, daemon=True)
    server_thread.start()

    cookies = []
    for user_id in user_ids:
        client = application.app.test_client()
        with client.session_transaction() as flask_session:
            flask_session['_user_id'] = tests.test_bootstrap.login_id(user_id)
            flask_session['_fresh'] = True
        cookies.append(client.get_cookie('session').value)

    paths = ['/api/dashboard', '/api/categories', '/progress', '/progress_report']

    def one_request(cookie, path):
        with requests.Session() as session:
            session.cookies.set('session', cookie)
            start = time.perf_counter()
            response = session.get(base_url + path, timeout=10)
            elapsed = time.perf_counter() - start
            return response.status_code, elapsed

    report = {'environment': 'local threaded Werkzeug + temporary SQLite + synthetic accounts/data',
              'providers': 'mock/unused; external network disabled by test bootstrap',
              'paths': paths, 'profiles': []}
    for workers in args.workers:
        timings, statuses = [], []
        start = time.perf_counter()
        tasks = []
        with ThreadPoolExecutor(max_workers=workers) as pool:
            for n in range(args.requests_per_worker * workers):
                tasks.append(pool.submit(one_request, cookies[n % len(cookies)], paths[n % len(paths)]))
            for task in as_completed(tasks):
                status, elapsed = task.result()
                statuses.append(status)
                timings.append(elapsed)
        duration = time.perf_counter() - start
        report['profiles'].append({
            'workers': workers, 'requests': len(statuses), 'duration_seconds': round(duration, 3),
            'requests_per_second': round(len(statuses) / duration, 2),
            'p50_ms': round(percentile(timings, .50), 2),
            'p95_ms': round(percentile(timings, .95), 2),
            'p99_ms': round(percentile(timings, .99), 2),
            'http_errors': sum(status < 200 or status >= 400 for status in statuses),
            'status_counts': {str(code): statuses.count(code) for code in sorted(set(statuses))},
        })

    if args.soak_seconds:
        end = time.monotonic() + args.soak_seconds
        count = errors = 0
        durations = []
        while time.monotonic() < end:
            status, elapsed = one_request(cookies[count % len(cookies)], paths[count % len(paths)])
            count += 1
            durations.append(elapsed)
            errors += status < 200 or status >= 400
        report['soak'] = {'duration_seconds': args.soak_seconds, 'requests': count, 'http_errors': errors,
                          'p95_ms': round(percentile(durations, .95), 2) if durations else None}

    server.shutdown()
    server.server_close()
    server_thread.join(timeout=2)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
