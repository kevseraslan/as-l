# Kitaplarım ve alıntılar

Üst şablon scripts bloğunu göstermediği ve Bootstrap yüklemediği için kitap, ilerleme, alıntı ekleme ve düzenleme pencereleri yerel dialog öğelerine taşındı. Silme onayı bağlı alıntıların da kaldırılacağını bildiriyor.

POST /delete-book, /delete-quote ve /edit-quote işlemleri oturum sahibine göre sınırlandırıldı. Kitap ve alıntıları tek işlemde siliniyor. Alıntı değişiklikleri boş içerik ve sayfa aralığı bakımından denetleniyor.

Geçici SQLite üzerinde tests.test_book_actions ve tests.test_business_routes_phase5.BookCrudRouteTests 4/4 geçti. Kapsam oluşturma, ilerleme, şablon çıktısı, yetki, CSRF, doğrulama, düzenleme, tekil silme, toplu silme ve rollback. Tarayıcı etkileşimi bu testlerde yürütülmedi.
