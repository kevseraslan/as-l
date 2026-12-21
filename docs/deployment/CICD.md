# ReviseMe GitHub Actions dağıtımı

`main` dalına gönderim, SQLite ve geçici PostgreSQL üzerinde gerçek sağlayıcılar engellenmiş regresyonu çalıştırır. Her iki iş başarılı olursa ve `REVISEME_AUTODEPLOY=enabled` ise üretim işi yalnız ReviseMe deposuna kayıtlı root olmayan self-hosted runner üzerinde başlar. Bu runner yalnızca dağıtım işinde kullanılır; testler GitHub-hosted runner'larda çalışır. Workflow'da `pull_request` veya `pull_request_target` tetikleyicisi yoktur; dağıtım işi yalnız `main` ref'inde ve test bağımlılığı başarıyla tamamlandıktan sonra çalışır.

Runner, `reviseme-deploy` hesabıyla çalışır. Bu hesabın `sudo` yetkisi yalnız root sahipli `/usr/local/sbin/reviseme-cicd-entry` yardımcısıyla sınırlıdır; yardımcı tam üç argüman doğrular ve root dağıtım kodu GitHub'da aynı commit için iki başarılı testi ve güncel `main` ucunu yeniden doğrular. Runner yalnız ReviseMe deposuna bağlanmıştır. SSH portu veya ortak firewall kuralı runner için açılmaz.

Sunucudaki root sahipli yardımcı yalnız ReviseMe web/scheduler servislerini yönetir. Dağıtım öncesi kod/yapılandırma görüntüsü ve PostgreSQL/özel medya yedeği alır; yedek checksum ve arşiv doğrulamasından sonra dosyaları uygular. Readiness başarısızlığında önceki kodu döndürür; veritabanı veya medyayı otomatik geri yüklemez. `ENV`, `instance`, SQLite dosyaları, `static/uploads` ve akademik veri arşivden dağıtılmaz.

**Güvenli sınır:** Bağımlılık veya PostgreSQL migration dosyası değişiklikleri otomatik yayını durdurur; ayrıca doğrulanmış, ayrı bakım işlemi gerekir. Otomatik dağıtıcı uygulama kodu, şablonlar ve tanımlı static alt dizinleriyle sınırlıdır; yeni desteklenmeyen dosya yollarını sessizce atlamaz. Canlıda elle değiştirilmiş bir dosyanın üzerine yazmaz. Sunucudaki root sahipli dağıtıcı güncellemeleri ayrı yönetim işlemidir; depodaki değişiklik kendi kendine root yetkisiyle çalıştırılmaz.

GitHub'da yalnız `REVISEME_AUTODEPLOY=enabled` variable gerekir. Runner kaydı repository-scoped ve rootless olmalıdır. Dağıtımda SSH key secret kullanılmaz. Yedekler aynı sunucudadır; sunucu kaybına karşı kapsam dışı risk sürer.

Manuel kontrol: GitHub Actions çalışmasını, `reviseme-web.service`, `reviseme-scheduler.service` ve `/health/ready` yanıtını gözden geçirin. Arşiv ve kod yedekleri `/root/backups/reviseme/` altındadır. Otomatik geri dönüş bir veri geri yüklemesi değildir.
