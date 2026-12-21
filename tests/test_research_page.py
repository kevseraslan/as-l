"""Local rendering checks for the public research summary."""
import unittest
import tempfile
import json
from pathlib import Path

from tests import test_bootstrap  # Configure the isolated local test database.
from app import app
from scripts.build_research_summary import build_summary


class ResearchPageTests(unittest.TestCase):
    def test_summary_builder_reads_general_rows(self):
        with tempfile.TemporaryDirectory() as directory:
            paths = [Path(directory) / name for name in ('first.csv', 'second.csv')]
            for path, counts in zip(paths, ((279, 254, 281), (278, 275, 286))):
                lines = ['model,scope,n,correct', 'OpenAI Terra,Matematik,100,95']
                for model, count in zip(('OpenAI Terra', 'DeepSeek Flash', 'Gemini Carbon'), counts):
                    lines.append(f'{model},Genel,300,{count}')
                path.write_text('\n'.join(lines), encoding='utf-8')
            summary = build_summary(*paths)
            self.assertEqual(summary['question_count'], 300)
            self.assertEqual(summary['models'][1]['correct_4096'], 254)
            self.assertEqual(summary['models'][1]['correct_16384'], 275)

    def test_public_research_is_closed(self):
        self.assertEqual(app.test_client().get('/research').status_code, 404)

    def test_research_summary_renders(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as directory:
            data_dir = Path(directory) / 'data'
            data_dir.mkdir()
            csv_paths = [Path(directory) / name for name in ('first.csv', 'second.csv')]
            for path, counts in zip(csv_paths, ((279, 254, 281), (278, 275, 286))):
                lines = ['model,scope,n,correct', 'OpenAI Terra,Matematik,100,95']
                for model, count in zip(('OpenAI Terra', 'DeepSeek Flash', 'Gemini Carbon'), counts):
                    lines.append(f'{model},Genel,300,{count}')
                path.write_text('\n'.join(lines), encoding='utf-8')
            summary_path = data_dir / 'research_summary.json'
            summary_path.write_text(json.dumps(build_summary(*csv_paths)), encoding='utf-8')
            root = patch.object(app, 'root_path', directory)
            root.start()
            self.addCleanup(root.stop)
            preview = patch.dict(app.config, TESTING=True, RESEARCH_PREVIEW=True)
            preview.start()
            self.addCleanup(preview.stop)
            with app.test_client() as client:
                response = client.get('/research')
        self.assertEqual(response.status_code, 200)
        page = response.get_data(as_text=True)
        for value in ('OpenAI Terra', 'DeepSeek Flash', 'Gemini Carbon',
                      '%93,0', '%92,7', '%84,7', '%91,7', '%93,7', '%95,3'):
            self.assertIn(value, page)
        self.assertIn('4096', page)
        self.assertIn('16384', page)
        self.assertIn('Çıktı sınırına göre doğruluk karşılaştırması', page)
        self.assertEqual(page.count('class="bar-track"'), 6)


if __name__ == '__main__':
    unittest.main()
