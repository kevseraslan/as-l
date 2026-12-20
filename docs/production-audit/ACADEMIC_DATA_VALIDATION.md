# Akademik veri ve analiz doğrulama notu

## Kapsam ve karar

Bu inceleme, yerel akademik veri ve analiz artefaktlarını salt okunur biçimde denetler. API çağrısı yapılmadı; deney yeniden çalıştırılmadı; veri, grafik veya uygulama dosyası değiştirilmedi. Ana sonuçların ham yanıtlarla ve yerel cevap anahtarıyla tutarlılığı **doğrulandı**. Bununla birlikte, cevap anahtarlarının bilimsel doğruluğu, her anahtarın kaynak görseli ve açıklamaların niteliği bu dosyalardan tamamen kanıtlanamıyor. Bu nedenle “kayıtlar tutarlı” sonucu “300 soru bağımsız uzman tarafından doğrulandı” anlamına gelmez.

Önceki uygulama denetimindeki **39/39** ve tarayıcı kanıtı bu çalışma kapsamında yeniden yürütülmedi veya değiştirilmedi. Bu rapor yalnızca akademik veri ve analiz kapsamını tamamlar.

## Salt okunur incelenen kaynaklar

Kanonik deney klasörü: `C:\Users\kevse\OneDrive\Desktop\TUBITAK_300_FINAL_CANONIK`

- `model_inputs_300.jsonl`, `answer_key_300.jsonl`, `metadata/kanonik_manifest.csv`
- 4096 ve 16384 sınırlarındaki altı ana deney JSONL dosyası:
  - `deepseek_flash_common_json_v2_main_4096.jsonl` ve `_16384.jsonl`
  - `openai_gpt61terra_common_json_v2_main_4096.jsonl` ve `_16384.jsonl`
  - `openrouter_gemini_4_carbon_common_json_v2_main_4096.jsonl` ve `_16384.jsonl`
- Her koşulun `ORTAK_DENEY_NIHAI_ANALIZ` ve `ORTAK_DENEY_16384_ANALIZ` altındaki raporu, CSV tabloları ve PNG grafikleri; token karşılaştırması tabloları
- Deney çalıştırıcıları ve [analiz kaynağı](C:/Users/kevse/Documents/Codex/2026-10-28/https-chatgpt-com-share-6ae1c993-7fb8-3/outputs/tubitak_300_final/analyze_common_experiment.py)

## Yeniden yapılan kontroller

| Kontrol | Sonuç |
|---|---|
| Soru girdileri | 300 kayıt; 300 benzersiz soru ID'si. Ders/sınav dağılımı üç dersin her birinde 50 TYT + 50 AYT. |
| Yerel cevap anahtarı | 300 benzersiz ID ve 300 A–E cevabı. Cevap anahtarı alanı model girdisi JSONL'sinde yok. |
| Görsel dosyaları | Manifestteki 300 görsel yolu mevcut; her dosyanın SHA-256 özeti manifest özetiyle eşleşti (300/300). Altı deney koşulundaki kayıtlı görsel özetleri de aynı soru ID'sinin manifest özetiyle eşleşti. |
| Prompt ve çıktı sınırı | Her ana deney dosyasında tek prompt bulundu; altı dosyanın promptu `ORTAK_LLM_PILOT_PROMPT_V2.txt` ile birebir aynı. Her dosyada her satırın sınırı ilgili koşul için 4096 veya 16384. |
| Model yanıtı ve kaynak satırı | İki koşulun `soru_bazli_sonuclar.csv` dosyalarındaki toplam 1800 model-soru satırının `source` + `raw_line` + soru ID'si + ayrıştırılan şıkkı ham JSONL kaydıyla karşılaştırıldı: fark yok. Ayrıştırılan şıkların yerel cevap anahtarıyla doğru/yanlış ilişkisi de tutarlı. |
| Token toplamı | JSONL `usage.total_tokens` toplamları, rapor ve metrik CSV'lerindeki toplamlarla altı koşulun tamamında eşleşti. Bu, sağlayıcı faturası doğrulaması değildir. |
| Grafik envanteri | `ORTAK_DENEY_NIHAI_ANALIZ` altında 153 PNG; `ORTAK_DENEY_16384_ANALIZ` altında 153 PNG; eşleştirilmiş token karşılaştırma klasöründe 8 PNG; eski `metadata/graphs` klasöründe 58 PNG mevcut. İçeriklerin piksel düzeyinde veya bilimsel sunum niteliği bakımından tümü tek tek gözle incelenmedi. |

