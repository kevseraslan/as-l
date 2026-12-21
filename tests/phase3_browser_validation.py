"""Headless Chromium E2E against tests/phase3_web_server.py (synthetic SQLite only)."""
from io import BytesIO
import json
import tempfile
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

BASE = 'http://127.0.0.1:5099'
WIDTHS = [360, 390, 768, 1024, 1440]
console_errors = []
failed_same_origin = []
results = []


def registration(page, username, email):
    page.goto(BASE + '/register', wait_until='domcontentloaded')
    page.locator('input[name="name"]').fill('Sentetik')
    page.locator('input[name="surname"]').fill('Test')
    page.locator('input[name="username"]').fill(username)
    page.locator('input[name="year_of_birth"]').fill('2005')
    page.locator('input[name="email"]').fill(email)
    page.locator('select[name="class_level"]').select_option('12')
    page.locator('select[name="area"]').select_option('sayisal')
    page.locator('input[name="aim"]').fill('Browser test')
    page.locator('select[name="security_question"]').select_option('ilk_okul')
    page.locator('input[name="security_answer"]').fill('sentetik')
    page.locator('input[name="password"]').fill('Synthetic-Test-Only-123!')
    page.locator('input[name="confirm_password"]').fill('Synthetic-Test-Only-123!')
    page.locator('input[name="terms"]').check()
    return page.locator('form').evaluate("f => ({valid:f.checkValidity(), invalid:[...f.elements].filter(e => !e.checkValidity()).map(e => e.name)})")


