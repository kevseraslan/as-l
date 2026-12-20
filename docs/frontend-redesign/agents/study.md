# Çalışma araçları • FRONT-11–13

Soru ekleme ekranındaki kısa video geçişi kaldırıldı. Hedefleyicide ayrı bir geçiş bulunmadı. Aynı sayfadaki iki Son Aktiviteler başlığı, filtreler ve tablo kaldırıldı. Oturum verileri korunuyor. Pomodoro geçmişinde yerel details ve summary kullanıldı. Özetin oku açık durumu izler. Sayaç kodu değiştirilmedi.

Değişen şablonlar add_question.html, hedefleyici.html ve timer.html. tests/frontend_study.py geçici SQLite oturumuyla Chromium üzerinde 390 ve 1366 pikselde bu sayfaları ve görev planlayıcıyı açar. Sekiz görünümde yatay taşma görülmedi. Tıklama, Enter ve boşluk tuşu çalıştı. Sayaç geçmiş açılırken ilerledi. Son koşuda yerel istek hatası veya JavaScript istisnası görülmedi. Test, sayfaların görünümünü ve geçmiş etkileşimini kapsar. Form gönderimleri bu testin dışında.

Kanıtlar evidence/study.log ve sekiz PNG dosyasında. İlk CDN zaman aşımının ardından testte Tailwind ve jQuery statik dosyaları scratch/tw-study.js ile scratch/jq-study.js üzerinden sunuldu. Harici yazı tipleri engellendi. Gerçek yapay zekâ çağrısı yapılmadı.
