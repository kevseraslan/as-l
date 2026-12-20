# 01 ve 10 • Hesap ve profil güvenliği

İzole SQLite, Flask test istemcisi ve sahte posta servisiyle yürütülen
`python -m unittest tests.test_account_flow tests.test_production_security`
çalışmasında 14 test geçti. Test başlangıcı dış ağ bağlantılarını engelledi.

- Kayıtta boş ad, geçersiz e-posta, kısa parola ve yinelenen e-posta reddedildi. Yeni güvenlik yanıtları özetleniyor. Yeni parolalar 8–256 karakter olmalı.
- Oturum kalıcılığı formdaki seçime bağlandı. Çıkışta hatırlama çerezinin silindiği doğrulandı.
- Profilde kısmi JSON güncellemesi ve web formuyla parola değişimi denendi. E-posta ve parola değişikliği mevcut parola gerektiriyor. Profil formuna CSRF alanı eklendi.
- Güvenlik cevabı tek başına parola sıfırlamıyor. Bir saatlik bağlantı kayıtlı adrese gönderiliyor. Başarılı kullanım sonrası aynı bağlantı yeniden açılamadı. HTTPS PUBLIC_BASE_URL ve SMTP yapılandırması gerekli.

## Kalan doğrulamalar

Gerçek posta teslimatı, canlı OAuth, üretim SQL Server davranışı, eşzamanlı kayıtların veritabanında e-posta benzersizliği, eski güvenlik yanıtlarının temizlenmesi, ve istek sınırları doğrulanmadı. Bu çalışma tam kapsamlı güvenlik onayı sağlamaz.

## Oturum ve form doğrulaması

Profil, şifremi unuttum ve sıfırlama formlarındaki alan adları ile HTML içindeki CSRF değeri Flask istemcisinde kullanıldı. Sahte postadaki bağlantı açıldı. Bu test JavaScript çalıştırmadı. Parola değişikliğinden sonra ikinci istemci hatırlama çerezine rağmen 401 aldı. Değişikliği yapan istemci profilini görüntüleyebildi.

Flask-Login kimliği parola özetine bağlı. Dağıtımda önceki sayısal oturum kimlikleri geçersiz olacağından tüm kullanıcılar yeniden giriş yapacak. Şema değişikliği gerekmiyor. Son kontrol sırasında `python -m unittest discover -s tests -t .` ile 86 test geçti.
