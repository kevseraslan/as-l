import os
import tempfile
import unittest
from io import BytesIO

from PIL import Image

import tests.test_bootstrap  # noqa: E402,F401
import app as application  # noqa: E402


class PrivateUploadSecurityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        application.app.config.update(TESTING=True)
        with application.app.app_context():
            application.db.create_all()
            cls.owner = application.User(UserName='upload_owner', PasswordHash='test', Name='Upload', Surname='Owner')
            cls.other = application.User(UserName='upload_other', PasswordHash='test', Name='Upload', Surname='Other')
            application.db.session.add_all([cls.owner, cls.other])
            application.db.session.commit()
            cls.owner_id = cls.owner.UserId
            cls.other_id = cls.other.UserId

    def setUp(self):
        self.client = application.app.test_client()

    def login(self, user_id):
        with self.client.session_transaction() as session:
            session['_user_id'] = tests.test_bootstrap.login_id(user_id)
            session['_fresh'] = True
        return self.client.get('/api/csrf-token').get_json()['csrf_token']

    def test_short_upload_rejects_anonymous_write(self):
        token = self.client.get('/api/csrf-token').get_json()['csrf_token']
        response = self.client.post('/api/shorts/upload', data={'question_text': 'synthetic'},
                                    headers={'X-CSRFToken': token})
        self.assertEqual(response.status_code, 401)

    def test_private_question_image_requires_owner_session(self):
        temp_root = tempfile.mkdtemp(prefix='reviseme-private-image-')
        original_dir = application.QUESTION_UPLOAD_DIR
        application.QUESTION_UPLOAD_DIR = temp_root
        try:
            owner_dir = os.path.join(temp_root, str(self.owner_id))
            os.makedirs(owner_dir)
            image = Image.new('RGB', (2, 2), 'blue')
            image.save(os.path.join(owner_dir, 'synthetic.jpg'), format='JPEG')
            url = f'/private/question-images/{self.owner_id}/synthetic.jpg'
            self.assertNotEqual(self.client.get(url).status_code, 200)
            self.login(self.other_id)
            self.assertEqual(self.client.get(url).status_code, 404)
            self.login(self.owner_id)
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.mimetype, 'image/jpeg')
            response.close()
        finally:
            application.QUESTION_UPLOAD_DIR = original_dir

    def test_private_upload_is_reencoded_outside_static_root(self):
        temp_root = tempfile.mkdtemp(prefix='reviseme-private-save-')
        stream = BytesIO()
        Image.new('RGB', (3, 3), 'red').save(stream, format='PNG')
        stream.seek(0)

        class Upload:
            filename = 'original.png'
            def __init__(self, data): self.stream = data

        marker = application._save_private_image(Upload(stream), temp_root, self.owner_id)
        self.assertTrue(marker.startswith('private/'))
        saved = os.path.join(temp_root, str(self.owner_id), marker.split('/', 1)[1])
        self.assertTrue(os.path.isfile(saved))
        with Image.open(saved) as saved_image:
            self.assertEqual(saved_image.format, 'JPEG')
        self.assertFalse(os.path.commonpath([saved, application.app.static_folder]) == application.app.static_folder)


if __name__ == '__main__':
    unittest.main()
