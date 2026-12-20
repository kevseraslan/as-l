"""Verify legacy-image migration only against disposable SQLite fixtures."""
import sqlite3
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from scripts.migrate_legacy_question_images import migrate


class LegacyImageMigrationTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix='reviseme-image-migration-test-'))
        self.public = self.root / 'static'
        self.public.mkdir()
        self.private = self.root / 'private_uploads' / 'questions'
        self.db_path = self.root / 'disposable-copy.db'
        self.backup = self.root / 'verified-backup.db'
        image_path = self.public / 'uploads' / 'legacy.png'
        image_path.parent.mkdir()
        Image.new('RGB', (3, 3), color='red').save(image_path)
        with sqlite3.connect(self.db_path) as connection:
            connection.execute('CREATE TABLE Questions (QuestionId INTEGER PRIMARY KEY, UserId INTEGER NOT NULL, ImagePath TEXT, PhotoPath TEXT)')
            connection.execute('INSERT INTO Questions VALUES (1, 17, ?, NULL)', ('uploads/legacy.png',))

    def test_dry_run_is_read_only_then_apply_updates_only_fixture_and_keeps_source(self):
        dry = migrate(self.db_path, self.public, self.private, self.backup)
        self.assertEqual(dry['mode'], 'DRY_RUN')
        self.assertEqual(dry['ready'], 1)
        self.assertFalse(self.backup.exists())
        with sqlite3.connect(self.db_path) as connection:
            self.assertEqual(connection.execute('SELECT ImagePath FROM Questions').fetchone()[0], 'uploads/legacy.png')

        applied = migrate(self.db_path, self.public, self.private, self.backup,
                          apply=True, acknowledge_copy=True)
        self.assertEqual(applied['migrated'], 1)
        self.assertTrue(self.backup.is_file())
        self.assertTrue((self.public / 'uploads' / 'legacy.png').is_file())
        with sqlite3.connect(self.db_path) as connection:
            saved = connection.execute('SELECT ImagePath FROM Questions').fetchone()[0]
        self.assertTrue(saved.startswith('private/'))
        self.assertTrue((self.private / '17' / saved.removeprefix('private/')).is_file())
        with sqlite3.connect(self.backup) as connection:
            self.assertEqual(connection.execute('SELECT ImagePath FROM Questions').fetchone()[0], 'uploads/legacy.png')

    def test_apply_requires_explicit_copy_acknowledgement_and_backup(self):
        with self.assertRaises(ValueError):
            migrate(self.db_path, self.public, self.private, self.backup, apply=True)
        with self.assertRaises(ValueError):
            migrate(self.db_path, self.public, self.private, None, apply=True, acknowledge_copy=True)

    def test_path_traversal_is_rejected_without_mutation(self):
        with sqlite3.connect(self.db_path) as connection:
            connection.execute('UPDATE Questions SET ImagePath=? WHERE QuestionId=1', ('../outside.png',))
        with self.assertRaises(ValueError):
            migrate(self.db_path, self.public, self.private, self.backup)
        self.assertFalse(self.private.exists())


if __name__ == '__main__':
    unittest.main()
