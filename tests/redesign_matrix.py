"""Local education-page viewport checks using a disposable synthetic account."""
import json
import argparse
import os
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import urlparse

import requests
from playwright.sync_api import sync_playwright
import phase5_browser_matrix as suite
suite.BASE="http://127.0.0.1:5196"
from phase5_browser_matrix import BASE, SERVER, ROOT, fill_register

ROUTES = ('/', '/add_question', '/today_questions', '/past_questions', '/reminders',
          '/progress', '/hedefleyici', '/gorevlerim', '/kitaplarim', '/timer',
          '/listening', '/favorites', '/settings', '/ai_quiz', '/ai_shorts', '/profile','/notifications','/report','/pomodoro_settings','/progress_report','/soru-coz','/privacy','/terms','/support')
WIDTHS = (320, 360, 390, 768, 1024, 1440, 1920)
OUTPUT = ROOT / 'docs/frontend-redesign/evidence/layout.json'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--engines', nargs='+', choices=('chromium', 'firefox', 'webkit'),
                        default=['chromium', 'firefox', 'webkit'])
    parser.add_argument('--routes', nargs='+', choices=ROUTES, default=list(ROUTES))
    parser.add_argument('--output', type=Path, default=OUTPUT)
    args = parser.parse_args()
    env = os.environ.copy()
    for key in ('GEMINI_API_KEY', 'OPENAI_API_KEY', 'DEEPSEEK_API_KEY', 'OPENROUTER_API_KEY',
                'REVISE_DATABASE_URI', 'REVISE_TEST_DATABASE_URI', 'DATABASE_URL'):
        env.pop(key, None)
    env['PYTHON_DOTENV_DISABLED'] = '1'
    server = subprocess.Popen([sys.executable,'-c','from tests.phase3_web_server import revise_app as a;a.app.run(port=5196)'], cwd=ROOT, env=env,
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    results = []
    try:
        for _ in range(150):
            if server.poll() is not None:
                raise RuntimeError('Local test server exited')
            try:
                if requests.get(BASE + '/welcome', timeout=.3).status_code == 200:
                    break
            except requests.RequestException:
                pass
            time.sleep(.2)
        else:
            raise RuntimeError('Local test server did not start')
        with sync_playwright() as playwright:
            for engine_name in args.engines:
                browser = getattr(playwright, engine_name).launch(headless=True)
                context = browser.new_context(viewport={'width': 320, 'height': 900})
                # Keep only the styling CDN and the loopback application available.
                def local_resources(route):
                    host = urlparse(route.request.url).hostname
                    if host in ('127.0.0.1', 'localhost', 'cdn.tailwindcss.com'):
                        route.continue_()
                    else:
                        route.abort()
                context.route('**/*', local_resources)
                context.route('https://cdn.tailwindcss.com/**',lambda r:r.fulfill(path='scratch/tw-study.js'))
                page = context.new_page()
                page.on('pageerror',lambda e: print('JS',engine_name,urlparse(page.url).path,str(e)[:90]))
                page.on('response',lambda r: print('HTTP',r.status,urlparse(r.url).path) if r.status>=400 and r.url.startswith(BASE) else None)
                fill_register(page, f'education_{engine_name}_user')
                for route in args.routes:
                    response = page.goto(BASE + route, wait_until='domcontentloaded', timeout=30000)
                    for width in WIDTHS:
                        page.set_viewport_size({'width': width, 'height': 900})
                        try:
                            page.wait_for_timeout(100)
                            if width==390 and route in ('/','/gorevlerim'):
                                menu=page.locator('#sidebar-toggle-btn,.rm-mobile-menu').first
                                menu.click(timeout=3000)
                                assert page.locator('#modern-sidebar').is_visible()
                                page.keyboard.press('Escape')
                                assert menu.get_attribute('aria-expanded')=='false'
                                assert menu.evaluate('e=>document.activeElement===e')
                            page.locator('body').wait_for(state='attached', timeout=5000)
                            sizes = page.evaluate('''() => ({document:document.documentElement.scrollWidth,
                                body:document.body.scrollWidth, path:location.pathname})''')
                            result = {'engine': engine_name, 'route': route, 'width': width,
                                      'status': response.status if response else None, **sizes}
                            result['passed'] = bool(response and response.status == 200 and
                                sizes['path'] == route and sizes['document'] <= width and sizes['body'] <= width)
                            if not result['passed']:
                                result['overflow'] = page.evaluate('''() => [...document.querySelectorAll('body *')]
                                  .map(e => ({tag:e.tagName, cls:String(e.className).slice(0,90),
                                    right:Math.round(e.getBoundingClientRect().right),
                                    left:Math.round(e.getBoundingClientRect().left)}))
                                  .filter(e => e.right > innerWidth + 1).slice(0,12)''')
                        except Exception as exc:
                            result = {'engine': engine_name, 'route': route, 'width': width,
                                      'passed': False, 'error': type(exc).__name__}
                        results.append(result)
                        print(f'{engine_name} {route} {width} {"PASS" if result["passed"] else "FAIL"}', flush=True)
                context.close()
                browser.close()
    finally:
        server.terminate()
        try:
            server.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server.kill()
            server.wait(timeout=5)
    report = {'scope': 'synthetic authenticated education routes, viewport overflow only',
              'checks': len(results), 'passed': sum(r['passed'] for r in results),
              'provider_calls': 0, 'results': results}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({k: v for k, v in report.items() if k != 'results'}))
    for result in results:
        if not result['passed']:
            print(json.dumps(result))
    return int(report['passed'] != report['checks'])


if __name__ == '__main__':
    raise SystemExit(main())
