"""Synthetic dashboard category counts, user isolation, and bounded SQL queries."""
import unittest
from sqlalchemy import event
import tests.test_bootstrap
import app as a

class DashboardQueryBudget(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  a.app.config.update(TESTING=True)
  with a.app.app_context():
   a.db.create_all()
   owner=a.User(UserName='dashboard-owner-synthetic',PasswordHash='synthetic')
   other=a.User(UserName='dashboard-other-synthetic',PasswordHash='synthetic')
   a.db.session.add_all([owner,other]);a.db.session.flush();cls.uid=owner.UserId
   cls.expected={}
   for n in range(10):
    cat=a.Category(Name=f'Synthetic category {n}');a.db.session.add(cat);a.db.session.flush()
    cls.expected[cat.CategoryId]=5
    for i in range(5):a.db.session.add(a.Question(UserId=owner.UserId,CategoryId=cat.CategoryId,content='synthetic',IsHidden=False))
    a.db.session.add(a.Question(UserId=owner.UserId,CategoryId=cat.CategoryId,content='hidden',IsHidden=True))
    a.db.session.add(a.Question(UserId=other.UserId,CategoryId=cat.CategoryId,content='other',IsHidden=False))
   a.db.session.commit()
 def test_counts_are_isolated_and_sql_query_count_is_bounded(self):
  client=a.app.test_client()
  with client.session_transaction() as session:session['_user_id']=tests.test_bootstrap.login_id(self.uid);session['_fresh']=True
  statements=[]
  def collect(conn,cursor,statement,parameters,context,executemany):
   if statement.lstrip().lower().startswith('select'):statements.append(statement)
  with a.app.app_context():
   engine=a.db.engine;event.listen(engine,'before_cursor_execute',collect)
  try:response=client.get('/api/dashboard')
  finally:event.remove(engine,'before_cursor_execute',collect)
  self.assertEqual(response.status_code,200)
  data=response.get_json();counts={row['id']:row['count'] for row in data['pools']}
  self.assertTrue(all(counts.get(category_id)==count for category_id,count in self.expected.items()))
  self.assertEqual({category_id:count for category_id,count in counts.items() if count},self.expected)
  self.assertEqual(data['stats']['total_questions'],50)
  self.assertLessEqual(len(statements),8,f'dashboard issued {len(statements)} SELECT queries for 10 categories')
