# AGENT 14 — Bağımsız final QA

**Rapor tarih bulgusu kapatıldı.** İlk incelemede 8 ve 31 tarih ile gelecekteki tamamlamalar sayılabiliyordu. Güncel app.py progress_report içinde dört sorgu da UTC bugün dahil 6 ve 29 gün geriden başlayıp şimdiki zamanda bitiyor. Yeniden çalıştırılan `..\.venv\Scripts\python.exe -m unittest tests.test_bootstrap tests.test_final_local.FinalLocal.test_report_windows` geçti (1 test, 0,452 saniye). Bugün, 6/7, 29/30 gün önce ve yarın için soru ve görev kayıtlarıyla her iki türde haftalık 2, aylık 4 ve başarı oranı %100 doğrulandı. İncelenen yerel akışlarda açık bulgu kalmadı. Kapsam sınırları aşağıdadır.

## Bağımsız çalıştırma

`..\.venv\Scripts\python.exe -m unittest tests.test_bootstrap tests.test_connected_student tests.test_account_flow tests.test_learning_workflows`

11 test, 12.635 saniye, OK. Flask-Login UTC ve SQLAlchemy Query.get uyarıları görüldü. Tam paket bu denetimde çalıştırılmadı. Bu sonuç bütün testlerin geçtiğini veya başka çalıştırmalarda hata gizlenmediğini kanıtlamaz.

- Envanterdeki 64 HTML dosyası sayım ile uyuşuyor. Kaynak sayımı bütün kullanıcı işlemlerinin kapsandığını kanıtlamıyor.
- Şifre kurtarmada sahte postanın bağlantısı ile parola değişti, kullanılmış bağlantı reddedildi. Profil parola değişimi diğer oturumu kapattı. Gerçek teslimat sınanmadı.
- Tekrar döngüsü, yinelenen gönderim, başarısız deneme ve aralık değişikliği geçti. İki öğrenci için yeni Python sürecinde ayrı ayrı iki soru (RepeatCount=2), bir quiz, bir görev, 10/11 soru hedefi ve 25/26 dakika oturum doğrulandı.
- Yüklenen sentetik soru analizi kaydedildi. Quiz isteminde zayıf konu sorusu, Shorts girdisinde ders, konu ve soru metni denetlendi. submit_quiz sahipliği ve sunucu cevap anahtarını kullanıyor. Hedef ekranındaki 4/5 ve 3/5 farklı kayıtlarla uyuştu. Bu örnekler tüm uçların izolasyonunu veya model yanıt kalitesini kanıtlamaz.
- evidence/final_browser.json içindeki yedi başarılı akış ve boş hata listesi tests/final_functional.py ile karşılaştırıldı. Süre kaydı, günlük rapor, kitap silme ve quiz puanı kontrolleri var. Tarayıcı bu incelemede yeniden çalıştırılmadı. Tüm ekranlar ve cihazlar için kabul verilmedi.
- Bootstrap geçici SQLite seçiyor, dotenv ve dış soket erişimini kapatıyor. Bu çalışmada canlı AI, e-posta ve kullanıcı veritabanı kullanılmadı. Akademik dosyalara dokunulmadı. Diğer süreçlerin dış trafik geçmişi ve akademik verilerin tümünün birebir korunduğu bağımsız doğrulanmadı.
