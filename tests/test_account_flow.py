import os
import re
import unittest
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
    @patch.object(a.mail, 'send')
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
        self.submit_form('/forgot_password', dict(email=data['email']))
        send.assert_called_once()
        path = send.call_args.args[0].body.split('https://example.invalid')[1]
        self.assertEqual(self.submit_form(path, dict(password=data['password'], confirm_password=data['password'])).location, '/login')
        self.assertEqual(self.client.get(path).location, '/login')
        self.post('/login', data=creds | dict(remember='on'))
        self.assertIsNotNone(self.client.get_cookie('remember_token'))
        self.post('/logout')
        self.assertIsNone(self.client.get_cookie('remember_token'))

