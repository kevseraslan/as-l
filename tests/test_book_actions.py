import tests.test_bootstrap
import app as a
from tests.test_business_routes_phase5 import BusinessRouteBase
from unittest.mock import patch


class BookActions(BusinessRouteBase):
    def seed(self, owner):
        with a.app.app_context():
            book = a.Book(UserId=owner, Title='Book', TotalPages=12, CurrentPage=1)
            quote = a.BookQuote(book=book, PageNumber=1, Content='Original')
            a.db.session.add(quote)
            a.db.session.commit()
            return book.BookId, quote.QuoteId

    def test_edit_and_delete(self):
        book, quote = self.seed(self.owner_id)
        html = self.client.get('/kitaplarim').get_data(as_text=True)
        self.assertIn("form.closest('dialog').showModal()", html)
        self.assertIn(f'data-quote-id="{quote}"', html)
        for page, text, expected in [(13, 'Bad', 'Original'), (1, ' ', 'Original'), (12, 'Edited', 'Edited')]:
            result = self.client.post(f'/edit-quote/{quote}', data=dict(page_number=page, content=text),
                                      headers=self.csrf_headers())
            self.assertEqual(result.status_code, 302)
            with a.app.app_context():
                self.assertEqual(a.db.session.get(a.BookQuote, quote).Content, expected)
        self.assertTrue(self.client.post(f'/delete-quote/{quote}', headers=self.csrf_headers()).json['success'])
        with a.app.app_context():
            self.assertIsNone(a.db.session.get(a.BookQuote, quote))
            self.assertIsNotNone(a.db.session.get(a.Book, book))

    def test_owner_and_rollback(self):
        book, quote = self.seed(self.other_id)
        for url in [f'/delete-book/{book}', f'/edit-quote/{quote}', f'/delete-quote/{quote}']:
            self.assertEqual(self.client.post(url, headers=self.csrf_headers()).status_code, 404)
        book, quote = self.seed(self.owner_id)
        url = f'/delete-book/{book}'
        self.assertEqual(self.client.post(url).status_code, 400)
        with patch.object(a.db.session, 'commit', side_effect=RuntimeError):
            self.assertEqual(self.client.post(url, headers=self.csrf_headers()).status_code, 500)
        with a.app.app_context():
            self.assertIsNotNone(a.db.session.get(a.BookQuote, quote))
        self.assertTrue(self.client.post(url, headers=self.csrf_headers()).json['success'])
        with a.app.app_context():
            self.assertIsNone(a.db.session.get(a.BookQuote, quote))
            self.assertIsNone(a.db.session.get(a.Book, book))