Görsel doğrulaması dosyanın bütünlüğünü ve ID ile manifest bağlantısını kanıtlar; basılı sorunun konu etiketi, zorluk etiketi veya kaynak cevap anahtarıyla anlamsal doğruluğunu kanıtlamaz.

## Ham sonuçlardan yeniden hesaplanan ana tablo

`RECEIVED` satırları soru ID'siyle bir kez alınmış, `raw_response.final_answer` JSON'dan ayrıştırılmış ve `answer_key_300.jsonl` içindeki cevapla karşılaştırılmıştır. Geçerli A–E şıkkı olmayan/ayrıştırılamayan yanıt `DEĞERLENDİRİLEMEDİ` sayılmıştır. Doğruluk paydası her koşulda 300'dür.

| Model | Maks. çıktı tokenı | Ham log satırı | Başarılı benzersiz yanıt | Ek API_HATASI satırı | Doğru | Yanlış | Değerlendirilemedi | Kayıtlı toplam token | Ham JSONL SHA-256 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| DeepSeek Flash | 4096 | 300 | 300 | 0 | 254 | 18 | 28 | 544538 | `afe7f2ba8bfb3cc77ceffa2a047c9f31b47baf3ff93a3f9e112d57eec0803eda` |
| OpenAI Terra | 4096 | 300 | 300 | 0 | 279 | 18 | 3 | 259202 | `db90704f7b2f5a900644beaae568717f2de6b5e1a7461458174851938307f4cd` |
| Gemini Carbon | 4096 | 304 | 300 | 4 | 281 | 14 | 5 | 608841 | `169304faf6461c16c067f874f62479795a25c65863c62a522307863feaadf0f4` |
| DeepSeek Flash | 16384 | 300 | 300 | 0 | 275 | 21 | 4 | 677814 | `fac597f66a8137c9dda2b967f0b44cdbfe290c37770cf845b7de87bfb4572761` |
| OpenAI Terra | 16384 | 300 | 300 | 0 | 278 | 19 | 3 | 260287 | `37dad6345834708f4844fb88462cb90da3671e6880739463de6eabf9410a87ce` |
| Gemini Carbon | 16384 | 301 | 300 | 1 | 286 | 14 | 0 | 615662 | `57599b99ee32b575d3dd02d692450509c22f715c045976131153df79b6dfc368` |

Gemini'nin 4096 logunda üç ID için birden fazla satır, 16384 logunda bir ID için birden fazla satır bulunuyor. Bu ek satırlar API hatası kayıtları; her ID için daha sonra başarılı bir `RECEIVED` kaydı var. Analiz kaynağı API hatalarını puanlamadan atlıyor ve yinelenen başarılı ID'lerde hata veriyor. Dolayısıyla tabloda 300 tamamlanmış benzersiz yanıt bulunması doğru; ham satır sayısının 300'den fazla olduğu da raporda görünür tutulmalıdır.

Değerlendirilemeyen kayıtların alt kümesi olarak DeepSeek 4096'da 1 JSON ayrıştırma hatası, Gemini 4096'da 3 JSON ayrıştırma hatası görüldü. Kalan değerlendirilemeyen yanıtlar geçerli JSON olsa da A–E `final_answer` içermiyor. Bu sınıflandırma modelin matematiksel/derse özgü hata nedenini belirlemez.

## Analiz ve grafiklerin hesaplama izi

Analiz kaynağı dosya adı `analyze_common_experiment.py`; çalışma dizinindeki kopyanın SHA-256 özeti `95badb56456ab6eb0d5e99ed6350c7faf35fc84f41bc78c2f4e3b8d9768366d7`. Kaynakta:

