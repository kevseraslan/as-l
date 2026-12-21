"""Targeted business-route checks on the fail-closed temporary SQLite DB."""
from datetime import datetime
import unittest

import tests.test_bootstrap  # noqa: F401
import app as application


class BusinessRouteBase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        application.app.config.update(TESTING=True, WTF_CSRF_ENABLED=True)
        with application.app.app_context():
            application.db.create_all()
            cls.owner = application.User.query.filter_by(UserName='phase5_business_owner').first()
            cls.other = application.User.query.filter_by(UserName='phase5_business_other').first()
            if cls.owner is None:
                cls.owner = application.User(UserName='phase5_business_owner', PasswordHash='test', Name='Business', Surname='Owner')
                application.db.session.add(cls.owner)
            if cls.other is None:
                cls.other = application.User(UserName='phase5_business_other', PasswordHash='test', Name='Business', Surname='Other')
                application.db.session.add(cls.other)
            cls.category = application.Category.query.filter_by(Name='Phase5 business').first()
            if cls.category is None:
                cls.category = application.Category(Name='Phase5 business')
                application.db.session.add(cls.category)
            application.db.session.commit()
            cls.owner_id, cls.other_id, cls.category_id = cls.owner.UserId, cls.other.UserId, cls.category.CategoryId

    def setUp(self):
        self.client = application.app.test_client()
        with self.client.session_transaction() as session:
            session['_user_id'] = tests.test_bootstrap.login_id(self.owner_id)
            session['_fresh'] = True
        self.csrf = self.client.get('/api/csrf-token').get_json()['csrf_token']

    def csrf_headers(self):
        return {'X-CSRFToken': self.csrf}


class TaskCrudRouteTests(BusinessRouteBase):
    def test_add_read_edit_delete_task_and_foreign_scope(self):
        created = self.client.post('/add_task', data={
            'title': 'Created task', 'description': 'synthetic',
            'due_date': '2030-03-04T10:30', 'priority': 'medium', 'category': 'personal',
            'csrf_token': self.csrf,
        })
        self.assertEqual(created.status_code, 302)
        with application.app.app_context():
            task = application.Task.query.filter_by(UserId=self.owner_id, Title='Created task').one()
            task_id = task.TaskId
        fetched = self.client.get(f'/get_task/{task_id}')
        self.assertEqual(fetched.status_code, 200)
        self.assertEqual(fetched.get_json()['Title'], 'Created task')
        edited = self.client.post('/edit_task_modal', data={
            'task_id': str(task_id), 'title': 'Edited task', 'description': 'updated',
            'due_date': '2030-03-05T12:00', 'priority': 'high', 'category': 'work',
            'csrf_token': self.csrf,
        })
        self.assertEqual(edited.status_code, 200)
        self.assertTrue(edited.get_json()['success'])
        with application.app.app_context():
            task = application.db.session.get(application.Task, task_id)
            self.assertEqual((task.Title, task.Priority, task.Category), ('Edited task', 'high', 'work'))
            foreign = application.Task(UserId=self.other_id, Title='Foreign task', DueDate=datetime(2030, 3, 4))
            application.db.session.add(foreign)
            application.db.session.commit()
            foreign_id = foreign.TaskId
        self.assertEqual(self.client.get(f'/get_task/{foreign_id}').status_code, 404)
        denied_delete = self.client.post('/delete_task', json={'task_id': foreign_id}, headers=self.csrf_headers())
        self.assertEqual(denied_delete.status_code, 404)
        delete = self.client.post('/delete_task', json={'task_id': task_id}, headers=self.csrf_headers())
        self.assertEqual(delete.status_code, 200)
        self.assertTrue(delete.get_json()['success'])
        with application.app.app_context():
            self.assertIsNone(application.db.session.get(application.Task, task_id))
            self.assertIsNotNone(application.db.session.get(application.Task, foreign_id))

    def test_task_create_rejects_invalid_date_without_persisting(self):
        response = self.client.post('/add_task', data={
            'title': 'Bad date task', 'description': '', 'due_date': 'not-a-date',
            'priority': 'low', 'category': 'work', 'csrf_token': self.csrf,
        })
        self.assertEqual(response.status_code, 302)
        with application.app.app_context():
            self.assertEqual(application.Task.query.filter_by(UserId=self.owner_id, Title='Bad date task').count(), 0)

    def test_task_create_requires_csrf(self):
        response = self.client.post('/add_task', data={
            'title': 'No token', 'due_date': '2030-03-04T10:30',
            'priority': 'medium', 'category': 'personal',
        })
        self.assertEqual(response.status_code, 400)
        with application.app.app_context():
            self.assertEqual(application.Task.query.filter_by(UserId=self.owner_id, Title='No token').count(), 0)


