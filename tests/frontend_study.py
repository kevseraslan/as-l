from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright
from werkzeug.serving import make_server
from tests.phase3_web_server import revise_app as a
out=Path("docs/frontend-redesign/evidence")
out.mkdir(exist_ok=True,parents=True)
with a.app.app_context():
    u=a.User(UserName="timerqa",PasswordHash="unused",Name="Deneme",Surname="Öğrenci")
    a.db.session.add(u)
    a.db.session.commit()
    uid=u.get_id()
client=a.app.test_client()
with client.session_transaction() as s:
    s['_user_id']=str(uid)
    s['_fresh']=True
server=make_server('127.0.0.1',0,a.app,threaded=True)
Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}'
with sync_playwright() as w:
    b=w.chromium.launch()
    c=b.new_context()
    c.add_cookies([dict(name='session',value=client.get_cookie('session').value,url=base)])
    c.route('**/*',lambda r:r.continue_() if r.request.url.startswith((base+'/',)) else r.abort())
    c.route('https://cdn.tailwindcss.com/**',lambda r:r.fulfill(path='scratch/tw-study.js'))
    c.route('https://code.jquery.com/jquery-3.6.0.min.js',lambda r:r.fulfill(path='scratch/jq-study.js'))
    p=c.new_page()
    p.set_default_timeout(30000)
    p.on('pageerror',lambda e:print('JS',e))
    p.on('response',lambda r:print('HTTP',r.status,r.url) if r.status>=400 and r.url.startswith(base) else None)
    for width in (1366,390):
        p.set_viewport_size(dict(width=width,height=900))
        for name in ('','notifications','hedefleyici','gorevlerim','add_question','timer'):
            r=p.goto(base+'/'+name,wait_until='domcontentloaded')
            assert r.status==200 and p.url==base+'/'+name,p.url
            assert 'Son Aktiviteler' not in p.inner_text('body')
            assert not p.locator('main a[href="/ai_shorts"]').count()
            if name=='timer':
                summary=p.locator('#session-history summary')
                assert not p.locator('#session-history[open]').count()
                p.locator('#resetBtn').click()
                p.locator('#startBtn').click()
                p.wait_for_timeout(2100)
                before=p.inner_text('#timerDisplay')
                summary.click()
                assert p.locator('#session-history[open]').count()
                p.wait_for_timeout(2100)
                summary.press('Enter')
                assert not p.locator('#session-history[open]').count()
                after=p.inner_text('#timerDisplay')
                print(before,after)
                assert after<before
                summary.press('Space')
                p.locator('#stopBtn').click()
                summary.scroll_into_view_if_needed()
            if width==1366 and name=='gorevlerim':
                btn=p.locator('#sidebar-toggle')
                btn.click()
                p.wait_for_timeout(400)
                assert btn.get_attribute('aria-expanded')=='false'
                assert btn.evaluate('e=>e.offsetWidth>=44 && e.parentElement.scrollWidth<=e.parentElement.clientWidth')
                btn.click()
                assert btn.get_attribute('aria-expanded')=='true'
                p.wait_for_timeout(400)
            print(name,width,p.evaluate('document.documentElement.scrollWidth'))
            p.screenshot(path=str(out/f'{name or "panel"}-{width}-final.png'),full_page=True)
    b.close()
server.shutdown()