- Her model/koşul için soru ID'leri, prompt, token sınırı ve görsel SHA-256 kontrol ediliyor; yalnızca `RECEIVED` satırı puanlamaya alınıyor.
- Doğru/yanlış/eksik, karışıklık matrisi, A–E sınıfı Precision/Recall/F1, ders/sınav/konu/zorluk kırılımları ve token toplamı hesaplanıyor.
- Accuracy ve makro metrik güven aralıkları soru ID'si bazında 10.000 bootstrap tekrarından; sabit tohum `2209` ile üretiliyor.
- Aynı sorulardaki eşleştirilmiş ikili sonuçlar için iki yönlü kesin McNemar testi ve Holm düzeltmesi; üç modelin ikili doğru/yanlış sonuçları için Cochran Q ve Holm düzeltmesi kodda yer alıyor.
- Confidence alanı üzerinden ROC/PR hesaplanıyor. Bu skorlar modelin kendi beyanıdır; kalibre edilmiş olasılık olarak doğrulanmış değildir. Bazı değerlendirilmemiş yanıtlarda confidence bilinçli olarak yok sayılıyor.
- Grafik üretim kodu analiz kaynağında mevcut. Çıktı klasörlerinde yukarıdaki sayıda PNG görüldü.

CSV satırlarının ham JSONL kaynak satırlarına birebir bağlanması ve ana metrik toplamları yeniden doğrulandı. İstatistik kodu salt okunur analiz kapsamında yeniden çalıştırılmadı; mevcut McNemar/Cochran p-değerleri, Holm düzeltmeleri, ROC/PR eğrisi koordinatları ve bootstrap sınırları bu incelemede yeniden hesaplanmış sayılmaz. Analiz scripti mevcut olsa da burada çıktı klasörüne yazılacak şekilde koşturulmadı. Uygulama/istatistik kütüphanelerinin sürümlerini sabitleyen requirements/lock dosyası bu deney paketinde bulunmadı.

## Deney kayıtlarının ispatlayabildiği ve ispatlayamadığı

**Kod ve kayıtlarla desteklenen:** Altı çalıştırıcı aynı 300 soru JSONL'sini ve aynı prompt dosyasını kullanıyor; analiz anahtarı çalıştırıcıların hiçbirinde okunmuyor. Kod, istek içeriğini prompt metni ve tek soru görseli olarak kuruyor. 4096/16384 çalıştırıcıları arasında kaynakta değişen deney ayarı çıktı token üst sınırı.

**Kayıtlardan tek başına desteklenmeyen:** Model sağlayıcı tarafında değişmeyen/immutable ağırlık sürümü, sağlayıcı faturasıyla maliyet, istek bitiş zamanı/gecikme, bütün isteklerin sağlayıcıya hangi byte payload ile ulaştığı ve kaynak kitap kullanım izinleri. Model kimliği logda bulunuyor; bu kimliğin zaman içinde aynı ağırlık sürümüne sabit kaldığına ilişkin sağlayıcı snapshot kanıtı yok. Çalıştırıcı kodu answer key yüklemiyor; bu güçlü bir kod kanıtıdır, ancak saklanmış ağ istek dökümü bulunmadığı için geçmiş isteklerin gerçek wire payload'ı bağımsız olarak kanıtlanamaz.

Kayıt şeması açısından ek bir sınırlama: Gemini/OpenRouter başarılı satırlarında `finish_reason` var. OpenAI/DeepSeek satırlarında bunun yerine sağlayıcının `response_status` değeri (`completed`/`incomplete`) var; analiz kaynağı bunu `finish` CSV sütununa yedek olarak yazıyor. Bu sütun bu iki sağlayıcı için gerçek finish reason değildir. Bitiş zaman damgası ve gecikme de kaydedilmemiştir.

## Veri izlenebilirliği ve insan incelemesi boşlukları

- `answer_key_300.jsonl` 300 geçerli A–E cevabı içeriyor. 200 kayıtta `answer_status=USER_PROVIDED`, `human_status=BEKLIYOR`; kalan 100 kayıtta bu iki alan yok. Bu durum, daha önce konuşmada ifade edilmiş kullanıcı beyanıyla aynı şey değildir ve bağımsız bilimsel kontrol anlamına gelmez.
- Aynı anahtar dosyasında 200 cevap anahtarı görsel yolu bulunup erişilebilir; 100 kayıtta `answer_key_image` alanı boş (kimya TYT/AYT kayıtları). Bu yüzden 300 cevabın görsel cevap anahtarı kaynağına kadar izlenebilir olduğu iddia edilemez.
- İki koşulun `aciklama_birim_inceleme.csv` dosyasında 900'er satırın tamamında `birim_uyumu` ve `aciklama_kalitesi` boş. Açıklama doğruluğu/birim uygunluğu insan tarafından puanlanmış değildir.
- Hatalı yanıtları “görsel okuma”, “kavram/konu”, “işlem/formül”, “soru kökünü/olumsuz ifadeyi kaçırma” gibi nedenlere ayırmak mevcut açıklama metni ve soru görsellerinden yapılabilir; fakat bunun için önceden tanımlı rubrikle insan kodlaması gerekir. Mevcut raporlarda bu hata türleri ölçülmüş gibi sunulmamalıdır.
- Kaynak yayınevi kullanım hakkı ve ticari/dış API aktarım izni bu veri dosyalarından doğrulanmadı.

