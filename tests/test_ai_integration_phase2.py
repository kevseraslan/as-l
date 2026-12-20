import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

import tests.test_bootstrap  # noqa: E402,F401
import app as revise_app  # noqa: E402


class GeminiIntegrationTests(unittest.TestCase):
    def test_successful_response_is_returned(self):
        response = SimpleNamespace(text='ok')
        client = SimpleNamespace(models=SimpleNamespace(generate_content=Mock(return_value=response)))
        result = revise_app._generate_gemini_content(
            client, model='gemini-2.5-flash-lite', contents='prompt', config={'http_options': {'timeout': 1000}}
        )
        self.assertIs(result, response)
        client.models.generate_content.assert_called_once()

    def test_malformed_json_is_rejected_without_provider_retry(self):
        response = SimpleNamespace(text='not valid json')
        client = SimpleNamespace(models=SimpleNamespace(generate_content=Mock(return_value=response)))
        with patch.object(revise_app, '_gemini_client', return_value=client):
            self.assertEqual(revise_app._generate_similar_questions_gemini('question'), [])
        client.models.generate_content.assert_called_once()

    def test_timeout_is_not_retried(self):
        client = SimpleNamespace(models=SimpleNamespace(generate_content=Mock(side_effect=TimeoutError('timeout'))))
        with self.assertRaises(TimeoutError):
            revise_app._generate_gemini_content(
                client, model='m', contents='p', config={'http_options': {'timeout': 1000}}
            )
        client.models.generate_content.assert_called_once()

    def test_rate_limit_gets_one_bounded_retry(self):
        response = SimpleNamespace(text='ok')
        client = SimpleNamespace(models=SimpleNamespace(
            generate_content=Mock(side_effect=[RuntimeError('429 RESOURCE_EXHAUSTED'), response])
        ))
        with patch.object(revise_app._time, 'sleep') as sleep:
            result = revise_app._generate_gemini_content(
                client, model='m', contents='p', config={'http_options': {'timeout': 1000}}
            )
        self.assertIs(result, response)
        self.assertEqual(client.models.generate_content.call_count, 2)
        sleep.assert_called_once_with(0.25)

    def test_nontransient_provider_error_is_not_retried(self):
        client = SimpleNamespace(models=SimpleNamespace(generate_content=Mock(side_effect=RuntimeError('400 INVALID_ARGUMENT'))))
        with self.assertRaises(RuntimeError):
            revise_app._generate_gemini_content(
                client, model='m', contents='p', config={'http_options': {'timeout': 1000}}
            )
        client.models.generate_content.assert_called_once()


if __name__ == '__main__':
    unittest.main()
