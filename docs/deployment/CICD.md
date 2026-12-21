# ReviseMe GitHub Actions dağıtımı

`main` dalına gönderim, SQLite ve geçici PostgreSQL üzerinde gerçek sağlayıcılar engellenmiş regresyonu çalıştırır. Her iki iş başarılı olursa ve `REVISEME_AUTODEPLOY=enabled` ise üretim işi sınırlandırılmış SSH anahtarı kullanarak bu commit'i ister. Sunucu da GitHub'da aynı commit için iki başarılı işi ve güncel `main` ucunu doğrular. GitHub ve sunucu tarafında eşzamanlı dağıtım kilitleri bulunur.

Dağıtım hesabının anahtarı yalnız zorunlu komuta izin verir; root SSH, kabuk, yönlendirme ve PTY verilmez. Sunucudaki root sahipli yardımcı, yalnız ReviseMe web/scheduler servislerini yönetir. Dağıtım öncesi kod/yapılandırma görüntüsü ve PostgreSQL/özel medya yedeği alır; yedek checksum ve arşiv doğrulamasından sonra dosyaları uygular. Readiness başarısızlığında önceki kodu döndürür; veritabanı veya medyayı otomatik geri yüklemez. `ENV`, `instance`, SQLite dosyaları, `static/uploads` ve akademik veri arşivden dağıtılmaz.

**Güvenli sınır:** Bağımlılık veya PostgreSQL migration dosyası değişiklikleri otomatik yayını durdurur; ayrıca doğrulanmış, ayrı bakım işlemi gerekir. Otomatik dağıtıcı uygulama kodu, şablonlar ve tanımlı static alt dizinleriyle sınırlıdır; yeni desteklenmeyen dosya yollarını sessizce atlamaz. Canlıda elle değiştirilmiş bir dosyanın üzerine yazmaz. Sunucudaki root sahipli dağıtıcı güncellemeleri ayrı yönetim işlemidir; depodaki değişiklik kendi kendine root yetkisiyle çalıştırılmaz.

İlk etkinleştirmede GitHub `REVISEME_DEPLOY_KEY` secret, `REVISEME_HOST_KEY` variable ve `REVISEME_AUTODEPLOY=enabled` variable gerekir. Host anahtarı SSH doğrulaması içindir. Kimlik bilgilerini günlük veya depoya yazmayın. Yedekler aynı sunucudadır; sunucu kaybına karşı kapsam dışı risk sürer.

Manuel kontrol: GitHub Actions çalışmasını, `reviseme-web.service`, `reviseme-scheduler.service` ve `/health/ready` yanıtını gözden geçirin. Arşiv ve kod yedekleri `/root/backups/reviseme/` altındadır. Otomatik geri dönüş bir veri geri yüklemesi değildir.