class BookCrudRouteTests(BusinessRouteBase):
    def test_add_book_progress_completion_and_quote_validation(self):
        response = self.client.post('/add_book', data={
            'title': 'Synthetic book', 'author': 'Test Author', 'total_pages': '12', 'csrf_token': self.csrf,
        })
        self.assertEqual(response.status_code, 302)
        with application.app.app_context():
            book = application.Book.query.filter_by(UserId=self.owner_id, Title='Synthetic book').one()
            book_id = book.BookId
            foreign = application.Book(UserId=self.other_id, Title='Other book', TotalPages=10, CurrentPage=0)
            application.db.session.add(foreign)
            application.db.session.commit()
            foreign_id = foreign.BookId
        invalid = self.client.post(f'/update_book_progress/{book_id}', data={'current_page': '13', 'csrf_token': self.csrf})
        self.assertEqual(invalid.status_code, 302)
        with application.app.app_context():
            self.assertEqual(application.db.session.get(application.Book, book_id).CurrentPage, 0)
        complete = self.client.post(f'/update_book_progress/{book_id}', data={'current_page': '12', 'csrf_token': self.csrf})
        self.assertEqual(complete.status_code, 302)
        with application.app.app_context():
            book = application.db.session.get(application.Book, book_id)
            self.assertEqual(book.CurrentPage, 12)
            self.assertTrue(book.IsCompleted)
        bad_quote = self.client.post(f'/add_quote/{book_id}', data={'page_number': '13', 'content': 'outside', 'csrf_token': self.csrf})
        self.assertEqual(bad_quote.status_code, 302)
        foreign_quote = self.client.post(f'/add_quote/{foreign_id}', data={'page_number': '1', 'content': 'forbidden', 'csrf_token': self.csrf})
        self.assertEqual(foreign_quote.status_code, 302)
        good_quote = self.client.post(f'/add_quote/{book_id}', data={'page_number': '3', 'content': 'Keep this line', 'csrf_token': self.csrf})
        self.assertEqual(good_quote.status_code, 302)
        with application.app.app_context():
            self.assertEqual(application.BookQuote.query.filter_by(BookId=book_id).count(), 1)
            self.assertEqual(application.BookQuote.query.filter_by(BookId=foreign_id).count(), 0)

    def test_add_book_rejects_missing_or_nonpositive_pages(self):
        for pages in ('0', '-2', 'not-an-int'):
            response = self.client.post('/add_book', data={
                'title': 'Invalid book ' + pages, 'author': 'Test', 'total_pages': pages,
                'csrf_token': self.csrf,
            })
            self.assertEqual(response.status_code, 302)
        with application.app.app_context():
            self.assertEqual(application.Book.query.filter_by(UserId=self.owner_id, Author='Test').count(), 0)