## 20 Aralık 2026 yeniden hesaplama eki

Önceki paragraftaki “istatistik kodu yeniden çalıştırılmadı” notu tarihsel ilk incelemeyi anlatır. Sonraki bağımsız kontrol sırasında analiz scriptinin bir kopyası ve sekiz veri/log girdisi geçici bir çalışma dizinine kopyalanarak hem 4096 hem 16384 koşulu yeniden hesaplandı. Kaynakların sekiz SHA-256 özeti işlem öncesi ve sonrası aynı kaldı. Yeniden hesaplama harici API çağrısı yapmadı, deney yanıtı üretmedi ve ana veri girdilerini değiştirmedi. Her koşul için 153 PNG ve altı CSV üretildi; tümü geçici dizinde tutuldu, ana akademik klasöre yazılmadı.

Yeni hesaplamanın temel sonuçları ve Holm-düzeltilmiş eşleştirilmiş McNemar karşılaştırmaları `ACADEMIC_CALCULATION_RECHECK.md` içinde verilmiştir. Bu, önceki analiz raporlarının hesaplama çıktılarıyla bağımsız tutarlılık kontrolüdür; yayınevi kullanım izni, sağlayıcı maliyeti, model snapshot'ı veya insan çözüm doğruluğunu kanıtlamaz.

## Mevcut dosyalarla, API çağrısı yapmadan yapılabilecek sonraki kontroller

1. **İstatistik çıktısını yeniden üretilebilir biçimde teyit et:** analiz scriptini izole bir çıktı klasörüne kopyala/parametreleştir, kodu ve Python paket sürümlerini kaydet; orijinal grafik/CSV klasörlerini değiştirmeden metrik ve p-değerlerini karşılaştır.
2. **Hata türü kodlaması:** `aciklama_birim_inceleme.csv` için tanımlı rubrik, iki bağımsız değerlendirici, uzlaşma ve değerlendiriciler arası uyum ölçüsü ekle. Bu yeni insan analizi mevcut ham sonuçları değiştirmeden ayrı dosyada tutulmalı.
3. **Anahtar izlenebilirliği:** eksik 100 cevap anahtarı görsel yolunu kaynak dosya/kanıtla ilişkilendir; mevcut `answer_key_300.jsonl` değerlerini sessizce değiştirme. Görsel veya kanıt yoksa kaydı “kaynak görseli eksik” olarak bildir.
4. **Duyarlılık kontrolleri:** değerlendirilemeyen cevapları ayrı başarı oranı olarak göster; accuracy paydasını 300 tutarak ve yalnızca puanlanabilir cevaplar üstünden koşullu doğruluğu ayrı raporlayarak sonucu sun. 4096/16384 eşleştirilmiş geçişlerinin tümünü, bu oranları ve model/subject kırılımlarını CSV ile karşılaştır.
5. **Sunum kontrolü:** grafik dosyalarının her birinin okunabilirliği, başlığı, eksenleri, paydası ve kullandığı analiz CSV'si görsel olarak gözden geçirilmeli; dosyanın mevcut olması grafiğin akademik olarak doğru olduğunu tek başına kanıtlamaz.

**Sonuç:** Birincil 300 soru × 3 model × 2 token sınırı için yanıt eşleştirme, durum sayıları ve gerçekleşen token toplamları mevcut yerel kayıtlarla tutarlı. Akademik sonuçları destekleyen analiz ve grafik çıktıları var; ancak görsel cevap anahtarı izi 100 soru için eksik, açıklama/birim incelemesi boş ve hata nedeni kategorileri henüz kodlanmış değil. Bu sınırlamalar final raporda açıkça yazılmalı.
