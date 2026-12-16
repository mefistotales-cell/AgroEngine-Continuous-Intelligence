# 24 saatlik sunucu testi (V7)

Editör talimatı: 14 Aralık 2026 15.01 TSİ. Araştırma, veri toplama, belge işleme, yapay zekâ çağrıları ve rapor üretimi sunucuda (4 işlemci, 4 GB bellek) çalışır. GitHub yalnız kod, sürüm, rapor ve arşiv içindir.

## Bileşenler

- `app/stres_yurutucu.py`: yürütücü. Görev komutları `scripts/server/cycle.sh` ile aynıdır, yeni araştırma mantığı yoktur.
- `config/stres_testi.json` (+ şema): görevler, motor eşlemesi, eşikler, aşamalar.
- `deploy/systemd/agroengine-stres.service`: deploy ile kurulur, başlatılmaz. Bellek sınırı olağan döngüyle aynı: 20 GB (editör kararı, 15 Aralık 2026).
- `scripts/server/ai_env.py` (Server bootstrap iş akışı adımı): GitHub Secrets'taki Groq, OpenRouter, DeepSeek ve Gemini anahtarlarını sunucuda `/etc/agroengine/ai.env` dosyasına yazar (640 root:agroengine). Değerler loga düşmez. Anthropic, Mistral, SambaNova ve Ollama taşınmaz. DeepSeek sınırları kodda kalır: günde 60 çağrı, 2 USD bakiye tabanı.
- `.github/workflows/stres-rapor.yml`: saatlik raporları sunucudan yalnız okur, `test/server-stress-24h` dalına `reports/server-stress-24h/` altında yazar. Paket boş değilse hedef klasörü silip yeniden açar; sunucunun göndermediği dosya daldan da düşer. 20 MB paket sınırı, 5 MB dosya sınırı ve anahtar benzeri dize denetimi durur.

## Çalıştırma

1. Server bootstrap → `deploy` (kod ve birim; iş akışı adımı eklendiğinde yapay zekâ ortam dosyası da).
2. Başlatma: depoya `deploy/server/stres-istegi` eklenir (ilk satır istek kimliği, ör. `2026-12-14a`), birleşir, ardından `deploy` çalışır. Aynı kimlik bir kez başlatılır. İş akışına `stres-baslat` seçeneği eklenince o da kullanılabilir. Olağan döngü durur, test 24 saat sürer, sonra olağan döngü kendiliğinden geri açılır.
3. Durum: `status` adımı canlı durumu da yazar. Erken durdurma: `stres-durdur`. Süreç önce nihai raporu `reports/` altına yazar ("erken durduruldu"); süreç sinyalden önce ölürse aynı komut raporu durdurma adımında yeniden yazar. Yeni çekim iş akışı bu klasörü alır; durdurma ayrı bir çekim başlatmaz.

Servis yeniden başlarsa aynı 24 saatlik pencereden sürer (`stres/durum/oturum.json`). Biten testin klasörü yeni testten önce `stres-<zaman>` adıyla kenara alınır.

## Kurallar

