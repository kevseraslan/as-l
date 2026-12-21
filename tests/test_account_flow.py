import os
import re
import unittest
import hashlib
from unittest.mock import patch

import tests.test_bootstrap
import app as a


class AccountFlow(unittest.TestCase):
    def setUp(self):
        self.client = a.app.test_client()
        with a.app.app_context():
            a.db.create_all()

    def post(self, url, **kwargs):
        token = self.client.get('/api/csrf-token').json['csrf_token']
        return self.client.post(url, headers={'X-CSRFToken': token}, **kwargs)

    def submit_form(self, path, values):
        page = self.client.get(path)
        self.assertEqual(page.status_code, 200)
        html = page.get_data(as_text=True)
        for field in values:
            self.assertIn(f'name="{field}"', html)
        csrf = re.search(r'name="csrf_token" value="([^"]+)"', html)[1]
        return self.client.post(path, data=dict(values, csrf_token=csrf))

    @patch.dict(os.environ, PUBLIC_BASE_URL='https://example.invalid')
    @patch.object(a, 'send_password_reset')
    def test_account_lifecycle(self, send):
        data = dict(username='auditFlow', email='Flow@Example.invalid', name='Ada', surname='Test',
                    password='password01', confirm_password='password01', area='Math', aim='Study',
                    class_level='10', year_of_birth='2008', security_question='Q', security_answer='A')
        for changes in [dict(email='invalid'), dict(name=' '), dict(password='a', confirm_password='a')]:
            self.assertTrue(self.post('/register', data=data | changes).location.endswith('/register'))
        self.assertTrue(self.post('/register', data=data).location.endswith('/login'))
        self.assertTrue(self.post('/register', data=data | dict(username='duplicate', email=data['email'].lower())).location.endswith('/register'))
        creds = dict(username=data['username'], password=data['password'])
        self.assertEqual(self.post('/login', json=creds).status_code, 200)
        self.assertIsNone(self.client.get_cookie('remember_token'))
        change = dict(new_password='password02', confirm_password='password02')
        self.assertEqual(self.post('/profile', json=change).status_code, 400)
        self.assertEqual(self.post('/profile', json=dict(email='new@example.invalid')).status_code, 400)
        self.assertEqual(self.post('/profile', json=dict(name='Ada2')).status_code, 200)
        peer = a.app.test_client()
        token = peer.get('/api/csrf-token').json['csrf_token']
        peer.post('/login', data=dict(creds, csrf_token=token, remember='on'))
        self.assertEqual(peer.get('/profile').status_code, 200)
        self.submit_form('/profile', change | dict(current_password=creds['password']))
        self.assertEqual(peer.get('/profile').status_code, 401)
        self.assertEqual(self.client.get('/profile').status_code, 200)
        self.post('/logout')
        self.assertEqual(self.post('/login', json=creds).status_code, 401)
        with patch.dict(os.environ, RESEND_DELIVERY_ENABLED='1'):
            self.submit_form('/forgot_password', dict(email=data['email']))
            self.assertTrue(a.run_recovery_job_once())
        send.assert_called_once()
        raw_token = send.call_args.kwargs['body'].rsplit('#', 1)[1]
        with a.app.app_context():
            saved = a.PasswordResetToken.query.one()
            self.assertEqual(saved.TokenDigest, hashlib.sha256(raw_token.encode('utf-8')).hexdigest())
            self.assertNotEqual(saved.TokenDigest, raw_token)
            self.assertEqual(len(saved.TokenDigest), 64)
            self.assertFalse(saved.IsUsed)
        exchange = self.submit_form('/reset_password', {'token': raw_token})
        self.assertEqual(exchange.location, '/reset_password/form')
        form = self.submit_form('/reset_password/form',
                                dict(password=data['password'], confirm_password=data['password']))
        self.assertEqual(form.location, '/login')
        self.assertEqual(self.client.get('/reset_password/' + raw_token).location, '/login')
        with a.app.app_context():
            self.assertTrue(a.PasswordResetToken.query.one().IsUsed)
        self.post('/login', data=creds | dict(remember='on'))
        self.assertIsNotNone(self.client.get_cookie('remember_token'))
        self.post('/logout')
        self.assertIsNone(self.client.get_cookie('remember_token'))

    @patch.dict(os.environ, PUBLIC_BASE_URL='https://example.invalid')
    @patch.object(a, 'send_password_reset')
    def test_new_reset_link_revokes_prior_link_and_expired_link_is_rejected(self, send):
        user = a.User(UserName='resetOwner', Email='reset@example.invalid',
                      PasswordHash=a._hash_password('old-password'))
        with a.app.app_context():
            a.db.session.add(user)
            a.db.session.commit()
        with patch.dict(os.environ, RESEND_DELIVERY_ENABLED='1'):
            self.submit_form('/forgot_password', {'email': 'reset@example.invalid'})
            self.assertTrue(a.run_recovery_job_once())
        first_raw = send.call_args.kwargs['body'].rsplit('#', 1)[1]

        # A fresh request is accepted when the old link is near expiry; a
        # successful replacement must then revoke it.
        with a.app.app_context():
            owner = a.User.query.filter_by(Email='reset@example.invalid').one()
            old = a.PasswordResetToken.query.filter_by(UserId=owner.UserId, IsUsed=False).one()
            old.ExpiresAt = a.datetime.now() + a.timedelta(minutes=59)
            a.db.session.commit()

        with patch.dict(os.environ, RESEND_DELIVERY_ENABLED='1'):
            self.submit_form('/forgot_password', {'email': 'reset@example.invalid'})
            self.assertTrue(a.run_recovery_job_once())
        second_raw = send.call_args.kwargs['body'].rsplit('#', 1)[1]
        self.assertNotEqual(first_raw, second_raw)
        self.assertEqual(self.submit_form('/reset_password', {'token': first_raw}).location, '/login')

        with a.app.app_context():
            current = a.PasswordResetToken.query.filter_by(
                TokenDigest=hashlib.sha256(second_raw.encode('utf-8')).hexdigest()).one()
            current.ExpiresAt = a.datetime.now() - a.timedelta(seconds=1)
            a.db.session.commit()
        self.assertEqual(self.submit_form('/reset_password', {'token': second_raw}).location, '/login')
        with a.app.app_context():
            current = a.PasswordResetToken.query.filter_by(
                TokenDigest=hashlib.sha256(second_raw.encode('utf-8')).hexdigest()).one()
            self.assertFalse(current.IsUsed)

