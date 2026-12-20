"""Run in a fresh process with python -m tests.archive_profile."""
import json
import time
from datetime import datetime, timedelta
from sqlalchemy import event
from tests import test_bootstrap
from app import app, db, Question, Category, User


def main():
    with app.app_context():
        db.create_all()
        engine = db.engine
        assert engine.dialect.name == 'sqlite'
        user = User(UserName='profile', PasswordHash='synthetic', Name='Test', Surname='Only')
        db.session.add(user)
        db.session.commit()
        uid = user.UserId
    client = app.test_client()
    with client.session_transaction() as session:
        session['_user_id'] = test_bootstrap.login_id(uid)
        session['_fresh'] = True
    results = []
    for n, size in [(1, 20), (8, 4000)]:
        with app.app_context():
            cats = [Category(Name=f'Synthetic {n}-{i}') for i in range(n)]
            db.session.add_all(cats)
            db.session.flush()
            first = cats[0].CategoryId
            now = datetime.now()
            for i in range(size):
                done = i % 2 == 0
                db.session.add(Question(UserId=uid, CategoryId=cats[(i//2) % n].CategoryId,
                    content='Synthetic', topic='Test', Repeat1Date=now-timedelta(days=1),
                    RepeatCount=3 if done else 0, IsCompleted=done, CompletedAt=now if done else None))
            db.session.commit()
        for path in [f'/api/category_questions/{first}', '/past_questions', '/progress_report', '/progress']:
            statements = []
            def record(*args):
                statements.append(time.perf_counter())
            event.listen(engine, 'before_cursor_execute', record)
            start = time.perf_counter()
            cpu = time.process_time()
            try:
                response = client.get(path, headers={'Accept':'application/json'})
            finally:
                event.remove(engine, 'before_cursor_execute', record)
            row = dict(path=path, added=size, sql=len(statements),
                       wall_ms=round((time.perf_counter()-start)*1000, 2),
                       cpu_ms=round((time.process_time()-cpu)*1000, 2))
            assert response.status_code == 200, row
            if 'progress_report' in path:
                assert response.json['weekly_questions'] == (10 if n == 1 else 2010)
                assert sum(c['count'] for c in response.json['category_stats']) == response.json['weekly_questions']
            elif 'questions' in path:
                row['returned'] = len(response.json['questions'])
                assert row['returned'] == (size//n if 'category' in path else (10 if n == 1 else 2010)), row
            results.append(row)
    assert [r["sql"] for r in results[:4]] == [r["sql"] for r in results[4:]], results
    print(json.dumps(results, indent=2))


if __name__ == '__main__':
    main()

