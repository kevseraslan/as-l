"""Build the public research summary from local metric CSVs. No network access."""
import argparse
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODELS = ('OpenAI Terra', 'DeepSeek Flash', 'Gemini Carbon')


def read_general_metrics(path):
    with path.open(encoding='utf-8-sig', newline='') as source:
        rows = [row for row in csv.DictReader(source) if row['scope'] == 'Genel']
    if len(rows) != len(MODELS) or {row['model'] for row in rows} != set(MODELS):
        raise ValueError('Expected one general row for each model')
    result = {}
    for row in rows:
        n, correct = int(row['n']), int(row['correct'])
        if n != 300 or not 0 <= correct <= n:
            raise ValueError('Invalid question or correct count')
        result[row['model']] = correct
    return result


def build_summary(csv_4096, csv_16384):
    first = read_general_metrics(csv_4096)
    second = read_general_metrics(csv_16384)
    return {
        'source': 'Local metrics CSV, scope=Genel',
        'question_count': 300,
        'models': [{'name': name, 'correct_4096': first[name],
                    'correct_16384': second[name]} for name in MODELS],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv_4096', type=Path)
    parser.add_argument('csv_16384', type=Path)
    parser.add_argument('--output', type=Path, default=ROOT / 'data' / 'research_summary.json')
    args = parser.parse_args()
    summary = build_summary(args.csv_4096, args.csv_16384)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