with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(viewport={'width': 1280, 'height': 900})
    page = context.new_page()
    page.on('console', lambda message: console_errors.append(message.text) if message.type == 'error' else None)
    page.on('requestfailed', lambda request: failed_same_origin.append(request.url) if request.url.startswith(BASE) else None)

    # Public routes at all required viewport widths.
    for route in ['/welcome', '/login', '/register']:
        for width in WIDTHS:
            page.set_viewport_size({'width': width, 'height': 900})
            response = page.goto(BASE + route, wait_until='domcontentloaded')
            metrics = page.evaluate('''() => ({w: innerWidth, d: document.documentElement.scrollWidth, b: document.body.scrollWidth,
                overflow:[...document.querySelectorAll('body *')].map(e=>({tag:e.tagName,id:e.id,cls:String(e.className).slice(0,100),left:Math.round(e.getBoundingClientRect().left),right:Math.round(e.getBoundingClientRect().right),width:Math.round(e.getBoundingClientRect().width)})).filter(x=>x.right>innerWidth+1).slice(0,12)})''')
            results.append({'route': route, 'width': width, 'status': response.status,
                            'document_width': metrics['d'], 'body_width': metrics['b']})
            if response.status != 200 or metrics['d'] > width or metrics['b'] > width:
                raise RuntimeError(f'Responsive route failure: {route} at {width}px: {metrics}')

    # Registration validation error and successful registration.
    page.set_viewport_size({'width': 390, 'height': 844})
    invalid = registration(page, 'phase3_browser_user', 'phase3_browser@example.invalid')
    page.locator('input[name="password"]').fill('Synthetic-Test-Only-123!')
    page.locator('input[name="confirm_password"]').fill('Different-Synthetic-456!')
    mismatch_validity = page.locator('form').evaluate('f => f.checkValidity()')
    results.append({'flow': 'registration_mismatch_validation', 'valid': mismatch_validity})
    page.locator('input[name="confirm_password"]').fill('Synthetic-Test-Only-123!')
    page.locator('form button[type="submit"]').click()
    page.wait_for_url('**/login', timeout=15000)
    results.append({'flow': 'registration', 'validity_before_mismatch': invalid, 'status': page.url})

    # Login, authenticated navigation, and responsive dashboard / question form.
    page.locator('input[name="username"]').fill('phase3_browser_user')
    page.locator('input[name="password"]').fill('Synthetic-Test-Only-123!')
    page.locator('form button[type="submit"]').click()
    page.wait_for_url(BASE + '/', timeout=15000)
    results.append({'flow': 'login', 'status': page.url})
    page.set_viewport_size({'width': 390, 'height': 844})
    page.goto(BASE + '/ai_quiz', wait_until='domcontentloaded')
    page.locator('#start-quiz-btn').click()
    page.wait_for_function("document.querySelector('#quiz-container') && !document.querySelector('#quiz-container').classList.contains('hidden')", timeout=15000)
    mocked_quiz_text = page.locator('#question-text').inner_text()
    results.append({'flow': 'ai_quiz_mocked', 'status': 'rendered' if mocked_quiz_text else 'empty',
                    'question_text': mocked_quiz_text})
    if not mocked_quiz_text:
        raise RuntimeError('Mocked AI quiz did not render a question')
    for route in ['/', '/add_question', '/hedefleyici']:
        for width in WIDTHS:
            page.set_viewport_size({'width': width, 'height': 900})
            response = page.goto(BASE + route, wait_until='domcontentloaded')
            metrics = page.evaluate('''() => ({w: innerWidth, d: document.documentElement.scrollWidth, b: document.body.scrollWidth,
                overflow:[...document.querySelectorAll('body *')].map(e=>({tag:e.tagName,id:e.id,cls:String(e.className).slice(0,100),left:Math.round(e.getBoundingClientRect().left),right:Math.round(e.getBoundingClientRect().right),width:Math.round(e.getBoundingClientRect().width)})).filter(x=>x.right>innerWidth+1).slice(0,12)})''')
            results.append({'route': route, 'width': width, 'status': response.status,
                            'document_width': metrics['d'], 'body_width': metrics['b']})
            if response.status != 200 or metrics['d'] > width or metrics['b'] > width:
                raise RuntimeError(f'Responsive route failure: {route} at {width}px: {metrics}')

    # Submit a real browser multipart form with a synthetic image.
    page.set_viewport_size({'width': 390, 'height': 844})
    page.goto(BASE + '/add_question', wait_until='domcontentloaded')
    category = page.locator('select[name="category"] option:not([value=""])').first.get_attribute('value')
    page.locator('select[name="category"]').select_option(category)
    page.locator('input[name="topic"]').fill('Phase 3 sentetik soru')
    page.locator('input[name="difficulty"][value="Kolay"]').locator('..').click()
    page.locator('textarea[name="explanation"]').fill('Tarayıcı doğrulama kaydı. <script>window.phase3xss=1</script>')
    image_bytes = BytesIO()
    Image.new('RGB', (24, 18), '#3478c4').save(image_bytes, format='PNG')
    page.locator('input[name="question_image"]').set_input_files({
        'name': 'synthetic-browser.png', 'mimeType': 'image/png', 'buffer': image_bytes.getvalue()
    })
    page.locator('form[enctype="multipart/form-data"] button[type="submit"]').click()
    page.wait_for_url('**/', timeout=15000)
    state_response = page.request.get(BASE + '/__test/state')
    state = state_response.json()
    question = state['questions'][0]
    results.append({'flow': 'question_create_upload', 'status': state_response.status,
                    'question_id': question['id'], 'private_marker': question['image_path'],
                    'private_image_url': question['image_url']})
    if not question['image_path'].startswith('private/'):
        raise RuntimeError('Question upload was not stored as private data')
    image_response = page.request.get(BASE + question['image_url'])
    results.append({'flow': 'question_image_owner_read', 'status': image_response.status,
                    'content_type': image_response.headers.get('content-type')})
    xss_value = page.evaluate('window.phase3xss === undefined ? "not-executed" : "executed"')
    results.append({'flow': 'stored_xss_payload', 'status': xss_value})
    if xss_value != 'not-executed':
        raise RuntimeError('Stored XSS payload executed in dashboard')

    # CSRF rejection without the browser-injected wrapper, then CAS repeat transition and stale replay.
    no_csrf = page.request.post(BASE + f"/update_repeat_count/{question['id']}", data={'expected_repeat_count': 0})
    results.append({'flow': 'csrf_missing_token', 'status': no_csrf.status})
    csrf_token = page.request.get(BASE + '/api/csrf-token').json()['csrf_token']
    headers = {'X-CSRFToken': csrf_token, 'Content-Type': 'application/json'}
    advance = page.request.post(BASE + f"/update_repeat_count/{question['id']}",
                                data=json.dumps({'expected_repeat_count': 0}), headers=headers)
    replay = page.request.post(BASE + f"/update_repeat_count/{question['id']}",
                               data=json.dumps({'expected_repeat_count': 0}), headers=headers)
    results.append({'flow': 'repeat_advance', 'status': advance.status, 'body': advance.json()})
    results.append({'flow': 'repeat_stale_replay', 'status': replay.status, 'body': replay.json()})

    shorts = page.request.post(BASE + '/api/shorts/upload', headers={'X-CSRFToken': csrf_token},
        multipart={'question_text': 'Sentetik shorts sorusu', 'question_image': {
            'name': 'synthetic-short.png', 'mimeType': 'image/png', 'buffer': image_bytes.getvalue()}})
    shorts_data = shorts.json()
    short_image_url = shorts_data.get('video', {}).get('sourceQuestionImage')
    results.append({'flow': 'shorts_upload_mocked', 'status': shorts.status,
                    'private_image_url': short_image_url})
    if shorts.status != 200 or not short_image_url:
        raise RuntimeError('Mocked shorts upload did not complete')
    short_image = page.request.get(BASE + short_image_url)
    results.append({'flow': 'shorts_image_owner_read', 'status': short_image.status})

    second_context = browser.new_context(viewport={'width': 390, 'height': 844})
    second_page = second_context.new_page()
    second_validity = registration(second_page, 'phase3_browser_user_two',
                                   'phase3_browser_user_two@example.invalid')
    second_page.locator('form button[type="submit"]').click()
    second_page.wait_for_url('**/login', timeout=15000)
    second_page.locator('input[name="username"]').fill('phase3_browser_user_two')
    second_page.locator('input[name="password"]').fill('Synthetic-Test-Only-123!')
    second_page.locator('form button[type="submit"]').click()
    second_page.wait_for_url(BASE + '/', timeout=15000)
    other_user_image = second_page.request.get(BASE + question['image_url'])
    results.append({'flow': 'private_image_other_user_read', 'status': other_user_image.status,
                    'registration_validity': second_validity})
    short_id = shorts_data['video']['id']
    other_user_short_action = second_page.request.post(BASE + f'/api/shorts/{short_id}/action',
        headers={'X-CSRFToken': second_page.request.get(BASE + '/api/csrf-token').json()['csrf_token'],
                 'Content-Type': 'application/json'}, data=json.dumps({'action': 'like'}))
    results.append({'flow': 'shorts_other_user_action', 'status': other_user_short_action.status})
    second_context.close()

    csrf_token = page.request.get(BASE + '/api/csrf-token').json()['csrf_token']
    deleted = page.request.post(BASE + f"/delete_question/{question['id']}",
        headers={'X-CSRFToken': csrf_token, 'Content-Type': 'application/json'}, data='{}')
    state_after_delete = page.request.get(BASE + '/__test/state').json()
    results.append({'flow': 'question_delete_and_file_cleanup', 'status': deleted.status,
                    'questions_remaining': len(state_after_delete['questions'])})
    deleted_image = page.request.get(BASE + question['image_url'], max_redirects=0)
    results.append({'flow': 'deleted_private_image_read', 'status': deleted_image.status})

    # Logout is an actual form submission; anonymous private image access must then be rejected.
    page.set_viewport_size({'width': 1440, 'height': 900})
    page.goto(BASE + '/', wait_until='domcontentloaded')
    logout_form = page.locator('form[action="/logout"]').first
    logout_form.locator('button[type="submit"]').click()
    page.wait_for_url('**/welcome', timeout=15000)
    anonymous_image = page.request.get(BASE + question['image_url'], max_redirects=0)
    results.append({'flow': 'logout', 'status': page.url})
    results.append({'flow': 'private_image_anonymous_read', 'status': anonymous_image.status})

    report = {'results': results, 'console_errors': console_errors,
              'failed_same_origin': failed_same_origin}
    report_path = Path(__file__).resolve().parents[1] / 'docs' / 'production-audit' / 'PHASE3_BROWSER_RESULTS.json'
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'responsive_checks': [r for r in results if 'route' in r],
                      'flows': [r for r in results if 'flow' in r],
                      'console_errors': console_errors, 'failed_same_origin': failed_same_origin,
                      'artifact': str(report_path)}, ensure_ascii=False, indent=2))
    browser.close()