class FavoriteAndSettingsRouteTests(BusinessRouteBase):
    def test_protected_settings_page_redirects_anonymous_user(self):
        anonymous = application.app.test_client()
        response = anonymous.get('/settings')
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login', response.headers.get('Location', ''))

    def test_favorite_toggle_is_owner_scoped_and_reversible(self):
        with application.app.app_context():
            own = application.Question(UserId=self.owner_id, CategoryId=self.category_id, content='Own favorite candidate')
            foreign = application.Question(UserId=self.other_id, CategoryId=self.category_id, content='Foreign favorite candidate')
            application.db.session.add_all([own, foreign])
            application.db.session.commit()
            own_id, foreign_id = own.QuestionId, foreign.QuestionId
        added = self.client.post(f'/toggle_favorite/{own_id}', headers=self.csrf_headers())
        self.assertEqual(added.status_code, 200)
        with application.app.app_context():
            self.assertEqual(application.Favorite.query.filter_by(UserId=self.owner_id, QuestionId=own_id).count(), 1)
        denied = self.client.post(f'/toggle_favorite/{foreign_id}', headers=self.csrf_headers())
        self.assertEqual(denied.status_code, 403)
        removed = self.client.post(f'/toggle_favorite/{own_id}', headers=self.csrf_headers())
        self.assertEqual(removed.status_code, 200)
        with application.app.app_context():
            self.assertEqual(application.Favorite.query.filter_by(UserId=self.owner_id, QuestionId=own_id).count(), 0)
            self.assertEqual(application.Favorite.query.filter_by(QuestionId=foreign_id).count(), 0)

    def test_settings_read_write_and_invalid_repeat_interval(self):
        initial = self.client.get('/api/settings')
        self.assertEqual(initial.status_code, 200)
        self.assertTrue(initial.get_json()['success'])
        saved = self.client.post('/api/settings', json={
            'theme': 'dark', 'email_notifications': False, 'repeat_interval': 3,
        }, headers=self.csrf_headers())
        self.assertEqual(saved.status_code, 200)
        with application.app.app_context():
            settings = application.UserSettings.query.filter_by(UserId=self.owner_id).one()
            self.assertEqual(settings.Theme, 'dark')
            self.assertFalse(settings.EmailNotifications)
            self.assertEqual(settings.RepeatInterval, 3)
        invalid = self.client.post('/api/settings', json={'repeat_interval': 999}, headers=self.csrf_headers())
        self.assertEqual(invalid.status_code, 200)
        with application.app.app_context():
            self.assertEqual(application.UserSettings.query.filter_by(UserId=self.owner_id).one().RepeatInterval, 3)


class ReminderListDeleteRouteTests(BusinessRouteBase):
    def test_list_scopes_to_owner_and_delete_does_not_mutate_foreign_reminder(self):
        with application.app.app_context():
            own_question = application.Question(UserId=self.owner_id, CategoryId=self.category_id, content='Own reminder list item')
            foreign_question = application.Question(UserId=self.other_id, CategoryId=self.category_id, content='Foreign reminder list item')
            application.db.session.add_all([own_question, foreign_question])
            application.db.session.flush()
            own_reminder = application.Reminder(UserId=self.owner_id, QuestionId=own_question.QuestionId, Frequency='daily', Time=application.datetime.strptime('08:15', '%H:%M').time(), IsActive=True)
            foreign_reminder = application.Reminder(UserId=self.other_id, QuestionId=foreign_question.QuestionId, Frequency='daily', Time=application.datetime.strptime('08:15', '%H:%M').time(), IsActive=True)
            application.db.session.add_all([own_reminder, foreign_reminder])
            application.db.session.commit()
            own_id, foreign_id = own_reminder.ReminderId, foreign_reminder.ReminderId
        listed = self.client.get('/get_reminders')
        self.assertEqual(listed.status_code, 200)
        listed_ids = {row['id'] for row in listed.get_json()['reminders']}
        self.assertIn(own_id, listed_ids)
        self.assertNotIn(foreign_id, listed_ids)
        deleted = self.client.post(f'/delete_reminder/{own_id}', headers=self.csrf_headers())
        self.assertEqual(deleted.status_code, 200)
        self.assertTrue(deleted.get_json()['success'])
        denied = self.client.post(f'/delete_reminder/{foreign_id}', headers=self.csrf_headers())
        self.assertEqual(denied.status_code, 404)
        self.assertFalse(denied.get_json()['success'])
        missing = self.client.post('/delete_reminder/999999', headers=self.csrf_headers())
        self.assertEqual(missing.status_code, 404)
        no_csrf = self.client.post(f'/delete_reminder/{foreign_id}')
        self.assertEqual(no_csrf.status_code, 400)
        with application.app.app_context():
            self.assertIsNone(application.db.session.get(application.Reminder, own_id))
            self.assertIsNotNone(application.db.session.get(application.Reminder, foreign_id))


if __name__ == '__main__':
    unittest.main(verbosity=2)
