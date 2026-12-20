# Ders kartları ve gecikmiş tekrarlar

FRONT-05–10 için templates/index.html ve templates/notifications.html güncellendi. Önceki çevrim içi fotoğraflarda yer alan ilgisiz içerik ve görsel kaynaklı yazı yerine static/subjects altında 13 özgün yerel SVG hazırlandı. Ders adları ve soru sayıları uygulamadan gelir. Türkçe büyük İ eşleştirmesi düzeltildi.

Tekrar kartı mevcut question_image_url yardımcısını kullanır. 96 piksel önizleme tam oranı korur. Dosya yoksa veya açılamazsa kullanıcı görselin olmadığını görür. Örnek ders resmi uygulamada sorunun yerine geçmez.

tests/dashboard_preview_check.py ile Chromium üzerinde geçici veritabanında beş ders ve varsayılan kartın altı ayrı görseli yüklendi. Sentetik soruya bağlı test dosyasının özel yolu ve okunabilmesi, düğmenin aynı soru ayrıntısına gitmesi doğrulandı. Dış kaynaklar engellendi. Bu koşu görsel tasarım kabulü veya gerçek kullanıcı kaydı doğrulaması içermez. FRONT-12 Hedefleyici sayfası sorumlusundadır.
Mobil panelde alt menü altı eşit sütuna ayrıldı. Soru ekleme düğmesi etiketlendi. Bildirimlerde görselsiz soru metninin iki defa görünmesi önlendi, konu ve tekrar aşaması korundu. Son Chromium denemesinde tests.dashboard_preview_check geçti. Karşılama ekranına dokunulmadı.
