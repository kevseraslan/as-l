# ReviseMe

ReviseMe, öğrencilerin sorularını düzenlemesine, tekrarlarını takip etmesine ve çalışma ilerlemesini izlemesine yardımcı olan bir web uygulamasıdır. Canlı adresler: [revisemee.com](https://revisemee.com) ve [www.revisemee.com](https://www.revisemee.com).

## Kullanım

Kullanıcılar hesap oluşturabilir, giriş yapabilir ve parola sıfırlayabilir; soru, kategori, favori ve notlarıyla çalışabilir; tekrarları, görevleri, hedefleri ve Pomodoro oturumlarını takip edebilir. Quiz ve soru üretimi gibi yapay zekâ özellikleri harici sağlayıcıya bağlıdır. Sağlayıcı davranışı önceki otomatik kontrollerde taklit edilmiştir; bu çalışma sırasında gerçek Gemini çağrısı yapılmamıştır.

Akademik sunumda mevcut bir hesapla giriş yapıp soru havuzunu, tekrar ekranını, görevleri ve ilerleme görünümünü gösterebilirsiniz. Önceki sınama kanıtları ve bunların sınırları [özellik kapsama matrisinde](docs/phase5/FEATURE_COVERAGE_MATRIX.md) yer alır. Bunlar bütün kullanıcı akışlarının veya gerçek AI sağlayıcısının yeniden doğrulandığı anlamına gelmez.

## Canlı ortam

- Flask uygulaması Python 3.12 ile Gunicorn/WSGI üzerinde çalışır; veritabanı PostgreSQL 17'dir.
- `reviseme-web.service` web uygulamasını, `reviseme-scheduler.service` tekil zamanlayıcıyı çalıştırır. HTTPS mevcut Caddy üzerinden sunulur.
- Parola sıfırlama e-postaları Resend ile gönderilir. Kullanıcının kontrollü gerçek teslimat ve parola değiştirme doğrulaması önceki kabulde kaydedilmiştir.
- Google OAuth yönlendirmesi yapılandırıldı; gerçek Google hesabıyla giriş ayrıca doğrulanmalıdır. Cloudflare gelen posta MX/SPF ve Resend gönderim DNS kayıtları görüldü; kurumsal adreslere gerçek teslimat ayrıca doğrulanmalıdır.
- Giriş ve kayıt sayfalarının stilleri yerel CSS dosyalarıdır. Font ve bazı görseller ayrı harici kaynaklardan yüklenebilir.
  Bu iki CSS dosyası Tailwind CSS 3.4.17, forms 0.5.10 ve container-queries 0.1.1 ile ilgili şablonlar ayrı taranarak derlenmiştir; sınıflar değişirse stiller yeniden üretilmelidir. Derleme araçları çalışma zamanında gerekli değildir.

Salt okunur sağlık kontrolü:

```sh
curl -fsS https://revisemee.com/health/live
curl -fsS https://revisemee.com/health/ready
systemctl is-active reviseme-web.service reviseme-scheduler.service
```

Production ayarları `/root/as-l/.env` içinde, root sahipliğinde ve `0600` izniyle tutulur. Kimlik bilgilerini, oturum anahtarlarını veya veritabanı bağlantısını çıktılara ya da Git'e yazmayın. Uygulama dizininde kayıtlı olmayan production değişiklikleri bulunduğundan, yalnız Git commit numarası çalışan kodu tam olarak tanımlamaz.

## İşletim, yedek ve test

Dağıtım ve geri dönüş için [deployment runbook](docs/phase5/DEPLOYMENT_RUNBOOK.md), [geri dönüş runbook'u](docs/deployment/ROLLBACK_RUNBOOK.md) ve [güncel hazırlık kaydı](docs/phase5/FINAL_PRODUCTION_READINESS.md) kullanılır. Yerel PostgreSQL ve medya yedekleri `/root/backups/reviseme/` altında tutulur; en güncel yedeğin ayrı veritabanına geri yükleme kanıtı ilgili rapordadır. Sunucu dışı yedekleme ve harici izleme kapsam dışıdır; sunucunun kaybı yerel yedekleri de etkileyebilir.

Bağımlılıklar `requirements.txt` içinde tanımlıdır. Otomatik testler geçici, izole veritabanında çalıştırılmalı; production ortam değişkenleri test sürecine verilmemeli ve gerçek sağlayıcılar engellenmelidir. Önceki regresyon sonuçları ile güncel değişikliklere ait sınamalar ayrı değerlendirilir; ayrıntılar [güncel hazırlık kaydındadır](docs/phase5/FINAL_PRODUCTION_READINESS.md). Yük ve dayanıklılık kanıtları [SOAK_TEST_REPORT.md](docs/phase5/SOAK_TEST_REPORT.md) dosyasında tutulur.

CI/CD işletimi ve koruma sınırları: [ReviseMe dağıtım runbook’u](docs/deployment/CICD.md).
