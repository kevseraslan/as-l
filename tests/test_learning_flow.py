import json
import unittest
from unittest.mock import patch

import tests.test_bootstrap
import app as a


class LearningFlow(unittest.TestCase):
    def test_student_boundaries(self):
        a.app.config.update(TESTING=True, WTF_CSRF_ENABLED=True)
        with a.app.app_context():
            a.db.create_all()
            students = {}
            for name in ('Orbit42', 'Algebra63'):
                u = a.User(UserName=name, PasswordHash='test', Name=name, Surname='Test')
                c = a.Category(Name=name)
                a.db.session.add_all([u, c])
                a.db.session.flush()
                students[name] = u.UserId
                for hidden in (False, True):
                    a.db.session.add(a.Question(UserId=u.UserId, CategoryId=c.CategoryId,
                        content='private-hidden' if hidden else name, topic=name,
                        FailedAttempts=1, IsHidden=hidden))
            a.db.session.commit()

        previous = None
        for name, uid in students.items():
            client = a.app.test_client()
            with client.session_transaction() as session:
                session.update(_user_id=tests.test_bootstrap.login_id(uid), _fresh=True)
            headers = {'X-CSRFToken': client.get('/api/csrf-token').json['csrf_token']}
            def post(path, **data):
                return client.post(path, json=data, headers=headers)

            with patch.object(a, '_gemini_client'), patch.object(a, '_generate_gemini_content') as ai:
                rows = [dict(topic='Weak' + name, question=f'{i}+1?', options=['1','2','3','4'],
                             correct_answer='B', explanation='mock') for i in range(5)]
                ai.return_value.text = json.dumps(rows)
                issued = post('/generate_ai_quiz').json
                self.assertEqual(len(issued['quiz']), 5)
                self.assertNotIn('correct_answer', issued['quiz'][0])
                path = '/api/quiz/' + issued['attempt_id'] + '/submit'
                answers = list('BBBBA')
                if previous:
                    self.assertEqual(post(previous, answers=answers).status_code, 404)
                previous = path
                self.assertEqual(post(path, answers=['A']).status_code, 400)
                for _ in range(2):
                    self.assertEqual(post(path, answers=answers, score=5).json['score'], 4)
                self.assertEqual(post(path, answers=list('BBBBB')).status_code, 409)
                with a.app.app_context():
                    self.assertEqual(len(a.recent_quizzes(uid)), 1)
                report = client.get('/hedefleyici').get_data(as_text=True)
                self.assertIn('Weak' + name, report)
                self.assertIn('4/5 (%80)', report)
                post('/generate_ai_quiz')
                prompt = ai.call_args.kwargs['contents']
                self.assertIn('Weak' + name, prompt)
                self.assertIn(name, prompt)
                self.assertNotIn('private-hidden', prompt)
                self.assertNotIn(next(n for n in students if n != name), prompt)
                for change in (dict(correct_answer=''), dict(options=['1']*4), dict(question='1+1?')):
                    ai.return_value.text = json.dumps([dict(rows[0], **change)] + rows[1:])
                    self.assertEqual(post('/generate_ai_quiz').status_code, 502)
            with patch.object(a, '_gemini_pick_tyt_topic', return_value={}) as pick,                     patch.object(a, '_youtube_search_tyt', return_value=[]):
                self.assertEqual(post('/api/generate_shorts', topic=name).json['data']['source'], 'curated')
                pick.assert_called_once_with(name, name, name)
                self.assertEqual(post('/api/generate_shorts', topic=[]).status_code, 400)
                self.assertEqual(post('/api/generate', question_text=42).status_code, 400)
            self.assertEqual(client.get('/api/dashboard').json['stats']['total_questions'], 1)
