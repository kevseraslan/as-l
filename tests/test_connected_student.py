"""Exercise two connected student journeys against disposable local storage."""
from datetime import datetime, timedelta
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image, ImageDraw
import tests.test_bootstrap
import app as a


def upload(label):
    stream = io.BytesIO()
    canvas = Image.new('RGB', (240, 80), 'white')
    ImageDraw.Draw(canvas).text((10, 10), label, fill='black')
    canvas.save(stream, 'PNG')
    stream.seek(0)
    return stream, 'exercise.png'


class ConnectedStudent(unittest.TestCase):
    def post(self, path, status=200, **kwargs):
        token = self.client.get('/api/csrf-token').json['csrf_token']
        result = self.client.post(path, headers={'X-CSRFToken': token}, **kwargs)
        self.assertEqual(result.status_code, status, (path, result.json if result.is_json else result.location))
        return result.json if result.is_json else None

    def solve(self, subject, topic, provider):
        label = topic + ' exercise?'
        analysis = dict(detected_text=label, subject=subject, topic=topic, difficulty='orta',
                        solution_steps=[topic + ' step'], final_answer=topic + ' answer')
        provider.return_value.text = json.dumps(analysis)
        result = self.post('/api/solve-image', data=dict(image=upload(label)))
        self.assertEqual(result, analysis)
        saved = self.post('/api/save-solved-question', data=result | dict(
            image=upload(label), solution_steps=json.dumps(result['solution_steps'])))
        self.assertEqual(saved['category'], subject)
        key = saved['question_id']
        with a.app.app_context():
            q = a.db.session.get(a.Question, key)
            self.assertEqual((q.topic, q.category.Name), (topic, subject))
            self.assertEqual(json.loads(q.Explanation), {**{k: analysis[k] for k in (
                'detected_text', 'subject', 'topic', 'final_answer')}, 'steps': analysis['solution_steps']})
            self.assertEqual(q.Repeat2Date - q.Repeat1Date, timedelta(days=self.interval))
            return key, q.UserId, '/private/question-images/' + str(q.UserId) + '/' + q.ImagePath.split('/')[1]

    @patch.object(a, 'send_password_reset')
    def test_connected_students(self, send):
        plans = [('DeltaOne', [('Matematik', 'Kesirler'), ('Fizik', 'Kuvvet')]),
                 ('EchoTwo', [('Kimya', 'Atomlar'), ('Biyoloji', 'Hucre')])]
        with a.app.app_context():
            a.db.create_all()
            for _, subjects in plans:
                for subject, _ in subjects:
                    if not a.Category.query.filter_by(Name=subject).first():
                        a.db.session.add(a.Category(Name=subject))
            a.db.session.commit()
        folder = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.object(a, 'QUESTION_UPLOAD_DIR', folder))
        provider = self.enterContext(patch.object(a, '_gemini_client')).return_value.models.generate_content
        records = []
        base = datetime.now().replace(hour=12, minute=0, second=0, microsecond=0)
        for i, (name, subjects) in enumerate(plans):
            self.client = a.app.test_client()
            self.interval = i + 2
            creds = dict(username=name, password='password01')
            self.post('/register', 302, data=creds | dict(email=name+'@example.invalid',
                      name=name, surname='Test', confirm_password=creds['password'], area='Math',
                      aim='Study', class_level='10', year_of_birth='2008', security_question='Q', security_answer='A'))
            self.post('/login', json=creds)
            self.post('/api/settings', json=dict(repeat_interval=self.interval))
            if not i:
                for error in (RuntimeError('synthetic'), None):
                    provider.side_effect = error
                    provider.return_value.text = 'invalid'
                    self.assertTrue(self.post('/api/solve-image', 502, data=dict(image=upload(name)))['error'])
                self.assertTrue(self.post('/api/solve-image', 400, data=dict(image=(io.BytesIO(b'bad'), 'x.png')))['error'])
                self.assertEqual(self.client.get('/api/dashboard').json['stats']['total_questions'], 0)
            with patch.object(a, 'datetime', wraps=datetime) as clock:
                clock.now.return_value = base
                rows = [self.solve(*pair, provider) for pair in subjects]
                key, uid, image = rows[0]
                self.post(f'/add_note/{key}', json=dict(content=name))
                for stage in range(2):
                    clock.now.return_value = base + timedelta(days=stage*self.interval)
                    due = self.client.get('/api/today_questions').json
                    with self.subTest(name=name, stage=stage):
                        self.assertCountEqual([q['id'] for q in due['today_questions']], [row[0] for row in rows])
                    for index, (qid, _, _) in enumerate(rows):
                        action = 'failed' if index == i else 'completed'
                        path = f'/mark_{action}/{qid}'
                        for status in (200, 409):
                            self.post(path, status, json=dict(expected_repeat_count=stage))
            with a.app.app_context():
                self.assertEqual([a.db.session.get(a.Question, qid).FailedAttempts for qid, _, _ in rows],
                                 [2, 0] if not i else [0, 2])
            weak = subjects[i][1]
            with patch.object(a, '_generate_gemini_content') as ai:
                ai.return_value.text = json.dumps([dict(topic=weak, question=f'{j}+1?',
                    options=list('1234'), correct_answer='B', explanation='mock') for j in range(5)])
                issued = self.post('/generate_ai_quiz', json={})
                prompt = ai.call_args.kwargs['contents']
                self.assertIn(weak + ' exercise?', prompt)
                path = '/api/quiz/' + issued['attempt_id'] + '/submit'
                for _ in range(2):
                    self.assertEqual(self.post(path, json=dict(answers=list('BBBAA' if i else 'BBBBA')))['score'], 4-i)
            with patch.object(a, '_gemini_pick_tyt_topic', return_value={}) as pick, patch.object(
                    a, '_youtube_search_tyt', return_value=[]):
                self.post('/api/generate_shorts', json={})
                text, topic, subject = pick.call_args.args
                self.assertIn((subject, topic), subjects)
                self.assertIn(topic + ' exercise?', text)
                for _, topic in plans[1-i][1]:
                    self.assertNotIn(topic, prompt)
                    self.assertNotIn(topic, str(pick.call_args))
            self.post('/save_pomodoro', json=dict(duration=25+i, type='pomodoro'))
            self.post('/add_task', 302, data=dict(title=name, description=name,
                      due_date='2030-03-04T10:30', priority='medium', category='personal'))
            self.post('/weekly-goal', 302, data=dict(questions=10+i, tasks=2))
            with patch.dict(a.app.config, PERMANENT_SESSION_LIFETIME=timedelta(seconds=-1)):
                expired = self.client.get('/api/dashboard')
                self.assertEqual(expired.status_code, 401)
                self.assertTrue(expired.json.get('error') or expired.json.get('message'))
            self.post('/logout', 302)
            self.assertEqual(self.client.get('/reset_password/synthetic-invalid').location, '/login')
            self.post('/login', json=creds)
            with a.app.app_context():
                task = a.Task.query.filter_by(UserId=uid).one().TaskId
                self.assertEqual(a.Note.query.filter_by(QuestionId=key).one().Content, name)
                self.assertEqual(a.db.session.get(a.WeeklyGoal, uid).Questions, 10+i)
                self.assertEqual(a.PomodoroSession.query.filter_by(UserId=uid).one().Duration, 25+i)
                self.assertEqual(len(a.recent_quizzes(uid)), 1)
            records.append((self.client, key, uid, image, task))

        for i, (client, key, uid, image, task) in enumerate(records):
            self.client = client
            _, foreign, _, other_image, other_task = records[1-i]
            with client.get(image) as response:
                self.assertEqual(response.status_code, 200)
            self.assertEqual(client.get(other_image).status_code, 404)
            self.assertEqual(client.get(f'/get_task/{other_task}').status_code, 404)
            self.post(f'/add_note/{foreign}', 403, json=dict(content='foreign'))
            self.post(f'/mark_failed/{foreign}', 403, json=dict(expected_repeat_count=2))
            self.assertEqual(client.get('/api/settings').json['settings']['repeat_interval'], 2+i)
            self.assertEqual(client.get('/api/dashboard').json['stats']['total_questions'], 2)
            report = client.get('/hedefleyici').get_data(as_text=True)
            self.assertIn(f'{4-i}/5 (%{80-i*20})', report)
            self.assertNotIn(plans[1-i][1][1-i][1], report)

        # A fresh interpreter boots against only this test's temporary SQLite database.
        subprocess.run([sys.executable, '-c', """
import os, sys
import tests.test_bootstrap
os.environ['REVISE_TEST_DATABASE_URI'] = sys.argv[1]
import app as a
with a.app.app_context():
    for i, uid in enumerate(map(int, sys.argv[2:])):
        assert a.Question.query.filter_by(UserId=uid, RepeatCount=2).count() == 2
        assert len(a.recent_quizzes(uid)) == 1
        assert a.db.session.get(a.WeeklyGoal, uid).Questions == 10+i
        assert a.Task.query.filter_by(UserId=uid).count() == 1
        assert a.PomodoroSession.query.filter_by(UserId=uid).one().Duration == 25+i
""", os.environ['REVISE_TEST_DATABASE_URI'], *(str(row[2]) for row in records)], check=True, timeout=60)
