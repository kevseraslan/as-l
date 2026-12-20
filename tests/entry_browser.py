import phase5_browser_matrix as suite
import subprocess,sys,time,requests,os
from playwright.sync_api import sync_playwright
suite.BASE='http://127.0.0.1:5198'
out=suite.ROOT/'docs/frontend-redesign/evidence'
out.mkdir(exist_ok=True,parents=True)
env={k:v for k,v in os.environ.items() if 'KEY' not in k and 'DATABASE' not in k}
env['PYTHON_DOTENV_DISABLED']='1'
server=subprocess.Popen([sys.executable,'-c',"from tests.phase3_web_server import revise_app;revise_app.app.run(port=5198)"],cwd=suite.ROOT,env=env,stdout=subprocess.DEVNULL)
try:
 for i in range(60):
  try:
   if requests.get(suite.BASE+'/welcome',timeout=1).ok:break
  except requests.RequestException:time.sleep(.25)
 with sync_playwright() as w:
  b=w.chromium.launch()
  p=b.new_page()
  p.route('**/*',lambda r:r.continue_() if r.request.url.startswith((suite.BASE+'/','https://cdn.tailwindcss.com/')) else r.abort())
  p.route('https://cdn.tailwindcss.com/**',lambda r:r.fulfill(path='scratch/tw-study.js'))
  for width in [320,360,390,768,1024,1440,1920,375]:
   p.set_viewport_size(dict(width=width,height=900))
   for route in ['welcome','login','register']:
    p.goto(suite.BASE+'/'+route)
    print(route,width,p.evaluate('document.body.scrollWidth'),flush=True)
    assert p.evaluate("document.documentElement.scrollWidth")<=width
    if width in (1440,375):p.screenshot(path=out/f'{route}-{width}.png',full_page=True)
  suite.fill_register(p,'entrysynthetic')
  assert p.goto(suite.BASE+'/welcome_options').ok and p.url==suite.BASE+'/'
  from io import BytesIO
  from PIL import Image
  page=p
  BASE=suite.BASE
  for width in (390,1440):
   p.set_viewport_size(dict(width=width,height=900))
   p.screenshot(path=out/f'dashboard-{width}.png',full_page=True)
  if True:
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
    assert state['questions'][0]['image_exists']
  print('PASS')
finally:server.terminate();server.wait()
