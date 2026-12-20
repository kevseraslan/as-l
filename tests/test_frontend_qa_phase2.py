from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class FrontendCsrfContractTests(unittest.TestCase):
    def test_all_main_js_mutations_send_csrf(self):
        source = (ROOT / 'static/js/main.js').read_text(encoding='utf-8')
        self.assertEqual(source.count("'X-CSRFToken': reviseCsrfToken()"), 4)

    def test_ai_shorts_mutations_send_csrf(self):
        source = (ROOT / 'templates/ai_shorts.html').read_text(encoding='utf-8')
        self.assertEqual(source.count("'X-CSRFToken': document.querySelector('meta[name=\"csrf-token\"]')?.content || ''"), 2)

    def test_settings_post_sends_csrf(self):
        source = (ROOT / 'templates/settings.html').read_text(encoding='utf-8')
        self.assertIn("'X-CSRFToken': document.querySelector('meta[name=\"csrf-token\"]')?.content || ''", source)

    def test_logout_is_post_with_hidden_csrf_field(self):
        for name in ('navbar.html', 'sidebar_modern.html'):
            source = (ROOT / 'templates/components' / name).read_text(encoding='utf-8')
            self.assertIn("action=\"{{ url_for('logout') }}\"", source)
            self.assertIn('name="csrf_token"', source)

    def test_registration_login_and_ai_quiz_expose_token(self):
        register = (ROOT / 'templates/register.html').read_text(encoding='utf-8')
        login = (ROOT / 'templates/login.html').read_text(encoding='utf-8')
        quiz = (ROOT / 'templates/ai_quiz.html').read_text(encoding='utf-8')
        self.assertIn('name="csrf_token"', register)
        self.assertIn('name="csrf_token"', login)
        self.assertIn('meta name="csrf-token"', quiz)


if __name__ == '__main__':
    unittest.main(verbosity=2)
