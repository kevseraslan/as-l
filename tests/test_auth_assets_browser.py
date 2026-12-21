"""Focused synthetic browser checks for the local authentication stylesheets."""
import os, socket, subprocess, sys, tempfile, time, unittest
from pathlib import Path

class AuthAssetsBrowser(unittest.TestCase):
 def test_auth_pages_at_three_widths_and_form_behaviour(self):
  with tempfile.TemporaryDirectory() as temp:
   root=Path(temp)
   with socket.socket() as sock:
    sock.bind(('127.0.0.1',0)); port=sock.getsockname()[1]
   server=root/'server.py'; server.write_text("import sys\nimport tests.test_bootstrap\nimport app as a\nwith a.app.app_context(): a.db.create_all()\na.app.run(host='127.0.0.1', port=int(sys.argv[1]), use_reloader=False)\n")
   env=os.environ.copy()
   for key in ('DATABASE_URL','REVISE_DATABASE_URI','REVISE_TEST_DATABASE_URI','GEMINI_API_KEY','RESEND_API_KEY'): env.pop(key,None)
   env.update(PYTHONPATH=str(Path.cwd()), PYTHONDONTWRITEBYTECODE='1')
   proc=subprocess.Popen([sys.executable,str(server),str(port)],cwd=Path.cwd(),env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
   try:
    for _ in range(120):
     if proc.poll() is not None: self.fail('isolated application exited')
     try:
      with socket.create_connection(('127.0.0.1',port),timeout=.2): break
     except OSError: time.sleep(.1)
    else: self.fail('isolated application did not start')
    script=root/'test.cjs'; script.write_text('''const {chromium}=require(process.env.REVISE_PLAYWRIGHT_MODULE || '/root/zeyn-butik/node_modules/playwright');
(async()=>{ const browser=await chromium.launch({executablePath:process.env.REVISE_BROWSER_EXECUTABLE || undefined,args:['--no-sandbox']});
for(const w of [375,768,1440]) { const page=await browser.newPage({viewport:{width:w,height:800}}), externalScripts=[];
await page.route('**/*',r=>{let u=new URL(r.request().url());if(u.hostname!=='127.0.0.1'){if(r.request().resourceType()==='script')externalScripts.push(u.origin);return r.abort()}return r.continue()});
for(const path of ['/login','/register']) {const res=await page.goto(process.env.TEST_BASE+path);if(res.status()!==200)throw Error(path+' status');
if(await page.locator('script[src^="http"]').count())throw Error(path+' has remote scripts');
const css=page.locator('link[href*="auth-"]');if(await css.count()!==1)throw Error('missing local css');
const sheet=await css.getAttribute('href');const cssRes=await page.request.get(process.env.TEST_BASE+sheet);if(cssRes.status()!==200)throw Error('stylesheet not served');
if(!await page.locator('input[name=password]').isVisible())throw Error(path+' password invisible');
if(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth))throw Error(path+' horizontal overflow at '+w);
}
await page.locator('#password').fill('test-password-123');await page.locator('#confirm_password').fill('different-password');
if(await page.locator('#confirm_password').evaluate(e=>e.validity.valid))throw Error('password mismatch accepted');
await page.locator('#confirm_password').fill('test-password-123');if(!await page.locator('#confirm_password').evaluate(e=>e.validity.valid))throw Error('matching passwords rejected');
if(externalScripts.length)throw Error('external script requested');await page.close(); }
const small=await browser.newPage({viewport:{width:375,height:568}});await small.route('**/*',r=>new URL(r.request().url()).hostname==='127.0.0.1'?r.continue():r.abort());await small.goto(process.env.TEST_BASE+'/login');await small.mouse.wheel(0,2000);await small.waitForTimeout(300);
if(!await small.locator('a[href=\"/register\"]').evaluate(e=>{let b=e.getBoundingClientRect();return b.top>=0&&b.bottom<=innerHeight}))throw Error('login registration link inaccessible on short mobile screen');
await small.setViewportSize({width:320,height:480});await small.goto(process.env.TEST_BASE+'/login');
await small.mouse.wheel(0,-2000);await small.waitForTimeout(100);
if(!await small.locator('input[name=username]').evaluate(e=>{let b=e.getBoundingClientRect();return b.top>=0&&b.bottom<=innerHeight}))throw Error('username field inaccessible at short mobile height');
await small.mouse.wheel(0,2000);await small.waitForTimeout(100);
if(!await small.locator('a[href=\"/register\"]').evaluate(e=>{let b=e.getBoundingClientRect();return b.top>=0&&b.bottom<=innerHeight}))throw Error('registration link inaccessible at short mobile height');
await small.setViewportSize({width:375,height:568});await small.goto(process.env.TEST_BASE+'/register');
for(const [name,value] of Object.entries({name:'Test',surname:'Student',username:'synthetic-auth',year_of_birth:'2001',email:'synthetic-auth@example.invalid',aim:'Study',security_answer:'answer',password:'synthetic-password-123',confirm_password:'synthetic-password-123'}))await small.locator('[name="'+name+'"]').fill(value);
for(const [name,value] of Object.entries({class_level:'12',area:'sayisal',security_question:'ilk_okul'}))await small.locator('[name="'+name+'"]').selectOption(value);
await small.locator('[name=terms]').check();await Promise.all([small.waitForURL('**/login'),small.locator('button[type=submit]').click()]);
await small.locator('[name=username]').fill('synthetic-auth');await small.locator('[name=password]').fill('synthetic-password-123');await small.locator('#remember').check();
await Promise.all([small.waitForURL(u=>!u.pathname.startsWith('/login')),small.locator('button[type=submit]').click()]);
if(await small.evaluate(()=>localStorage.getItem('reviseme_saved_username'))!=='synthetic-auth')throw Error('remember username behavior failed');
await small.close();await browser.close();
})().catch(e=>{console.error(e.stack);process.exit(1)});''')
    run=subprocess.run([os.environ.get('REVISE_NODE', 'node'),str(script)],env=env|{'TEST_BASE':f'http://127.0.0.1:{port}'},capture_output=True,text=True,timeout=60)
    self.assertEqual(run.returncode,0,msg=run.stderr[-2000:])
   finally:
    proc.terminate();proc.wait(timeout=10)
