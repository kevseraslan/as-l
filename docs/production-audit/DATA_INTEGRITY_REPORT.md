# Veri bütünlüğü ve güvenli migration denetimi

## Uygulama verisi

- Soru tekrar geçişi owner + expected stage + incomplete state koşullu güncellemesiyle atomik compare-and-set yapar. Stale/duplicate request 409 döner; repeat regresyon testleri SQLite üzerinde PASS.
- Son tekrar adımı artık `Question.CompletedAt` zamanını aynı koşullu update'te yazar. Dashboard ve progress rapor tarih hesaplamaları SQLite `date()` ile, SQL Server için `CAST(... AS DATE)` ile çalışır.
- Dashboard etkinlik gruplaması, boş veri sayfaları ve tamamlanan soru tarih aralığı yeni üç testle doğrulandı.
- Bildirimler `IsRead` ve nullable `QuestionId` sütunlarıyla kullanıcıya/soruya bağlı; read endpoint idempotent ve owner-scoped. Scheduler tekrar çalıştırma denemesi aynı dönem için ikinci notification üretmedi.
- 1.800 akademik model yanıtı salt okunur yeniden hesaplandı; üç model/iki token koşulu sonuçları ve kaynak özetleri `ACADEMIC_DATA_VALIDATION.md` ve `ACADEMIC_CALCULATION_RECHECK.md` içinde. Akademik kaynaklar değiştirilmedi.

## Eski görsel migration mekanizması

`scripts/migrate_legacy_question_images.py` varsayılan olarak dry-run yapar. Sadece SQLite DB kopyası alır, repo `instance/revise.db` dosyasını reddeder, hedefi public root dışına zorlar, path traversal'ı reddeder, görseli açıp JPEG olarak yeniden kodlar, apply öncesinde ayrı backup ister ve source dosyayı silmez. Apply için ayrıca açık `--acknowledge-disposable-copy` gerekir. SQL Server veya gerçek kullanıcı DB'sinde çalıştırılmadı.

Üç fixture testi: dry-run'ın değiştirmemesi; yedekli apply'ın yalnızca disposable kopyayı güncellemesi ve eski dosyayı tutması; traversal/acknowledgment/backup gereksinimleri. **3/3 PASS.** Yedi legacy satırın gerçek DB'den taşınması hâlâ backup, gerçek schema ve staging onayı gerektirir.

## Açık veri bütünlüğü riskleri

- Bildirim/Question.CompletedAt migration'ı lokal test DB'sinde ORM `create_all` ile kanıtlandı, migration hedef SQL Server'da uygulanmadı.
- Yeni `Question.CompletedAt` sütununu gerçek SQL Server'a taşıyacak migration planlandı; eski tamamlanmış kayıtların gerçek completion timestamp'i yoksa sonradan uydurulmayacak ve NULL kalacaktır.
- Reminder duplicate koruması route düzeyinde idempotent; eşzamanlı SQL Server yarışına karşı unique constraint veya serialization staging'de doğrulanmadı.
- Gerçek SQL Server transaction/concurrency/backup/restore kanıtı bulunmuyor; bu gereksinimler BLOCKED.
