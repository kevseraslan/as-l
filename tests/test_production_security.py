"""Security regression checks; run with unittest and a disposable SQLite database."""
import os
import subprocess
import sys
import unittest
from unittest.mock import patch

import tests.test_bootstrap  # noqa: E402,F401
os.environ.pop('GOOGLE_ID_TOKEN_AUDIENCES', None)

import app as application  # noqa: E402


class SecurityRegressionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        application.app.config.update(TESTING=True)
        with application.app.app_context():
            application.db.create_all()

    def setUp(self):
        self.client = application.app.test_client()

    def csrf_token(self):
        response = self.client.get('/api/csrf-token')
        self.assertEqual(response.status_code, 200)
        return response.get_json()['csrf_token']

    def test_mutating_login_requires_csrf(self):
        response = self.client.post('/login', json={'username': 'nobody', 'password': 'x'})
        self.assertEqual(response.status_code, 400)
        token = self.csrf_token()
        response = self.client.post('/login', json={'username': 'nobody', 'password': 'x'},
                                    headers={'X-CSRFToken': token})
        self.assertEqual(response.status_code, 401)

    def test_registration_requires_csrf(self):
        response = self.client.post('/register', data={'username': 'nobody'})
        self.assertEqual(response.status_code, 400)

    def test_public_pages_render_with_csrf_ready_registration(self):
        for path in ('/welcome', '/register', '/terms'):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)
        register_html = self.client.get('/register').get_data(as_text=True)
        self.assertIn('name="csrf_token"', register_html)
        self.assertIn('/terms', register_html)

    def test_logout_is_not_a_get_mutation(self):
        self.assertEqual(self.client.get('/logout').status_code, 405)
        response = self.client.post('/logout')
        self.assertEqual(response.status_code, 400)

    def test_social_login_fails_closed_without_google_token(self):
        token = self.csrf_token()
        response = self.client.post('/api/social_login', json={'provider': 'Google'},
                                    headers={'X-CSRFToken': token})
        self.assertEqual(response.status_code, 401)

    def test_social_login_rejects_invalid_and_expired_tokens(self):
        os.environ['GOOGLE_ID_TOKEN_AUDIENCES'] = 'test-client-id'
        token = self.csrf_token()
        for reason in ('invalid signature', 'expired token'):
            with self.subTest(reason=reason), patch('google.oauth2.id_token.verify_oauth2_token',
                                                    side_effect=ValueError(reason)):
                response = self.client.post('/api/social_login', json={'provider': 'Google', 'token': 'opaque'},
                                            headers={'X-CSRFToken': token})
                self.assertEqual(response.status_code, 401)

    def test_social_login_rejects_wrong_audience_and_unverified_email(self):
        os.environ['GOOGLE_ID_TOKEN_AUDIENCES'] = 'test-client-id'
        token = self.csrf_token()
        cases = (
            {'aud': 'other-client', 'email_verified': True, 'email': 'user@example.org'},
            {'aud': 'test-client-id', 'email_verified': False, 'email': 'user@example.org'},
        )
        for claims in cases:
            with self.subTest(claims=claims), patch('google.oauth2.id_token.verify_oauth2_token',
                                                    return_value=claims):
                response = self.client.post('/api/social_login', json={'provider': 'Google', 'token': 'opaque'},
                                            headers={'X-CSRFToken': token})
                self.assertEqual(response.status_code, 401)
        with application.app.app_context():
            self.assertIsNone(application.User.query.filter_by(Email='user@example.org').first())

    def test_production_config_fails_closed_without_secret(self):
        env = os.environ.copy()
        env['REVISE_ENV'] = 'production'
        for key in ('SECRET_KEY', 'REVISE_DATABASE_URI', 'REVISE_TEST_DATABASE_URI', 'REVISE_CORS_ORIGINS'):
            env.pop(key, None)
        result = subprocess.run([sys.executable, '-c', 'import app'], env=env,
                                capture_output=True, text=True, timeout=20)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('SECRET_KEY must be configured', result.stderr)

    def test_test_mode_fails_closed_without_explicit_test_database(self):
        env = os.environ.copy()
        env['REVISE_ENV'] = 'test'
        env['SECRET_KEY'] = 'isolated-test-only'
        env.pop('REVISE_DATABASE_URI', None)
        env.pop('REVISE_TEST_DATABASE_URI', None)
        result = subprocess.run([sys.executable, '-c', 'import app'], env=env,
                                capture_output=True, text=True, timeout=20)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('REVISE_TEST_DATABASE_URI must be explicitly configured', result.stderr)

    def test_test_mode_rejects_same_runtime_database_uri(self):
        env = os.environ.copy()
        env['REVISE_ENV'] = 'test'
        env['SECRET_KEY'] = 'isolated-test-only'
        env['REVISE_DATABASE_URI'] = 'sqlite:///do-not-use-this.db'
        env['REVISE_TEST_DATABASE_URI'] = env['REVISE_DATABASE_URI']
        result = subprocess.run([sys.executable, '-c', 'import app'], env=env,
                                capture_output=True, text=True, timeout=20)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Test database URI must not equal REVISE_DATABASE_URI', result.stderr)

    def test_cors_does_not_reflect_untrusted_origin(self):
        blocked = self.client.get('/api/check_session', headers={'Origin': 'https://attacker.invalid'})
        allowed = self.client.get('/api/check_session', headers={'Origin': 'http://127.0.0.1:5018'})
        self.assertNotEqual(blocked.headers.get('Access-Control-Allow-Origin'), 'https://attacker.invalid')
        self.assertEqual(allowed.headers.get('Access-Control-Allow-Origin'), 'http://127.0.0.1:5018')

    def test_security_headers_and_upload_limit(self):
        response = self.client.get('/welcome')
        self.assertEqual(response.headers.get('X-Content-Type-Options'), 'nosniff')
        self.assertEqual(response.headers.get('X-Frame-Options'), 'DENY')
        self.assertEqual(application.app.config['MAX_CONTENT_LENGTH'], 10 * 1024 * 1024)

    def test_password_hash_is_slow_and_legacy_upgrade_is_supported(self):
        password = 'test-password-only'
        modern_hash = application._hash_password(password)
        self.assertTrue(modern_hash.startswith('pbkdf2:sha256:600000$'))
        self.assertTrue(application.check_password_hash(modern_hash, password))

        class UserStub:
            PasswordHash = application.hashlib.sha256(password.encode()).hexdigest()

        with patch.object(application.db.session, 'commit'):
            self.assertTrue(application._verify_password_and_upgrade(UserStub, password))
        self.assertTrue(UserStub.PasswordHash.startswith('pbkdf2:sha256:600000$'))


if __name__ == '__main__':
    unittest.main(verbosity=2)
