"""Repeat-stage compare-and-swap tests with a disposable SQLite database."""
import unittest

import tests.test_bootstrap  # noqa: E402,F401
import app as application  # noqa: E402


class RepeatStageCASTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        application.app.config.update(TESTING=True)
        with application.app.app_context():
            application.db.create_all()
            cls.owner = application.User(UserName='repeat_owner', PasswordHash='test', Name='Repeat', Surname='Owner')
            cls.other = application.User(UserName='repeat_other', PasswordHash='test', Name='Repeat', Surname='Other')
            cls.category = application.Category(Name='Test')
            application.db.session.add_all([cls.owner, cls.other, cls.category])
            application.db.session.commit()
            cls.owner_id = cls.owner.UserId
            cls.other_id = cls.other.UserId
            cls.category_id = cls.category.CategoryId

    def setUp(self):
        self.client = application.app.test_client()

    def add_question(self, repeat_count=0):
        with application.app.app_context():
            question = application.Question(
                UserId=self.owner_id, CategoryId=self.category_id,
                content='synthetic test question', RepeatCount=repeat_count,
                IsCompleted=False, FailedAttempts=0,
            )
            application.db.session.add(question)
            application.db.session.commit()
            return question.QuestionId

    def login_as_owner(self):
        with self.client.session_transaction() as sess:
            sess['_user_id'] = tests.test_bootstrap.login_id(self.owner_id)
            sess['_fresh'] = True
        return self.client.get('/api/csrf-token').get_json()['csrf_token']

    def post_stage(self, route, question_id, expected, token):
        return self.client.post(
            f'/{route}/{question_id}',
            json={'expected_repeat_count': expected},
            headers={'X-CSRFToken': token},
        )

    def test_duplicate_stage_request_advances_only_once(self):
        question_id = self.add_question(0)
        token = self.login_as_owner()
        first = self.post_stage('update_repeat_count', question_id, 0, token)
        duplicate = self.post_stage('update_repeat_count', question_id, 0, token)
        self.assertEqual(first.status_code, 200)
        self.assertEqual(first.get_json()['repeat_count'], 1)
        self.assertEqual(duplicate.status_code, 409)
        with application.app.app_context():
            question = application.db.session.get(application.Question, question_id)
            self.assertEqual(question.RepeatCount, 1)

    def test_mark_failed_increments_attempt_only_for_winning_transition(self):
        question_id = self.add_question(0)
        token = self.login_as_owner()
        first = self.post_stage('mark_failed', question_id, 0, token)
        duplicate = self.post_stage('mark_failed', question_id, 0, token)
        self.assertEqual(first.status_code, 200)
        self.assertEqual(duplicate.status_code, 409)
        with application.app.app_context():
            question = application.db.session.get(application.Question, question_id)
            self.assertEqual(question.RepeatCount, 1)
            self.assertEqual(question.FailedAttempts, 1)

    def test_terminal_stage_completes_once_and_rejects_replay(self):
        question_id = self.add_question(2)
        token = self.login_as_owner()
        first = self.post_stage('mark_completed', question_id, 2, token)
        replay = self.post_stage('mark_completed', question_id, 2, token)
        self.assertEqual(first.status_code, 200)
        self.assertTrue(first.get_json()['is_completed'])
        self.assertEqual(replay.status_code, 409)

    def test_cross_user_stage_transition_is_forbidden(self):
        question_id = self.add_question(0)
        token = self.login_as_owner()
        with self.client.session_transaction() as sess:
            sess['_user_id'] = tests.test_bootstrap.login_id(self.other_id)
            sess['_fresh'] = True
        response = self.post_stage('mark_completed', question_id, 0, token)
        self.assertEqual(response.status_code, 403)
        with application.app.app_context():
            question = application.db.session.get(application.Question, question_id)
            self.assertEqual(question.RepeatCount, 0)

    def test_missing_expected_stage_is_rejected(self):
        question_id = self.add_question(0)
        token = self.login_as_owner()
        response = self.client.post(
            f'/update_repeat_count/{question_id}', json={},
            headers={'X-CSRFToken': token},
        )
        self.assertEqual(response.status_code, 400)


if __name__ == '__main__':
    unittest.main(verbosity=2)
