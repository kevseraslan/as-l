# ReviseMe arayüz teslimi

| Gereksinim | Uygulama ve kanıt |
|---|---|
| FRONT-01, 02 | Son talimatla kapsam dışı. 5018 üzerindeki Türkçe menü ve rozet korundu. |
| FRONT-03 | Kısmi kabul. Ortak menüler, giriş, ders, test, dinleme, sayaç ve soru ekranları Türkçeleştirildi. Tüm dinamik uyarıların dil kontrolü kanıtlanmadı. |
| FRONT-04 | Kayıt sonrası giriş, ardından doğrudan panel. Eski adres yönlendirmesi Chromium'da geçti. Google başarı dalı kaynakta incelendi. |
| FRONT-05–09 | static/subjects içinde 13 özgün yerel SVG. Fizik, biyoloji, yabancı dil ve felsefe dahil ders eşleştirmeleri değişti. Chromium örnekleminde altı kart kontrol edildi. |
| FRONT-10 | Bildirimlerde özel soru dosyası, metin yedeği ve doğru soru bağlantısı. tests/dashboard_preview_check.py sentetik yükleme yolunu sınadı. |
| FRONT-11, 12 | Soru ekleme ve Hedefleyici geçişleri ile aktivite tablosu kaldırıldı. |
| FRONT-13 | Kapalı başlayan geçmiş fare ve klavyeyle açılıyor. Sayaç ilerlemeye devam etti. |
| FRONT-14 | /research normal kullanımda 404. İçerik testi sadece test önizlemesinde çalışıyor. Akademik dosyalar korundu. |
| FRONT-15 | Kısmi kabul. Ortak stil, kartlar, alanlar, odak, navigasyon ve dar ekran düzeltmeleri uygulandı. Tüm etkileşimlerin manuel kabulü sürüyor. |

## Sonuçlar

80/80 birleşik test geçti. Önceki 78 teste süreç kalıcılığı ve kapalı araştırma rotası kontrolü eklendi. 24 yol × 7 genişlik × 3 motor ilk koşuda 501/504 geçti. Planlayıcı başlığı daraltıldı ve mevcut jQuery 3.6.0 yerel kopyaya alındı. Beş yolun tekrarında 105/105 geçti. Aynı kombinasyonları iki kez saymadan son durum 504/504. Ölçüm HTTP yanıtı, yol ve yatay taşmayı kapsıyor. Harici yazı tipi ve bazı CDN kaynakları engellendi. Son metin düzenlemelerinden önceki ekran kanıtları evidence altında. Chromium giriş, kayıt, soru görseli gönderimi ve oturum geçişleri geçti.

## İş bölümü ve sınırlar

Giriş, panel, çalışma ve bağımsız QA ajanlarının kayıtları agents altında. Koordinatör ortak stil, Türkçe, araştırma ayrımı, testler ve QA bulgularını üstlendi. Gerçek AI çağrısı sıfır. Gerçek Google oturumu, SQL Server ve hedef sunucu dış bağımlılıklardır. Manuel ekran okuyucu, tüm form ve hata durumları, gerçek telefon klavyesi ve eksiksiz güvenlik denetimi doğrulanmadı. Yayın kararı NO-GO.

## Güncel 5018 önizlemesi

Karşılama şablonunun işlem öncesi ve sonrası SHA-256 değeri aynı. Diğer ekranlarda ortak menü, klavye odağı, mobil geçişler, tekrar kartları ve Türkçe etiketler güncellendi. Bağımsız incelemede bildirilen dar menü düğmesi düzeltildi. Ayrıntılar agents/language.md ve agents/dashboard.md içinde.

Yeni koşu evidence/current.json içinde 24 yol, yedi genişlik ve üç motorda 504/504 geçti. Panel ve Planlayıcı için 390 pikselde menüyü açma, Escape ile kapatma ve odak dönüşü kontrol edildi. Chromium masaüstünde Planlayıcı menüsü daraltıldı ve yeniden açıldı. 12 güncel ekran görüntüsünün adları -final.png ile biter. Pomodoro her iki boyutta 24:59'dan 24:57'ye ilerledi. Son birleşik koşu evidence/final-suite.txt içinde 80/80 geçti. Harici AI çağrısı yapılmadı. Eski kapsam sınırlamaları geçerlidir.