- **Ayrı veritabanı:** test verisi `/var/lib/agroengine/stres/calisma/research.duckdb` dosyasında. Başta sunucudaki hazinenin kopyasıdır. data dalına, sunucunun kendi hazinesine ve sunucu paketine yazılmaz. Doğrulanmamış bulgu kalıcı hazineye girmez. Hazineye aktarım test sonrası editör kararıdır.
- **Kilitler:** yazıcı kilitleri tektir (`db`, `yz`, `tob`, `kuyruk`, `kuyruk_kesif`). `db_oku` birden çok okuyucu taşır; yazıcı varken okuyucu, okuyucu varken yazıcı başlamaz. `docling` aynı anda en çok `agir_max` (4) görev taşır. Dolu kilit ölçüm satırına ve olay günlüğüne yazılır. Haber toplama kilit tutmaz. Veritabanına yazan adımlar `haber_db` (`db` ve `yz`) olarak `gaps-registry.json` oluşunca başlar. Tam metin ve maliyet keşfi arşivi yalnız okur (`db_oku`).
- **Dinamik yük:** her 5 saniyede `/proc` ve cgroup ölçülür.
  - Boş bellek %15'in altına inerse ya da PSI avg10 20'yi aşarsa yeni ağır görev başlamaz ve hafif görev sınırı bir düşer.
  - Disk %85'i ya da takas 1 GB'ı aşarsa yeni görev başlamaz.
  - Boş bellek %6'nın altına inerse ya da cgroup sınırına 200 MB'tan az kalırsa en yüksek bellekli görev durur. 14 Aralık koşusunda en yeni hafif görev her 5 saniyede öldürülmüştü (123 durdurma). Aynı dakikada ikinci kurban seçilmez; duran görev 15 dakika sonra yeniden sıraya girer.
  - İşlemci %15'ten fazla boştaysa ve başlayabilecek iş varsa eşzamanlılık her örnekte `artir_adim` (4) kadar artar, hazır iş sayısını geçmez (en çok 20). İş yoksa sınır `hafif_bas` tabanına iner. Bellek baskısı sınırı bir düşürür; baskı 2 ve üstünde yeni görev başlamaz. Her motor aynı anda en çok `motor_tavan` (4) görev taşır, kuyruk motorlar arasında sırayla dolar. Hazır iş varken örnekleme 0,5 saniyeye iner. `calisan_ort`, `bos_slot_yuzde` ve `kuyruk_bekleme_sn` ölçülür; örnek yoksa `olculemedi`.
  - Yapay yük üretilmez. Boş kalan kapasite raporda olduğu gibi yazılır.
- **Hata:** her hata sınıflanır (429, robots, ağ, erişim, zaman aşımı, bellek, veritabanı, diğer). Zaman aşımı ayrı durumdur. Görev artan beklemeyle yeniden denenir, 429'da en az 15 dakika beklenir. Üst üste 3 hatadan sonra görev o aşama boyunca askıya alınır. Sonsuz deneme yoktur. Çıkış kodu 0 olsa bile çıktı `hata_sinifi` taşıyorsa ve pozitif çıktı yoksa bu bir hatadır.
- **Kaynak kuralları:** robots.txt, hız sınırları ve modüllerin kendi periyot damgaları aynen geçerlidir (günlük ya da haftalık adımlar test içinde de bir kez çalışır). Yürütücünün `aralik_dk` değeri bu periyottan kısa değildir. İç periyot yüzünden çıkan koşu `atlandi` yazılır, `ok` sayılmaz. Çıktı sayısı ölçülebildiyse günlük satırına geçer; ölçülen sıfır çıktı da başarılı sayılmaz.
- **Yayın yok:** `publish_enabled` false. Çukurova Defteri sitesine dokunulmaz.

## Motorlar

23 motorun her biri en az bir göreve bağlıdır (`tests/test_stres_yurutucu.py` denetler). Daha önce hiçbir çalıştırıcıya bağlı olmayan yedi motor `python -m app.stres_yurutucu motor <ad>` sarmalayıcısıyla çalışır:

| Motor | Gerçek görev |
|---|---|
| Hayvancılık | kayıt raporları ve test veritabanına hayvancılık kayıtları |
| Yem | USDA FDC (CC0) kıyası; INRAE/Feedipedia tablosu yoksa o kıyas yapılmaz |
| Üretim maliyeti | `cost_discovery` iki aşama (`kesif`, `belge`) ve `agroengine_hesap` eksik raporu |
| İklim | SPI/SPEI arşivinin CHIRPS ve AgERA5 il serilerinden yeniden üretimi |
| Toprak ve sulama | `su_toprak` denetimi |
| Grafik veri | sunucudaki PDF'lerde vektörel grafik okuma; işlenen dosya tekrar işlenmez |
| Ekonomik hesap | `feasibility` (NBD, İVO, Monte Carlo) test veritabanında |

Başarı, görevin gerçekten bitmesidir. Atlanan koşu ve zaman aşımı başarılı sayılmaz. Çıktı ya da doğrulama sayısı okunamazsa `olculemedi` yazılır, sıfır uydurulmaz. Bir görev birden çok motora yazılıysa ölçüm her motor satırında ayrı durur; motor toplamları birbirine eklenip tekil görev sayısı yapılmaz. Her motor satırında koşu, hata, zaman aşımı, çıktı ve doğrulama ayrıdır (`MOTOR_PERFORMANCE.csv`, saatlik madde 2b, nihai rapor). Olağan döngü aynı sayımı `motor-sayim.json` olarak yazar (`app.motor_sayim`).

