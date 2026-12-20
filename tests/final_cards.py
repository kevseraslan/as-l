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
    c.route('https://fonts.googleapis.com/css2?family=Material**',lambda r:r.fulfill(path='scratch/symbol.css',content_type='text/css'))
    c.route('https://fonts.gstatic.com/**',lambda r:r.fulfill(path='scratch/symbol.ttf',headers={'Access-Control-Allow-Origin':'*'}))
    with a.app.app_context():
        a.db.session.add(a.Category(Name='İngilizce'))
        a.db.session.commit()
    p=c.new_page()
    p.set_default_timeout(6000)
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    for width in [1440,390]:
        p.set_viewport_size(dict(width=width,height=950))
        assert p.goto(base+'/').ok
        p.evaluate("document.fonts.ready")
        images=p.locator('.subject-card img')
        images.evaluate_all("imgs=>Promise.all(imgs.map(i=>{i.loading='eager';return i.decode()}))")
        assert len(set(images.evaluate_all('es=>es.map(e=>e.src)')))==11
        assert p.evaluate('document.documentElement.scrollWidth')<=width
        assert not p.locator("nav a[href='/gorevlerim']").count()
        if width==390: p.locator('#sidebar-toggle-btn').click()
        assert p.locator('#modern-sidebar a[href="/ai_shorts"]').inner_text().endswith('AI Shorts')
        if width==390:
            p.keyboard.press('Escape')
            assert 'AI Shorts' in p.locator('nav[aria-label="Mobil gezinme"]').inner_text()
        assert '19 Haziran 2027' in p.inner_text('#tyt-note')
        assert p.locator('#tyt-clock').is_visible()
        p.wait_for_timeout(600)
        if width==1440:
            assert p.locator('.subject-card').first.bounding_box()['x'] >= p.locator('#modern-sidebar').bounding_box()['width']
        p.screenshot(path=out/f'dersler-{width}.png',full_page=True,animations="disabled")
        print(width,'PASS')
    for link in p.locator('.subject-card').all():
        assert c.request.get(base+link.get_attribute('href')).ok
    for route in ['/timer','/hedefleyici','/ai_shorts','/gorevlerim']:
        assert p.goto(base+route).ok
        assert not p.locator('nav').get_by_text('Plan',exact=True).count()
    print(errors)
    assert not errors
    b.close()
server.shutdown()


