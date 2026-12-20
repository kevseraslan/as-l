"""Recovery controls on disposable SQLite only; never uses the application DB."""
import sqlite3
import tempfile
import unittest
from pathlib import Path


class SQLiteBackupRestoreTests(unittest.TestCase):
    def test_backup_restore_keeps_committed_data_and_excludes_rolled_back_write(self):
        root = Path(tempfile.mkdtemp(prefix='reviseme-recovery-test-'))
        source, backup, restored = (root / name for name in ('source.db', 'backup.db', 'restored.db'))
        with sqlite3.connect(source) as db:
            db.execute('CREATE TABLE sample (id INTEGER PRIMARY KEY, value TEXT NOT NULL)')
            db.execute('INSERT INTO sample(value) VALUES (?)', ('committed fixture',))
            db.commit()
            try:
                db.execute('INSERT INTO sample(value) VALUES (?)', ('uncommitted fixture',))
                raise RuntimeError('synthetic failure')
            except RuntimeError:
                db.rollback()
            with sqlite3.connect(backup) as backup_db:
                db.backup(backup_db)
        with sqlite3.connect(backup) as db:
            self.assertEqual(db.execute('PRAGMA quick_check').fetchone()[0], 'ok')
            self.assertEqual(db.execute('SELECT value FROM sample').fetchall(), [('committed fixture',)])
            with sqlite3.connect(restored) as restored_db:
                db.backup(restored_db)
        with sqlite3.connect(restored) as db:
            self.assertEqual(db.execute('PRAGMA quick_check').fetchone()[0], 'ok')
            self.assertEqual(db.execute('SELECT count(*) FROM sample').fetchone()[0], 1)


if __name__ == '__main__':
    unittest.main()
