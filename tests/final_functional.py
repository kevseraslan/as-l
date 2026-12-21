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
    import json
    p.set_default_timeout(4500)
    errors=[]
    done=[]
    p.on('dialog',lambda d:d.accept())
    p.on('pageerror',lambda e:errors.append(str(e)[:100]))
    def visit(route):
        r=p.goto(base+'/'+route,wait_until='domcontentloaded')
        assert r.status==200 and p.url.endswith('/'+route),p.url
    def submit(css):
        with p.expect_navigation(wait_until='domcontentloaded'):
            p.click(css)
    visit('gorevlerim')
    p.click('#newTask')
    p.fill('#addTaskDialog [name=title]','Sentetik')
    submit('#addTaskDialog [type=submit]')
    p.fill('#taskSearch','yok')
    assert not p.locator('[data-task]').first.is_visible()
    p.fill('#taskSearch','')
    p.click('[onclick^="editTask"]')
    p.fill('#editTitle','Edited')
    submit('#editTaskDialog [type=submit]')
    submit('[onclick^="completeTask"]')
    with a.app.app_context():
        assert a.Task.query.filter_by(Title='Edited').one().Status=='completed'
    done.append('task create filter edit complete')
    visit('hedefleyici')
    p.click('summary:has-text("Hedefi")')
    p.fill('[name=tasks]','5')
    submit('form[action="/weekly-goal"] [type=submit]')
    assert '1 / 5' in p.inner_text('body')
    done.append('goal save and task progress')
    visit('pomodoro_settings')
    p.fill('#shortBreakDuration','7')
    p.click('[onclick="saveSettings()"]')
    visit('timer')
    assert p.input_value('#shortBreakDuration')=='7'
    p.fill('#workDuration','1')
    p.click('#saveSettingsBtnMain')
    p.click('#startBtn')
    p.click('#stopBtn')
    p.click('#startBtn')
    p.reload()
    assert p.evaluate('PomodoroManager.getState().isRunning')
    with p.expect_response('**/save_pomodoro') as res:
        p.evaluate('''() => {const m=PomodoroManager;const s=m.getState();s.endTime=Date.now()-100;m.saveState(s);m.tick();m.tick()}''')
    assert res.value.ok
    assert p.text_content('#timerModeTitle')=='Kısa Mola'
    with a.app.app_context():
        assert a.PomodoroSession.query.one().Duration==1
    done.append('timer pause resume reload expiry break one row')
    visit('report')
    assert '1 dk' in p.inner_text('body') and 'Edited' in p.inner_text('body')
    done.append('daily report task and timer')
    visit('listening')
    with p.expect_response('**/mark_listening_watched') as res:
        p.locator('.mark-watched').first.click()
    assert res.value.ok
    p.wait_for_function("document.querySelectorAll('.video-card').length===1")
    done.append('listening mark watched')
    visit('kitaplarim')
    p.click('[data-bs-target="#addBookModal"]')
    p.fill('#title','Test Book')
    p.fill('#author','Test')
    p.fill('#total_pages','10')
    submit('#addBookModal [type=submit]')
    p.click('[data-bs-target^="#addQuoteModal"]')
    p.fill('dialog[open] [name=page_number]','2')
    p.fill('dialog[open] textarea','Quote')
    submit('dialog[open] [type=submit]')
    p.click('.edit-quote')
    p.fill('#edit_content','Updated')
    submit('#editQuoteModal [type=submit]')
    assert 'Updated' in p.inner_text('body')
    submit('.delete-quote')
    submit('.delete-book')
    with a.app.app_context():
        assert not a.Book.query.count()
    done.append('book add quote edit delete cascade')
    visit('ai_quiz')
    p.click('#start-quiz-btn')
    for i in range(5):
        p.locator('.option-btn').nth(1).click()
        p.click('#next-q-btn')
    p.wait_for_selector('#score-text:visible')
    assert '5 / 5' in p.text_content('#score-text')
    visit('hedefleyici')
    assert '5/5 (%100)' in p.inner_text('body')
    done.append('quiz issued answered scored persisted')
    a._youtube_search_tyt = lambda q: []
    a._gemini_pick_tyt_topic = lambda *args: {}
    visit('ai_shorts')
    with p.expect_response('**/api/save_short_to_pool') as saved:
        p.locator('.save-short').first.press('Enter')
    assert saved.value.ok
    with a.app.app_context():
        assert 'youtube.com/shorts/' in a.Question.query.one().content
    done.append('short keyboard save to question pool')
    print(done,errors)
    assert not errors
    Path('docs/production-audit/evidence/final_browser.json').write_text(json.dumps(dict(passed=done,errors=errors)),encoding='utf8')
    b.close()
server.shutdown()

