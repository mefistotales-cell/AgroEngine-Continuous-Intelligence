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
- **Kilitler:** aynı kilidi isteyen iki görev aynı anda çalışmaz (`db`: DuckDB tek yazar, `yz`: model kullanım sayacı, `tob` ve `kuyruk`: sqlite durumları). `docling` kilidi ağır görev sayısı kadar (`agir_max`, en çok 4) birlikte tutulur; bellek baskısı ayrıca yeni ağır görevi keser. Dolu kilit yüzünden başlayamayan görev ölçüm satırına ve olay günlüğüne yazılır. Haber toplama (okuma, FAOSTAT, açıklar) kilit tutmaz; puanlama modeli çağırmaz. Veritabanına yazan adımlar ayrı görevdir (`haber_db`, `db` ve `yz`) ve ancak `gaps-registry.json` oluşunca başlar. Kuyruk araması (`kuyruk_kesfi`) kuyruk üretimini kilitlemez.
- **Dinamik yük:** her 5 saniyede `/proc` ve cgroup ölçülür.
  - Boş bellek %15'in altına inerse ya da PSI avg10 20'yi aşarsa yeni ağır görev başlamaz ve hafif görev sınırı bir düşer.
  - Disk %85'i ya da takas 1 GB'ı aşarsa yeni görev başlamaz.
  - Boş bellek %6'nın altına inerse ya da cgroup sınırına 200 MB'tan az kalırsa en yeni hafif görev durdurulur ve 5 dakika sonra yeniden sıraya girer.
  - İşlemci %15'ten fazla boştaysa eşzamanlılık bir artar (en çok 20, `hafif_max`). Başlangıç 4 (`hafif_bas`).
  - Yapay yük üretilmez. Boş kalan kapasite raporda olduğu gibi yazılır.
- **Hata:** her hata sınıflanır (429, robots, ağ, erişim, zaman aşımı, bellek, veritabanı). Görev artan beklemeyle yeniden denenir, 429'da en az 15 dakika beklenir. Üst üste 3 hatadan sonra görev o aşama boyunca askıya alınır. Sonsuz deneme yoktur.
- **Kaynak kuralları:** robots.txt, hız sınırları ve modüllerin kendi periyot damgaları aynen geçerlidir (günlük ya da haftalık adımlar test içinde de bir kez çalışır). Yürütücünün `aralik_dk` değeri bu periyottan kısa değildir. İç periyot yüzünden çıkan koşu `atlandi` yazılır, `ok` sayılmaz. Çıktı sayısı ölçülebildiyse günlük satırına geçer; ölçülen sıfır çıktı da başarılı sayılmaz.
- **Yayın yok:** `publish_enabled` false. Çukurova Defteri sitesine dokunulmaz.

## Motorlar

23 motorun her biri en az bir göreve bağlıdır (`tests/test_stres_yurutucu.py` denetler). Daha önce hiçbir çalıştırıcıya bağlı olmayan yedi motor `python -m app.stres_yurutucu motor <ad>` sarmalayıcısıyla çalışır:

| Motor | Gerçek görev |
|---|---|
| Hayvancılık | kayıt raporları ve test veritabanına hayvancılık kayıtları |
| Yem | USDA FDC (CC0) kıyası; INRAE/Feedipedia tablosu yoksa o kıyas yapılmaz |
| Üretim maliyeti | `cost_discovery` (ağır) ve `agroengine_hesap` eksik raporu |
| İklim | SPI/SPEI arşivinin CHIRPS ve AgERA5 il serilerinden yeniden üretimi |
| Toprak ve sulama | `su_toprak` denetimi |
| Grafik veri | sunucudaki PDF'lerde vektörel grafik okuma; işlenen dosya tekrar işlenmez |
| Ekonomik hesap | `feasibility` (NBD, İVO, Monte Carlo) test veritabanında |

Başarı ölçüsü, motorun en az bir görevi başarıyla bitirmesidir. Yalnız başlatılmış görev başarı sayılmaz.

## Raporlar

`/var/lib/agroengine/stres/reports/`: KOSU.json, BU_KOSU.md, BASELINE.md, LIVE_STATUS.json, HOURLY_REPORTS/saat-NN.md (talimattaki 11 soru), SERVER_METRICS.csv (dakikalık), MOTOR_PERFORMANCE.csv, AI_PROVIDER_REPORT.csv, SOURCE_REPORT.csv, alan raporları (SCIENCE, PATENT, LIVESTOCK, COST, TECHNOLOGY, LEARNING), ERROR_REPORT.md, KNOWLEDGE_GROWTH.csv, GUNDEM_ALANI.csv, gorevler.csv, olaylar.csv, EXAM_100.md, sinav-100.json, sinav-kabul.json, FINAL_REPORT.md, IMPROVEMENT_PLAN.md.

Yeni koşu bu klasörü temizler. Henüz dolmayan saat ve henüz yazılmayan nihai rapor, koşu başlangıcını taşıyan kısa bir dosyayla yer tutar; böylece çekilen kopyada önceki koşunun saati ya da nihai raporu kalmaz. `BU_KOSU.md` hangi saatlerin yazıldığını söyler. `gorevler.csv` ve `olaylar.csv` her satırda `kosu` sütununda başlangıç zamanını taşır.

- Ham görev günlükleri (`stres/log/`), anahtarlar ve test veritabanı GitHub'a taşınmaz. Görev ve olay özetleri (CSV) rapor klasöründedir.
- "Doğrulanmış bilgi" sayısı otomatik ölçülmez. Rapor test veritabanının satır artışını ayrıca yazar; doğrulama editör işidir.

## 100 görev sınavı

22. saatte başlar. Görev 41–60 eski çekme betiğidir: ilgili yayın, bulgu ve tam metin sayıları eski ham sonuçlarla yan yana yazılır. Dört görev (3, 8, 36, 82) depodaki kod ve yapılandırmadan yeniden ölçülür; ölçüm puana yazılmaz. Geri kalan görevlerin otomatik ölçümü yoktur: "ölçülemedi" kalır ve notu "puan editör incelemesi gerekir" der. Eski tamamlandı/kısmi hükmü kopyalanmaz. Kabul koşusu (`sinav-kabul.json`) ayrı 100 çağrıdır; sayımı EXAM_100.md'de durur ve katalog puanı değildir. Yürütücü puan uydurmaz. Çıktılar rapor klasörüne de kopyalanır.

## Sınırlar

- Test boyunca olağan döngü durur. Sunucu paketi güncellenmediği için server-sync eski paketi okur, sağlık kontrolü "sunucu çalışması eski" uyarısı açabilir. Bu beklenen bir durumdur.
- Raporların GitHub'a gelmesi Actions zamanlayıcısına bağlıdır. Zamanlayıcı atlarsa raporlar sunucuda birikir ve sonraki çalışmada hepsi birlikte gelir.
