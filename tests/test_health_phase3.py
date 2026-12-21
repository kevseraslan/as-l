import unittest
from unittest.mock import patch

import tests.test_bootstrap  # noqa: F401 — test env before importing app
from wsgi import app, db


class HealthEndpointTests(unittest.TestCase):
    def setUp(self):
        app.config.update(TESTING=True)
        self.client = app.test_client()

    def test_liveness_does_not_depend_on_database(self):
        response = self.client.get('/health/live')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {'status': 'live'})

    def test_readiness_returns_200_when_database_is_reachable(self):
        with app.app_context():
            db.create_all()
        response = self.client.get('/health/ready')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {'status': 'ready'})

    def test_readiness_returns_503_when_database_probe_fails(self):
        with patch.object(db.session, 'execute', side_effect=RuntimeError('synthetic DB outage')):
            response = self.client.get('/health/ready')
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.get_json(), {'status': 'not_ready'})


if __name__ == '__main__':
    unittest.main()
