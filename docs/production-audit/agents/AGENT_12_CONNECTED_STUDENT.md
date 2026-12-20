# Ajan 12 — Bağlantılı öğrenci senaryoları

Geçici SQLite, geçici görsel dizini ve Flask test istemcisi kullanıldı. E-posta, Gemini ve YouTube çağrıları taklit edildi. Üretim verisi kullanılmadı.

- A ve B için ayrı hesaplar açıldı. Matematik ve Fizik ile Kimya ve Biyoloji görsellerinin analizleri, dersleri ve tekrar tarihleri doğrulandı. Kontrollü saatte iki tur tekrar yapıldı. Quiz girdisinde hatalı sorunun metni, Shorts girdisinde öğrenciye ait metin, konu ve ders kontrol edildi. Raporlarda sırasıyla 4/5 (%80) ve 3/5 (%60) görüldü.
- Yabancı not ve tekrar yazma istekleri 403, görev ve dosya okuma istekleri 404 döndürdü. Tekrar aralıkları 2 ve 3 gün olarak ayrı kaldı. Yeni Python sürecinde iki hesabın soru, tekrar, quiz, görev, haftalık hedef ve Pomodoro kayıtları yeniden okundu.
- C için sağlayıcı hatası, bozuk yanıt, bozuk görsel, tekrar ve quiz tekrar gönderimi, süresi geçmiş oturum, geçersiz sıfırlama bağlantısı ve yeniden giriş sınandı. Bildirim yazma hatasında geri alma ile hesap kurtarma mevcut testlerle denetlendi.

İlk çalışmada SQLite tarih karşılaştırması bugünün sorularını boş döndürdü. Ayrıca analiz metninin Explanation içinde kaldığı görüldü. Uygulama düzeltmelerinden sonra aşağıdaki üç test geçti.

```
..\.venv\Scripts\python.exe -m unittest tests.test_connected_student tests.test_learning_workflows.LearningWorkflowTests.test_notification_rollback tests.test_account_flow
```

Kapsam Flask yanıtları ve kayıt kalıcılığıdır. Gerçek modelin doğruluğu, video oynatma, tarayıcıdaki mesaj görünümü ve canlı SQL Server davranışı bu testle ölçülmedi.
