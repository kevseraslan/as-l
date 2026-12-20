"""One-shot application process for a disposable restart fixture."""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import tests.test_bootstrap  # noqa: F401

database, action = sys.argv[1:]
os.environ['REVISE_TEST_DATABASE_URI'] = 'sqlite:///' + Path(database).as_posix()
import app as application

with application.app.app_context():
    application.db.create_all()
    if action == 'write':
        user = application.User(UserName='restart_fixture', PasswordHash='synthetic', Name='Test', Surname='Fixture')
        application.db.session.add(user)
        application.db.session.commit()
    elif action == 'read':
        print(json.dumps({'count': application.User.query.filter_by(UserName='restart_fixture').count()}))
    else:
        raise ValueError('Unknown fixture action')
