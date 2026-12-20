from tests.test_business_routes_phase5 import BusinessRouteBase as Base, application as a
from datetime import datetime,timedelta
from pathlib import Path
from playwright.sync_api import sync_playwright
from urllib.parse import urlsplit
import tempfile, shutil
dest=Path("docs/frontend-redesign/evidence")
dest.mkdir(parents=True,exist_ok=True)
Base.setUpClass()
b=Base()
b.setUp()
with tempfile.TemporaryDirectory() as tmp, a.app.app_context(), sync_playwright() as pw:
    a.QUESTION_UPLOAD_DIR=tmp
    folder=Path(tmp)/str(b.owner_id)
    folder.mkdir()
    asset=next(Path('static').rglob('ai_learning_illustration.png'))
    shutil.copy(asset,folder/'qa.png')
    for name in ['Fizik','Biyoloji','Yabancı Dil','Türk Dili ve Edebiyatı','Felsefe']:
        if not a.Category.query.filter_by(Name=name).first():
            a.db.session.add(a.Category(Name=name))
    a.db.session.commit()
    q=a.Question(UserId=b.owner_id,CategoryId=a.Category.query.filter_by(Name='Fizik').first().CategoryId,content='Test',topic='Hareket',ImagePath='private/qa.png',RepeatCount=0,Repeat1Date=datetime.now()-timedelta(days=2),IsCompleted=False,IsHidden=False)
    a.db.session.add(q)
    a.db.session.commit()
    browser=pw.chromium.launch()
    page=browser.new_page()
    def route(r):
        u=urlsplit(r.request.url)
        if u.hostname!='localhost':
            return r.abort()
        res=b.client.get(u.path)
        r.fulfill(status=res.status_code,body=res.data,content_type=res.content_type)
    page.route('**/*',route)
    page.goto('http://localhost/')
    images=page.locator('.subject-card img').evaluate_all('els=>els.map(e=>[e.src,e.naturalWidth])')
    print(images)
    assert len(images)>=5 and all(w>0 for _,w in images) and len(set(i for i,w in images))==len(images)
    page.goto('http://localhost/notifications')
    img=page.locator('img[alt="Soru önizlemesi"]').first
    assert img.get_attribute('src',timeout=2000)==f'/private/question-images/{b.owner_id}/qa.png' and img.evaluate('e=>e.naturalWidth>0')
    page.get_by_text('Hemen Tekrar Et',exact=True).first.click(timeout=2500)
    assert page.url.endswith('/view_question/'+str(q.QuestionId)),page.url
    print('PASS',page.url)
    browser.close()
