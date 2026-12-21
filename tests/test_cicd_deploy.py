"""Synthetic checks for the restricted production deployment gate."""
import importlib.util
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

spec=importlib.util.spec_from_file_location('reviseme_deploy',Path(__file__).parents[1]/'ops/deploy/reviseme-deploy.py')
deploy=importlib.util.module_from_spec(spec);spec.loader.exec_module(deploy)

class DeployGateTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
  for name,data in {'app.py':b'old','requirements.txt':b'fixed','migrations_postgresql/a.py':b'migration'}.items():
   p=self.root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
  self.old={n:deploy.digest(self.root/n) for n in ('app.py','requirements.txt','migrations_postgresql/a.py')}
 def tearDown(self):self.tmp.cleanup()
 def test_valid_plan_and_local_edits_are_protected(self):
  new=dict(self.old,**{'app.py':'a'*64});self.assertEqual(deploy.validate_plan(self.old,new,self.root),['app.py'])
  (self.root/'app.py').write_bytes(b'local edit')
  with self.assertRaises(RuntimeError):deploy.validate_plan(self.old,new,self.root)
 def test_schema_or_dependencies_require_manual_release(self):
  for path in ('requirements.txt','migrations_postgresql/a.py'):
   new=dict(self.old,**{path:'a'*64})
   with self.assertRaises(RuntimeError):deploy.validate_plan(self.old,new,self.root)
 def test_symlinks_and_sensitive_paths_are_rejected(self):
  (self.root/'app.py').unlink();(self.root/'app.py').symlink_to('/etc/passwd')
  with self.assertRaises(RuntimeError):deploy.validate_plan(self.old,self.old,self.root)
  for p in ('.env','../app.py','static/uploads/user.jpg','templates/x.db','instance/x.sqlite'):
   self.assertIsNone(deploy.safe_kind(p))
 def test_only_exact_tested_main_workflow_is_accepted(self):
  sha='a'*40
  info={'head_sha':sha,'head_branch':'main','event':'push','path':'.github/workflows/reviseme-production.yml@main'}
  jobs={'jobs':[{'name':n,'status':'completed','conclusion':'success'} for n in ('Test (sqlite)','Test (postgresql)')]}
  with patch.object(deploy,'api_json',side_effect=[info,jobs]):deploy.verify_run(sha,'1','1')
  jobs['jobs'][0]['conclusion']='failure'
  with patch.object(deploy,'api_json',side_effect=[info,jobs]):
   with self.assertRaises(RuntimeError):deploy.verify_run(sha,'1','1')
  info['head_branch']='other'
  with patch.object(deploy,'api_json',return_value=info):
   with self.assertRaises(RuntimeError):deploy.verify_run(sha,'1','1')
 def test_apply_and_restore_only_changes_requested_file(self):
  with tempfile.TemporaryDirectory() as temp:
   staged=Path(temp);(staged/'app.py').write_bytes(b'new')
   proposed=dict(self.old,**{'app.py':deploy.digest(staged/'app.py')})
   backup=staged/'backup';backup.mkdir();(backup/'app.py').write_bytes(b'old')
   (staged/'templates').mkdir();(staged/'templates/new.html').write_bytes(b'new template')
   proposed['templates/new.html']=deploy.digest(staged/'templates/new.html')
   changes=['app.py','templates/new.html']
   deploy.apply_files(self.root,staged,changes,proposed)
   self.assertEqual((self.root/'app.py').read_bytes(),b'new')
   deploy.restore_files(self.root,backup,changes,proposed)
   self.assertEqual((self.root/'app.py').read_bytes(),b'old')
   self.assertFalse((self.root/'templates/new.html').exists())
   self.assertEqual((self.root/'requirements.txt').read_bytes(),b'fixed')

if __name__=='__main__':unittest.main()
