# 24 saatlik sunucu testi (V7)

Editör talimatı: 14 Aralık 2026 15.01 TSİ. Araştırma, veri toplama, belge işleme, yapay zekâ çağrıları ve rapor üretimi sunucuda (4 işlemci, 4 GB bellek) çalışır. GitHub yalnız kod, sürüm, rapor ve arşiv içindir.

## Bileşenler

- `app/stres_yurutucu.py`: yürütücü. Görev komutları `scripts/server/cycle.sh` ile aynıdır, yeni araştırma mantığı yoktur.
- `config/stres_testi.json` (+ şema): görevler, motor eşlemesi, eşikler, aşamalar.
- `deploy/systemd/agroengine-stres.service`: deploy ile kurulur, başlatılmaz. Bellek sınırı olağan döngüyle aynı: 20 GB (editör kararı, 15 Aralık 2026). 14-15 Aralık testi 3 GB sınırla koştu.
- `scripts/server/ai_env.py` (Server bootstrap iş akışı adımı): GitHub Secrets'taki Groq, OpenRouter, DeepSeek ve Gemini anahtarlarını sunucuda `/etc/agroengine/ai.env` dosyasına yazar (640 root:agroengine). Değerler loga düşmez. Anthropic, Mistral, SambaNova ve Ollama taşınmaz. DeepSeek sınırları kodda kalır: günde 60 çağrı, 2 USD bakiye tabanı.
- `.github/workflows/stres-rapor.yml`: saatlik raporları sunucudan yalnız okur, `test/server-stress-24h` dalına `reports/server-stress-24h/` altında yazar.

## Çalıştırma

1. Server bootstrap → `deploy` (kod ve birim; iş akışı adımı eklendiğinde yapay zekâ ortam dosyası da).
2. Başlatma: depoya `deploy/server/stres-istegi` eklenir (ilk satır istek kimliği), birleşir, ardından `deploy` çalışır. Aynı kimlik bir kez başlatılır. `2026-12-14a` isteği 15 Aralık 2026'da kaldırıldı; dosya yokken deploy yeni test başlatmaz. İş akışına `stres-baslat` seçeneği eklenince o da kullanılabilir. Olağan döngü durur, test 24 saat sürer, sonra olağan döngü kendiliğinden geri açılır.
3. Durum: `status` adımı canlı durumu da yazar. Erken durdurma: `stres-durdur` (nihai rapor "erken durduruldu" notuyla yazılır).

Servis yeniden başlarsa aynı 24 saatlik pencereden sürer (`stres/durum/oturum.json`). Biten testin klasörü yeni testten önce `stres-<zaman>` adıyla kenara alınır.

## Kurallar

- **Ayrı veritabanı:** test verisi `/var/lib/agroengine/stres/calisma/research.duckdb` dosyasında. Başta sunucudaki hazinenin kopyasıdır. data dalına, sunucunun kendi hazinesine ve sunucu paketine yazılmaz. Doğrulanmamış bulgu kalıcı hazineye girmez. Hazineye aktarım test sonrası editör kararıdır.
- **Kilitler:** aynı kilidi isteyen iki görev aynı anda çalışmaz (`db`: DuckDB tek yazar, `yz`: model kullanım sayacı, `tob` ve `kuyruk`: sqlite durumları, `docling`). Ağır görev aynı anda en çok bir tanedir.
- **Dinamik yük:** her 5 saniyede `/proc` ve cgroup ölçülür.
  - Boş bellek %15'in altına inerse ya da PSI avg10 20'yi aşarsa yeni ağır görev başlamaz ve hafif görev sınırı bir düşer.
  - Disk %85'i ya da takas 1 GB'ı aşarsa yeni görev başlamaz.
  - Boş bellek %6'nın altına inerse ya da cgroup sınırına 200 MB'tan az kalırsa en yeni hafif görev durdurulur ve 5 dakika sonra yeniden sıraya girer.
  - İşlemci %15'ten fazla boştaysa eşzamanlılık bir artar (en çok 12).
  - Yapay yük üretilmez. Boş kalan kapasite raporda olduğu gibi yazılır.
- **Hata:** her hata sınıflanır (429, robots, ağ, erişim, zaman aşımı, bellek, veritabanı). Görev artan beklemeyle yeniden denenir, 429'da en az 15 dakika beklenir. Üst üste 3 hatadan sonra görev o aşama boyunca askıya alınır. Sonsuz deneme yoktur.
- **Kaynak kuralları:** robots.txt, hız sınırları ve modüllerin kendi periyot damgaları aynen geçerlidir (günlük ya da haftalık adımlar test içinde de bir kez çalışır).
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

`/var/lib/agroengine/stres/reports/`: BASELINE.md, LIVE_STATUS.json, HOURLY_REPORTS/saat-NN.md (talimattaki 11 soru), SERVER_METRICS.csv (dakikalık), MOTOR_PERFORMANCE.csv, AI_PROVIDER_REPORT.csv, SOURCE_REPORT.csv, alan raporları (SCIENCE, PATENT, LIVESTOCK, COST, TECHNOLOGY, LEARNING), ERROR_REPORT.md, KNOWLEDGE_GROWTH.csv, EXAM_100.md, FINAL_REPORT.md, IMPROVEMENT_PLAN.md.

- Ham veri, görev günlükleri, anahtarlar ve test veritabanı GitHub'a taşınmaz.
- "Doğrulanmış bilgi" sayısı otomatik ölçülmez. Rapor test veritabanının satır artışını ayrıca yazar; doğrulama editör işidir.

## 100 görev sınavı

22. saatte başlar. Otomatik koşabilen bölüm, eski sınavın 41–60 numaralı görevleridir: aynı betik ve aynı görev yapılandırması kullanılır, ilgili yayın, bulgu ve tam metin sayıları eski ham sonuçlarla yan yana yazılır. Öteki 80 görevin eski değerlendirmesi kanıt incelemesiyle yapılmıştı ve otomatik koşucusu yoktur. Bu görevler "ölçülemedi" sayılır, başarılı sayılmaz. Eski yöntemle 100 üzerinden puan, ölçümlerin kanıt incelemesinden sonra verilir; yürütücü puan uydurmaz.

## Sınırlar

- Test boyunca olağan döngü durur. Sunucu paketi güncellenmediği için server-sync eski paketi okur, sağlık kontrolü "sunucu çalışması eski" uyarısı açabilir. Bu beklenen bir durumdur.
- Raporların GitHub'a gelmesi Actions zamanlayıcısına bağlıdır. Zamanlayıcı atlarsa raporlar sunucuda birikir ve sonraki çalışmada hepsi birlikte gelir.
