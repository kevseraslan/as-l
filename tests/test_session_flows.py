"""Synthetic local session behavior tests."""
import unittest
import tests.test_bootstrap  # noqa: F401
import app as application
from tests.test_business_routes_phase5 import BusinessRouteBase


class SessionFlowTests(BusinessRouteBase):
    def test_listening_watched_is_idempotent(self):
        for _ in range(2):
            response = self.client.post('/mark_listening_watched', json={'video_id': 'synthetic'}, headers=self.csrf_headers())
            self.assertEqual(response.status_code, 200)
        with self.client.session_transaction() as session:
            self.assertEqual(session['watched_listening_videos'], ['synthetic'])

    def test_pomodoro_session_persists_duration_and_type(self):
        response = self.client.post('/save_pomodoro', json={'duration': 25, 'type': 'pomodoro'}, headers=self.csrf_headers())
        self.assertEqual(response.status_code, 200)
        with application.app.app_context():
            row = application.PomodoroSession.query.filter_by(UserId=self.owner_id).order_by(application.PomodoroSession.SessionId.desc()).first()
            self.assertEqual((row.Duration, row.Type), (25, 'pomodoro'))
