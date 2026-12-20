"""Synthetic-data checks for empty and populated progress calculations."""
import unittest

import tests.test_bootstrap  # noqa: F401 — configure isolated SQLite first
import app as application


class AnalyticsRouteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        application.app.config.update(TESTING=True, WTF_CSRF_ENABLED=True)
        with application.app.app_context():
            application.db.create_all()
            cls.owner = application.User(
                UserName='analytics_owner', PasswordHash='test', Name='Analytics', Surname='Owner'
            )
            cls.category = application.Category(Name='Analytics test')
            application.db.session.add_all([cls.owner, cls.category])
            application.db.session.commit()
            cls.user_id = cls.owner.UserId
            cls.category_id = cls.category.CategoryId

    def setUp(self):
        self.client = application.app.test_client()
        with self.client.session_transaction() as session:
            session['_user_id'] = tests.test_bootstrap.login_id(self.user_id)
            session['_fresh'] = True
        self.csrf = self.client.get('/api/csrf-token').get_json()['csrf_token']

    def test_dashboard_returns_empty_activity_and_personal_counts(self):
        response = self.client.get('/api/dashboard')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data['stats']['total_questions'], 0)
        self.assertEqual(data['stats']['success_rate'], 0)
        self.assertEqual(len(data['weekly_activity']), 7)
        self.assertEqual(sum(day['count'] for day in data['weekly_activity']), 0)

    def test_progress_pages_render_for_no_repeat_rows(self):
        self.assertEqual(self.client.get('/progress').status_code, 200)
        report = self.client.get('/progress_report')
        self.assertEqual(report.status_code, 200)
        self.assertIn('weekly_questions', report.get_json())

    def test_final_repeat_sets_completion_timestamp_used_by_report(self):
        with application.app.app_context():
            question = application.Question(
                UserId=self.user_id, CategoryId=self.category_id,
                content='Synthetic completed question', RepeatCount=2, IsCompleted=False,
            )
            application.db.session.add(question)
            application.db.session.commit()
            question_id = question.QuestionId
        response = self.client.post(
            f'/mark_completed/{question_id}',
            json={'expected_repeat_count': 2},
            headers={'X-CSRFToken': self.csrf},
        )
        self.assertEqual(response.status_code, 200)
        with application.app.app_context():
            question = application.Question.query.get(question_id)
            self.assertTrue(question.IsCompleted)
            self.assertIsNotNone(question.CompletedAt)
        report = self.client.get('/progress_report')
        self.assertEqual(report.status_code, 200)
        self.assertGreaterEqual(report.get_json()['weekly_questions'], 1)


if __name__ == '__main__':
    unittest.main()
