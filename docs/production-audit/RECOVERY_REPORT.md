# Recovery ve dayanıklılık test raporu

## İzole ortamda doğrulanan

- Health readiness, sağlıklı disposable DB için 200 ve synthetic DB probe failure için 503 döndürüyor; liveness DB'den bağımsız. Önceki sağlık testleri korunmuştur.
- Mevcut Gemini uygulama yardımcıları için mock timeout ve bounded retry/429 davranışı test edildi. Gerçek provider çağrısı yapılmadı.
- Scheduler için dondurulmuş saatli doğrudan `check_reminders()` testi aynı reminder'ı iki kez işleyince bir adet question-linked unread notification bıraktı. Arka plan thread'i başlatılmadı.
- `tests/test_recovery_phase4.py` committed satır ve başarısız transaction rollback'ini ayrı geçici SQLite kopyasında backup/restore ederek doğrular; `PRAGMA quick_check` ve satır sayısı PASS.
- Eski görsel migration fixture'ı exception durumunda DB rollback ve yeni private dosyaları temizleme davranışını doğruluyor; gerçek kullanıcı dosyalarına erişmedi.

## BLOCKED / NOT RUN

- SQL Server erişilemediği ve staging DB olmadığı için SQL Server native backup/restore, schema migration rollback, failover ve connection pool toparlanması doğrulanmadı.
- Hedef host, process supervisor, durable volume, backup destination, RPO/RTO ve alert sistemi verilmediği için servis yeniden başlatma/restore drill ve production scheduler tekil-process kontrolü BLOCKED.
- SMTP/OAuth/AI provider failure gerçek servislere istek gönderilerek test edilmedi; sıfır harici AI tüketim politikası korunuyor. AI testleri mock'tur.
- Dosya storage'ın uygulama prosesinin yeniden başlatılması veya çoklu host durumunda kalıcılığı hedef altyapıda ölçülmedi.

Bu nedenle local recovery kanıtı production recovery readiness yerine geçmez.

## Ek yerel süreç kontrolü

`tests/test_restart_fixture.py` geçici SQLite verisinin ayrı uygulama süreçleri arasında korunmasını doğruladı. 1/1 geçti. Hedef sunucu ve SQL Server kurtarması hâlâ dış bağımlılığa bağlıdır.

## Ek doğrulama

`python -m unittest tests.test_recovery_phase4 tests.test_restart_fixture` ile iki test 5,553 saniyede geçti. Yedekleme testi küçük bir örnek tabloyu kullanır. Süreç testi ayrı bir uygulama kaydının korunduğunu kontrol eder. Bu iki test tüm uygulama dosyalarının ve veritabanının birlikte geri yüklenmesini kapsamaz. Sonuç kaydı `evidence/recovery_13.json` içindedir.
