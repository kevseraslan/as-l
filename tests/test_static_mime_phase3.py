import unittest

import tests.test_bootstrap  # noqa: E402,F401
import app as application  # noqa: E402


class StaticMimeTests(unittest.TestCase):
    def test_javascript_static_file_uses_executable_mime_type(self):
        response = application.app.test_client().get('/static/js/csrf-fetch.js')
        self.assertEqual(response.status_code, 200)
        self.assertIn(response.mimetype, {'text/javascript', 'application/javascript'})


if __name__ == '__main__':
    unittest.main()