Zaman aşımı kendi durumudur (`zaman_asimi`), `diger` değildir. Uzun iş kendi bütçesinde durur ve `devam` derse kısa aralıkla sürer: tam metin 4 belge / 480 sn, maliyet keşfi ayrı `kesif` ve `belge` aşaması, kuyruk keşfi 240 sn, sınav 600 sn tarama bütçesi ve kabulde ara kayıt. 14 Aralık'ta tam metin kabuğu 7200 sn'de kesilmiş, ara dosya yazılmadığı için parti kaybolmuştu.

Görev satırında gündem alanı, gündem nedeni, kaynak, kapsam ve il kapsamı boş kalmaz. Alan tek gündeme bağlanamıyorsa etiket `belirsiz` ve neden kodu yazılır (`haber_kaynagi_konuya_bagli`, `kurum_belgesi_konuya_bagli` gibi). Bilim altyapısı görevleri `diger_konulari:bilim` ile `diger`dir.

## Raporlar

`/var/lib/agroengine/stres/reports/`: KOSU.json, BU_KOSU.md, BASELINE.md, LIVE_STATUS.json, HOURLY_REPORTS/saat-NN.md (talimattaki 11 soru), SERVER_METRICS.csv (dakikalık), MOTOR_PERFORMANCE.csv, AI_PROVIDER_REPORT.csv, SOURCE_REPORT.csv, alan raporları (SCIENCE, PATENT, LIVESTOCK, COST, TECHNOLOGY, LEARNING), ERROR_REPORT.md, KNOWLEDGE_GROWTH.csv, GUNDEM_ALANI.csv, gorevler.csv, olaylar.csv, EXAM_100.md, sinav-100.json, sinav-kabul.json, FINAL_REPORT.md, IMPROVEMENT_PLAN.md.

Yeni koşu bu klasörü temizler. Henüz dolmayan saat ve henüz yazılmayan nihai rapor, koşu başlangıcını taşıyan kısa bir dosyayla yer tutar; böylece çekilen kopyada önceki koşunun saati ya da nihai raporu kalmaz. `BU_KOSU.md` hangi saatlerin yazıldığını söyler. `gorevler.csv` ve `olaylar.csv` her satırda `kosu` sütununda başlangıç zamanını taşır.

- Ham görev günlükleri (`stres/log/`), anahtarlar ve test veritabanı GitHub'a taşınmaz. Görev ve olay özetleri (CSV) rapor klasöründedir.
- "Doğrulanmış bilgi" ayrı sayılır. Görev çıktısında `dogrulanan` ya da `dogrulama` tam sayısı yoksa alan `olculemedi` kalır; sıfır yazılmaz. Test veritabanının satır artışı doğrulama sayısı değildir.

## 100 görev sınavı

22. saatte başlar. Görev 41–60 eski çekme betiğidir: ilgili yayın, bulgu ve tam metin sayıları eski ham sonuçlarla yan yana yazılır. Dört görev (3, 8, 36, 82) depodaki kod ve yapılandırmadan yeniden ölçülür; ölçüm puana yazılmaz. Geri kalan görevlerin otomatik ölçümü yoktur: "ölçülemedi" kalır ve notu "puan editör incelemesi gerekir" der. Eski tamamlandı/kısmi hükmü kopyalanmaz. Kabul koşusu (`sinav-kabul.json`) ayrı 100 çağrıdır; sayımı EXAM_100.md'de durur ve katalog puanı değildir. Yürütücü puan uydurmaz. Çıktılar rapor klasörüne de kopyalanır.

## Sınırlar

- Test boyunca olağan döngü durur. Sunucu paketi güncellenmediği için server-sync eski paketi okur, sağlık kontrolü "sunucu çalışması eski" uyarısı açabilir. Bu beklenen bir durumdur.
- Raporların GitHub'a gelmesi Actions zamanlayıcısına bağlıdır. Zamanlayıcı atlarsa raporlar sunucuda birikir ve sonraki çalışmada hepsi birlikte gelir.
