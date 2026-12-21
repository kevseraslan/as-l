from datetime import datetime, timedelta
from unittest.mock import patch
from tests.test_business_routes_phase5 import BusinessRouteBase, application as a


class FinalLocal(BusinessRouteBase):
    def test_report_windows(self):
        with a.app.app_context():
            u = a.User(UserName='windows_qa', PasswordHash='unused')
            a.db.session.add(u)
            a.db.session.flush()
            login = u.get_id()
            for delta in (0, 6, 7, 29, 30, -1):
                when = datetime.utcnow() - timedelta(days=delta)
                a.db.session.add(a.Question(UserId=u.UserId, CategoryId=self.category_id,
                    content='win', IsCompleted=True, CompletedAt=when, Repeat1Date=when-timedelta(days=10)))
                a.db.session.add(a.Task(UserId=u.UserId, Title='win', Status='completed', CompletedAt=when))
            a.db.session.commit()
        with self.client.session_transaction() as s:
            s['_user_id'] = login
        d = self.client.get('/progress_report').json
        for k in ('questions','tasks'):
            self.assertEqual(d['weekly_'+k], 2)
            self.assertEqual(d['monthly_'+k], 4)
        self.assertEqual(d['success_rate'], 100)

    def test_timer_replay(self):
        def post(**kw):
            return self.client.post('/save_pomodoro',json=kw,headers=self.csrf_headers())
        for n in (0, True, 61, '15', 0.1):
            self.assertEqual(post(duration=n).status_code,400)
        self.assertEqual(post(duration=17,event_id='once').status_code,200)
        self.assertTrue(post(duration=17,event_id='once').json['duplicate'])
        self.assertEqual(post(duration=18,event_id='once').status_code,409)
        with a.app.app_context():
            self.assertEqual(a.PomodoroSession.query.filter_by(UserId=self.owner_id,Duration=17).count(),1)

    def test_goal_validation(self):
        def post(**kw):
            return self.client.post('/weekly-goal',data=kw,headers=self.csrf_headers())
        self.assertEqual(post(questions=0,tasks=3).status_code,400)
        for n in (10,11):
            self.assertEqual(post(questions=n,tasks=3).status_code,302)
            with a.app.app_context():
                self.assertEqual(a.db.session.get(a.WeeklyGoal,self.owner_id).Questions,n)
                self.assertIsNone(a.db.session.get(a.WeeklyGoal,self.other_id))
        self.assertEqual(post(reset=1).status_code,302)
        with a.app.app_context():
            self.assertIsNone(a.db.session.get(a.WeeklyGoal,self.owner_id))

    def test_window_limit(self):
        with patch.object(a,'_request_windows',{}), patch.object(a,'_limits',{'save_pomodoro':1}):
            def post():
                return self.client.post('/save_pomodoro',json={},headers=self.csrf_headers())
            self.assertEqual(post().status_code,400)
            self.assertEqual(post().status_code,429)

    def test_google_verified(self):
        c=a.app.test_client()
        with patch.object(a,'google') as google:
            profile=dict(email='verified@example.org',sub='synthetic-sub',email_verified=False)
            google.get.return_value.json.return_value=profile
            path='/login/google/authorize'
            self.assertTrue(c.get(path).location.endswith('/login'))
            profile['email_verified']=True
            self.assertEqual(c.get(path).location,'/')
            self.assertEqual(c.get('/profile').status_code,200)

    def test_task_blank_and_listening_invalid(self):
        self.assertEqual(self.client.post('/add_task',data=dict(title='   ',due_date='2030-01-01T00:00',
            priority='Low', category='Study'),headers=self.csrf_headers()).status_code,302)
        with a.app.app_context():
            self.assertFalse(a.Task.query.filter_by(UserId=self.owner_id,Title='   ').count())
        self.assertEqual(self.client.post('/mark_listening_watched',json=[],headers=self.csrf_headers()).status_code,400)

    def test_short_data(self):
        def post(path, **data):
            return self.client.post(path, json=data, headers=self.csrf_headers())
        with a.app.app_context():
            a.db.session.add(a.Question(UserId=self.owner_id, CategoryId=self.category_id,
                                       content='sample visible'))
            a.db.session.commit()
        sample = dict(new_question='Question?', solution_steps=['step'], final_answer='yes')
        with patch.object(a,'_generate_similar_questions_gemini',return_value=[None, sample]) as provide:
            video = self.client.get('/api/shorts/videos').json['videos'][0]
            self.assertEqual(video['questionText'],'Question?')
            self.client.get('/api/shorts/videos')
            self.assertEqual(provide.call_count,1)
            r=self.client.post('/api/shorts/upload',data={'question_text':'sample'},headers=self.csrf_headers())
            self.assertEqual(r.json['video']['finalAnswer'],'yes')
            self.assertEqual(provide.call_count,2)
        path='/api/shorts/'+video['id']+'/action'
        self.assertTrue(post(path,action='bookmark').json['video']['bookmarked'])
        self.assertEqual(post(path,action='like').json['video']['likes'],1)
        self.assertTrue(self.client.get('/api/shorts_feed').json['items'][0]['bookmarked'])
        self.assertTrue(post('/api/shorts/clear').json['success'])
        self.assertEqual(post(path,action='like').status_code,404)
        self.assertEqual(self.client.get('/api/shorts_feed').json['items'],[])
        path='/api/save_short_to_pool'
        self.assertEqual(post(path).status_code,400)
        data=dict(video_id='abcdefghijk',title='Test',topic='Phase5 business')
        self.assertTrue(post(path,**data).json['success'])
        self.assertTrue(post(path,**data).json['duplicate'])

    def test_visible_question_and_days(self):
        with a.app.app_context():
            u = a.User(UserName='daily_qa', PasswordHash='unused')
            a.db.session.add(u)
            a.db.session.flush()
            login, uid = u.get_id(), u.UserId
            for days in (0,1,2):
                when=datetime.utcnow()-timedelta(days=days)
                q=a.Question(UserId=uid, CategoryId=self.category_id, content='archiveRow'+str(days),
                    created_at=when,Repeat1Date=when,topic='Biology')
                a.db.session.add(q)
            a.db.session.commit()
            key=q.QuestionId
        with self.client.session_transaction() as session:
            session['_user_id']=login
        self.assertEqual(self.client.get('/api/check_session').json['user']['id'],uid)
        self.assertIn(self.category_id,[r['id'] for r in self.client.get('/api/categories').json['categories']])
        for page in ('view_question','view_today_question','edit_question'):
            self.assertIn('archiveRow2', self.client.get(f'/{page}/{key}').get_data(as_text=True))
        self.client.post(f'/edit_question/{key}',data=dict(content='updatedQa',difficulty='Orta',
            category_id=self.category_id),headers=self.csrf_headers())
        self.assertIn('updatedQa',self.client.get(f'/view_question/{key}').get_data(as_text=True))
        self.assertTrue(self.client.post(f'/hide_question/{key}',headers=self.csrf_headers()).json['success'])
        rows=self.client.get('/api/category_questions/'+str(self.category_id)).json['questions']
        self.assertEqual(len(rows),2)
        self.assertEqual(len(self.client.get('/past_questions',headers={'Accept':'application/json'}).json['questions']),1)
        self.assertEqual(len(self.client.get('/api/today_questions').json['past_questions']),1)
        d=self.client.get('/api/notifications').json
        self.assertEqual((d['today_count'],d['past_count']),(1,1))
        with patch.object(a,'render_template',return_value='ok') as render:
            self.client.get('/')
            ctx=render.call_args.kwargs
            self.assertEqual(ctx['total_questions'],2)
            self.assertEqual([row['count'] for row in ctx['weekly_activity']], [0]*5+[1,1])

    def test_public_and_navigation(self):
        for path, marker in [('privacy','Gizlilik'),('terms','Kullanım'),('support','Destek'),('soru-coz','Soru')]:
            with self.subTest(path=path):
                self.assertIn(marker,self.client.get('/'+path).get_data(as_text=True))
        self.assertTrue(self.client.get('/logo.png').data.startswith(bytes.fromhex('89504e47')))
        for path in ('welcome_after_login','welcome_options'):
            self.assertEqual(self.client.get('/'+path).location,'/')
        self.assertEqual(self.client.post('/verify_security',headers=self.csrf_headers()).location,'/forgot_password')
        self.assertIn('Pomodoro', self.client.post('/send-message',data={'content':'pomodoro'},
            headers=self.csrf_headers()).json['ai_response'])
        with patch.object(a,'_generate_similar_questions_gemini',return_value=[{'new_question':'trial'}]):
            self.assertEqual(self.client.post('/api/generate',json={'question_text':'sum'},
                headers=self.csrf_headers()).json['generated']['new_question'],'trial')
        with patch.object(a,'google') as google:
            google.authorize_redirect.return_value=a.redirect('/mock')
            with patch.dict('os.environ', GOOGLE_CLIENT_ID='synthetic-client',
                            GOOGLE_CLIENT_SECRET='synthetic-secret'):
                self.assertEqual(self.client.get('/login/google').location,'/mock')
                google.authorize_redirect.assert_called_once_with(
                    'https://revisemee.com/login/google/authorize')
