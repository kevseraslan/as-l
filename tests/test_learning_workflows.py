"""Local synthetic learning workflow checks."""
from datetime import datetime, timedelta
import unittest

import tests.test_bootstrap  # noqa: F401
import app as application
from tests.test_business_routes_phase5 import BusinessRouteBase


class LearningWorkflowTests(BusinessRouteBase):
    def make_question(self, count=0, offset=0, category_id=None):
        base = datetime.now().replace(hour=12, minute=0, second=0, microsecond=0)
        with application.app.app_context():
            row = application.Question(
                UserId=self.owner_id, CategoryId=category_id or self.category_id,
                content='Synthetic learning question', RepeatCount=count,
                Repeat1Date=base + timedelta(days=offset),
                Repeat2Date=base + timedelta(days=offset + 1),
                Repeat3Date=base + timedelta(days=offset + 2),
                IsCompleted=False, FailedAttempts=0,
            )
            application.db.session.add(row)
            application.db.session.commit()
            return row.QuestionId

    def test_full_repeat_cycle_and_replay(self):
        question_id = self.make_question()
        for stage in range(3):
            response = self.client.post(f'/mark_completed/{question_id}',
                json={'expected_repeat_count': stage}, headers=self.csrf_headers())
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.get_json()['repeat_count'], stage + 1)
        replay = self.client.post(f'/mark_completed/{question_id}',
            json={'expected_repeat_count': 2}, headers=self.csrf_headers())
        self.assertEqual(replay.status_code, 409)
        with application.app.app_context():
            row = application.db.session.get(application.Question, question_id)
            self.assertTrue(row.IsCompleted)
            self.assertIsNotNone(row.CompletedAt)
            self.assertEqual(row.FailedAttempts, 0)

    def test_failed_repeat_records_attempt_once(self):
        question_id = self.make_question()
        for expected_status in (200, 409):
            response = self.client.post(f'/mark_failed/{question_id}',
                json={'expected_repeat_count': 0}, headers=self.csrf_headers())
            self.assertEqual(response.status_code, expected_status)
        with application.app.app_context():
            row = application.db.session.get(application.Question, question_id)
            self.assertEqual((row.RepeatCount, row.FailedAttempts), (1, 1))
            self.assertFalse(row.IsCompleted)

    def test_category_navigation_wraps(self):
        with application.app.app_context():
            category = application.Category(Name='Synthetic navigation category')
            application.db.session.add(category)
            application.db.session.commit()
            category_id = category.CategoryId
        first = self.make_question(category_id=category_id)
        second = self.make_question(category_id=category_id)
        suffix = f'?source=kategori&category_id={category_id}'
        self.assertEqual(self.client.get(f'/next_question/{first}{suffix}').get_json()['next_id'], second)
        self.assertEqual(self.client.get(f'/next_question/{second}{suffix}').get_json()['next_id'], first)

    def test_note_is_persisted(self):
        question_id = self.make_question()
        response = self.client.post(f'/add_note/{question_id}', json={'content': '  Tekrar notu  '},
                                    headers=self.csrf_headers())
        self.assertEqual(response.status_code, 200)
        with application.app.app_context():
            self.assertEqual(application.Note.query.filter_by(QuestionId=question_id).one().Content, 'Tekrar notu')

    def test_interval_change_recalculates_pending_schedule(self):
        question_id = self.make_question()
        response = self.client.post('/api/settings', json={'repeat_interval': 4},
                                    headers=self.csrf_headers())
        self.assertEqual(response.status_code, 200)
        with application.app.app_context():
            row = application.db.session.get(application.Question, question_id)
            self.assertEqual(row.Repeat2Date - row.Repeat1Date, timedelta(days=4))
            self.assertEqual(row.Repeat3Date - row.Repeat1Date, timedelta(days=8))


    def test_invalid_stage_types(self):
        key = self.make_question()
        for value in (False, 0.8, [], '00'):
            result = self.client.post(f'/mark_failed/{key}', headers=self.csrf_headers(),
                                      json={'expected_repeat_count': value})
            self.assertEqual(result.status_code, 400)

    def test_category_validation(self):
        key = self.make_question()
        result = self.client.post('/add_question', headers=self.csrf_headers(),
            json=dict(category=2147483647, topic='Test', difficulty='Orta'))
        self.assertEqual(result.status_code, 400)
        self.client.post(f'/edit_question/{key}', headers=self.csrf_headers(),
            data=dict(category_id='2147483647', content='Changed', difficulty='Orta'))
        with application.app.app_context():
            row = application.db.session.get(application.Question, key)
            self.assertEqual(row.CategoryId, self.category_id)
            self.assertEqual(row.content, 'Synthetic learning question')

    def test_notification_rollback(self):
        from sqlalchemy import event
        def fail(*args):
            raise RuntimeError('synthetic failure')
        event.listen(application.Notification, 'before_insert', fail)
        try:
            result = self.client.post('/add_question', headers=self.csrf_headers(),
                json=dict(category=self.category_id, content='rollback demo', topic='Test', difficulty='Orta'))
            self.assertEqual(result.status_code, 500)
            self.assertNotIn('synthetic failure', result.get_data(as_text=True))
        finally:
            event.remove(application.Notification, 'before_insert', fail)
        with application.app.app_context():
            self.assertFalse(application.Question.query.filter_by(content='rollback demo').first())


    def test_image_transaction_lifecycle(self):
        from io import BytesIO
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from PIL import Image

        def upload():
            stream = BytesIO()
            Image.new('RGB', (3, 3)).save(stream, format='PNG')
            stream.seek(0)
            return stream, 'test.png'

        def submit():
            return self.client.post('/add_question', headers={**self.csrf_headers(), 'Accept': 'application/json'},
                data=dict(category=self.category_id, topic='Test', difficulty='Orta', question_image=upload()))

        with TemporaryDirectory() as root, patch.object(application, 'QUESTION_UPLOAD_DIR', root):
            with patch.object(application.db.session, 'commit', side_effect=RuntimeError):
                self.assertEqual(submit().status_code, 500)
                solved = self.client.post('/api/save-solved-question', headers=self.csrf_headers(),
                    data=dict(detected_text='sample', image=upload()))
                self.assertEqual(solved.status_code, 500)
            self.assertFalse(list(Path(root).rglob('*.jpg')))
            key = submit().get_json()['question_id']
            image, = Path(root).rglob('*.jpg')
            url = f'/delete_question/{key}'
            with patch.object(application.db.session, 'commit', side_effect=RuntimeError):
                self.assertEqual(self.client.post(url, headers=self.csrf_headers()).status_code, 500)
            self.assertTrue(image.exists())
            with application.app.app_context():
                self.assertEqual(application.Notification.query.filter_by(QuestionId=key).count(), 1)
            self.assertEqual(self.client.post(url, headers=self.csrf_headers()).status_code, 200)
            self.assertFalse(image.exists())
            with application.app.app_context():
                self.assertEqual(application.Notification.query.filter_by(QuestionId=key).count(), 0)
            self.assertEqual(self.client.post(url, headers=self.csrf_headers()).status_code, 404)


if __name__ == '__main__':
    unittest.main()
