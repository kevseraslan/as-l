"""Additional 320/1920 viewport smoke in Chromium/Firefox/WebKit; no provider calls."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
BASE = "http://127.0.0.1:5099"
PYTHON = Path(sys.executable)
SERVER = ROOT / "tests" / "phase3_web_server.py"
RESULT = ROOT / "docs" / "production-audit" / "evidence" / "browser_matrix_320_1920.json"


def fill_register(page, username: str) -> None:
    page.goto(BASE + "/register", wait_until="domcontentloaded")
    values = {
        'input[name="name"]': "Sentetik",
        'input[name="surname"]': "Tarayıcı",
        'input[name="username"]': username,
        'input[name="year_of_birth"]': "2005",
        'input[name="email"]': f"{username}@example.invalid",
        'input[name="aim"]': "Test",
        'input[name="security_answer"]': "sentetik",
        'input[name="password"]': "Synthetic-Test-Only-123!",
        'input[name="confirm_password"]': "Synthetic-Test-Only-123!",
    }
    for selector, value in values.items():
        page.locator(selector).fill(value)
    for selector, value in [
        ('select[name="class_level"]', "12"),
        ('select[name="area"]', "sayisal"),
        ('select[name="security_question"]', "ilk_okul"),
    ]:
        page.locator(selector).select_option(value)
    page.locator('input[name="terms"]').check()
    page.locator('form button[type="submit"]').click()
    page.wait_for_url("**/login", timeout=15000)
    page.locator('input[name="username"]').fill(username)
    page.locator('input[name="password"]').fill("Synthetic-Test-Only-123!")
    page.locator('form button[type="submit"]').click()
    page.wait_for_url(BASE + "/", timeout=15000)


def main() -> int:
    env = os.environ.copy()
    for key in ("GEMINI_API_KEY", "OPENAI_API_KEY", "DEEPSEEK_API_KEY", "OPENROUTER_API_KEY",
                "REVISE_DATABASE_URI", "DATABASE_URL"):
        env.pop(key, None)
    env["PYTHON_DOTENV_DISABLED"] = "1"
    server = subprocess.Popen([str(PYTHON), str(SERVER)], cwd=ROOT, env=env,
                              stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    results = []
    try:
        import requests
        for _ in range(100):
            if server.poll() is not None:
                raise RuntimeError("Disposable browser server exited before ready")
            try:
                if requests.get(BASE + "/welcome", timeout=0.25).status_code == 200:
                    break
            except requests.RequestException:
                time.sleep(0.1)
        else:
            raise RuntimeError("Disposable browser server did not become ready")

        with sync_playwright() as playwright:
            for engine_name in ("chromium", "firefox", "webkit"):
                engine = getattr(playwright, engine_name)
                browser = engine.launch(headless=True)
                context = browser.new_context(viewport={"width": 1280, "height": 900})
                # Fonts and decorative remote imagery are irrelevant to layout assertions
                # and can hold DOMContentLoaded on constrained network paths. Keep Tailwind
                # CDN available because templates depend on it for their actual layout.
                for pattern in ("https://fonts.googleapis.com/**", "https://fonts.gstatic.com/**",
                                "https://images.unsplash.com/**"):
                    context.route(pattern, lambda route: route.abort())
                page = context.new_page()
                username = f"phase5_{engine_name}_user"
                page.set_viewport_size({"width": 320, "height": 900})
                fill_register(page, username)
                for route in ["/"]:
                    for width in (320, 1920):
                        page.set_viewport_size({"width": width, "height": 900})
                        response = page.goto(BASE + route, wait_until="commit", timeout=15000)
                        try:
                            page.wait_for_load_state("domcontentloaded", timeout=3000)
                        except Exception:
                            pass
                        metrics = page.evaluate("""() => ({viewport: innerWidth,
                            document: document.documentElement.scrollWidth,
                            body: document.body.scrollWidth,
                            overflow: [...document.querySelectorAll('body *')].map(e => ({
                              tag:e.tagName,id:e.id,cls:String(e.className).slice(0,100),
                              left:Math.round(e.getBoundingClientRect().left),
                              right:Math.round(e.getBoundingClientRect().right),
                              width:Math.round(e.getBoundingClientRect().width)
                            })).filter(e => e.right > innerWidth + 1 || e.left < -1).slice(0,16),
                            namedFocusables: [...document.querySelectorAll('a,button,input,select,textarea')]
                              .filter(e => e.getAttribute('aria-label') || e.getAttribute('aria-labelledby') ||
                                e.labels?.length || e.innerText?.trim()).length})""")
                        result = {"engine": engine_name, "route": route, "width": width,
                                  "status": response.status if response else None, **metrics}
                        results.append(result)
                        if not response or response.status != 200 or metrics["document"] > width or metrics["body"] > width:
                            raise RuntimeError(f"Responsive failure: {result}")
                context.close()
                browser.close()
    finally:
        server.terminate()
        try:
            server.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server.kill()
            server.wait(timeout=5)

    report = {
        "scope": "authenticated dashboard route only; widths 320 and 1920; Chromium/Firefox/WebKit",
        "prior_30_checks_repeated": False,
        "mock_ai_only": True,
        "provider_api_calls": 0,
        "checks": len(results), "passed": sum(r["status"] == 200 for r in results),
        "results": results,
    }
    RESULT.parent.mkdir(parents=True, exist_ok=True)
    RESULT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "results"}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
