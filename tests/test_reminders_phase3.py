"""Focused, temporary-SQLite coverage for reminder ownership and validation."""
from datetime import datetime as _datetime
import unittest

import tests.test_bootstrap  # noqa: F401 — fail-closed test database before app import
import app as application


class ReminderRouteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        application.app.config.update(TESTING=True, WTF_CSRF_ENABLED=True)
        with application.app.app_context():
            application.db.create_all()
            cls.owner = application.User(
                UserName='reminder_owner', PasswordHash='test', Name='Reminder', Surname='Owner'
            )
            cls.other = application.User(
                UserName='reminder_other', PasswordHash='test', Name='Reminder', Surname='Other'
            )
            cls.category = application.Category(Name='Reminder test')
            application.db.session.add_all([cls.owner, cls.other, cls.category])
            application.db.session.commit()
            cls.owner_id = cls.owner.UserId
            cls.other_id = cls.other.UserId
            cls.category_id = cls.category.CategoryId

    def setUp(self):
        self.client = application.app.test_client()
        with self.client.session_transaction() as session:
            session['_user_id'] = tests.test_bootstrap.login_id(self.owner_id)
            session['_fresh'] = True
        self.csrf = self.client.get('/api/csrf-token').get_json()['csrf_token']
        with application.app.app_context():
            self.question = application.Question(
                UserId=self.owner_id,
                CategoryId=self.category_id,
                content='Synthetic reminder question',
            )
            self.foreign_question = application.Question(
                UserId=self.other_id,
                CategoryId=self.category_id,
                content='Synthetic private question',
            )
            application.db.session.add_all([self.question, self.foreign_question])
            application.db.session.commit()
            self.question_id = self.question.QuestionId
            self.foreign_question_id = self.foreign_question.QuestionId

    def post(self, question_id, data, token=True):
        headers = {'X-CSRFToken': self.csrf} if token else {}
        return self.client.post(
            f'/set_reminder/{question_id}',
            json=data,
            headers=headers,
        )

    def test_valid_reminder_is_saved_and_duplicate_is_idempotent(self):
        data = {'frequency': 'weekly', 'time': '08:30'}
        first = self.post(self.question_id, data)
        second = self.post(self.question_id, data)
        self.assertEqual(first.status_code, 200)
        self.assertFalse(first.get_json()['already_exists'])
        self.assertEqual(second.status_code, 200)
        self.assertTrue(second.get_json()['already_exists'])
        with application.app.app_context():
            count = application.Reminder.query.filter_by(
                UserId=self.owner_id,
                QuestionId=self.question_id,
                Frequency='weekly',
                IsActive=True,
            ).count()
            self.assertEqual(count, 1)

    def test_invalid_frequency_or_time_returns_400(self):
        self.assertEqual(
            self.post(self.question_id, {'frequency': 'hourly', 'time': '08:30'}).status_code,
            400,
        )
        self.assertEqual(
            self.post(self.question_id, {'frequency': [], 'time': '08:30'}).status_code,
            400,
        )
        self.assertEqual(
            self.post(self.question_id, {'frequency': 'daily', 'time': '8:30'}).status_code,
            400,
        )
        response = self.client.post(
            f'/set_reminder/{self.question_id}',
            json=[],
            headers={'X-CSRFToken': self.csrf},
        )
        self.assertEqual(response.status_code, 400)

    def test_missing_or_foreign_question_is_not_exposed(self):
        data = {'frequency': 'daily', 'time': '08:30'}
        self.assertEqual(self.post(999999, data).status_code, 404)
        self.assertEqual(self.post(self.foreign_question_id, data).status_code, 404)

    def test_mutation_requires_csrf(self):
        response = self.post(self.question_id, {'frequency': 'daily', 'time': '08:30'}, token=False)
        self.assertEqual(response.status_code, 400)


class TaskCompletionRouteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with application.app.app_context():
            cls.owner = application.User.query.filter_by(UserName='task_owner').first()
            cls.other = application.User.query.filter_by(UserName='task_other').first()
            cls.category = application.Category.query.filter_by(Name='Task test').first()
            if cls.owner is None:
                cls.owner = application.User(UserName='task_owner', PasswordHash='test', Name='Task', Surname='Owner')
            if cls.other is None:
                cls.other = application.User(UserName='task_other', PasswordHash='test', Name='Task', Surname='Other')
            if cls.category is None:
                cls.category = application.Category(Name='Task test')
            application.db.session.add_all([cls.owner, cls.other, cls.category])
            application.db.session.commit()
            cls.owner_id = cls.owner.UserId
            cls.other_id = cls.other.UserId

    def setUp(self):
        self.client = application.app.test_client()
        with self.client.session_transaction() as session:
            session['_user_id'] = tests.test_bootstrap.login_id(self.owner_id)
            session['_fresh'] = True
        self.csrf = self.client.get('/api/csrf-token').get_json()['csrf_token']
        with application.app.app_context():
            self.owner_task = application.Task(
                UserId=self.owner_id, Title='Owner task', Status='new',
                DueDate=application.datetime.now(),
            )
            self.foreign_task = application.Task(
                UserId=self.other_id, Title='Other task', Status='new',
                DueDate=application.datetime.now(),
            )
            application.db.session.add_all([self.owner_task, self.foreign_task])
            application.db.session.commit()
            self.owner_task_id = self.owner_task.TaskId
            self.foreign_task_id = self.foreign_task.TaskId

    def test_active_tasks_template_uses_registered_completion_route(self):
        response = self.client.get('/gorevlerim')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"/complete_task/${taskId}", response.data)
        self.assertNotIn(b"/complete-task/${taskId}", response.data)

    def test_owner_can_complete_task_and_other_user_cannot(self):
        owner_response = self.client.post(
            f'/complete_task/{self.owner_task_id}',
            headers={'X-CSRFToken': self.csrf},
            json={},
        )
        foreign_response = self.client.post(
            f'/complete_task/{self.foreign_task_id}',
            headers={'X-CSRFToken': self.csrf},
            json={},
        )
        self.assertEqual(owner_response.status_code, 200)
        self.assertTrue(owner_response.get_json()['success'])
        self.assertEqual(foreign_response.status_code, 404)
        with application.app.app_context():
            owner_task = application.db.session.get(application.Task, self.owner_task_id)
            foreign_task = application.db.session.get(application.Task, self.foreign_task_id)
            self.assertEqual(owner_task.Status, 'completed')
            first_completed_at = owner_task.CompletedAt
            self.assertIsNotNone(first_completed_at)
            self.assertEqual(foreign_task.Status, 'new')

        repeated_response = self.client.post(
            f'/complete_task/{self.owner_task_id}',
            headers={'X-CSRFToken': self.csrf},
            json={},
        )
        self.assertEqual(repeated_response.status_code, 200)
        with application.app.app_context():
            owner_task = application.db.session.get(application.Task, self.owner_task_id)
            self.assertEqual(owner_task.CompletedAt, first_completed_at)

    def test_task_completion_requires_csrf(self):
        response = self.client.post(f'/complete_task/{self.owner_task_id}', json={})
        self.assertEqual(response.status_code, 400)


class InheritedPlannerPageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with application.app.app_context():
            application.db.create_all()
            cls.user = application.User.query.filter_by(UserName='planner_page_owner').first()
            if cls.user is None:
                cls.user = application.User(
                    UserName='planner_page_owner', PasswordHash='test', Name='Planner', Surname='Owner'
                )
                application.db.session.add(cls.user)
                application.db.session.commit()
            cls.user_id = cls.user.UserId

    def setUp(self):
        self.client = application.app.test_client()
        with self.client.session_transaction() as session:
            session['_user_id'] = tests.test_bootstrap.login_id(self.user_id)
            session['_fresh'] = True

    def test_books_page_renders_its_empty_state(self):
        response = self.client.get('/kitaplarim')
        self.assertEqual(response.status_code, 200)
        self.assertIn('Kitap Listesi', response.get_data(as_text=True))
        self.assertIn('Henüz kitap bulunmuyor.', response.get_data(as_text=True))

    def test_listening_page_renders_its_own_content(self):
        response = self.client.get('/listening')
        self.assertEqual(response.status_code, 200)
        self.assertIn('Her gün 2 yeni video!', response.get_data(as_text=True))

    def test_daily_report_renders_empty_task_states(self):
        response = self.client.get('/report')
        body = response.get_data(as_text=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn('Tamamlanan Görevler', body)
        self.assertIn('Geciken Görevler', body)
        self.assertIn('Bugün tamamlanan görev yok.', body)
        self.assertIn('Geciken görev yok.', body)


class NotificationReadRouteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with application.app.app_context():
            application.db.create_all()
            cls.owner = application.User.query.filter_by(UserName='notification_owner').first()
            cls.other = application.User.query.filter_by(UserName='notification_other').first()
            if cls.owner is None:
                cls.owner = application.User(
                    UserName='notification_owner', PasswordHash='test', Name='Notification', Surname='Owner'
                )
            if cls.other is None:
                cls.other = application.User(
                    UserName='notification_other', PasswordHash='test', Name='Notification', Surname='Other'
                )
            application.db.session.add_all([cls.owner, cls.other])
            application.db.session.commit()
            cls.owner_id = cls.owner.UserId
            cls.other_id = cls.other.UserId

    def setUp(self):
        self.client = application.app.test_client()
        with self.client.session_transaction() as session:
            session['_user_id'] = tests.test_bootstrap.login_id(self.owner_id)
            session['_fresh'] = True
        self.csrf = self.client.get('/api/csrf-token').get_json()['csrf_token']
        with application.app.app_context():
            self.owner_notification = application.Notification(
                UserId=self.owner_id, NotificationType='synthetic', Schedule=application.datetime.now()
            )
            self.foreign_notification = application.Notification(
                UserId=self.other_id, NotificationType='synthetic', Schedule=application.datetime.now()
            )
            application.db.session.add_all([self.owner_notification, self.foreign_notification])
            application.db.session.commit()
            self.owner_notification_id = self.owner_notification.NotificationId
            self.foreign_notification_id = self.foreign_notification.NotificationId

    def post(self, notification_id, token=True):
        headers = {'X-CSRFToken': self.csrf} if token else {}
        return self.client.post(f'/mark_notification_read/{notification_id}', headers=headers)

    def test_owner_marks_notification_read_idempotently(self):
        first = self.post(self.owner_notification_id)
        second = self.post(self.owner_notification_id)
        self.assertEqual(first.status_code, 200)
        self.assertTrue(first.get_json()['is_read'])
        self.assertEqual(second.status_code, 200)
        self.assertTrue(second.get_json()['success'])
        with application.app.app_context():
            row = application.db.session.get(application.Notification, self.owner_notification_id)
            self.assertTrue(row.IsRead)

    def test_missing_or_foreign_notification_returns_404(self):
        self.assertEqual(self.post(999999).status_code, 404)
        self.assertEqual(self.post(self.foreign_notification_id).status_code, 404)

    def test_notification_read_mutation_requires_csrf(self):
        response = self.post(self.owner_notification_id, token=False)
        self.assertEqual(response.status_code, 400)
        with application.app.app_context():
            row = application.db.session.get(application.Notification, self.owner_notification_id)
            self.assertFalse(row.IsRead)


class ReminderSchedulerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with application.app.app_context():
            application.db.create_all()
            cls.user = application.User.query.filter_by(UserName='scheduler_owner').first()
            if cls.user is None:
                cls.user = application.User(
                    UserName='scheduler_owner', PasswordHash='test', Name='Scheduler', Surname='Owner'
                )
                application.db.session.add(cls.user)
                application.db.session.flush()
            cls.category = application.Category.query.filter_by(Name='Scheduler test').first()
            if cls.category is None:
                cls.category = application.Category(Name='Scheduler test')
                application.db.session.add(cls.category)
                application.db.session.flush()
            cls.user_id = cls.user.UserId
            cls.category_id = cls.category.CategoryId
            application.db.session.commit()

    def test_due_reminder_creates_one_question_linked_notification_per_period(self):
        fixed_now = _datetime(2030, 1, 2, 9, 30, 0)
        with application.app.app_context():
            question = application.Question(
                UserId=self.user_id,
                CategoryId=self.category_id,
                content='Synthetic scheduled question',
                IsCompleted=False,
            )
            application.db.session.add(question)
            application.db.session.flush()
            reminder = application.Reminder(
                UserId=self.user_id,
                QuestionId=question.QuestionId,
                Frequency='daily',
                Time=fixed_now.time(),
                IsActive=True,
            )
            application.db.session.add(reminder)
            application.db.session.commit()
            question_id = question.QuestionId
            reminder_id = reminder.ReminderId

        class FrozenDateTime(_datetime):
            @classmethod
            def now(cls, tz=None):
                return fixed_now if tz is None else fixed_now.replace(tzinfo=tz)

        original_datetime = application.datetime
        try:
            application.datetime = FrozenDateTime
            application.check_reminders()
            application.check_reminders()
        finally:
            application.datetime = original_datetime

        with application.app.app_context():
            notifications = application.Notification.query.filter_by(
                UserId=self.user_id,
                QuestionId=question_id,
                NotificationType='reminder',
            ).all()
            saved_reminder = application.db.session.get(application.Reminder, reminder_id)
            self.assertEqual(len(notifications), 1)
            self.assertFalse(notifications[0].IsRead)
            self.assertEqual(saved_reminder.LastSent, fixed_now)


if __name__ == '__main__':
    unittest.main(verbosity=2)
