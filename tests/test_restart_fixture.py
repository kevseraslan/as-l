"""Verify a disposable application database survives a process restart."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class RestartFixtureTests(unittest.TestCase):
    def test_committed_row_survives_restart(self):
        worker = Path(__file__).with_name('restart_fixture_worker.py')
        env = os.environ.copy()
        for key in ('GEMINI_API_KEY', 'OPENAI_API_KEY', 'DEEPSEEK_API_KEY', 'OPENROUTER_API_KEY',
                    'REVISE_DATABASE_URI', 'DATABASE_URL'):
            env.pop(key, None)
        env['PYTHON_DOTENV_DISABLED'] = '1'
        with tempfile.TemporaryDirectory(prefix='revise-restart-') as directory:
            database = str(Path(directory) / 'fixture.db')
            for action in ('write', 'read'):
                result = subprocess.run([sys.executable, str(worker), database, action], env=env,
                                        capture_output=True, text=True, timeout=60, check=True)
            self.assertEqual(json.loads(result.stdout.strip().splitlines()[-1])['count'], 1)


if __name__ == '__main__':
    unittest.main()
