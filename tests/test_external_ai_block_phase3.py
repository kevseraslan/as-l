import os
import socket
import unittest

import tests.test_bootstrap  # noqa: F401 — installs test-only network guard before app import
import app as application


class ExternalAINetworkBlockTests(unittest.TestCase):
    def test_test_bootstrap_removes_provider_credentials(self):
        for key in ('GEMINI_API_KEY', 'OPENAI_API_KEY', 'DEEPSEEK_API_KEY', 'OPENROUTER_API_KEY'):
            self.assertFalse(key in os.environ, msg=f'{key} remained in the test environment')

    def test_test_bootstrap_blocks_external_dns(self):
        with self.assertRaisesRegex(RuntimeError, 'External network access is disabled'):
            socket.getaddrinfo('generativelanguage.googleapis.com', 443)

    def test_test_bootstrap_blocks_external_socket_connect(self):
        client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            with self.assertRaisesRegex(RuntimeError, 'External network access is disabled'):
                client.connect(('8.8.8.8', 443))
        finally:
            client.close()

    def test_live_gemini_client_is_disabled_in_test_mode(self):
        previous = os.environ.pop('REVISE_TEST_ALLOW_MOCK_AI', None)
        try:
            with self.assertRaisesRegex(RuntimeError, 'Live AI providers are disabled'):
                application._gemini_client()
        finally:
            if previous is not None:
                os.environ['REVISE_TEST_ALLOW_MOCK_AI'] = previous


if __name__ == '__main__':
    unittest.main()
