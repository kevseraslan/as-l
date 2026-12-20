"""Local browser-test server; test bootstrap forces disposable SQLite before app import."""
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import tests.test_bootstrap  # noqa: F401 — intentionally configures isolated test environment first
import app as revise_app
from flask import jsonify
from flask_login import current_user

_UPLOAD_ROOT = tempfile.mkdtemp(prefix='reviseme-browser-uploads-')
revise_app.QUESTION_UPLOAD_DIR = os.path.join(_UPLOAD_ROOT, 'questions')
revise_app.SHORTS_UPLOAD_DIR = os.path.join(_UPLOAD_ROOT, 'shorts')


class _MockModels:
    def generate_content(self, *, model, contents, config=None):
        text = str(contents)
        if 'detected_text' in text:
            payload = {'detected_text': '2 + 2', 'subject': 'Matematik', 'topic': 'Toplama',
                       'difficulty': 'kolay', 'solution_steps': ['Topla'], 'final_answer': '4'}
        elif 'correct_answer' in text or '"questions"' in text:
            payload = {'questions': [{'topic': 'Toplama', 'difficulty': 'kolay', 'question': f'{n}+2 kaçtır?',
                                      'options': [f'{letter}) {n+i}' for i, letter in enumerate('ABCD', 1)],
                                      'correct_answer': 'B', 'explanation': f'{n}+2={n+2}'} for n in range(2, 7)]}
        elif 'new_question' in text:
            payload = [{'subject': 'Matematik', 'topic': 'Toplama', 'difficulty': 'kolay',
                        'new_question': '3+1 kaçtır?', 'solution_steps': ['Topla'],
                        'final_answer': '4', 'voiceover': 'Dört'}]
        else:
            payload = {'category': 'Matematik', 'sub_topic': 'Toplama', 'title': 'Toplama'}
        return type('MockResponse', (), {'text': json.dumps(payload, ensure_ascii=False)})()


class _MockClient:
    def __init__(self, *args, **kwargs):
        self.models = _MockModels()


revise_app.genai.Client = _MockClient
revise_app._gemini_client = _MockClient
revise_app._generate_similar_questions = lambda *args, **kwargs: [
    {'questionText': '3+1 kaçtır?', 'steps': ['Toplama işlemi'], 'finalAnswer': '4', 'voiceover': 'Dört'}
]


@revise_app.app.get('/__test/state')
def _phase3_test_state():
    """Loopback-only test introspection for the disposable browser test server."""
    if not current_user.is_authenticated:
        return jsonify({'error': 'unauthorized'}), 401
    questions = revise_app.Question.query.filter_by(UserId=current_user.UserId).order_by(
        revise_app.Question.QuestionId.desc()).all()
    return jsonify({'user_id': current_user.UserId, 'questions': [
        {'id': q.QuestionId, 'topic': q.topic, 'repeat_count': q.RepeatCount,
         'image_path': q.ImagePath, 'image_url': revise_app.question_image_url(q),
         'image_exists': (os.path.isfile(os.path.join(revise_app.QUESTION_UPLOAD_DIR,
             str(current_user.UserId), os.path.basename(q.ImagePath.split('/', 1)[1])))
             if q.ImagePath and q.ImagePath.startswith('private/') else None)} for q in questions
    ]})

with revise_app.app.app_context():
    revise_app.db.create_all()
    if revise_app.Category.query.count() == 0:
        revise_app.create_categories()

if __name__ == '__main__':
    revise_app.app.run(host='127.0.0.1', port=5099, debug=False, use_reloader=False, threaded=True)
