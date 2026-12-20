# Akademik hesaplama yeniden kontrolü

**Tarih:** 20 Aralık 2026  
**Kapsam:** Mevcut 4096 ve 16384 çıktı sınırı deney kayıtlarının analizini yeniden hesaplama. Yeni akademik deney veya API isteği yapılmadı.

## İzolasyon ve bütünlük

- Altı ana model/koşul sonuç dosyası, model girdisi, cevap anahtarı ve analiz scripti dahil sekiz girdi geçici dizine kopyalandı.
- Analiz scriptinin kopyası yalnızca geçici kopyaları okudu ve geçici çıktı dizinine yazdı.
- Sekiz kaynağın işlem öncesi ve sonrası SHA-256 özetleri aynıdır (`source_hashes_unchanged=true`).
- Her koşulda 900 model-soru sonucu işlendi: 3 model × 300 soru.
- Her koşulda 153 grafik ve altı CSV üretildi. Çıktı raporlarının SHA-256 özetleri sırasıyla 4096 için `d39fae626b2d967c64de9bc05f4ac91afe90a4d205640ed3ab9ab292effd9253`, 16384 için `00109df266b9e926652c61cb4de3234e97d0c16687b1f57e8b4ceafde59f6a17`.

## Yeniden hesaplanan toplamlar

| Model | Çıktı sınırı | Doğru | Yanlış | Değerlendirilemedi | Doğruluk | Kayıtlı token |
|---|---:|---:|---:|---:|---:|---:|
| OpenAI Terra | 4096 | 279 | 18 | 3 | 93,0% | 259.202 |
| DeepSeek Flash | 4096 | 254 | 18 | 28 | 84,7% | 544.538 |
| Gemini Carbon | 4096 | 281 | 14 | 5 | 93,7% | 608.841 |
| OpenAI Terra | 16384 | 278 | 19 | 3 | 92,7% | 260.287 |
| DeepSeek Flash | 16384 | 275 | 21 | 4 | 91,7% | 677.814 |
| Gemini Carbon | 16384 | 286 | 14 | 0 | 95,3% | 615.662 |

Toplam token, sağlayıcının kayıtlı `usage.total_tokens` alanlarının toplamıdır. Tokenizasyonlar sağlayıcılar arasında karşılaştırılabilir bir ortak maliyet ölçüsü değildir ve fatura kaydı yerine geçmez.

## Genel ikili model karşılaştırmaları

Eşleştirilmiş doğru/yanlış sonuçları için iki yönlü kesin McNemar testi ve Holm düzeltmesi kullanılmıştır.

| Koşul | Model A − Model B | Fark | %95 GA | Holm p | Yorum |
|---|---|---:|---:|---:|---|
| 4096 | OpenAI − DeepSeek | +8,33 yüzde puan | +5,00 – +11,67 | 0,000005 | OpenAI lehine fark |
| 4096 | OpenAI − Gemini | −0,67 yüzde puan | −2,67 – +1,33 | 1,000000 | Düzeltilmiş anlamlı fark yok |
| 4096 | DeepSeek − Gemini | −9,00 yüzde puan | −12,67 – −5,33 | 0,000014 | Gemini lehine fark |
| 16384 | OpenAI − DeepSeek | +1,00 yüzde puan | −1,33 – +3,33 | 1,000000 | Düzeltilmiş anlamlı fark yok |
| 16384 | OpenAI − Gemini | −2,67 yüzde puan | −4,67 – −1,00 | 0,085938 | Holm sonrası 0,05 eşiğini geçmiyor |
| 16384 | DeepSeek − Gemini | −3,67 yüzde puan | −6,00 – −1,67 | 0,011719 | Gemini lehine fark |

Bu tablolar analiz scriptinin yeniden çalıştırdığı genel karşılaştırmalardır. Ders bazlı p-değerleri için analiz çıktısındaki kapsam satırları ayrıca okunmalıdır. Çıktı sınırı artışı 4096'dan 16384'e geçişte DeepSeek ve Gemini'nin puanlanabilirlik/doğruluğunu belirgin artırırken OpenAI'nin toplam doğruluğunu artırmamıştır. Bu gözlemsel sonuç, token sınırının tek başına nedensel açıklaması değildir; model sürümü, örneklem, tekrar ölçümü ve yanıt stili sınırlılıkları raporda korunmalıdır.

## Sınırlamalar

- `/research` sayfasındaki doğruluk tablosu ve çubuk grafik `data/research_summary.json` içindeki doğru sayılarından hesaplanır. `scripts/build_research_summary.py` iki yerel metrik CSV'sinin `Genel` satırlarından özeti yeniden üretir. Özet dağıtım öncesinde kaynak sonuçlarla güncellenmelidir. Sayfa ve özet üreticisinin iki yerel testi geçti.

- Cevap anahtarları bağımsız konu uzmanı doğrulaması olarak gösterilmemelidir.
- Altı koşulda model kimliği loglanmıştır, ancak değişmez sağlayıcı ağırlık sürümü kanıtı yoktur.
- Gemini 4096 logunda dört, Gemini 16384 logunda bir ek API hata satırı vardır; 300 puanlanabilir ID başarı yanıtıyla tamamlanmıştır.
- Kaynak görsel lisansı, dış servise gönderim izni, açıklama kalitesi, güven skoru kalibrasyonu ve gerçek maliyet bu yeniden hesaplamayla doğrulanmaz.
- Geçici analiz PNG/CSV dosyaları ana akademik proje çıktılarını değiştirmek için kullanılmamıştır.
