"""Synthetic legacy image access checks; never touches production data or media."""
import os, tempfile, unittest
from pathlib import Path
import tests.test_bootstrap
import app as a

class LegacyOwnerAccess(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.tmp=tempfile.TemporaryDirectory(prefix='reviseme-legacy-owner-')
  cls.original_static=a.app.static_folder
  a.app.static_folder=cls.tmp.name
  (Path(cls.tmp.name)/'uploads').mkdir()
  (Path(cls.tmp.name)/'uploads'/'legacy.png').write_bytes(b'\x89PNG\r\n\x1a\nsynthetic-image')
  with a.app.app_context():
   a.db.create_all()
   owner=a.User(UserName='legacy-owner-synthetic',PasswordHash='synthetic')
   other=a.User(UserName='legacy-other-synthetic',PasswordHash='synthetic')
   category=a.Category(Name='synthetic')
   a.db.session.add_all([owner,other,category]);a.db.session.flush()
   cls.owner_id=owner.UserId;cls.other_id=other.UserId
   q=a.Question(UserId=owner.UserId,CategoryId=category.CategoryId,content='synthetic',ImagePath='uploads/legacy.png')
   a.db.session.add(q);a.db.session.commit();cls.qid=q.QuestionId;cls.category_id=category.CategoryId
 @classmethod
 def tearDownClass(cls):
  a.app.static_folder=cls.original_static;cls.tmp.cleanup()
 def setUp(self):self.client=a.app.test_client()
 def login(self,uid):
  with self.client.session_transaction() as session:
   session['_user_id']=tests.test_bootstrap.login_id(uid);session['_fresh']=True
 def test_anonymous_and_other_user_rejected_owner_gets_private_no_store(self):
  url=f'/private/legacy-question-images/{self.qid}'
  self.assertNotEqual(self.client.get(url).status_code,200)
  self.login(self.other_id);self.assertEqual(self.client.get(url).status_code,404)
  self.login(self.owner_id);response=self.client.get(url)
  self.assertEqual(response.status_code,200);self.assertEqual(response.mimetype,'image/png')
  self.assertEqual(response.data,b'\x89PNG\r\n\x1a\nsynthetic-image');self.assertEqual(response.headers['Cache-Control'],'private, no-store');response.close()
  with a.app.test_request_context('/'):
   q=a.db.session.get(a.Question,self.qid);self.assertEqual(a.question_image_url(q),url)
 def test_shared_legacy_path_fails_closed_even_with_backslash_variant(self):
  with a.app.app_context():
   q=a.Question(UserId=self.other_id,CategoryId=self.category_id,content='synthetic',PhotoPath='uploads\\legacy.png')
   a.db.session.add(q);a.db.session.commit();other_qid=q.QuestionId
  try:
   self.login(self.owner_id);self.assertEqual(self.client.get(f'/private/legacy-question-images/{self.qid}').status_code,404)
  finally:
   with a.app.app_context():a.db.session.delete(a.db.session.get(a.Question,other_qid));a.db.session.commit()
 def test_missing_traversal_and_symlink_are_404(self):
  self.login(self.owner_id)
  with tempfile.TemporaryDirectory(prefix='reviseme-legacy-outside-') as outside:
   target=Path(outside)/'outside.png';target.write_bytes(b'outside')
   os.symlink(target,Path(self.tmp.name)/'uploads'/'link.png')
   for path in ('uploads/missing.png','uploads/../outside.png','uploads/link.png','uploads/legacy.svg'):
    with self.subTest(path=path):
     with a.app.app_context():q=a.db.session.get(a.Question,self.qid);q.ImagePath=path;a.db.session.commit()
     self.assertEqual(self.client.get(f'/private/legacy-question-images/{self.qid}').status_code,404)
   with a.app.app_context():q=a.db.session.get(a.Question,self.qid);q.ImagePath='uploads/legacy.png';a.db.session.commit()
 def test_response_creation_failure_closes_open_file(self):
  from unittest.mock import patch
  self.login(self.owner_id);opened=[]
  def reject(handle,**kwargs):
   opened.append(handle)
   raise ValueError('synthetic response failure')
  with patch.object(a,'send_file',side_effect=reject):
   self.assertEqual(self.client.get(f'/private/legacy-question-images/{self.qid}').status_code,404)
  self.assertEqual(len(opened),1);self.assertTrue(opened[0].closed)
 def test_photo_path_only_shows_owner_url_in_question_views(self):
  self.login(self.owner_id)
  with a.app.app_context():
   q=a.db.session.get(a.Question,self.qid);q.ImagePath=None;q.PhotoPath='uploads/legacy.png';a.db.session.commit()
  try:
   for path in (f'/view_question/{self.qid}',f'/view_today_question/{self.qid}',f'/category/{self.category_id}'):
    with self.subTest(path=path):
     response=self.client.get(path)
     self.assertEqual(response.status_code,200)
     self.assertIn(f'/private/legacy-question-images/{self.qid}'.encode(),response.data)
  finally:
   with a.app.app_context():
    q=a.db.session.get(a.Question,self.qid);q.ImagePath='uploads/legacy.png';q.PhotoPath=None;a.db.session.commit()
