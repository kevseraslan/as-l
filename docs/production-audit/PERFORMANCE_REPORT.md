# Yerel performans ve yük testi

## Bu çalıştırmada ölçülen

Runner: `tests/phase4_local_load.py`. Ölçüm; 32 sentetik kullanıcı, geçici SQLite, loopback üzerinde thread'li Werkzeug geliştirme sunucusu ve yalnızca kimliği doğrulanmış okuma akışlarını kullandı. Her kullanıcıda 10 sentetik soru vardı. İstekler dört yola dağıtıldı: `/api/dashboard`, `/api/categories`, `/progress`, `/progress_report`. Her istek ayrı HTTP session kurdu. AI provider çağrısı yok; test bootstrap dış DNS/TCP bağlantılarını engelledi.

| Eşzamanlı worker | İstek | RPS | p50 | p95 | p99 | HTTP hata |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 10 | 74,33 | 5,32 ms | 49,02 ms | 49,02 ms | 0/10 |
| 4 | 40 | 179,50 | 18,85 ms | 41,18 ms | 46,66 ms | 0/40 |
| 8 | 80 | 191,62 | 28,74 ms | 91,85 ms | 108,62 ms | 0/80 |
| 16 | 160 | 171,99 | 59,49 ms | 221,43 ms | 255,08 ms | 0/160 |
| 32, anlık artış | 320 | 170,58 | 141,49 ms | 353,42 ms | 394,16 ms | 0/320 |

20 saniyelik seri okuma soak ölçümünde **2.291 istek**, sıfır HTTP hatası ve p95 **24,68 ms** kaydedildi. Ayrıntılı makine çıktısı `evidence/local_load_results.json` içindedir.

## Yorum ve sınırlar

- 32 thread profili kısa burst/stress kontrolüdür; 10 dakika veya daha uzun soak, CPU/RAM/disk ölçümü, gerçek SQL Server, upload yazma ve production WSGI worker davranışı bu ölçümde yoktur.
- Profil 16 worker'dan 32'ye çıktığında throughput artmadı ve p95 yükseldi. Bu, bu yerel geliştirme sunucusu/SQLite konfigürasyonundaki darboğazı gösterir; production kapasitesi veya kullanıcı sayısı tahmini değildir.
- Önceki `/welcome` 120 istek smoke ölçümü farklı URL, istemci ve veri profili kullandığından doğrudan önce/sonra kıyaslanamaz.
- Gerçek host, reverse proxy, SQL Server, kalıcı depolama ve production worker sayısı sağlanmadığı için üretim performans kabul kriteri **BLOCKED**. Bu nedenle bu sayılar yayın kapasitesi olarak sunulmamalıdır.
- LCP/CLS/INP/Lighthouse laboratuvar ölçümleri ve resource telemetry kaydedilmedi.

## Ek kontrollü profiller (1/10/25/50)

Önceki senaryolar tekrar çalıştırılmadı. Ayrı yeni ölçüm dosyası `evidence/local_load_1_10_25_50.json` içindedir. Her worker için 10 authenticated GET isteği, toplam 860 istek; temporary SQLite, 50 sentetik kullanıcı, Werkzeug threaded dev server ve loopback kullanıldı. Dış provider DNS/TCP engelliydi.

| Worker | İstek | RPS | p50 | p95 | p99 | HTTP hata |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 10 | 63,99 | 11,74 ms | 48,16 ms | 48,16 ms | 0/10 |
| 10 | 100 | 179,10 | 35,07 ms | 129,86 ms | 140,80 ms | 0/100 |
| 25 | 250 | 162,75 | 108,72 ms | 322,56 ms | 381,15 ms | 0/250 |
| 50 | 500 | 171,41 | 247,52 ms | 453,73 ms | 489,81 ms | 0/500 |

Windows process sampler produced an approximate process WorkingSet peak of 4.86 MB and CPU estimate of 0.01%; these unusually small values are not reliable host resource evidence and must not be interpreted as capacity. The raw sample is retained in `evidence/load_1_10_25_50_process_telemetry.json`; host-wide CPU/RAM and short peak telemetry remain unmeasured. At 25 and 50 workers, p95 latency rose substantially without throughput growth. The local server/SQLite serial bottleneck is visible; production sizing remains BLOCKED pending a real target.

## Büyük arşiv ve tekrar listesi

`python -m tests.archive_profile` ile Flask test istemcisinde önce 20 soru, ardından 8 yeni kategori ve 4.000 ek soru kullanıldı. Geçici SQLite üzerinde toplam 4.020 sorunun 2.010 tanesi gecikmiş, 2.010 tanesi tamamlanmıştı. Son aşamadaki tekil ölçümler aşağıdadır.

| Yol | SQL önce → sonra | Süre önce → sonra (ms) |
|---|---:|---:|
| Kategori API, 500 satır | 3 → 3 | 9,47 → 11,09 |
| /past_questions | 11 → 2 | 85,93 → 30,18 |
| /progress_report | 16 → 7 | 38,11 → 6,38 |
| /progress | 17 → 8 | 371,88 → 471,49 |

Kategori ilişkileri aynı sorguda yükleniyor. Rapor haftalık sayıları kategoriye göre grupluyor ve diğer toplamları SQL ile hesaplıyor. İki veri boyutunda da sorgu sayıları artık aynı. Grafik üreten /progress bu örnekte yavaşladı. Tek isteğin süresi genel hız kazanımı kanıtlamaz. Süreç CPU zamanı düşük çözünürlüklüdür. Bellek, görsel yükleme ve uzun süreli çalışma burada ölçülmedi. Ham veriler `evidence/archive_before.json` ve `evidence/archive_profile.json` içinde. Eşzamanlı yük tekrarlanmadı.
