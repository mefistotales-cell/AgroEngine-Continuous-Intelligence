# Kaynak envanteri (Aşama 1)

Kontrol tarihi: 2026-12-09 (Europe/Istanbul). Makine okunur karşılığı: `config/source_inventory.json`, şeması `config/schemas/source_inventory.schema.json`. Bu dosya o yapılandırmadan `scripts/source_inventory_render.py` ile üretilir; elle düzenlenmez.

Kapsam: iklim, su, toprak, hayvancılık ve dünya tarım teknolojileri katmanlarını genişletme talimatının (9 Aralık 2026) birinci aşaması. Bu belge yalnızca kaynak gerçeklerini kaydeder. Kök neden, çözüm, kaynak karşılaştırması, sıralama ve karar içermez; editör bunları en sona bıraktı. Okunamayan her alan 'doğrulanamadı' diye yazıldı; hiçbir lisans, sayı ya da tarih uydurulmadı. Yalnızca kaynağın kendi sayfasında okunanlar kanıt sayıldı; arama özetinden gelen bilgi 'kısmen doğrulandı' ya da 'doğrulanamadı' olarak işaretli.

Ücretli hizmetler kapsam dışı: kısmen ücretli kaynaklarda yalnızca ücretsiz kısım sayıldı, ücretli kısım `kapsam_disi` alanında yazılı. robots.txt yalnızca düz GET ile okundu (RFC 9309, depodaki `app/robots_gate.py` kuralları); iç ya da belgelenmemiş uç noktalar yoklanmadı, TLS doğrulaması kapatılmadı.

## Özet

Değerlendirilen kaynak sayısı: **43**.

### Ana katmana göre kaynak sayısı

| Katman | Kaynak sayısı | Katmanı ikincil olarak da içeren |
|---|---|---|
| İklim | 12 | 12 |
| Su | 2 | 3 |
| Toprak | 1 | 3 |
| Hayvancılık | 8 | 11 |
| Teknoloji | 1 | 1 |
| Bilim | 13 | 15 |
| Ekonomi | 4 | 9 |
| Bitkisel üretim | 2 | 8 |

(Son sütun kaynağın katman listesinde ana ya da ikincil olarak geçtiği sayıdır; bir kaynak birden çok katmanda sayılabilir.)

### Önceliğe göre

- Öncelik 1: 8 kaynak
- Öncelik 2: 11 kaynak
- Öncelik 3: 24 kaynak

### Katalogdaki durum

| Durum | Sayı | Anlamı |
|---|---|---|
| mükerrer | 4 | Depoda kaydı ve çalışan kullanımı var; bu envanter yalnızca erişim ve lisans gerçeklerini ekler |
| genişlet | 24 | Depoda kayıt var (çoğu yalnızca ana sayfa ya da haber akışı düzeyinde); veri düzeyinde yeni bilgi eklendi |
| yeni | 15 | Depoda kaydı yok |

### robots.txt ve erişim

| Durum | Sayı |
|---|---|
| serbest | 19 |
| kısmen yasak | 8 |
| robots.txt yok (4xx) | 4 |
| engelli | 9 |
| erişilemedi | 3 |

Bilgi Eksiklikleri Atlası listesine giren kaynak sayısı: **24** (aşağıda). Bunlardan robots nedeniyle engelli ya da erişilemeyen: **12**.

## İklim, hayvancılık ve teknoloji katmanlarında erişim dökümü

Yalnızca erişim yöntemi gerçekleri; sıralama ya da öneri değildir. Ücretli bileşenler dışarıda bırakılmıştır.

### İklim

| Kaynak | Öncelik | API | Biçimler | Ücret | robots.txt | Atlas |
|---|---|---|---|---|---|---|
| Copernicus AgERA5: yeniden analizden türetilmiş tarımsal meteoroloji göstergeleri | 1 | evet | NetCDF-4 | ücretsiz, hesap ya da anahtarla | kısmen yasak | hayır |
| NASA POWER (Prediction Of Worldwide Energy Resources) | 1 | evet | JSON, CSV, NetCDF, ASCII | ücretsiz | kısmen yasak | evet |
| Meteoroloji Genel Müdürlüğü (MGM): resmî iklim istatistikleri ve MEVBİS | 2 | doğrulanamadı | HTML tablo, PDF | kısmen ücretli | serbest | evet |
| CHIRPS v3 (uydu ve yağış istasyonu birleşik yağış verisi) | 3 | doğrulanamadı | GeoTIFF, NetCDF, BIL, COG | ücretsiz | engelli | evet |
| FAO CLIMWAT 2.0 | 3 | hayır | Windows kurulum dosyası | ücretsiz | serbest | evet |
| ECA&D günlük istasyon verisi | 3 | doğrulanamadı | doğrulanamadı | ücretsiz | robots.txt yok (4xx) | evet |
| ERA5-Land günlük istatistik (toprak nemi, toprak sıcaklığı, kabuk sıcaklığı) | 3 | evet | NetCDF | ücretsiz, hesap ya da anahtarla | kısmen yasak | hayır |
| Meteostat günlük istasyon dökümü | 3 | evet | CSV, gzip | ücretsiz | serbest | evet |
| MODIS/Terra MOD11A1 sürüm 6.1 günlük yer yüzeyi sıcaklığı | 3 | evet | HDF | ücretsiz | kısmen yasak | evet |
| OGIMET günlük SYNOP özetleri | 3 | hayır | HTML | ücretsiz | engelli | evet |
| TARBİL (Tarımsal İzleme ve Bilgi Sistemi) | 3 | doğrulanamadı | doğrulanamadı | ücretsiz | engelli | evet |
| WMO OSCAR/Surface istasyon kataloğu | 3 | doğrulanamadı | HTML | ücretsiz | engelli | evet |
### Hayvancılık

| Kaynak | Öncelik | API | Biçimler | Ücret | robots.txt | Atlas |
|---|---|---|---|---|---|---|
| FAO AGRIS (Uluslararası Tarım Bilimi ve Teknolojisi Bilgi Sistemi) | 1 | doğrulanamadı | ZIP, XML, AGRIS AP, RDF | ücretsiz | engelli | evet |
| FAOSTAT | 1 | evet | ZIP/CSV (normalleştirilmiş toplu dosya), JSON (API) | ücretsiz | serbest | hayır |
| Feedipedia: hayvan yemi kaynakları bilgi sistemi | 1 | doğrulanamadı | HTML | ücretsiz | serbest | hayır |
| ILRI (Uluslararası Hayvancılık Araştırma Enstitüsü) veri portalı ve çıktıları | 1 | evet | CSV, STATA, SPSS, XML, JSON, SQL, ZIP, PDF | ücretsiz | serbest | hayır |
| Et ve Süt Kurumu (ESK): fiyat listeleri ve raporlar | 2 | doğrulanamadı | HTML | ücretsiz | serbest | hayır |
| TÜİK (Türkiye İstatistik Kurumu): Veri Portalı, SDMX servisi, bülten ve bölgesel tablolar | 2 | evet | Excel, CSV, SDMX-CSV, PDF | kısmen ücretli | serbest | hayır |
| TÜRKİYEM-BİR karma yem istatistikleri ve sektör raporları | 2 | doğrulanamadı | PDF | ücretsiz | serbest | evet |
| Ulusal Süt Konseyi (USK) istatistikleri ve raporları | 2 | doğrulanamadı | HTML, PDF | ücretsiz | serbest | evet |
| FAO GLEAM (Küresel Hayvancılık Çevresel Değerlendirme Modeli) araçları ve verisi | 3 | doğrulanamadı | Etkileşimli panolar, R paketi | ücretsiz | serbest | hayır |
| FAO Gridded Livestock of the World (GLW4), 2020, 10 km | 3 | doğrulanamadı | GeoTIFF, WMTS | ücretsiz | serbest | hayır |
| WOAH WAHIS (Dünya Hayvan Sağlığı Bilgi Sistemi) | 3 | doğrulanamadı | Arayüzden dışa aktarma (biçimler doğrulanamadı) | ücretsiz | serbest | evet |
### Teknoloji

| Kaynak | Öncelik | API | Biçimler | Ücret | robots.txt | Atlas |
|---|---|---|---|---|---|---|
| CORDIS (AB Araştırma Sonuçları) | 1 | evet | CSV, JSON, XML, XLSX, RDF (SPARQL) | ücretsiz | kısmen yasak | hayır |
Not (boşluk): bu envanterde teknolojinin maliyetini, verim etkisini ya da başarısızlık örneklerini doğrudan veren açık bir kaynak yok. CORDIS AB hibe proje kaydıdır; OpenAlex, Crossref, AGRIS, DergiPark ve CGSpace bibliyografik künye sağlar ve bilim katmanında sayılmıştır. Ticari iddialar bağımsız kanıt sayılmaz.

## Kaynak ayrıntıları

### 1. Birinci öncelik (editör, 9 Aralık 2026 10:08)

#### NASA POWER (Prediction Of Worldwide Energy Resources) (`nasa-power`)

- **Kurum:** NASA Langley Araştırma Merkezi
- **Öncelik:** 1
- **Katman:** İklim, Bitkisel üretim (ana katman: İklim)
- **Adres:** https://power.larc.nasa.gov/; erişim: https://power.larc.nasa.gov/docs/services/api/
- **Erişim yöntemi:** REST API (günlük, aylık vb. zamansal uçlar; nokta ve bölge istekleri). Okunan belgede anahtar ya da hesap şartı geçmiyor; HTTP 429 sınırı var. Web arayüzü olarak Data Access Viewer sunuluyor.
- **Destek:** API: evet; RSS: doğrulanamadı; HTML: evet; PDF: doğrulanamadı
- **Biçimler:** JSON, CSV, NetCDF, ASCII
- **Lisans:** Okunan sayfalarda açık bir lisans metni bulunmadı. Başvuru kılavuzu, veri ürünü kullanılan yayınlarda NASA POWER ve sürüm numarasıyla erişim tarihinin belirtilmesini istiyor; ana sayfa verileri ücretsiz diye tanımlıyor. [kısmen doğrulandı]
- **Veri kökeni:** Meteoroloji parametreleri NASA GMAO MERRA-2 model verisinden; güneş parametreleri GEWEX SRB R4-IP (1984–2000), CERES SYN1deg (2001'den yakın gerçek zamana) ve CERES FLASHFlux (yaklaşık 7 gün gecikmeli) arşivlerinden türetiliyor. İstasyon ölçümü değil.
- **Güvenilirlik türü:** model. Yeniden analiz ve uydu türevi karışımı; istasyon ölçümü ayrı tutulmalı.
- **Güncelleme sıklığı:** Günlük veri 1981/01/01'den yakın gerçek zamana kadar (Daily API sayfası). Aylık meteoroloji verisi 'bir önceki yıla kadar' (Monthly API sayfası).
- **Coğrafi kapsam:** Küresel; bölgesel günlük istekler 0,5° x 0,5° ızgarada; parametreler kendi kaynak çözünürlüğünde.
- **Tarihsel kapsam:** Günlük 1981'den; aylık güneş verisi 1984'ten (GEWEX SRB).
- **robots.txt:** kısmen yasak (power.larc.nasa.gov). robots.txt okundu: kök ve /api/pages/ serbest, ancak 'Disallow: /api/'. Günlük veri API'si (/api/temporal/daily/point) bu yolda olduğu için depodaki robots kapısı çekime izin vermez. Önceki kayıttaki 'kök yol serbest' ifadesi yalnızca kök yolu kapsıyordu; düzeltildi.
- **Ücret:** ücretsiz
- **Katalogdaki durum:** genişlet: `cause_sources:nasa-power`
- **Boşluk atlası:** evet: Günlük veri API'si robots.txt ile yasak (/api/); lisanslı API kararı yalnız AgERA5 için verildi. Editör kararı bekleniyor; bağlayıcı kodu hazır ama kapalı (app.iklim_katmani.power_fetch → RobotsBlocked). Hiçbir NASA POWER isteği gönderilmedi.
- **Doğrulama:** kısmen doğrulandı (2026-12-09)
- **Okunan sayfalar:** https://power.larc.nasa.gov/docs/services/api/; https://power.larc.nasa.gov/docs/services/api/temporal/daily/; https://power.larc.nasa.gov/docs/services/api/temporal/monthly/; https://power.larc.nasa.gov/docs/referencing/; https://power.larc.nasa.gov/
- **Aktivasyon:** bekliyor. Bağlayıcı: app.iklim_katmani. Ortak anahtarlar: il, yil, ay, tur. editör onayı bekliyor (robots /api/ yasağı); AgERA5 aynı il ve yıl anahtarlarıyla birincil iklim akışı olarak çekildi.
- **Not:** Depodaki kayıt (cause_sources) kapsamı 'belgede; uç nokta bu kayıtta sabit değil' diye bırakmıştı; burada zamansal kapsam ve kaynaklar belge sayfalarından doğrulandı. Resmî bir lisans cümlesi bulunamadığı için lisans alanı kısmen doğrulandı sayıldı.

#### Copernicus AgERA5: yeniden analizden türetilmiş tarımsal meteoroloji göstergeleri (`copernicus-agera5`)

- **Kurum:** Copernicus İklim Değişikliği Servisi (C3S) / ECMWF, İklim Veri Deposu (CDS)
- **Öncelik:** 1
- **Katman:** İklim, Bitkisel üretim (ana katman: İklim)
- **Adres:** https://cds.climate.copernicus.eu/datasets/sis-agrometeorological-indicators; erişim: https://cds.climate.copernicus.eu/how-to-api
- **Erişim yöntemi:** CDS API (cdsapi istemcisi, kişisel erişim anahtarıyla) ve web indirme formu. Veri kümesinin kullanım şartları indirmeden önce sayfadan elle kabul edilmeli (CDS yardım sayfası).
- **Destek:** API: evet; RSS: doğrulanamadı; HTML: evet; PDF: doğrulanamadı
- **Biçimler:** NetCDF-4
- **Lisans:** CC-BY lisansı (CDS 'CC-BY licence (rev. 1)' sayfası; veri kümesi sayfası lisansı CC-BY olarak gösteriyor). [doğrulandı]
- **Veri kökeni:** ECMWF ERA5 saatlik yüzey verisinden günlük (yerel saat dilimi) toplulaştırma; HRES ile eğitilmiş regresyonla 0,1° ızgaraya düzeltme. Copernicus İklim Değişikliği Servisi adına üretilmiş.
- **Güvenilirlik türü:** model. Yeniden analiz türevi. Yağış ve kar değişkenleri yalnızca en yakın komşu ile ölçek küçültülmüş; etkin çözünürlük ERA5'in 0,25° çözünürlüğü (kalite sayfası). Belirsizlik tahmini sağlanmıyor.
- **Güncelleme sıklığı:** Günlük (veri kümesi sayfası); kalite sayfasına göre yaklaşık 8 gün gecikmeli. Sürüm 2.0 güncelleniyor; 1.1 sürümü güncellenmiyor ve kaldırılacak (sayfa duyurusu, 16 Haziran 2026).
- **Coğrafi kapsam:** Küresel, 0,1° x 0,1° düzenli enlem-boylam ızgarası.
- **Tarihsel kapsam:** 1979'dan günümüze.
- **robots.txt:** kısmen yasak (cds.climate.copernicus.eu). robots.txt okundu: kök serbest, ancak /api/ yolu (Allow: /api/pages/ dışında) yasak.
- **Ücret:** ücretsiz, hesap ya da anahtarla
- **Katalogdaki durum:** yeni
- **İlgili depo kayıtları:** `cause_sources:copernicus-era5-land`, `global_sources:Copernicus`
- **Boşluk atlası:** hayır
- **Doğrulama:** doğrulandı (2026-12-09)
- **Okunan sayfalar:** https://cds.climate.copernicus.eu/datasets/sis-agrometeorological-indicators; https://cds.climate.copernicus.eu/datasets/sis-agrometeorological-indicators?tab=quality_assurance_tab; https://cds.climate.copernicus.eu/licences/cc-by; https://cds.climate.copernicus.eu/how-to-api
- **Editör kararı:** hesap açık; veri seti lisansı kabul edilmiş (istekler 403 vermeden tamamlandı). editör kararı 2026-12-09 11:11: robots /api/ tarayıcılar içindir, lisanslı API kullanımı onaylandı. Resmî cdsapi istemcisiyle yıllık parçalarla çekildi; hesap kimlik bilgisi depoya konmadı. (editör iletisi t1219u, 2026-12-09) Durum: aktif.
- **Aktivasyon:** aktif: son başarılı çekim 2026-12-09. Bağlayıcı: app.iklim_katmani. Ortak anahtarlar: il, yil, ay, tur. 81 il × 2015–2025 günlük 7 değişken ve il × yıl 14 gösterge (12 tanesi kayıt sayılır) ve il × ay aylık tablo; model/yeniden analiz türevi, ölçüm değil. Çıktı datasets/iklim/. Zamanlanmış çalışma yok (ayrı onay).
- **Not:** Depoda aynı yayıncının ERA5-Land aylık ortalamaları (copernicus-era5-land) kayıtlı; AgERA5 ayrı bir veri kümesi olduğundan yeni sayıldı. Hesap kimlik bilgisi bu envanterde tutulmaz.

#### FAOSTAT (`faostat`)

- **Kurum:** FAO (Birleşmiş Milletler Gıda ve Tarım Örgütü)
- **Öncelik:** 1
- **Katman:** Bitkisel üretim, Hayvancılık, Ekonomi (ana katman: Bitkisel üretim)
- **Adres:** https://www.fao.org/faostat/; erişim: https://www.fao.org/faostat/en/docs/redoc-static.html
- **Erişim yöntemi:** Toplu indirme dosyaları (bulks-faostat.fao.org altında ZIP/CSV) ve OpenAPI belgeli API (faostatservices.fao.org). API belgesi 'bearerAuth' yetkilendirmesi gösteriyor; depodaki toplayıcı yalnızca toplu dosyayı kullanıyor.
- **Destek:** API: evet; RSS: doğrulanamadı; HTML: evet; PDF: doğrulanamadı
- **Biçimler:** ZIP/CSV (normalleştirilmiş toplu dosya), JSON (API)
- **Lisans:** FAO İstatistik Veri Tabanı Kullanım Şartları: aksi belirtilmedikçe CC BY 4.0. Üçüncü taraf verisi aynı koşullarda olmayabilir; FAO'nun verdiği atıf biçimi zorunlu; veri, ticari bir işletmeyi veya ürünü tanıtmak için ve FAO onayı izlenimi verecek biçimde kullanılamaz. [doğrulandı]
- **Veri kökeni:** FAO'nun derlediği ülke düzeyi istatistikler. Depodaki kayda göre Türkiye serileri için köken TÜİK'tir (cause_sources: origin_id=tuik); bu yüzden bağımsız kaynak sayılmaz.
- **Güvenilirlik türü:** resmî istatistik. Ulusal kaynaktan aktarma; Türkiye için TÜİK ile aynı kökenli.
- **Güncelleme sıklığı:** doğrulanamadı
- **Coğrafi kapsam:** Ülke düzeyi (il düzeyi yok); kapsam sayfası JavaScript gerektirdiği için ayrıntı okunamadı.
- **Tarihsel kapsam:** doğrulanamadı
- **robots.txt:** serbest (www.fao.org; bulks-faostat.fao.org). www.fao.org robots.txt okundu, kök serbest. bulks-faostat.fao.org robots.txt 403 döndürdü (4xx: kural yok sayılır).
- **Ücret:** ücretsiz
- **Katalogdaki durum:** mükerrer: `global_sources:FAOSTAT`, `cause_sources:faostat`, `kod:app/open_data.py`, `kod:app/hayvancilik.py`
- **Boşluk atlası:** hayır
- **Doğrulama:** kısmen doğrulandı (2026-12-09)
- **Okunan sayfalar:** https://www.fao.org/contact-us/terms/db-terms-of-use/en; https://www.fao.org/faostat/en/docs/redoc-static.html
- **Not:** Mükerrer: toplu dosya adresi depoda tanımlı (app/open_data.py: FAO_BULK, Production_Crops_Livestock). Bu çalışmada eklenen yeni bilgi yalnızca lisans ve API yetkilendirme gerçekleri. Kapsam sayfası okunamadığı için güncelleme sıklığı ve tarihsel kapsam doğrulanamadı. 9 Aralık 2026 hayvancılık dilimi: fenixservices.fao.org zaman aşımına düştü, API kullanılmadı. faostatservices veri yolu 404 verdi. Kayıtlar bulks-faostat toplu dosyalarından türetildi.

#### Feedipedia: hayvan yemi kaynakları bilgi sistemi (`feedipedia`)

- **Kurum:** INRAE, CIRAD, AFZ ve FAO ortak projesi
- **Öncelik:** 1
- **Katman:** Hayvancılık (ana katman: Hayvancılık)
- **Adres:** https://www.feedipedia.org/; erişim: https://www.feedipedia.org/content/feed-databases
- **Erişim yöntemi:** Web sayfaları (yem veri sayfaları, bileşim tabloları, kaynakçalar). Okunan sayfalarda API, RSS ya da toplu indirme belirtilmiyor.
- **Destek:** API: doğrulanamadı; RSS: doğrulanamadı; HTML: evet; PDF: doğrulanamadı
- **Biçimler:** HTML
- **Lisans:** Telif sayfası: INRAE, CIRAD, AFZ ve FAO yayınların çoğaltılmasını ve yayılmasını teşvik ediyor; alıntılar özel çalışma, araştırma ve öğretim için ya da sınırlı dolaşımlı ticari olmayan belgelerde, INRAE, CIRAD, AFZ ve FAO kaynak ve telif sahibi olarak gösterilerek kullanılabilir. Çeviri, uyarlama, yeniden satış ve ticari kullanım hakları için AFZ'ye başvurulur. Açık (Creative Commons) lisans değil. [doğrulandı]
- **Veri kökeni:** Bilimsel literatürden derlenmiş yem veri sayfaları (hakkında sayfası yaklaşık 1400 yem kaynağı diyor); kurumsal derleme.
- **Güvenilirlik türü:** kurumsal derleme. Sayfa başına kaynakça var; bağımsız ölçüm verisi değil.
- **Güncelleme sıklığı:** doğrulanamadı
- **Coğrafi kapsam:** Dünya geneli yemler; Türkiye'ye özgü kayıt sayısı doğrulanamadı.
- **Tarihsel kapsam:** doğrulanamadı
- **robots.txt:** serbest (www.feedipedia.org). robots.txt okundu; Crawl-delay: 10 saniye; kök yol serbest. Yönetim ve betik dizinleri yasak.
- **Ücret:** ücretsiz
- **Katalogdaki durum:** genişlet: `global_sources:Feedipedia`, `source_candidates:Feedipedia`
- **Boşluk atlası:** hayır
- **Doğrulama:** doğrulandı (2026-12-09)
- **Okunan sayfalar:** https://www.feedipedia.org/content/copyright; https://www.feedipedia.org/content/about-feedipedia; https://www.feedipedia.org/content/feed-databases
- **Editör kararı:** AgroEngine'in Feedipedia kullanımı ticari değildir (editör, Mustafa, 9 Aralık 2026 10:30). robots.txt'deki Crawl-delay: 10 saniye kuralına uyulur. (editör iletisi t1205u, 2026-12-09)
- **Not:** Depodaki iki kayıt yalnızca ana sayfa ve haber akışı düzeyinde. Telif şartı ticari olmayan kullanımı kapsıyor; sitenin içeriğini toplu yeniden dağıtmak için AFZ izni gerektiği sayfada yazıyor (editörün 9 Aralık 2026 10:30 kararı: kullanım ticari olmayan).

#### ILRI (Uluslararası Hayvancılık Araştırma Enstitüsü) veri portalı ve çıktıları (`ilri`)

- **Kurum:** ILRI / CGIAR
- **Öncelik:** 1
- **Katman:** Hayvancılık, Bilim (ana katman: Hayvancılık)
- **Adres:** https://www.ilri.org/; erişim: https://data.ilri.org/portal/
- **Erişim yöntemi:** ILRI Veri Portalı (CKAN tabanlı; kayıt sayfası 'API Docs' bağlantısı gösteriyor). Yayınlar için CGSpace (OAI-PMH ve REST API). Veri dosyalarının bir kısmı genel erişime açık, bir kısmı kayıtlı kullanıcıya ya da istek üzerine veriliyor.
- **Destek:** API: evet; RSS: doğrulanamadı; HTML: evet; PDF: evet
- **Biçimler:** CSV, STATA, SPSS, XML, JSON, SQL, ZIP, PDF
- **Lisans:** ILRI bilgi ürünlerini Creative Commons lisanslarıyla açtığını belirtiyor (ILRI haberi, 23 Ekim 2025). Veri kümesi bazında erişim koşulu değişiyor; veri kümesi lisansları tek tek okunmadı. [kısmen doğrulandı]
- **Veri kökeni:** ILRI ve CGIAR araştırma programı çıktıları; kişisel bilgiler çıkarılmış saha ve anket verisi. Kurumsal araştırma verisi.
- **Güvenilirlik türü:** kurumsal derleme. Kayıt bazında araştırma tasarımı farklı; tek bir güvenilirlik düzeyi verilemez.
- **Güncelleme sıklığı:** doğrulanamadı
- **Coğrafi kapsam:** Portal listesinde görülen örnekler Kenya, Tanzanya ve Vietnam; Türkiye kaydı doğrulanamadı.
- **Tarihsel kapsam:** doğrulanamadı
- **robots.txt:** serbest (www.ilri.org; data.ilri.org). www.ilri.org robots.txt okundu, kök serbest. data.ilri.org robots.txt 404 (kural yok sayılır).
- **Ücret:** ücretsiz
- **Katalogdaki durum:** genişlet: `global_sources:ILRI`
- **Boşluk atlası:** hayır
- **Doğrulama:** kısmen doğrulandı (2026-12-09)
- **Okunan sayfalar:** https://data.ilri.org/; https://data.ilri.org/portal/; https://data.ilri.org/portal/dataset?organization=ilri; https://www.ilri.org/news/who-owns-our-knowledge-ilris-commitment-open-access-livestock-research-development; https://cgspace.cgiar.org/info/about
- **Not:** Depodaki kayıt (global_sources) 'no_feed_discovered' durumunda ve yalnızca haber akışı arıyor; veri portalı ve CGSpace yolu yeni bilgi. Haber bağlantısı arama sonucundan alındı; sayfa metni bu çalışmada doğrudan okunmadı.

#### FAO AGRIS (Uluslararası Tarım Bilimi ve Teknolojisi Bilgi Sistemi) (`agris`)

- **Kurum:** FAO
- **Öncelik:** 1
- **Katman:** Bilim, Toprak, Hayvancılık (ana katman: Bilim)
- **Adres:** https://agris.fao.org/; erişim: https://www.fao.org/agris/download
- **Erişim yöntemi:** AGRIS Açık Veri Seti (ODS): agris.fao.org/agris_ods/ adresinden zip/XML toplu indirme (AGRIS AP ve RDF biçimleri). Web arama arayüzü. Resmî bir API belgesi bulunamadı.
- **Destek:** API: doğrulanamadı; RSS: doğrulanamadı; HTML: evet; PDF: doğrulanamadı
- **Biçimler:** ZIP, XML, AGRIS AP, RDF
- **Lisans:** Kaynak sayfaları çelişiyor: indirme sayfası ODS için CC BY 3.0 IGO, ODS sayfası ve 30 Temmuz 2024 duyurusu CC BY 4.0 diyor. Kesin lisans doğrulanamadı; kullanım öncesi AGRIS'e (copyright@fao.org) sorulmalı. Ayrıca 'Kabul edilebilir kullanım politikası' var. [kısmen doğrulandı]
- **Veri kökeni:** Dünya genelinden veri sağlayıcıların bibliyografik kayıtları (ana sayfa, 9 Aralık 2026: 16.091.319 kayıt, 2109 veri sağlayıcı, 235 dil, 168 ülke). ODS bu kayıtların yaklaşık yarısı (ODS sayfası). Kayıtlar künyedir; bulgu doğrulaması içermez.
- **Güvenilirlik türü:** bibliyografik künye. Künye ve tam metin bağlantısı; kayıt başına kalite denetimi doğrulanamadı.
- **Güncelleme sıklığı:** doğrulanamadı
- **Coğrafi kapsam:** Küresel; 168 ülke (ana sayfa).
- **Tarihsel kapsam:** Ağ 1974'ten beri çalışıyor (ana sayfa); kayıt yılı aralığı doğrulanamadı.
- **robots.txt:** engelli (agris.fao.org). robots.txt iki 'User-agent: *' bloğu içeriyor: 'Disallow: /' ve ayrıca /search/*/records/, /search/*?fields=*, /search/*?query=*, /sitemaps/ için Allow. RFC 9309 birleştirmesiyle yalnızca bu Allow yolları açık olur; depodaki kapı (urllib robotparser) ise bloğu sırayla okuyup tümünü yasak sayıyor. /agris_ods/ yolu Allow listesinde yok.
- **Ücret:** ücretsiz
- **Katalogdaki durum:** genişlet: `source_candidates:FAO AGRIS`
- **Boşluk atlası:** evet: ODS indirme yolu (agris.fao.org/agris_ods/) robots.txt tarafından izinli yollar arasında değil; depodaki robots kapısı tüm siteyi yasak sayıyor. Bu çalışmada indirme yapılmadı. Çözüm yolu: AGRIS ile yazılı izin ya da başka bir toplu veri kanalı.
- **Doğrulama:** kısmen doğrulandı (2026-12-09)
- **Okunan sayfalar:** https://agris.fao.org/; https://www.fao.org/agris/download; https://www.fao.org/agris/services; https://www.fao.org/agris/agris-ods; https://www.fao.org/agris/news/fao-releases-agris-open-data-set-enhance-global-access-agricultural-knowledge
- **Not:** Lisans çelişkisi editör kararı gerektirir. Sayılar kaynağın ana sayfasından o günkü değerdir.

#### CORDIS (AB Araştırma Sonuçları) (`cordis`)

- **Kurum:** Avrupa Birliği Yayın Ofisi
- **Öncelik:** 1
- **Katman:** Teknoloji, Bilim (ana katman: Teknoloji)
- **Adres:** https://cordis.europa.eu/; erişim: https://cordis.europa.eu/about/services
- **Erişim yöntemi:** data.europa.eu üzerinden toplu indirme (Horizon Europe, Horizon 2020 ve FP7 proje veri kümeleri; aylık), SPARQL uç noktası (bağlantılı açık veri), RSS akışları, arama sonuçlarının XML/CSV/JSON dışa aktarımı. Tam veri çıkarımı kaydı ve bildirimler için EU Login hesabı gerekiyor.
- **Destek:** API: evet; RSS: evet; HTML: evet; PDF: doğrulanamadı
- **Biçimler:** CSV, JSON, XML, XLSX, RDF (SPARQL)
- **Lisans:** CORDIS yasal bildirimi: aksi belirtilmedikçe AB'ye ait editoryal içerik CC BY 4.0 ile yeniden kullanılabilir (atıf ve değişikliklerin belirtilmesi şartıyla). Hibe alıcılarının sağladığı materyal hibe koşullarına tabi; AB'ye ait olmayan üçüncü taraf içerik için ayrıca izin gerekebilir. [doğrulandı]
- **Veri kökeni:** Avrupa Komisyonu fonlu araştırma projelerinin resmî kayıtları: katılımcı kuruluşlar, konu, çıktılar, yayınlar, özet raporlar. Proje beyanlarına dayanır.
- **Güvenilirlik türü:** kurumsal derleme. Resmî hibe kaydı; teknolojinin etkisi ya da bağımsız kanıtı değildir.
- **Güncelleme sıklığı:** Veri kümeleri aylık üretiliyor; canlı site ile veri kümesi arasında tutarsızlık olabilir (data.europa.eu sayfası).
- **Coğrafi kapsam:** AB fonlu projeler (data.europa.eu: mekânsal kaynak Avrupa); katılımcılar dünya geneli olabilir.
- **Tarihsel kapsam:** Horizon Europe 2021–2027 (veri kümesi zamansal kapsamı 31 Aralık 2020 – 31 Aralık 2027); Horizon 2020 2014–2020; FP7 2007–2013 (CORDIS projeler sayfası).
- **robots.txt:** kısmen yasak (cordis.europa.eu; data.europa.eu). cordis.europa.eu robots.txt okundu: *format=xml, */result_*, /*/rcn/*.xml|pdf|rtf ve /*/id/*.xml|pdf|rtf yasak. data.europa.eu robots.txt okundu, kök serbest.
- **Ücret:** ücretsiz
- **Katalogdaki durum:** yeni
- **Boşluk atlası:** hayır
- **Doğrulama:** doğrulandı (2026-12-09)
- **Okunan sayfalar:** https://cordis.europa.eu/about/services; https://cordis.europa.eu/about/legal; https://cordis.europa.eu/projects; https://data.europa.eu/data/datasets/cordis-eu-research-projects-under-horizon-europe-2021-2027
- **Not:** Depoda hiçbir kayıt yok. Toplu veri data.europa.eu üzerinden alınırsa robots yasağı (format=xml) CORDIS sitesinin kendi bağlantılarına ilişkin kalır. Tarımla ilgili projeleri ayıklama yöntemi bu envanterin konusu değil.

#### CGIAR ve CGSpace deposu (`cgiar`)

- **Kurum:** CGIAR
- **Öncelik:** 1
- **Katman:** Bilim (ana katman: Bilim)
- **Adres:** https://www.cgiar.org/; erişim: https://cgspace.cgiar.org/info/about
- **Erişim yöntemi:** CGSpace (DSpace tabanlı): meta veriler OAI-PMH ve REST API ile açık (CGSpace hakkında sayfası). Sayfa, kullanıcı aracısı belirtilmesini, robots.txt kurallarına uyulmasını ve deneme için ayrı test sunucusunun (dspace7test.ilri.org) kullanılmasını istiyor.
- **Destek:** API: evet; RSS: doğrulanamadı; HTML: evet; PDF: evet
- **Biçimler:** Dublin Core (OAI-PMH), JSON (REST), PDF
- **Lisans:** CGIAR Açık ve FAIR Veri Varlıkları Politikası: veri varlıkları varsayılan olarak açık erişimli; CC0 ya da CC BY gibi izin veren lisans, tercih edilen CC BY 4.0 (politika belgesi arama özetinde; belge doğrudan okunmadı). Kayıt bazında lisans değişir. [kısmen doğrulandı]
- **Veri kökeni:** CGIAR merkezlerinin ve ortak girişimlerin yayınları, raporları, veri kümeleri ve araçları; bazı içerik başka platformlarda (CGSpace hakkında sayfası).
- **Güvenilirlik türü:** kurumsal derleme. Kayıt türü karışık (rapor, makale, veri kümesi, görsel); bağımsız doğrulama kayıt bazında yapılmalı.
- **Güncelleme sıklığı:** doğrulanamadı
- **Coğrafi kapsam:** Küresel; Türkiye'ye özgü kayıt sayısı doğrulanamadı.
- **Tarihsel kapsam:** Güncel ve tarihsel çıktılar; CGIAR araştırma programları 2011–2021 ve tarihsel arşiv (CGSpace hakkında sayfası).
- **robots.txt:** kısmen yasak (www.cgiar.org; cgspace.cgiar.org). www.cgiar.org robots.txt okundu, kök serbest. cgspace.cgiar.org robots.txt okundu: /search, /browse/*, /statistics vb. yasak; kök ve kayıt sayfaları yasak listesinde değil.
- **Ücret:** ücretsiz
- **Katalogdaki durum:** genişlet: `global_sources:CGIAR`, `source_candidates:CGIAR News`
- **Boşluk atlası:** hayır
- **Doğrulama:** kısmen doğrulandı (2026-12-09)
- **Okunan sayfalar:** https://cgspace.cgiar.org/info/about
- **Not:** Depoda CGIAR yalnızca haber akışı düzeyinde ve başka CGIAR merkezleri (CIMMYT, ICARDA, IRRI vb.) ayrı kayıtlı; CGSpace bunların çoğunu tek yerden tarayan bir depodur. CGSpace hakkında sayfasına göre ICRISAT ve IRRI depolarını şu an taşıyor, ICARDA, CIMMYT ve WorldFish için yalnızca seçili çıktılar var.

### 2. İkinci öncelik: Türkiye'nin kurumsal kaynakları

#### DergiPark (TÜBİTAK ULAKBİM akademik dergi platformu) (`dergipark`)

- **Kurum:** TÜBİTAK ULAKBİM
- **Öncelik:** 2
- **Katman:** Bilim (ana katman: Bilim)
- **Adres:** https://dergipark.org.tr/; erişim: https://dergipark.org.tr/tr/pub/page/dergipark-politikasi
- **Erişim yöntemi:** Makale sayfaları (HTML/PDF) ve OAI-PMH 2.0 uç noktası (https://dergipark.org.tr/api/public/oai/); Identify isteğine 2.0 sürümüyle yanıt geldi (9 Aralık 2026, 10:15 TSİ, tek istek). DergiPark politikası, açık erişim makale üst verilerinin belirlenmiş teknik protokollerle paylaşıldığını söylüyor.
- **Destek:** API: evet; RSS: doğrulanamadı; HTML: evet; PDF: evet
- **Biçimler:** OAI-PMH (XML), HTML, PDF
- **Lisans:** DergiPark politikası (sürüm 1.0, 5 Mayıs 2026) madde 4.3.6: her dergi tercih ettiği lisansı dergi sayfasında belirtmekle yükümlü; lisans dergiden dergiye değişir. [doğrulandı]
- **Veri kökeni:** Türkiye'deki hakemli akademik dergilerin makale künyeleri ve tam metinleri. Bibliyografik; bulgu doğrulaması içermez.
- **Güvenilirlik türü:** bibliyografik künye. Dergi ve makale bazında hakem süreci ve kalite farklıdır.
- **Güncelleme sıklığı:** doğrulanamadı
- **Coğrafi kapsam:** Türkiye'deki dergiler; makalenin ili makaleye göre.
- **Tarihsel kapsam:** doğrulanamadı
- **robots.txt:** kısmen yasak (dergipark.org.tr). robots.txt okundu: kök serbest; /api/ (OAI-PMH uç noktası dahil), /search, /tr/journal/ ve benzeri yollar genel kullanıcı aracıları için yasak.
- **Ücret:** ücretsiz
- **Katalogdaki durum:** genişlet: `cost_sources:dergipark`, `cause_sources:dergipark`, `cost_source_catalog:dergipark-maliyet-makaleleri`
- **Boşluk atlası:** evet: OAI-PMH toplu toplama yolu /api/public/oai/ robots.txt tarafından yasaklı (Disallow: /api/). Bu yolda yalnızca robots dosyası okunmadan önce tek bir Identify isteği gönderildi, başka istek yapılmadı. Toplu künye toplama için DergiPark'tan yazılı izin gerekir.
- **Doğrulama:** kısmen doğrulandı (2026-12-09)
- **Okunan sayfalar:** https://dergipark.org.tr/tr/pub/page/dergipark-politikasi; https://dergipark.org.tr/robots.txt
- **Not:** Depoda DergiPark arama biçiminde kayıtlı (arama sayfaları da robots'ta yasak). OAI-PMH yolu robots engeline takıldığı için kullanılabilirliği editör kararı ve kurum izni gerektirir.

#### Devlet Su İşleri (DSİ) (`dsi`)

- **Kurum:** DSİ Genel Müdürlüğü
- **Öncelik:** 2
- **Katman:** Su (ana katman: Su)
- **Adres:** https://www.dsi.gov.tr/
- **Erişim yöntemi:** doğrulanamadı
- **Destek:** API: doğrulanamadı; RSS: doğrulanamadı; HTML: doğrulanamadı; PDF: doğrulanamadı
- **Biçimler:** doğrulanamadı
- **Lisans:** doğrulanamadı [doğrulanamadı]
- **Veri kökeni:** doğrulanamadı
- **Güvenilirlik türü:** resmî ölçüm. Kurumun kendi ölçüm ve idari kayıtları olması beklenir; sayfa içeriği okunmadığı için doğrulanamadı.
- **Güncelleme sıklığı:** doğrulanamadı
- **Coğrafi kapsam:** doğrulanamadı
- **Tarihsel kapsam:** doğrulanamadı
- **robots.txt:** engelli (www.dsi.gov.tr; strateji.dsi.gov.tr). İki alan adının robots.txt dosyası düz GET ile okundu (www.dsi.gov.tr önceki turda, strateji.dsi.gov.tr 9 Aralık 2026 10:33). İkisinde de aynı yapı var: adı geçen arama botlarına (Googlebot, Applebot, Yandex, DuckDuckBot, Bingbot, Googlebot-Image, Googlebot-Video, Googlebot-News, Google-InspectionTool, WaybackMachine) 'Allow:/'; 'User-agent: *' için 'Disallow: /'. AgroEngineResearch bu adlarda geçmediği için '*' grubuna girer. Yol yol denetim (depodaki app/robots_gate.py ile): /, /sayfa/detay/759 (arama sonucunda 'Faaliyet Raporları' başlığı görülen yol), /Duyuru/Detay/17526 (strateji alt alan adı, faaliyet raporu duyurusu), /*.pdf ve /dokuman/ yollarının hepsi AgroEngineResearch için yasak; Googlebot için serbest. Bu alan adlarında robots.txt'nin izin verdiği belge yolu yok. Bu yollara robots denetiminden sonra hiçbir istek gönderilmedi.
- **Ücret:** ücretsiz
- **Katalogdaki durum:** genişlet: `source_candidates:DSİ`
- **Boşluk atlası:** evet: robots.txt genel kullanıcı aracılarına iki DSİ alan adında da tüm siteyi yasaklıyor; izinli belge yolu bulunamadı, sayfa içeriği okunmadı. Bilgi edinme başvurusu editör kararıyla kullanılmayacak. Alternatif açık kaynak eşlemesi eklendi; bu eşlemedeki kaynakların ilgili göstergeyi gerçekten içerdiği bu çalışmada doğrulanmadı.
- **Doğrulama:** doğrulanamadı (2026-12-09)
- **Okunan sayfalar:** yok (yalnızca robots.txt ya da arama özeti)
- **Editör kararı:** DSİ için bilgi edinme başvurusu yapılmayacak; süreç yavaş ilerliyor (editör, 9 Aralık 2026). Başvuru taslağı hazırlanmadı. (editör iletisi t1207u, 2026-12-09)
- **Erişim durumu:** kısmen alternatif kaynakla karşılanıyor
- **Not:** Yalnızca robots.txt dosyaları okundu. Arama sonuçlarında DSİ sayfalarının varlığı görüldü ancak içerikleri okunmadı ve bu envantere yazılmadı.

Alternatif açık kaynak eşlemesi (bilgi edinme başvurusu yok; köken türü ayrı tutulur):

| Gösterge | Alternatif kaynak | Köken türü | robots.txt | Durum |
|---|---|---|---|---|
| Sulama oranı ve sulanan alan (resmî istatistik) | TÜİK su/sulama istatistikleri (`tuik`) | resmî istatistik | serbest | doğrulanamadı: TÜİK'in su ve sulama tablolarının varlığı ve kırılımı bu çalışmada TÜİK sayfasından okunmadı. Depodaki gösterge kataloğunda (config/indicators.json) 'Sulama oranı' için Türkiye kaynağı olarak TÜİK yazılı. |
| Ülke düzeyi su kaynakları, su kullanımı ve tarımsal su yönetimi | FAO AQUASTAT (`aquastat`) | kurumsal derleme | serbest | katalog açıklaması 'by country' diyor; ülke bildirimlerine dayanan derleme. Lisans kaydı CC BY-NC-SA 4.0 (ticari olmayan); editör sorusu açık. |
| Yağış ve toprak nemi (iklim girdisi; sulama ihtiyacının doğrudan ölçüsü değil) | NASA POWER (`nasa-power`) | model | serbest | yöntem sayfasında IMERG yağış (0,1°, 1998'den) ve SMAP L4 toprak nemi (~0,09°, 31 Mart 2015'ten) kaynak olarak listeleniyor. Buharlaşma-terleme (ET) parametresi okunan sayfalarda görülmedi, doğrulanamadı. Editör kararıyla şimdilik birincil iklim kaynağı. |
| Yağış (uydu ve istasyon birleşimi) | CHIRPS v3 (`chirps`) | uydu ve istasyon karması | engelli | indirme alan adı data.chc.ucsb.edu robots.txt 'Disallow: /'; editör kararıyla (2026-12-09) 1981–2025 günlük yağış indiriliyor, 81 il serisi scripts/chirps_il.py. |
| Buharlaşma-terleme (ET) ve kuraklık (uydu ürünleri) | FAO WaPOR (yalnızca robots.txt denetimi yapıldı; envanterde ayrı kayıt değil) | uydu tahmini | engelli | wapor.apps.fao.org robots.txt yerine HTML sayfası döndü; depo kuralı bunu tümü yasak sayar. İçerik okunmadı; ürün kapsamı doğrulanamadı. |

#### Et ve Süt Kurumu (ESK): fiyat listeleri ve raporlar (`esk`)

- **Kurum:** Et ve Süt Kurumu
- **Öncelik:** 2
- **Katman:** Hayvancılık, Ekonomi (ana katman: Hayvancılık)
- **Adres:** https://www.esk.gov.tr/; erişim: https://www.esk.gov.tr/tr/11009/Kirmizi-Et
- **Erişim yöntemi:** HTML sayfaları: Bilgi Bankası (Kırmızı Et), Fiyatlarımız (ithal besilik sığır satış, karkas geri alım ve hayvan satış fiyat listeleri), raporlar ve faaliyet raporları. API belgesi bulunamadı.
- **Destek:** API: doğrulanamadı; RSS: doğrulanamadı; HTML: evet; PDF: doğrulanamadı
- **Biçimler:** HTML
- **Lisans:** doğrulanamadı [doğrulanamadı]
- **Veri kökeni:** Kurumun kendi alım-satış fiyat listeleri ve raporları; kurum uygulaması olduğu için piyasa ortalaması değildir.
- **Güvenilirlik türü:** kurumsal derleme. Kamu kurumunun kendi uygulama fiyatı; piyasa istatistiği olarak kullanılması bu envanterin kararı değil.
- **Güncelleme sıklığı:** doğrulanamadı
- **Coğrafi kapsam:** Türkiye; kombina ve mağaza listesi sayfada var, il kırılımlı veri doğrulanamadı.
- **Tarihsel kapsam:** doğrulanamadı
- **robots.txt:** serbest (www.esk.gov.tr). robots.txt okundu; yalnızca iki yönerge dosyası yasak; kök serbest.
- **Ücret:** ücretsiz
- **Katalogdaki durum:** genişlet: `source_candidates:ESK`
- **Boşluk atlası:** hayır
- **Doğrulama:** kısmen doğrulandı (2026-12-09)
- **Okunan sayfalar:** https://www.esk.gov.tr/tr/11009/Kirmizi-Et
- **Not:** Yalnızca Kırmızı Et bilgi bankası sayfası okundu; fiyat listelerinin biçimi ve tarihsel kapsamı açılmadı.

#### Tarım ve Orman Bakanlığı İstatistik Bülteni sitesi (`istatistik-tarimorman`)

- **Kurum:** Tarım ve Orman Bakanlığı
- **Öncelik:** 2
- **Katman:** Ekonomi, Bitkisel üretim (ana katman: Ekonomi)
- **Adres:** https://istatistik.tarimorman.gov.tr/
- **Erişim yöntemi:** doğrulanamadı
- **Destek:** API: doğrulanamadı; RSS: doğrulanamadı; HTML: doğrulanamadı; PDF: doğrulanamadı
- **Biçimler:** doğrulanamadı
- **Lisans:** doğrulanamadı [doğrulanamadı]
- **Veri kökeni:** doğrulanamadı
- **Güvenilirlik türü:** resmî istatistik. Bakanlığın istatistik bültenleri; içerik okunmadığı için doğrulanamadı.
- **Güncelleme sıklığı:** doğrulanamadı
- **Coğrafi kapsam:** doğrulanamadı
- **Tarihsel kapsam:** doğrulanamadı
- **robots.txt:** engelli (istatistik.tarimorman.gov.tr). robots.txt okundu: yalnızca adı geçen bazı arama botlarına Allow: /, diğer tüm kullanıcı aracıları için 'Disallow: /'.
- **Ücret:** ücretsiz
- **Katalogdaki durum:** genişlet: `cost_sources:istatistik-tarimorman`, `cause_sources:bakanlik-bitkisel-uretim-2025`, `cause_sources:bakanlik-bulten-analitik-cerceve`
- **Boşluk atlası:** evet: robots.txt genel kullanıcı aracılarına tüm siteyi yasaklıyor. Depodaki iki cause_sources kaydı bu alan adındaki bülten sayfasına işaret ediyor.
- **Doğrulama:** doğrulanamadı (2026-12-09)
- **Okunan sayfalar:** yok (yalnızca robots.txt ya da arama özeti)
- **Not:** Yalnızca robots.txt okundu.

#### Meteoroloji Genel Müdürlüğü (MGM): resmî iklim istatistikleri ve MEVBİS (`mgm`)

- **Kurum:** Meteoroloji Genel Müdürlüğü
- **Öncelik:** 2
- **Katman:** İklim, Bitkisel üretim (ana katman: İklim)
- **Adres:** https://www.mgm.gov.tr/; erişim: https://mgm.gov.tr/veridegerlendirme/il-ve-ilceler-istatistik.aspx
- **Erişim yöntemi:** HTML sayfaları (il ve ilçe istatistikleri, il mevsim normalleri 1991–2020, yıllık iklim değerlendirmeleri PDF, kuraklık analizi). Ayrıntılı gözlem verisi MEVBİS (e-Devlet; veri bilgi sunum ve satış sistemi) ve bilgi edinme yoluyla; iklim projeksiyonları dilekçeyle. Genel bir açık API belgesi bulunamadı.
- **Destek:** API: doğrulanamadı; RSS: doğrulanamadı; HTML: evet; PDF: evet
- **Biçimler:** HTML tablo, PDF
- **Lisans:** Yasal uyarı sayfası bu çalışmada okunmadı; genel yeniden kullanım lisansı doğrulanamadı. İklim projeksiyonu veri talebi kılavuzu: kamu kurumları ve üniversitelere ücretsiz, özel sektöre ücretli; kullanılan tez, makale ve raporlarda verinin MGM'den alındığı belirtilmeli. [kısmen doğrulandı]
- **Veri kökeni:** Resmî istasyon gözlemleri (klima istasyonları). Bilgi edinme sayfası: bilgi bankasındaki saatlik ve günlük klima verileri çoğu parametre için 1975'ten bugüne (büyük ve küçük klima istasyonları).
- **Güvenilirlik türü:** resmî ölçüm. İstasyon ölçümü; iklim projeksiyonları ise model çıktısıdır ve ayrı tutulmalı.
- **Güncelleme sıklığı:** Aylık iklim haber bülteni menüde var; sıklık doğrulanamadı.
- **Coğrafi kapsam:** Türkiye; il ve ilçe merkezleri (il listesi sayfada var, sayısı sayılmadı).
- **Tarihsel kapsam:** Ankara örnek sayfasında ölçüm periyodu 1927–2025 (aylık ortalamalar ve uç değerler); diğer iller için doğrulanamadı.
- **robots.txt:** serbest (www.mgm.gov.tr). robots.txt okundu: tüm kullanıcı aracıları için Allow: /; yalnızca /index.aspx/ yasak (iki belirli bot tamamen yasak).
- **Ücret:** kısmen ücretli. Kapsam dışı: MEVBİS ücretli ürünler ve özel sektör için ücretli veri talepleri bu envanterin dışında; yalnızca kamuya açık sayfalar sayıldı.
- **Katalogdaki durum:** genişlet: `source_candidates:MGM`, `cause_sources:mgm-yillik-iklim-2025`, `cause_sources:mgm-kuraklik-analizi`, `cause_sources:mgm-afet-2025`, `cause_sources:mgm-aylik-iklim-2025-04`
- **Boşluk atlası:** evet: 81 il için günlük istasyon serisi kamuya açık sayfada yok. Başvuru yolu MEVBİS ve dilekçe; talep aşamasında, dilekçe gönderilmedi. Yazılı izin olmadan ham dosya depoya girmez.
- **Doğrulama:** kısmen doğrulandı (2026-12-09)
- **Okunan sayfalar:** https://mgm.gov.tr/veridegerlendirme/il-ve-ilceler-istatistik.aspx; https://www.mgm.gov.tr/iklim/iklim-degisikligi.aspx?s=veriTalebi; https://mgm.gov.tr/site/bilgi-edinme.aspx?r=d; https://www.turkiye.gov.tr/mevbis-meteorolojik-veri-bilgi-satis-sunum-sistemi; https://www.mgm.gov.tr/FILES/kurumsal/kamuhizmet/meteorolojikveri.pdf; https://www.mgm.gov.tr/FILES/kurumsal/mevzuat/muafiyet.pdf; https://mgm.gov.tr/site/urunler.aspx?u=tum; https://www.mgm.gov.tr/FILES/resmi-istatistikler/2026_%C4%B0klim_Metaveri.pdf
- **Editör kararı:** Ham MGM dosyası yazılı yeniden dağıtım izni olmadan depoya girmez. İzin yoksa yalnız türetilmiş özetler girebilir. Dilekçe taslağı hazırlandı, gönderilmedi. (bu çalışma; gönderim yok, 2026-12-09) Durum: talep aşamasında.
- **Aktivasyon:** bekliyor. Bağlayıcı: app.mgm_istasyon. Ortak anahtarlar: il, yil. Talep aşamasında. Şablon boş. Ham satır izin bayrağı kapalıyken yüklenmez.
- **Not:** Talep aşamasında. Depoda dört MGM sayfa kaydı vardı. 9 Aralık 2026'da MEVBİS e-Devlet kapısı, hizmet standardı, muafiyet usulü, 2026 iklim metaverisi ve ücretli ürün sayfası okundu. Dilekçe gönderilmedi. Ham dosya izinsiz depoya girmez.

#### TAGEM (Tarımsal Araştırmalar ve Politikalar Genel Müdürlüğü) (`tagem`)

- **Kurum:** Tarım ve Orman Bakanlığı, TAGEM
- **Öncelik:** 2
- **Katman:** Bilim (ana katman: Bilim)
- **Adres:** https://arastirma.tarimorman.gov.tr/tagem; erişim: https://arastirma.tarimorman.gov.tr/Sayfalar/Detay.aspx?SayfaId=66
- **Erişim yöntemi:** HTML sayfaları ve PDF raporlar. Araştırma Kuruluşları sayfası kuruluşları Bölgesel, Konu ve Merkez Araştırma Enstitüleri olarak üç grupta gösteriyor. API belgesi bulunamadı.
- **Destek:** API: doğrulanamadı; RSS: doğrulanamadı; HTML: evet; PDF: evet
- **Biçimler:** HTML, PDF
- **Lisans:** doğrulanamadı [doğrulanamadı]
- **Veri kökeni:** Bakanlığın araştırma kuruluşlarının yayınları ve projeleri; kurumsal araştırma.
- **Güvenilirlik türü:** kurumsal derleme. Kurum yayını; hakemli olup olmadığı belge bazında değişir.
- **Güncelleme sıklığı:** doğrulanamadı
- **Coğrafi kapsam:** Türkiye
- **Tarihsel kapsam:** doğrulanamadı
- **robots.txt:** serbest (arastirma.tarimorman.gov.tr). robots.txt okundu: yalnızca /_layouts/, /_vti_bin/, /_catalogs/ yasak; kök serbest. Site yavaş: iki denemede 60 saniyelik zaman aşımı oldu.
- **Ücret:** ücretsiz
- **Katalogdaki durum:** genişlet: `source_candidates:TAGEM`, `cost_sources:tagem`
- **Boşluk atlası:** hayır
- **Doğrulama:** kısmen doğrulandı (2026-12-09)
- **Okunan sayfalar:** https://arastirma.tarimorman.gov.tr/Sayfalar/Detay.aspx?SayfaId=66
- **Not:** Kuruluş listesi JavaScript ağacında olduğundan enstitü sayısı sayfadan çıkarılamadı. Editörün 9 Aralık mesajındaki '48 enstitü' sayısı bu çalışmada kaynak sayfadan doğrulanamadı.

#### TAGEM'e bağlı araştırma enstitüleri (grup kaydı) (`tagem-enstituleri`)

- **Kurum:** Tarım ve Orman Bakanlığı, TAGEM
- **Öncelik:** 2
- **Katman:** Bilim (ana katman: Bilim)
- **Adres:** https://arastirma.tarimorman.gov.tr/Sayfalar/Detay.aspx?SayfaId=66
- **Erişim yöntemi:** Her enstitünün kendi sayfası ve yayınları; ortak erişim yöntemi doğrulanamadı. Adı arama sonuçlarında geçen enstitüler: Bahri Dağdaş Uluslararası Tarımsal Araştırma Enstitüsü (Konya), Batı Akdeniz Tarımsal Araştırma Enstitüsü (Antalya), Doğu Akdeniz Tarımsal Araştırma Enstitüsü (Adana).
- **Destek:** API: doğrulanamadı; RSS: doğrulanamadı; HTML: doğrulanamadı; PDF: doğrulanamadı
- **Biçimler:** doğrulanamadı
- **Lisans:** doğrulanamadı [doğrulanamadı]
- **Veri kökeni:** Enstitü araştırma çıktıları ve yayınları; kurumsal araştırma.
- **Güvenilirlik türü:** kurumsal derleme. Enstitü bazında doğrulanmadı.
- **Güncelleme sıklığı:** doğrulanamadı
- **Coğrafi kapsam:** Türkiye (enstitü bölgeleri doğrulanamadı)
- **Tarihsel kapsam:** doğrulanamadı
- **robots.txt:** erişilemedi (arastirma.tarimorman.gov.tr (enstitü alt sayfaları)). Ana alan adının robots.txt dosyası okundu (yalnızca yönetim yolları yasak) ancak enstitü alt sayfalarına erişim denemesi 60 saniyede zaman aşımına uğradı; enstitülerin ayrı alan adları denetlenmedi.
- **Ücret:** ücretsiz
- **Katalogdaki durum:** yeni
- **İlgili depo kayıtları:** `source_candidates:TAGEM`
- **Boşluk atlası:** evet: Enstitü listesi ve yayın adresleri kaynak sayfadan çıkarılamadı (JavaScript ağacı, zaman aşımı). Enstitü bazlı erişim yolu belirlenemedi.
- **Doğrulama:** doğrulanamadı (2026-12-09)
- **Okunan sayfalar:** https://arastirma.tarimorman.gov.tr/Sayfalar/Detay.aspx?SayfaId=66
- **Not:** Üç enstitü adı arama sonucu özetinden; enstitü sayfaları açılmadı. DergiPark, OpenAlex ve CGSpace gibi toplu kanallarda enstitü adıyla künye aranması ayrı bir iş.

#### TÜİK (Türkiye İstatistik Kurumu): Veri Portalı, SDMX servisi, bülten ve bölgesel tablolar (`tuik`)

- **Kurum:** Türkiye İstatistik Kurumu
- **Öncelik:** 2
- **Katman:** Ekonomi, Bitkisel üretim, Hayvancılık (ana katman: Ekonomi)
- **Adres:** https://www.tuik.gov.tr/; erişim: https://veriportali.tuik.gov.tr/
- **Erişim yöntemi:** Veri Portalı tablo indirme (Excel/CSV), SDMX REST servisi (nsiws.tuik.gov.tr; API anahtarı ile erişim belirteci; depodaki toplayıcı bunu kullanıyor), bülten dosyaları ve bölgesel istatistik tabloları. Özel veri ve mikro veri talepleri ücretli.
- **Destek:** API: evet; RSS: doğrulanamadı; HTML: evet; PDF: evet
- **Biçimler:** Excel, CSV, SDMX-CSV, PDF
- **Lisans:** TÜİK Yasal Uyarı sayfası: internet sitesinden, yayınlardan ve veri tabanlarından elde edilen verilerin kaynak gösterilerek izin gerekmeksizin yeniden kullanımı mümkündür. Ücretlendirme sayfası: web sitesi ve sosyal medyadan sunulan bilgiler ücretsiz; özel talepler ücretli (kamu kurumları, basın, kurumsal projeler için üniversiteler ve uluslararası kuruluşlara ücretsiz). [doğrulandı]
- **Veri kökeni:** Resmî istatistik (anket, sayım ve idari kayıt derlemesi). FAOSTAT ve USDA gibi uluslararası kaynakların Türkiye serilerinin kökeni.
- **Güvenilirlik türü:** resmî istatistik. Kurumun kendi yayımladığı resmî istatistik; revizyon geçmişi ayrıca izlenmeli.
- **Güncelleme sıklığı:** Yayımlama takvimine göre (takvim.tuik.gov.tr); tablo bazında sıklık doğrulanamadı.
- **Coğrafi kapsam:** Türkiye; il ve bölge düzeyi tablolar var, hayvancılık tablolarının il kırılımı tablo bazında bu çalışmada doğrulanmadı.
- **Tarihsel kapsam:** doğrulanamadı
- **robots.txt:** serbest (www.tuik.gov.tr; veriportali.tuik.gov.tr). www.tuik.gov.tr robots.txt 404 (kural yok sayılır); veriportali.tuik.gov.tr robots.txt okundu, kök serbest. Bağlantı denemelerinde ara sıra TLS 'beklenmedik EOF' hatası görüldü (sertifika doğrulaması kapatılmadı).
- **Ücret:** kısmen ücretli. Kapsam dışı: Özel veri, mikro veri ve grid düzeyi talepleri ücretli; envanter yalnızca kamuya açık portal ve SDMX akışlarını kapsar.
- **Katalogdaki durum:** genişlet: `cost_sources:tuik`, `cause_sources:tuik-fiyat`, `kod:app/tuik_sdmx.py`, `kod:app/official_tables.py`, `kod:app/hayvancilik.py`
- **Boşluk atlası:** hayır
- **Doğrulama:** kısmen doğrulandı (2026-12-09)
- **Okunan sayfalar:** https://www.tuik.gov.tr/Kurumsal/Veri_Bilgilerin_Ucretlendirilmesi; https://takvim.tuik.gov.tr/Kurumsal/Yasal_Uyari; https://veriportali.tuik.gov.tr/
- **Not:** Mükerrer değil: depodaki SDMX akışları girdi fiyatı, işçi ücreti, üretici fiyatı ve süt ürünleri; bitkisel üretim SDMX'te yok (depo notu, 8 Aralık 2026). Hayvancılık il düzeyi tablolarının hangi akışta ya da portal tablosunda olduğu ayrıca taranmalı. 9 Aralık 2026 hayvancılık dilimi: veri portalı JavaScript kabuğu verdi, bülten tablosu gelmedi. biruni.tuik.gov.tr robots.txt 503 olduğu için istek atılmadı. SDMX anahtarsız 401 döndü. İl düzeyi hayvan sayısı bu çalışmada TÜİK dosyasından alınamadı.

#### TÜRKİYEM-BİR karma yem istatistikleri ve sektör raporları (`turkiyembir`)

- **Kurum:** Türkiye Yem Sanayicileri Birliği
- **Öncelik:** 2
- **Katman:** Hayvancılık, Ekonomi (ana katman: Hayvancılık)
- **Adres:** https://www.yem.org.tr/; erişim: https://yem.org.tr/DosyaMerkezi/Dergi/yem%20magazin%20say%C4%B1%20105/105.pdf
- **Erişim yöntemi:** Dosya merkezindeki PDF. Ana sayfa bu çalışmada HTTP 403 verdi, yeniden denenmedi. robots.txt yasak koymuyor ve içerik sinyali satırı yok.
- **Destek:** API: doğrulanamadı; RSS: doğrulanamadı; HTML: hayır; PDF: evet
- **Biçimler:** PDF
- **Lisans:** doğrulanamadı [doğrulanamadı]
- **Veri kökeni:** Yem Magazin sayı 105 il tablosunun kaynak satırı Gıda ve Kontrol Genel Müdürlüğü kayıtları diyor. Üretim cümlesi de aynı kurumu anıyor. Birliğin kendi fiyat tablosu 2019 raporunda duruyor, sütunları bu çalışmada ayrılmadı.
- **Güvenilirlik türü:** kurumsal derleme. İl üretim tablosu bakanlık kaydının aktarımıdır, bağımsız sayım değildir. Kapaktaki ilan kanıt değildir.
- **Güncelleme sıklığı:** Sayı 105 kapağı Nisan 2026 diyor. Gün yok.
- **Coğrafi kapsam:** Türkiye, il tablosu. K.MARAŞ ve Ş.URFA yazımı kaynaktaki gibi durur.
- **Tarihsel kapsam:** Okunan tablo 2025 üretim yılı. 2019 raporundaki fiyat serisi ayrılmadı.
- **robots.txt:** serbest (www.yem.org.tr). robots.txt okundu, User-agent yasağı yok. Ana sayfa HTTP 403. Dosya merkezi PDF 200.
- **Ücret:** ücretsiz
- **Katalogdaki durum:** genişlet: `source_candidates:Türkiye Yem Sanayicileri Birliği`, `kod:app/hayvancilik.py`
- **Boşluk atlası:** evet: Ana sayfa HTTP 403. Fiyat arşivinin tamamı listelenemedi. 2019 rapor fiyat tablosu ayrılmadı. Lisans doğrulanamadı.
- **Doğrulama:** kısmen doğrulandı (2026-12-09)
- **Okunan sayfalar:** https://yem.org.tr/DosyaMerkezi/Dergi/yem%20magazin%20say%C4%B1%20105/105.pdf
- **Not:** 9 Aralık 2026. Ana sayfa zorlanmadı. Dergideki ilan satıra girmedi.

#### Ulusal Süt Konseyi (USK) istatistikleri ve raporları (`usk`)

- **Kurum:** Ulusal Süt Konseyi
- **Öncelik:** 2
- **Katman:** Hayvancılık, Ekonomi (ana katman: Hayvancılık)
- **Adres:** https://ulusalsutkonseyi.org.tr/; erişim: https://ulusalsutkonseyi.org.tr/istatistikler/
- **Erişim yöntemi:** HTML sayfaları ve rapor dosyaları. İstatistik menüsü: dış ticaret, üretim, hayvan varlığı (il ve ilçe bazında), fiyatlar, çiğ süt üretim maliyeti, çiğ süt tavsiye fiyatları, yem fiyatları, dünya fiyatları, çiğ süt/yem paritesi; raporlar bölümünde USK, IDF ve IFCN raporları. API belgesi bulunamadı.
- **Destek:** API: doğrulanamadı; RSS: doğrulanamadı; HTML: evet; PDF: evet
- **Biçimler:** HTML, PDF
- **Lisans:** doğrulanamadı [doğrulanamadı]
- **Veri kökeni:** Üretim sayfası: 'Kaynak: Türkiye İstatistik Kurumu', Agrimetre tarafından aylık TÜİK bültenlerinden hazırlanmış. Yani üretim verisi TÜİK kökenli, bağımsız değil.
- **Güvenilirlik türü:** kurumsal derleme. Sektör kuruluşunun derlemesi; üretim istatistikleri TÜİK'ten aktarılıyor.
- **Güncelleme sıklığı:** İstatistikler sayfasında listelenen en yeni TÜİK süt bülteni bağlantısı Kasım 2022 (13 Ocak 2023 tarihli); güncellik doğrulanamadı.
- **Coğrafi kapsam:** Türkiye; hayvan varlığı il ve ilçe bazında (menü açıklaması).
- **Tarihsel kapsam:** doğrulanamadı
- **robots.txt:** serbest (ulusalsutkonseyi.org.tr). robots.txt okundu; yalnızca iki kullanım kılavuzu dosyası yasak; Crawl-Delay: 7.
- **Ücret:** ücretsiz
- **Katalogdaki durum:** genişlet: `cost_source_catalog:usk`, `cost_sources:usk`, `kod:app/hayvancilik.py`
- **Boşluk atlası:** evet: Atlas satırı 'İl bazında süt üretim maliyeti → USK ve üretici birlikleri': 'ÇİĞ SÜT ÜRETİM MALİYETİ' menüsü var ancak içeriği bu çalışmada okunmadı; il bazında maliyet doğrulanamadı.
- **Doğrulama:** kısmen doğrulandı (2026-12-09)
- **Okunan sayfalar:** https://ulusalsutkonseyi.org.tr/istatistikler/; https://ulusalsutkonseyi.org.tr/uretimler/
- **Not:** Depoda USK maliyet kaynağı olarak kayıtlı; hayvan varlığı, yem fiyatları ve parite sayfaları yeni bilgi. 9 Aralık 2026: tavsiye fiyat, parite ve yem fiyatı HTML tabloları ile maliyet PDF arşivi okundu. Lisans sayfası bulunamadı. Aralık hücre orta noktaya çekilmedi. Bölge sütunları karışan PDF yazılmadı.

#### YÖK Ulusal Tez Merkezi (`yok-tez`)

- **Kurum:** Yükseköğretim Kurulu
- **Öncelik:** 2
- **Katman:** Bilim (ana katman: Bilim)
- **Adres:** https://tez.yok.gov.tr/UlusalTezMerkezi/
- **Erişim yöntemi:** Web arama arayüzü. Arama sonucu özetine göre resmî bir API ya da toplu dışa aktarma yok (üçüncü taraf paket belgesi; kaynağın kendi sayfasında doğrulanamadı).
- **Destek:** API: doğrulanamadı; RSS: doğrulanamadı; HTML: doğrulanamadı; PDF: doğrulanamadı
- **Biçimler:** doğrulanamadı
- **Lisans:** Yasal uyarı PDF'i: tezlerin ticari amaçla çoğaltılması ve dağıtılması yazar izni olmadan yasak (arama özeti; belge doğrudan okunmadı). [kısmen doğrulandı]
- **Veri kökeni:** Türkiye'de lisansüstü tezlerin künyeleri ve izin verilenlerin tam metni; bibliyografik.
- **Güvenilirlik türü:** bibliyografik künye. Tez bazında doğrulama gerekir.
- **Güncelleme sıklığı:** doğrulanamadı
- **Coğrafi kapsam:** Türkiye
- **Tarihsel kapsam:** doğrulanamadı
- **robots.txt:** erişilemedi (tez.yok.gov.tr). robots.txt isteği üç denemede de 'SSL: UNEXPECTED_EOF_WHILE_READING' ile başarısız oldu (RFC 9309: erişilemez = tümü yasak sayılır).
- **Ücret:** ücretsiz
- **Katalogdaki durum:** yeni
- **Boşluk atlası:** evet: robots.txt ve site bu çalışma ortamından TLS hatasıyla erişilemedi (sertifika doğrulaması kapatılmadı); API ve lisans doğrulanamadı.
- **Doğrulama:** doğrulanamadı (2026-12-09)
- **Okunan sayfalar:** yok (yalnızca robots.txt ya da arama özeti)
- **Not:** Mustafa'nın kaynak gruplarında 'YÖK Tez' geçiyor (akademik grup). Bu çalışmada içerik okunamadı.

### 3. Diğer kaynaklar

#### FAO AQUASTAT (`aquastat`)

- **Kurum:** FAO
- **Öncelik:** 3
- **Katman:** Su (ana katman: Su)
- **Adres:** https://data.apps.fao.org/aquastat; erişim: https://data.apps.fao.org/catalog/dataset/aquastat-ds
- **Erişim yöntemi:** FAO veri kataloğu: CSV indirme dosyaları, SQL sorgu dosyaları, şema JSON'ları ve veri sözlüğü; 'AQUASTAT Dissemination System' kaydı.
- **Destek:** API: doğrulanamadı; RSS: doğrulanamadı; HTML: evet; PDF: doğrulanamadı
- **Biçimler:** CSV, JSON, SQL
- **Lisans:** FAO kataloğu bu kaydı CC BY-NC-SA 4.0 (ticari olmayan, benzer paylaşım) olarak gösteriyor. FAO İstatistik Veri Tabanı Kullanım Şartları 'aksi belirtilmedikçe CC BY 4.0' dediği için bu kayıtta aksi belirtilmiş sayılır. [doğrulandı]
- **Veri kökeni:** Ülke bazında su kaynakları, su kullanımı ve tarımsal su yönetimi verisi (katalog açıklaması: 'by country'); ülke bildirimlerine dayanan kurumsal derleme.
- **Güvenilirlik türü:** kurumsal derleme. Ülke düzeyi; il ya da havza düzeyi yok.
- **Güncelleme sıklığı:** Katalog kaydı 13 Temmuz 2026'da güncellenmiş; veri güncelleme sıklığı doğrulanamadı.
- **Coğrafi kapsam:** Ülke düzeyi.
- **Tarihsel kapsam:** doğrulanamadı
- **robots.txt:** serbest (data.apps.fao.org). robots.txt okundu: /catalog/dataset? ve organizasyon/grup arama yolları yasak, /catalog/dataset/ ayrıntı sayfaları serbest; Crawl-delay: 10.
- **Ücret:** ücretsiz
- **Katalogdaki durum:** yeni
- **Boşluk atlası:** hayır
- **Doğrulama:** kısmen doğrulandı (2026-12-09)
- **Okunan sayfalar:** https://data.apps.fao.org/catalog/dataset/aquastat-ds
- **Not:** Ticari olmayan lisans şartı editör onayı gerektirir. Depoda AQUASTAT kaydı yok.

#### CAAS (Çin Tarım Bilimleri Akademisi) ve Ulusal Tarımsal Bilim Veri Merkezi (`caas`)

- **Kurum:** Çin Tarım Bilimleri Akademisi
- **Öncelik:** 3
- **Katman:** Bilim (ana katman: Bilim)
- **Adres:** https://www.caas.cn/; erişim: https://www.agridata.cn/
- **Erişim yöntemi:** Arama özetine göre Ulusal Tarımsal Bilim Veri Merkezi açık meta veri ve kademeli erişim sunuyor; genel kullanıcı kayıtsız göz atabiliyor, kısıtlı veri onay gerektiriyor (kaynak sayfası okunamadı).
- **Destek:** API: doğrulanamadı; RSS: doğrulanamadı; HTML: doğrulanamadı; PDF: doğrulanamadı
- **Biçimler:** doğrulanamadı
- **Lisans:** Arama özeti: ücretsiz alınan veri ticari olmayan kullanımla sınırlı ve yeniden satılamaz; kaynak sayfasında doğrulanamadı. [doğrulanamadı]
- **Veri kökeni:** doğrulanamadı
- **Güvenilirlik türü:** kurumsal derleme. Doğrulanamadı.
- **Güncelleme sıklığı:** doğrulanamadı
- **Coğrafi kapsam:** Çin ağırlıklı (doğrulanamadı).
- **Tarihsel kapsam:** doğrulanamadı
- **robots.txt:** erişilemedi (www.caas.cn; agridata.cn). www.caas.cn robots.txt isteği üç denemede 'SSL: UNEXPECTED_EOF_WHILE_READING' hatası verdi. agridata.cn robots.txt 404 (kural yok sayılır) ancak veri sayfaları açılmadı.
- **Ücret:** ücretsiz
- **Katalogdaki durum:** genişlet: `source_candidates:CAAS`
- **Boşluk atlası:** evet: www.caas.cn bu çalışma ortamından TLS hatasıyla erişilemedi (sertifika doğrulaması kapatılmadı); veri merkezi erişim ve lisans koşulları doğrulanamadı; Çince kaynak.
- **Doğrulama:** doğrulanamadı (2026-12-09)
- **Okunan sayfalar:** yok (yalnızca robots.txt ya da arama özeti)
- **Not:** Depoda CAAS yalnızca ana sayfa düzeyinde.

#### CHIRPS v3 (uydu ve yağış istasyonu birleşik yağış verisi) (`chirps`)

- **Kurum:** Climate Hazards Center, UC Santa Barbara
- **Öncelik:** 3
- **Katman:** İklim (ana katman: İklim)
- **Adres:** https://www.chc.ucsb.edu/data/chirps3; erişim: https://data.chc.ucsb.edu/products/CHIRPS/v3.0/
- **Erişim yöntemi:** Dosya indirme (GeoTIFF, NetCDF, BIL, COG; günlük, pentad, dekad, aylık, yıllık) ve Google Earth Engine kopyası. API belgesi yok.
- **Destek:** API: doğrulanamadı; RSS: doğrulanamadı; HTML: evet; PDF: doğrulanamadı
- **Biçimler:** GeoTIFF, NetCDF, BIL, COG
- **Lisans:** CC BY 4.0 / kamu malı. Tanıtım sayfası (okundu 2026-12-09): 'CHIRPS3 is in the public domain, as registered with Creative Commons, and is licensed under a Creative Commons Attribution 4.0 International License.' Veri DOI 10.15780/G2JQ0P. [doğrulandı]
- **Veri kökeni:** Uydu termal kızılötesi yağış tahmini (CHIRP) ile yer istasyonu gözlemlerinin birleşimi; günlük ürünlerden biri ERA5, diğeri IMERG ile günlüğe bölünüyor.
- **Güvenilirlik türü:** uydu ve istasyon karması. Karma ürün: uydu tahmini artı istasyon; günlük değerlerin tarih etiketi tek tip gözlem penceresi anlamına gelmiyor (sayfa uyarısı).
- **Güncelleme sıklığı:** Ön ürün pentad sonundan 2 gün sonra; nihai ürün ayda bir, genellikle sonraki ayın üçüncü haftasında (tanıtım sayfası).
- **Coğrafi kapsam:** 60°K–60°G, tüm boylamlar (kara); 0,05° ızgara; Türkiye bu aralıkta.
- **Tarihsel kapsam:** 1981'den yakın zamana.
- **robots.txt:** engelli (data.chc.ucsb.edu; www.chc.ucsb.edu). www.chc.ucsb.edu robots.txt okundu: kök serbest, Crawl-delay: 10. data.chc.ucsb.edu (indirme alan adı) robots.txt: 'User-agent: *' için 'Disallow: /'. Editör kararı 2026-12-09 19.50 TSİ: yıllık günlük NetCDF dosyaları GitHub Actions ile, her yıl bir kez, istekler arası ≥10 sn indirilir (config/iklim_ham_veri.json).
- **Ücret:** ücretsiz
- **Katalogdaki durum:** yeni
- **Boşluk atlası:** evet: İndirme alan adı data.chc.ucsb.edu robots.txt tüm yolları yasaklıyor; veri yalnız editör kararıyla (2026-12-09) GitHub Actions üzerinden, her yıl bir kez alınıyor (scripts/chirps_il.py). Robots izni olmadığı için atlasta kalır.
- **Doğrulama:** doğrulandı (2026-12-09)
- **Okunan sayfalar:** https://data.chc.ucsb.edu/products/CHIRPS/v3.0/README-CHIRPSv3.0.txt; https://www.chc.ucsb.edu/data/chirps3
- **Not:** Depoda CHIRPS il serileri: scripts/chirps_il.py, datasets/iklim/chirps_hucre_agirlik.csv.gz; docs/IKLIM_KATMANI.md.

#### FAO CLIMWAT 2.0 (`climwat`)

- **Kurum:** FAO
- **Öncelik:** 3
- **Katman:** İklim (ana katman: İklim)
- **Adres:** https://www.fao.org/land-water/resources/tools/software/climwat/en; erişim: https://www.fao.org/fileadmin/user_upload/faowater/Applications/CLIMWAT2.zip
- **Erişim yöntemi:** Sayfadaki zipin içinde yalnız CLIMWAT_2.0_for_CROPWAT_Setup.EXE var (9.846.237 bayt). Ayrı veri dosyası yok.
- **Destek:** API: hayır; RSS: hayır; HTML: evet; PDF: hayır
- **Biçimler:** Windows kurulum dosyası
- **Lisans:** Kurulum dosyasının lisansı zip içinde ayrı metin olarak yok. [doğrulanamadı]
- **Veri kökeni:** Sayfa, uzun dönem aylık ortalamaların FAO Agromet grubundan geldiğini yazar.
- **Güvenilirlik türü:** kurumsal derleme. Aylık norm. 2015–2025 günlük seri değildir. Program açılmadı.
- **Güncelleme sıklığı:** Zip Last-Modified 14 Temmuz 2018.
- **Coğrafi kapsam:** Sayfa dünya istasyonları der. Türkiye listesi program açılmadan okunamadı.
- **Tarihsel kapsam:** Sayfa çoğunlukla 1971–2000. Günlük 2015–2025 yok.
- **robots.txt:** serbest (www.fao.org). robots.txt 2026-12-09'da okundu; CLIMWAT yolunu yasaklayan satır görülmedi. Eski adres HTTP 404.
- **Ücret:** ücretsiz
- **Katalogdaki durum:** yeni
- **Boşluk atlası:** evet: Paket veri dosyası değil, Windows kurulum programı. İçerik depoya konmadı.
- **Doğrulama:** kısmen doğrulandı (2026-12-09)
- **Okunan sayfalar:** https://www.fao.org/land-water/resources/tools/software/climwat/en; https://www.fao.org/fileadmin/user_upload/faowater/Applications/CLIMWAT2.zip; https://www.fao.org/land-water/databases-and-software/climwat-for-cropwat/en/
- **Not:** Ayrıntı docs/CLIMWAT.md.

#### Crossref REST API (`crossref`)

- **Kurum:** Crossref
- **Öncelik:** 3
- **Katman:** Bilim (ana katman: Bilim)
- **Adres:** https://www.crossref.org/; erişim: https://www.crossref.org/documentation/retrieve-metadata/rest-api/access-and-authentication/
- **Erişim yöntemi:** REST API; kayıt ya da kimlik doğrulama gerekmiyor. 'Public', 'Polite' (mailto parametresi veya agent başlığı) ve ücretli 'Metadata Plus' havuzları var; hız sınırları havuza göre değişiyor.
- **Destek:** API: evet; RSS: doğrulanamadı; HTML: doğrulanamadı; PDF: doğrulanamadı
- **Biçimler:** JSON
- **Lisans:** Okunan erişim sayfasında lisans cümlesi yok; arama özeti Crossref'in ürettiği verinin CC0 olduğunu söylüyor, doğrulanamadı. Özetler (abstract) yayıncıya ait olabilir. [kısmen doğrulandı]
- **Veri kökeni:** Yayıncıların kaydettiği DOI künyeleri; bibliyografik.
- **Güvenilirlik türü:** bibliyografik künye. Künye yayıncı beyanıdır.
- **Güncelleme sıklığı:** doğrulanamadı
- **Coğrafi kapsam:** Küresel.
- **Tarihsel kapsam:** doğrulanamadı
- **robots.txt:** robots.txt yok (4xx) (api.crossref.org; www.crossref.org). api.crossref.org robots.txt 404 (kural yok sayılır); www.crossref.org robots.txt okundu.
- **Ücret:** ücretsiz. Kapsam dışı: Metadata Plus ücretli; envanter dışında.
- **Katalogdaki durum:** mükerrer: `global_sources:Crossref`, `kod:app/discovery_pilot.py`, `kod:app/sample_audit.py`
- **Boşluk atlası:** hayır
- **Doğrulama:** kısmen doğrulandı (2026-12-09)
- **Okunan sayfalar:** https://www.crossref.org/documentation/retrieve-metadata/rest-api/access-and-authentication/
- **Not:** Mükerrer: keşif ve örnek denetim kodunda kullanılıyor.

#### ECA&D günlük istasyon verisi (`ecad`)

- **Kurum:** KNMI / ECA&D
- **Öncelik:** 3
- **Katman:** İklim (ana katman: İklim)
- **Adres:** https://www.ecad.eu/; erişim: https://www.ecad.eu/dailydata/index.php
- **Erişim yöntemi:** Web sitesinden indirme. Veri politikası ticari olmayan araştırma ve eğitim şartı koyar.
- **Destek:** API: doğrulanamadı; RSS: doğrulanamadı; HTML: evet; PDF: evet
- **Biçimler:** doğrulanamadı
- **Lisans:** Gözlem ve E-OBS yalnız ticari olmayan araştırma ve eğitim için. Ham serinin kamu deposunda yeniden dağıtımı metinde yok. [kısmen doğrulandı]
- **Veri kökeni:** Ulusal meteoroloji servisleri. İndirilemeyen istasyonlar sitede yayımlanmaz.
- **Güvenilirlik türü:** resmî ölçüm. Türkiye istasyonlarının indirilebilirliği sayılmadı. Dosya alınmadı.
- **Güncelleme sıklığı:** doğrulanamadı
- **Coğrafi kapsam:** Avrupa ve Akdeniz. Ülke dökümü okunmadı.
- **Tarihsel kapsam:** doğrulanamadı
- **robots.txt:** robots.txt yok (4xx) (www.ecad.eu). robots.txt 2026-12-09'da HTTP 404. Depo kuralı bunu serbest sayar. Veri politikası indirmeyi sınırladığı için dosya alınmadı.
- **Ücret:** ücretsiz
- **Katalogdaki durum:** yeni
- **Boşluk atlası:** evet: Ham verinin kamu deposunda paylaşımı politika metninde yok. Dosya indirilmedi.
- **Doğrulama:** kısmen doğrulandı (2026-12-09)
- **Okunan sayfalar:** https://www.ecad.eu/documents/ECAD_datapolicy.pdf; https://www.ecad.eu/FAQ/; https://www.ecad.eu/dailydata/index.php
- **Not:** Politika PDF'si 2026-12-09'da açıldı. Sayfa metni çıkarılamadı; şartlar site metninden alındı.

#### Embrapa (Redape veri deposu ve Alice yayın deposu) (`embrapa`)

- **Kurum:** Embrapa (Brezilya Tarımsal Araştırma Kuruluşu)
- **Öncelik:** 3
- **Katman:** Bilim (ana katman: Bilim)
- **Adres:** https://www.embrapa.br/; erişim: https://www.redape.dados.embrapa.br/
- **Erişim yöntemi:** Redape (Dataverse) ve Alice (yayın deposu; OAI-PMH, Dublin Core). Arama özetine göre Redape REST ve OAI-PMH sunuyor (kaynak sayfasında doğrulanamadı).
- **Destek:** API: doğrulanamadı; RSS: doğrulanamadı; HTML: evet; PDF: doğrulanamadı
- **Biçimler:** doğrulanamadı
- **Lisans:** Redape'de varsayılan lisans CC0, veri kümesi bazında değişebilir; genel şartlar CC BY-NC de öngörüyor (arama özeti; doğrudan okunmadı). [kısmen doğrulandı]
- **Veri kökeni:** Embrapa araştırma veri kümeleri ve yayınları; kurumsal araştırma.
- **Güvenilirlik türü:** kurumsal derleme. Veri kümesi bazında doğrulanmalı.
- **Güncelleme sıklığı:** doğrulanamadı
- **Coğrafi kapsam:** Ağırlıkla Brezilya; Türkiye'ye uyarlama ayrı konu.
- **Tarihsel kapsam:** doğrulanamadı
- **robots.txt:** engelli (www.redape.dados.embrapa.br; www.embrapa.br). www.redape.dados.embrapa.br robots.txt: 'Disallow: /' (tümü yasak). www.embrapa.br robots.txt okundu, kök serbest. Alice alan adının robots.txt dosyası denetlenmedi.
- **Ücret:** ücretsiz
- **Katalogdaki durum:** genişlet: `global_sources:Embrapa`
- **Boşluk atlası:** evet: Redape veri deposu robots.txt ile tümüyle yasak; Alice alan adı denetlenmedi.
- **Doğrulama:** doğrulanamadı (2026-12-09)
- **Okunan sayfalar:** yok (yalnızca robots.txt ya da arama özeti)
- **Not:** Depodaki kayıt 6 Aralık denetiminde 'robots: timeout' idi; bugün www.embrapa.br robots.txt okundu.

#### ERA5-Land günlük istatistik (toprak nemi, toprak sıcaklığı, kabuk sıcaklığı) (`era5-land`)

- **Kurum:** Copernicus İklim Değişikliği Servisi (C3S) / ECMWF
- **Öncelik:** 3
- **Katman:** İklim, Toprak (ana katman: İklim)
- **Adres:** https://cds.climate.copernicus.eu/datasets/derived-era5-land-daily-statistics; erişim: https://cds.climate.copernicus.eu/api/retrieve/v1/processes/derived-era5-land-daily-statistics
- **Erişim yöntemi:** CDS API, resmî cdsapi istemcisi. Anahtar ortam değişkeninden okunur, depoya yazılmaz. Günlük istatistik istek anında hesaplanır.
- **Destek:** API: evet; RSS: doğrulanamadı; HTML: evet; PDF: doğrulanamadı
- **Biçimler:** NetCDF
- **Lisans:** Tanıtım sayfası lisansı CC-BY diye gösteriyor. Lisans sayfası https://cds.climate.copernicus.eu/licences/cc-by 2026-12-09'da HTTP 200 döndü; gövde bu istemcide metin olarak ayrılamadı. [kısmen doğrulandı]
- **Veri kökeni:** ERA5 kara yüzeyi yeniden analizi. Toprak nemi m3/m3, toprak ve kabuk sıcaklığı kelvin. Ölçüm değil.
- **Güvenilirlik türü:** model. Yeniden analiz. Kabuk sıcaklığı çim minimumunun yerine geçmez; don için vekil olarak ayrıca işaretlenir.
- **Güncelleme sıklığı:** Günlük istatistik ürün sayfası gecikmeyi yaklaşık 6 gün diye yazar. Bu çalışmada tam dönem indirilmedi.
- **Coğrafi kapsam:** Küresel, 0,1° düzenli enlem-boylam. İstek alanı Türkiye kutusu ya da duman için Tarsus çevresi.
- **Tarihsel kapsam:** Süreç şemasında yıl listesi 1950'den başlıyor (2026-12-09). Bu çalışma 2015–2025'i hedefler; indirilen yıl yok.
- **robots.txt:** kısmen yasak (cds.climate.copernicus.eu). AgERA5 kaydıyla aynı: kök serbest, /api/ yasak. Lisanslı API kararı ERA5-Land için de config/iklim_ham_veri.json içinde.
- **Ücret:** ücretsiz, hesap ya da anahtarla
- **Katalogdaki durum:** genişlet: `cause_sources:copernicus-era5-land`
- **Boşluk atlası:** hayır
- **Doğrulama:** kısmen doğrulandı (2026-12-09)
- **Okunan sayfalar:** https://cds.climate.copernicus.eu/datasets/derived-era5-land-daily-statistics; https://cds.climate.copernicus.eu/api/retrieve/v1/processes/derived-era5-land-daily-statistics; https://cds.climate.copernicus.eu/licences/cc-by; https://doi.org/10.5194/essd-13-4349-2021
- **Editör kararı:** Lisanslı CDS API kullanımı ERA5-Land için de onaylı. Karar metni #236 dalındaki kayıttan alındı (9 Aralık 2026 19.50 TSİ). (ai/claude/chirps-uzun-donem config/iklim_ham_veri.json, 2026-12-09) Durum: onaylı, veri indirilmedi.
- **Not:** Kod scripts/era5_land_toprak.py. Tam 2015–2025 bu ortamda çalıştırılmadı; anahtar yok. İş akışı yalnız elle başlar.

#### FAO GLEAM (Küresel Hayvancılık Çevresel Değerlendirme Modeli) araçları ve verisi (`fao-gleam`)

- **Kurum:** FAO
- **Öncelik:** 3
- **Katman:** Hayvancılık, Su (ana katman: Hayvancılık)
- **Adres:** https://www.fao.org/gleam/; erişim: https://www.fao.org/gleam/tools-and-data/
- **Erişim yöntemi:** GLEAM-X web uygulaması, GLEAM-X R paketi (CRAN ve GitHub), GLEAM v3 emisyon ve su kullanımı panoları (referans yılı 2015) ve GLEAM Data Explorer (emisyon faktörleri, yem besin parametreleri, yem su ayak izi).
- **Destek:** API: doğrulanamadı; RSS: doğrulanamadı; HTML: evet; PDF: doğrulanamadı
- **Biçimler:** Etkileşimli panolar, R paketi
- **Lisans:** doğrulanamadı [doğrulanamadı]
- **Veri kökeni:** IPCC Tier 2 yöntemi ve yaşam döngüsü yaklaşımıyla FAO'nun hesapladığı model çıktısı; ölçüm değil.
- **Güvenilirlik türü:** model. Model; referans yılı 2015.
- **Güncelleme sıklığı:** doğrulanamadı
- **Coğrafi kapsam:** Küresel; Türkiye düzeyi çıktı doğrulanamadı.
- **Tarihsel kapsam:** Referans yılı 2015 (panolar).
- **robots.txt:** serbest (www.fao.org). robots.txt okundu; kök serbest.
- **Ücret:** ücretsiz
- **Katalogdaki durum:** yeni
- **Boşluk atlası:** hayır
- **Doğrulama:** kısmen doğrulandı (2026-12-09)
- **Okunan sayfalar:** https://www.fao.org/gleam/tools-and-data/
- **Not:** Veri indirme biçimi ve lisans okunan sayfada yok; doğrulanamadı.

#### FAO Gridded Livestock of the World (GLW4), 2020, 10 km (`fao-glw4`)

- **Kurum:** FAO
- **Öncelik:** 3
- **Katman:** Hayvancılık (ana katman: Hayvancılık)
- **Adres:** https://data.apps.fao.org/catalog/iso/9d1e149b-d63f-4213-978b-317a8eb42d02
- **Erişim yöntemi:** FAO veri kataloğundan GeoTIFF indirme (tüm türler ve tür bazında) ve WMTS katmanı.
- **Destek:** API: doğrulanamadı; RSS: doğrulanamadı; HTML: evet; PDF: doğrulanamadı
- **Biçimler:** GeoTIFF, WMTS
- **Lisans:** Creative Commons Attribution 4.0 International (CC-BY-4.0) (katalog kaydı). [doğrulandı]
- **Veri kökeni:** Alt ulusal hayvan sayım verisinin Random Forest modeliyle ızgaraya dağıtımı; türler: manda, sığır, tavuk, keçi, domuz, koyun. Model çıktısı.
- **Güvenilirlik türü:** model. Sayım verisinin modelle ızgaralanmış hâli; ölçüm değil. Yoğunluk birimi baş/km² (tavuk için kuş/km²).
- **Güncelleme sıklığı:** Güncelleme sıklığı 'gerektikçe' (asNeeded); yayın tarihi 15 Temmuz 2024; katalog kaydı 23 Ekim 2025'te güncellenmiş.
- **Coğrafi kapsam:** Küresel, yaklaşık 10 km (0,08333°).
- **Tarihsel kapsam:** Referans yılı 2020.
- **robots.txt:** serbest (data.apps.fao.org). robots.txt okundu: /catalog/dataset? vb. arama yolları yasak, kayıt ayrıntı sayfaları serbest; Crawl-delay: 10. Bu kayıt /catalog/iso/ yolunda.
- **Ücret:** ücretsiz
- **Katalogdaki durum:** yeni
- **Boşluk atlası:** hayır
- **Doğrulama:** doğrulandı (2026-12-09)
- **Okunan sayfalar:** https://data.apps.fao.org/catalog/iso/9d1e149b-d63f-4213-978b-317a8eb42d02
- **Not:** Depoda kayıt yok. Türkiye alt ulusal sayım katkısı bu kayıtta doğrulanamadı.

#### Data INRAE (Recherche Data Gouv Dataverse deposu) (`inrae`)

- **Kurum:** INRAE (Fransız Ulusal Tarım, Gıda ve Çevre Araştırma Enstitüsü)
- **Öncelik:** 3
- **Katman:** Bilim (ana katman: Bilim)
- **Adres:** https://www.inrae.fr/; erişim: https://entrepot.recherche.data.gouv.fr/dataverse/inrae
- **Erişim yöntemi:** Dataverse tabanlı depo; re3data kaydına göre REST API ve OAI-PMH uç noktası var (üçüncü taraf kayıt; kaynak sayfasında doğrulanamadı).
- **Destek:** API: doğrulanamadı; RSS: doğrulanamadı; HTML: evet; PDF: doğrulanamadı
- **Biçimler:** doğrulanamadı
- **Lisans:** Veri kümesi bazında; kabul edilen lisanslar Creative Commons, OGL ve Etalab 2.0 (Cat OPIDoR kaydı, arama özeti). [kısmen doğrulandı]
- **Veri kökeni:** INRAE araştırmacılarının yüklediği veri kümeleri; açık, gömülü, kısıtlı ya da kapalı olabilir.
- **Güvenilirlik türü:** kurumsal derleme. Veri kümesi bazında doğrulanmalı.
- **Güncelleme sıklığı:** doğrulanamadı
- **Coğrafi kapsam:** doğrulanamadı
- **Tarihsel kapsam:** doğrulanamadı
- **robots.txt:** serbest (www.inrae.fr; entrepot.recherche.data.gouv.fr; data.inrae.fr). www.inrae.fr robots.txt okundu (yalnızca arama arayüzü parametreleri yasak). entrepot.recherche.data.gouv.fr robots.txt 200 ve içeriği 'OK' (kural yok); data.inrae.fr aynı depoya yönleniyor. İlk denemede zaman aşımı oldu, ikincide başarılı.
- **Ücret:** ücretsiz
- **Katalogdaki durum:** genişlet: `global_sources:INRAE`
- **Boşluk atlası:** hayır
- **Doğrulama:** doğrulanamadı (2026-12-09)
- **Okunan sayfalar:** yok (yalnızca robots.txt ya da arama özeti)
- **Not:** Feedipedia'nın ortaklarından biri. Depodaki kayıt haber akışı düzeyinde; depo ve API yolu üçüncü taraf kayıttan öğrenildi.

#### Meteostat günlük istasyon dökümü (`meteostat`)

- **Kurum:** Meteostat
- **Öncelik:** 3
- **Katman:** İklim (ana katman: İklim)
- **Adres:** https://meteostat.net/docs/license; erişim: https://meteostat.net/docs/data/timeseries/daily
- **Erişim yöntemi:** İstasyon ve yıl başına gzip CSV. Adres kalıbı config/iklim_ham_veri.json içinde. Anahtar yok. İstekler arasında 2 saniye beklenir.
- **Destek:** API: evet; RSS: hayır; HTML: evet; PDF: hayır
- **Biçimler:** CSV, gzip
- **Lisans:** Creative Commons Attribution 4.0 International (CC BY 4.0). Sayfa, atıfla paylaşımı ve ticari kullanımı serbest bırakır. Meteostat verinin sahibi olmadığını yazar. [doğrulandı]
- **Veri kökeni:** Birden çok kamu kaynağının birleşimi. Sütun adı_source kökeni yazar. metno_forecast model doldurmasıdır, gözlem değildir.
- **Güvenilirlik türü:** kurumsal derleme. Sıcaklık çoğu örnekte NOAA ISD-Lite. Bu, #231'deki ISD ile aynı ağdır; bağımsız ölçüm sayılmaz.
- **Güncelleme sıklığı:** Günlük döküm sayfası dosyaların düzenli yenilendiğini yazar. Sürüm numarası yok.
- **Coğrafi kapsam:** Küresel istasyonlar. Depoda doğrulanan numaralar Adana 17352 ve Mersin 17340. Tarsus 17978 editör listesinde.
- **Tarihsel kapsam:** Dosya yolu yıl parametresi alır. 2015–2025'in tamamı bu çalışmada indirilmedi.
- **robots.txt:** serbest (data.meteostat.net). robots.txt 2026-12-09'da okundu: Disallow satırı yok. meteostat.net kökü Allow: /.
- **Ücret:** ücretsiz
- **Katalogdaki durum:** yeni
- **Boşluk atlası:** evet: Çim minimumu, açık yüzey buharlaşması, kalite bayrağı ve güneşlenme süresi günlük dosyada yok. Ham seri depoya konmaz.
- **Doğrulama:** doğrulandı (2026-12-09)
- **Okunan sayfalar:** https://meteostat.net/docs/license; https://meteostat.net/docs/data/timeseries/daily; https://meteostat.net/docs/parameters; https://data.meteostat.net/robots.txt
- **Not:** Bağlayıcı app/istasyon_meteostat.py. Lisans yeniden dağıtıma izin verir; ISD kopyası ve tahmin doldurması yüzünden ham değer yazılmaz.

#### MODIS/Terra MOD11A1 sürüm 6.1 günlük yer yüzeyi sıcaklığı (`modis-mod11a1`)

- **Kurum:** NASA LP DAAC
- **Öncelik:** 3
- **Katman:** İklim (ana katman: İklim)
- **Adres:** https://cmr.earthdata.nasa.gov/search/collections.json?short_name=MOD11A1&version=061
- **Erişim yöntemi:** CMR koleksiyon kaydı okundu. Karo indirilmedi. LP DAAC ürün sayfası HTTP 403 döndü.
- **Destek:** API: evet; RSS: doğrulanamadı; HTML: doğrulanamadı; PDF: doğrulanamadı
- **Biçimler:** HDF
- **Lisans:** CMR kaydında lisans alanı yok. [doğrulanamadı]
- **Veri kökeni:** Uydu. Günlük yer yüzeyi sıcaklığı, 1 km. Özet, gündüz ve gece bantları ile kalite kontrolünü anar.
- **Güvenilirlik türü:** uydu tahmini. Hava sıcaklığı, çim minimumu veya açık yüzey buharlaşması değildir.
- **Güncelleme sıklığı:** CMR özeti Terra gözlemlerinin 1 Aralık 2026'da durduğunu yazar.
- **Coğrafi kapsam:** Küresel, 1 km.
- **Tarihsel kapsam:** CMR time_start 2000-02-24. Karo indirilmedi.
- **robots.txt:** kısmen yasak (cmr.earthdata.nasa.gov). robots.txt 2026-12-09: Disallow yalnız /ingest/ yolları. Koleksiyon araması serbest.
- **Ücret:** ücretsiz
- **Katalogdaki durum:** yeni
- **Boşluk atlası:** evet: Karo büyük, ürün sayfası 403, lisans CMR kaydında yok. İndirme kodu yazılmadı.
- **Doğrulama:** kısmen doğrulandı (2026-12-09)
- **Okunan sayfalar:** https://cmr.earthdata.nasa.gov/search/collections.json?short_name=MOD11A1&version=061
- **Not:** Don vekili adayı. Uygulanan vekil ERA5-Land kabuk sıcaklığıdır; o da henüz indirilmedi.

#### NARO (Japonya Ulusal Tarım ve Gıda Araştırma Kuruluşu) (`naro`)

- **Kurum:** NARO
- **Öncelik:** 3
- **Katman:** Bilim (ana katman: Bilim)
- **Adres:** https://www.naro.go.jp/; erişim: https://www.naro.go.jp/english/contents/terms-of-use.html
- **Erişim yöntemi:** Web sayfaları ve araştırma verisi temel politikası (PDF); kurum deposu için arama özetinde adres bulunamadı. API belgesi doğrulanamadı.
- **Destek:** API: doğrulanamadı; RSS: doğrulanamadı; HTML: evet; PDF: evet
- **Biçimler:** HTML, PDF
- **Lisans:** Kullanım şartları sayfası CC BY 4.0 ile uyumlu olduğunu belirtiyor (arama özeti; sayfa doğrudan okunmadı). [kısmen doğrulandı]
- **Veri kökeni:** Kurumsal araştırma çıktıları; açık veri örnekleri CC BY 4.0 ile yayımlanmış (arama özeti).
- **Güvenilirlik türü:** kurumsal derleme. Doğrulanamadı.
- **Güncelleme sıklığı:** doğrulanamadı
- **Coğrafi kapsam:** Japonya ağırlıklı (doğrulanamadı).
- **Tarihsel kapsam:** doğrulanamadı
- **robots.txt:** robots.txt yok (4xx) (www.naro.go.jp). robots.txt 404 (kural yok sayılır).
- **Ücret:** ücretsiz
- **Katalogdaki durum:** genişlet: `source_candidates:NARO`
- **Boşluk atlası:** hayır
- **Doğrulama:** doğrulanamadı (2026-12-09)
- **Okunan sayfalar:** yok (yalnızca robots.txt ya da arama özeti)
- **Not:** Depoda NARO yalnızca ana sayfa düzeyinde. Japonca kaynak; bu çalışmada yalnızca robots.txt doğrudan okundu.

#### OGIMET günlük SYNOP özetleri (`ogimet`)

- **Kurum:** G. Ballester Valor (OGIMET)
- **Öncelik:** 3
- **Katman:** İklim (ana katman: İklim)
- **Adres:** https://www.ogimet.com/; erişim: https://www.ogimet.com/gsynres.phtml.en
- **Erişim yöntemi:** Web formu. Otomatik çekim yok.
- **Destek:** API: hayır; RSS: doğrulanamadı; HTML: evet; PDF: hayır
- **Biçimler:** HTML
- **Lisans:** Lisans sayfası, metin tablolarının OGIMET bağlantısıyla kullanılabileceğini yazar. Açık veri lisansı bu cümleden çıkmıyor. [kısmen doğrulandı]
- **Veri kökeni:** SYNOP özetleri. Köken ulusal meteoroloji servisleri.
- **Güvenilirlik türü:** kurumsal derleme. Yer minimum grubu bazı SYNOP raporlarında olur. Rapor indirilmediği için Türkiye doluluğu yazılmadı.
- **Güncelleme sıklığı:** doğrulanamadı
- **Coğrafi kapsam:** WMO istasyonları. Türkiye dosyası alınmadı.
- **Tarihsel kapsam:** Form 1999'dan yıl listeler. 2015–2025 istenmedi.
- **robots.txt:** engelli (www.ogimet.com). robots.txt 2026-12-09: User-agent: * için Disallow: /. Otomatik istek gönderilmedi.
- **Ücret:** ücretsiz
- **Katalogdaki durum:** yeni
- **Boşluk atlası:** evet: robots.txt otomatik erişimi yasaklıyor. Lisans açık veri lisansı değil. Çekim yok.
- **Doğrulama:** kısmen doğrulandı (2026-12-09)
- **Okunan sayfalar:** https://www.ogimet.com/robots.txt; https://www.ogimet.com/licencia.phtml; https://www.ogimet.com/gsynres.phtml.en
- **Not:** İstasyon alternatifi olarak değerlendirildi. Bağlayıcı kod yok.

#### OpenAlex (`openalex`)

- **Kurum:** OurResearch (OpenAlex)
- **Öncelik:** 3
- **Katman:** Bilim (ana katman: Bilim)
- **Adres:** https://openalex.org/; erişim: https://help.openalex.org/api/authentication/
- **Erişim yöntemi:** REST API (GET). Anahtarsız temel sorgular serbest; ücretsiz anahtar günlük bütçeyi 10 katına çıkarıyor ve ilk sayfadan sonrası için imleç sayfalaması anahtar gerektiriyor. Ücretsiz hesap günde 1 ABD doları değerinde kullanım alıyor.
- **Destek:** API: evet; RSS: doğrulanamadı; HTML: doğrulanamadı; PDF: doğrulanamadı
- **Biçimler:** JSON
- **Lisans:** Tüm OpenAlex verisi CC0 kamu malı bildirimiyle yayımlanıyor; ticari kullanım ve yeniden dağıtım izinsiz serbest, atıf istenmiyor ama hoş karşılanıyor (OpenAlex fiyatlandırma sayfası). [doğrulandı]
- **Veri kökeni:** Bibliyografik künye grafı (eser, yazar, kurum, konu). Bulgu doğrulaması içermez.
- **Güvenilirlik türü:** bibliyografik künye. Künye ve atıf bağlantıları; kayıtta otomatik sınıflandırma hataları olabilir (doğrulanamadı).
- **Güncelleme sıklığı:** Veri her gün değişiyor; ücretsiz yol üç ayda bir yenilenen tam anlık görüntü (snapshot); günlük eşitleme ücretli planlarda.
- **Coğrafi kapsam:** Küresel.
- **Tarihsel kapsam:** doğrulanamadı
- **robots.txt:** serbest (api.openalex.org; openalex.org). robots.txt okundu: Allow: /.
- **Ücret:** ücretsiz, hesap ya da anahtarla. Kapsam dışı: Günlük eşitleme (Member+ planı), yüksek bütçeli planlar ve PDF eşitleme ücretli; bu envanterin dışında.
- **Katalogdaki durum:** mükerrer: `global_sources:OpenAlex`, `kod:app/cost_discovery.py`
- **Boşluk atlası:** hayır
- **Doğrulama:** doğrulandı (2026-12-09)
- **Okunan sayfalar:** https://help.openalex.org/api/authentication/; https://help.openalex.org/access/pricing/
- **Not:** Mükerrer: maliyet keşfi motoru OpenAlex API'sini kullanıyor. Bu kayıt yalnızca erişim ve lisans gerçeklerini ekler.

#### SoilGrids (küresel gridlenmiş toprak bilgisi) (`soilgrids`)

- **Kurum:** ISRIC – Dünya Toprak Bilgi Merkezi
- **Öncelik:** 3
- **Katman:** Toprak (ana katman: Toprak)
- **Adres:** https://www.isric.org/; erişim: https://docs.isric.org/globaldata/soilgrids/SoilGrids_faqs_02.html
- **Erişim yöntemi:** WMS (görüntüleme), WCS (alt küme alma), WebDAV (tüm küresel haritalar VRT ve GeoTIFF döşemeleri olarak; her harita yaklaşık 5 GB). REST API v2.0 beta ve belgeye göre şu an duraklatılmış; adil kullanım sınırı dakikada 5 çağrı.
- **Destek:** API: evet; RSS: doğrulanamadı; HTML: evet; PDF: doğrulanamadı
- **Biçimler:** GeoTIFF, VRT, WMS, WCS
- **Lisans:** 2019'dan beri CC BY 4.0 (ISRIC SoilGrids erişim sayfası). [doğrulandı]
- **Veri kökeni:** WoSIS toprak profili verilerinden makine öğrenmesiyle üretilmiş tahmin haritaları (belge: profil verisi WoSIS'ten).
- **Güvenilirlik türü:** model. Ölçüm değil, modelleme çıktısı; yerel doğrulama gerekir.
- **Güncelleme sıklığı:** Son sürüm 'latest' yolunda; güncelleme sıklığı doğrulanamadı (sayfa 27 Ocak 2026'da güncellenmiş).
- **Coğrafi kapsam:** Küresel; çözünürlük okunan sayfada yazmıyor (arama özeti 250 m diyor, doğrulanamadı).
- **Tarihsel kapsam:** Zaman serisi değil, tek tahmin kümesi; ayrıntı doğrulanamadı.
- **robots.txt:** serbest (www.isric.org; files.isric.org; rest.isric.org; soilgrids.org). files.isric.org ve www.isric.org robots.txt okundu (kısıtlama yok). rest.isric.org ve soilgrids.org robots.txt 404 (kural yok sayılır); REST servisi belgeye göre duraklatılmış.
- **Ücret:** ücretsiz
- **Katalogdaki durum:** genişlet: `source_candidates:ISRIC`
- **İlgili depo kayıtları:** `kod:MASTER_INFRASTRUCTURE_ROADMAP.md`
- **Boşluk atlası:** evet: REST API belgeye göre geçici olarak duraklatılmış; toplu erişim WebDAV/WCS ile mümkün. Bu çalışmada veri indirilmedi.
- **Doğrulama:** doğrulandı (2026-12-09)
- **Okunan sayfalar:** https://docs.isric.org/globaldata/soilgrids/SoilGrids_faqs_02.html
- **Not:** Depoda ISRIC yalnızca ana sayfa düzeyinde; yol haritası dosyasında SoilGrids planlı adaptör olarak geçiyor.

#### TARBİL (Tarımsal İzleme ve Bilgi Sistemi) (`tarbil`)

- **Kurum:** Tarım ve Orman Bakanlığı
- **Öncelik:** 3
- **Katman:** İklim, Bitkisel üretim (ana katman: İklim)
- **Adres:** https://www.tarimorman.gov.tr/
- **Erişim yöntemi:** Kamuya açık indirme veya API bu çalışmada bulunamadı.
- **Destek:** API: doğrulanamadı; RSS: doğrulanamadı; HTML: doğrulanamadı; PDF: evet
- **Biçimler:** doğrulanamadı
- **Lisans:** doğrulanamadı [doğrulanamadı]
- **Veri kökeni:** Bakanlık içi kayıt ve gözlem ağı.
- **Güvenilirlik türü:** resmî ölçüm. 2019 çalıştay raporu 440 istasyon, fenoloji, toprak nemi ve yaprak nemi der. Günlük sıcaklık dosyası raporda yok.
- **Güncelleme sıklığı:** doğrulanamadı
- **Coğrafi kapsam:** Çalıştay raporu 440 istasyon der. İl listesi okunmadı.
- **Tarihsel kapsam:** doğrulanamadı
- **robots.txt:** engelli (www.tarimorman.gov.tr). robots.txt 2026-12-09: User-agent: * için Disallow: /. Ek sayfa istenmedi.
- **Ücret:** ücretsiz
- **Katalogdaki durum:** yeni
- **Boşluk atlası:** evet: Açık indirme kapısı bulunamadı. robots.txt genel kullanıcı aracına siteyi yasaklıyor. Veri alınmadı.
- **Doğrulama:** kısmen doğrulandı (2026-12-09)
- **Okunan sayfalar:** https://www.tarimorman.gov.tr/TAGEM/Belgeler/yayin/T%C3%9CRK%C3%87E_ULUSAL%20E-TARIM%20STRATEJ%C4%B0S%C4%B0%20HAZIRLIK%20%C3%87ALI%C5%9ETAYI_RAPORU.pdf
- **Not:** Çalıştay PDF'si robots denetiminden önce açıldı. 440 istasyon cümlesi oradan. Başka bakanlık sayfası okunmadı.

#### USDA ERS veri ürünleri ve Data APIs (`usda-ers`)

- **Kurum:** USDA Ekonomik Araştırma Servisi
- **Öncelik:** 3
- **Katman:** Ekonomi (ana katman: Ekonomi)
- **Adres:** https://www.ers.usda.gov/; erişim: https://www.ers.usda.gov/developer/data-apis
- **Erişim yöntemi:** Data APIs sayfası: ad ve geçerli e-posta ile ortak anahtar (arama özeti). İndirilebilir veri ürünleri sayfalarda.
- **Destek:** API: evet; RSS: doğrulanamadı; HTML: evet; PDF: doğrulanamadı
- **Biçimler:** CSV, JSON (API)
- **Lisans:** USDA verisi genel olarak ABD kamu malı; USDA atıf ister (USDA politika sayfası arama özeti; doğrudan okunmadı). [kısmen doğrulandı]
- **Veri kökeni:** ABD resmî ekonomik araştırma verisi (maliyet-getiri, tahminler); ABD odaklı.
- **Güvenilirlik türü:** resmî istatistik. ABD üretim koşulları; Türkiye verisi içermez.
- **Güncelleme sıklığı:** doğrulanamadı
- **Coğrafi kapsam:** Ağırlıklı ABD; uluslararası bazı ürünler olabilir (doğrulanamadı).
- **Tarihsel kapsam:** doğrulanamadı
- **robots.txt:** serbest (www.ers.usda.gov). robots.txt okundu; kök serbest.
- **Ücret:** ücretsiz, hesap ya da anahtarla
- **Katalogdaki durum:** genişlet: `global_sources:USDA ERS`, `cost_sources:usda-ers-costs-returns`, `cost_sources:usda-ers-forecasts`
- **Boşluk atlası:** hayır
- **Doğrulama:** doğrulanamadı (2026-12-09)
- **Okunan sayfalar:** yok (yalnızca robots.txt ya da arama özeti)
- **Not:** Maliyet kaynağı olarak depoda var; API anahtarı yolu yeni bilgi (arama özetinden).

#### USDA NASS Quick Stats (`usda-nass`)

- **Kurum:** USDA Ulusal Tarımsal İstatistik Servisi
- **Öncelik:** 3
- **Katman:** Ekonomi (ana katman: Ekonomi)
- **Adres:** https://www.nass.usda.gov/; erişim: https://quickstats.nass.usda.gov/api
- **Erişim yöntemi:** Quick Stats API: ücretsiz anahtar (e-posta ile) gerekiyor (arama özeti). ABD verisi; Türkiye serisi yok.
- **Destek:** API: evet; RSS: doğrulanamadı; HTML: doğrulanamadı; PDF: doğrulanamadı
- **Biçimler:** JSON, CSV, XML
- **Lisans:** NASS atıf ister, değiştirilmiş içeriği NASS'ınmış gibi göstermeyi yasaklar (arama özeti; sayfa robots nedeniyle okunmadı). [kısmen doğrulandı]
- **Veri kökeni:** ABD resmî tarım istatistikleri ve sayımlar.
- **Güvenilirlik türü:** resmî istatistik. Yalnızca ABD; Türkiye'ye uyarlanabilirlik ayrı değerlendirme konusu.
- **Güncelleme sıklığı:** doğrulanamadı
- **Coğrafi kapsam:** ABD (eyalet ve ilçe).
- **Tarihsel kapsam:** doğrulanamadı
- **robots.txt:** engelli (quickstats.nass.usda.gov). robots.txt okundu: 'User-agent: *' için 'Disallow: /'.
- **Ücret:** ücretsiz, hesap ya da anahtarla
- **Katalogdaki durum:** genişlet: `global_sources:USDA NASS`
- **Boşluk atlası:** evet: Quick Stats alan adının robots.txt dosyası tüm yolları yasaklıyor ve API anahtar gerektiriyor; anahtar alınmadı, istek gönderilmedi.
- **Doğrulama:** doğrulanamadı (2026-12-09)
- **Okunan sayfalar:** yok (yalnızca robots.txt ya da arama özeti)
- **Not:** Yalnızca robots.txt doğrudan okundu; diğer alanlar arama özetinden.

#### USDA FAS PSD Online (Üretim, Arz ve Dağıtım) (`usda-psd`)

- **Kurum:** USDA Dış Tarım Servisi
- **Öncelik:** 3
- **Katman:** Bitkisel üretim, Ekonomi (ana katman: Bitkisel üretim)
- **Adres:** https://apps.fas.usda.gov/psdonline/; erişim: https://apps.fas.usda.gov/psdonline/downloads/psd_alldata_csv.zip
- **Erişim yöntemi:** Toplu CSV zip indirme (anahtarsız); depodaki toplayıcı (app/open_data.py) Türkiye (TU) satırlarını okuyor.
- **Destek:** API: doğrulanamadı; RSS: doğrulanamadı; HTML: evet; PDF: doğrulanamadı
- **Biçimler:** ZIP/CSV
- **Lisans:** doğrulanamadı [doğrulanamadı]
- **Veri kökeni:** USDA'nın kendi tahmini (ataşe raporları); depo notuna göre TÜİK/FAO aktarımı değil, bağımsız yayıncı.
- **Güvenilirlik türü:** kurumsal derleme. Yabancı bir kurumun tahmini; resmî Türkiye istatistiği değildir.
- **Güncelleme sıklığı:** doğrulanamadı
- **Coğrafi kapsam:** Ülke düzeyi (Türkiye dahil).
- **Tarihsel kapsam:** doğrulanamadı
- **robots.txt:** robots.txt yok (4xx) (apps.fas.usda.gov). robots.txt 404 (kural yok sayılır).
- **Ücret:** ücretsiz
- **Katalogdaki durum:** mükerrer: `kod:app/open_data.py`
- **Boşluk atlası:** hayır
- **Doğrulama:** doğrulanamadı (2026-12-09)
- **Okunan sayfalar:** yok (yalnızca robots.txt ya da arama özeti)
- **Not:** Mükerrer: depoda çalışan toplayıcısı var. Bu çalışmada sayfa ve lisans okunmadı; yalnızca robots.txt ve depo kodu denetlendi.

#### Wageningen University & Research (WUR) açık araştırma verisi (`wageningen`)

- **Kurum:** Wageningen University & Research
- **Öncelik:** 3
- **Katman:** Bilim (ana katman: Bilim)
- **Adres:** https://www.wur.nl/; erişim: https://research.wur.nl/en/organisations/wageningen-environmental-research/datasets/
- **Erişim yöntemi:** WUR Araştırma Portalı veri kümesi listesi, e-depot (edepot.wur.nl) ve 4TU.ResearchData deposu. API belgesi doğrulanamadı.
- **Destek:** API: doğrulanamadı; RSS: doğrulanamadı; HTML: evet; PDF: doğrulanamadı
- **Biçimler:** doğrulanamadı
- **Lisans:** WUR açık araştırma verisi için CC BY 4.0 öneriyor ve 4TU.ResearchData, DANS, Zenodo'ya yüklemeyi destekliyor (e-depot belgeleri arama özetinde; doğrudan okunmadı). [kısmen doğrulandı]
- **Veri kökeni:** Üniversite ve WENR araştırma veri kümeleri; kurumsal araştırma verisi.
- **Güvenilirlik türü:** kurumsal derleme. Veri kümesi bazında doğrulanmalı.
- **Güncelleme sıklığı:** doğrulanamadı
- **Coğrafi kapsam:** doğrulanamadı
- **Tarihsel kapsam:** doğrulanamadı
- **robots.txt:** kısmen yasak (www.wur.nl; research.wur.nl; edepot.wur.nl; data.4tu.nl). www.wur.nl, research.wur.nl ve edepot.wur.nl robots.txt okundu (www.wur.nl'de /api/ yasak). data.4tu.nl robots.txt: 'Disallow: /' ve Crawl-delay: 20 (tümü yasak).
- **Ücret:** ücretsiz
- **Katalogdaki durum:** genişlet: `global_sources:Wageningen`
- **Boşluk atlası:** evet: WUR verilerinin yüklendiği 4TU.ResearchData alan adı (data.4tu.nl) robots.txt ile tümüyle yasak; WUR portalı ve e-depot yolları ayrıca doğrulanmalı.
- **Doğrulama:** doğrulanamadı (2026-12-09)
- **Okunan sayfalar:** yok (yalnızca robots.txt ya da arama özeti)
- **Not:** Depodaki kayıt haber akışı düzeyinde. Bu çalışmada yalnızca robots.txt doğrudan okundu.

#### WMO OSCAR/Surface istasyon kataloğu (`wmo-oscar`)

- **Kurum:** Dünya Meteoroloji Örgütü
- **Öncelik:** 3
- **Katman:** İklim (ana katman: İklim)
- **Adres:** https://oscar.wmo.int/surface/
- **Erişim yöntemi:** Web arayüzü. Otomatik istek yok.
- **Destek:** API: doğrulanamadı; RSS: doğrulanamadı; HTML: evet; PDF: doğrulanamadı
- **Biçimler:** HTML
- **Lisans:** doğrulanamadı [doğrulanamadı]
- **Veri kökeni:** İstasyon üstverisi. Günlük gözlem bu çalışmada görülmedi.
- **Güvenilirlik türü:** kurumsal derleme. Gözlem serisi değildir. Çekilmedi.
- **Güncelleme sıklığı:** doğrulanamadı
- **Coğrafi kapsam:** Küresel yüzey istasyonları. Türkiye dökümü okunmadı.
- **Tarihsel kapsam:** doğrulanamadı
- **robots.txt:** engelli (oscar.wmo.int). robots.txt 2026-12-09: User-agent: * için Disallow: /. İstek gönderilmedi.
- **Ücret:** ücretsiz
- **Katalogdaki durum:** yeni
- **Boşluk atlası:** evet: robots.txt tüm siteyi yasaklıyor. Koordinat ve rakım alınmadı.
- **Doğrulama:** doğrulanamadı (2026-12-09)
- **Okunan sayfalar:** https://oscar.wmo.int/robots.txt
- **Not:** İstasyon listesinin boş koordinatları bu yüzden doldurulmadı.

#### WOAH WAHIS (Dünya Hayvan Sağlığı Bilgi Sistemi) (`woah`)

- **Kurum:** WOAH (Dünya Hayvan Sağlığı Örgütü)
- **Öncelik:** 3
- **Katman:** Hayvancılık (ana katman: Hayvancılık)
- **Adres:** https://www.woah.org/; erişim: https://www.woah.org/en/what-we-do/animal-health-and-welfare/disease-data-collection/
- **Erişim yöntemi:** WAHIS kamusal arayüzü (wahis.woah.org): ülke, hastalık ve rapor türüne göre arama; WOAH sayfası harita dahil bilgilerin çeşitli biçimlerde dışa aktarılabildiğini söylüyor. Belgelenmiş resmî bir API bulunamadı; üçüncü taraf kaynaklarda anlatılan iç uç noktalar kullanılmaz.
- **Destek:** API: doğrulanamadı; RSS: doğrulanamadı; HTML: evet; PDF: doğrulanamadı
- **Biçimler:** Arayüzden dışa aktarma (biçimler doğrulanamadı)
- **Lisans:** WOAH sayfası resmî verinin analiz, yorum ve risk temelli karar için kısıtlama olmaksızın kamuya açık olduğunu söylüyor; yeniden yayın şartları sayfası okunmadı. [kısmen doğrulandı]
- **Veri kökeni:** WOAH üyelerinin resmî bildirimleri (acil bildirimler, altı aylık ve yıllık raporlar). Doğrulanmış veri 2005'ten beri; 2005 öncesi ayrı bölüm.
- **Güvenilirlik türü:** resmî istatistik. Ülkelerin kendi bildirimi; ülkelerin bildirim ve tanı kapasitesi farklıdır.
- **Güncelleme sıklığı:** Acil bildirimler olay oldukça, altı aylık ve yıllık raporlar (WOAH sayfası).
- **Coğrafi kapsam:** Üye ülkeler; ilk idari düzey seçeneği (il benzeri) bazı raporlarda.
- **Tarihsel kapsam:** Doğrulanmış veri 2005'ten; öncesi ayrı.
- **robots.txt:** serbest (www.woah.org; wahis.woah.org). www.woah.org robots.txt okundu (kök serbest, '?' içeren yollar yasak). wahis.woah.org robots.txt 404 (kural yok sayılır).
- **Ücret:** ücretsiz
- **Katalogdaki durum:** genişlet: `source_candidates:WOAH`
- **Boşluk atlası:** evet: Belgelenmiş resmî API bulunamadı; toplu ve otomatik erişim için WOAH'tan yazılı yol gerekir. Belgelenmemiş iç uç noktalar yoklanmadı.
- **Doğrulama:** kısmen doğrulandı (2026-12-09)
- **Okunan sayfalar:** https://www.woah.org/en/what-we-do/animal-health-and-welfare/disease-data-collection/
- **Not:** Depoda WOAH yalnızca ana sayfa düzeyinde.

## Editör kararları (bu envantere işlenen)

- **Copernicus AgERA5: yeniden analizden türetilmiş tarımsal meteoroloji göstergeleri** (`copernicus-agera5`): hesap açık; veri seti lisansı kabul edilmiş (istekler 403 vermeden tamamlandı). editör kararı 2026-12-09 11:11: robots /api/ tarayıcılar içindir, lisanslı API kullanımı onaylandı. Resmî cdsapi istemcisiyle yıllık parçalarla çekildi; hesap kimlik bilgisi depoya konmadı. Durum: aktif. Kaynak: editör iletisi t1219u, 2026-12-09.
- **Feedipedia: hayvan yemi kaynakları bilgi sistemi** (`feedipedia`): AgroEngine'in Feedipedia kullanımı ticari değildir (editör, Mustafa, 9 Aralık 2026 10:30). robots.txt'deki Crawl-delay: 10 saniye kuralına uyulur. Kaynak: editör iletisi t1205u, 2026-12-09.
- **Meteoroloji Genel Müdürlüğü (MGM): resmî iklim istatistikleri ve MEVBİS** (`mgm`): Ham MGM dosyası yazılı yeniden dağıtım izni olmadan depoya girmez. İzin yoksa yalnız türetilmiş özetler girebilir. Dilekçe taslağı hazırlandı, gönderilmedi. Durum: talep aşamasında. Kaynak: bu çalışma; gönderim yok, 2026-12-09.
- **Devlet Su İşleri (DSİ)** (`dsi`): DSİ için bilgi edinme başvurusu yapılmayacak; süreç yavaş ilerliyor (editör, 9 Aralık 2026). Başvuru taslağı hazırlanmadı. Kaynak: editör iletisi t1207u, 2026-12-09.
- **ERA5-Land günlük istatistik (toprak nemi, toprak sıcaklığı, kabuk sıcaklığı)** (`era5-land`): Lisanslı CDS API kullanımı ERA5-Land için de onaylı. Karar metni #236 dalındaki kayıttan alındı (9 Aralık 2026 19.50 TSİ). Durum: onaylı, veri indirilmedi. Kaynak: ai/claude/chirps-uzun-donem config/iklim_ham_veri.json, 2026-12-09.

## Bilgi Eksiklikleri Atlası listesi (bu envanterden)

Erişilemeyen, robots tarafından engellenen, hesap ya da izin gerektiren ya da doğrulanamayan kaynaklar. Çözüm yolu kararı editöre aittir.

| Kaynak | robots.txt | Neden |
|---|---|---|
| FAO AGRIS (Uluslararası Tarım Bilimi ve Teknolojisi Bilgi Sistemi) (`agris`) | engelli | ODS indirme yolu (agris.fao.org/agris_ods/) robots.txt tarafından izinli yollar arasında değil; depodaki robots kapısı tüm siteyi yasak sayıyor. Bu çalışmada indirme yapılmadı. Çözüm yolu: AGRIS ile yazılı izin ya da başka bir toplu veri kanalı. |
| NASA POWER (Prediction Of Worldwide Energy Resources) (`nasa-power`) | kısmen yasak | Günlük veri API'si robots.txt ile yasak (/api/); lisanslı API kararı yalnız AgERA5 için verildi. Editör kararı bekleniyor; bağlayıcı kodu hazır ama kapalı (app.iklim_katmani.power_fetch → RobotsBlocked). Hiçbir NASA POWER isteği gönderilmedi. |
| DergiPark (TÜBİTAK ULAKBİM akademik dergi platformu) (`dergipark`) | kısmen yasak | OAI-PMH toplu toplama yolu /api/public/oai/ robots.txt tarafından yasaklı (Disallow: /api/). Bu yolda yalnızca robots dosyası okunmadan önce tek bir Identify isteği gönderildi, başka istek yapılmadı. Toplu künye toplama için DergiPark'tan yazılı izin gerekir. |
| Devlet Su İşleri (DSİ) (`dsi`) | engelli | robots.txt genel kullanıcı aracılarına iki DSİ alan adında da tüm siteyi yasaklıyor; izinli belge yolu bulunamadı, sayfa içeriği okunmadı. Bilgi edinme başvurusu editör kararıyla kullanılmayacak. Alternatif açık kaynak eşlemesi eklendi; bu eşlemedeki kaynakların ilgili göstergeyi gerçekten içerdiği bu çalışmada doğrulanmadı. |
| Tarım ve Orman Bakanlığı İstatistik Bülteni sitesi (`istatistik-tarimorman`) | engelli | robots.txt genel kullanıcı aracılarına tüm siteyi yasaklıyor. Depodaki iki cause_sources kaydı bu alan adındaki bülten sayfasına işaret ediyor. |
| Meteoroloji Genel Müdürlüğü (MGM): resmî iklim istatistikleri ve MEVBİS (`mgm`) | serbest | 81 il için günlük istasyon serisi kamuya açık sayfada yok. Başvuru yolu MEVBİS ve dilekçe; talep aşamasında, dilekçe gönderilmedi. Yazılı izin olmadan ham dosya depoya girmez. |
| TAGEM'e bağlı araştırma enstitüleri (grup kaydı) (`tagem-enstituleri`) | erişilemedi | Enstitü listesi ve yayın adresleri kaynak sayfadan çıkarılamadı (JavaScript ağacı, zaman aşımı). Enstitü bazlı erişim yolu belirlenemedi. |
| TÜRKİYEM-BİR karma yem istatistikleri ve sektör raporları (`turkiyembir`) | serbest | Ana sayfa HTTP 403. Fiyat arşivinin tamamı listelenemedi. 2019 rapor fiyat tablosu ayrılmadı. Lisans doğrulanamadı. |
| Ulusal Süt Konseyi (USK) istatistikleri ve raporları (`usk`) | serbest | Atlas satırı 'İl bazında süt üretim maliyeti → USK ve üretici birlikleri': 'ÇİĞ SÜT ÜRETİM MALİYETİ' menüsü var ancak içeriği bu çalışmada okunmadı; il bazında maliyet doğrulanamadı. |
| YÖK Ulusal Tez Merkezi (`yok-tez`) | erişilemedi | robots.txt ve site bu çalışma ortamından TLS hatasıyla erişilemedi (sertifika doğrulaması kapatılmadı); API ve lisans doğrulanamadı. |
| CAAS (Çin Tarım Bilimleri Akademisi) ve Ulusal Tarımsal Bilim Veri Merkezi (`caas`) | erişilemedi | www.caas.cn bu çalışma ortamından TLS hatasıyla erişilemedi (sertifika doğrulaması kapatılmadı); veri merkezi erişim ve lisans koşulları doğrulanamadı; Çince kaynak. |
| CHIRPS v3 (uydu ve yağış istasyonu birleşik yağış verisi) (`chirps`) | engelli | İndirme alan adı data.chc.ucsb.edu robots.txt tüm yolları yasaklıyor; veri yalnız editör kararıyla (2026-12-09) GitHub Actions üzerinden, her yıl bir kez alınıyor (scripts/chirps_il.py). Robots izni olmadığı için atlasta kalır. |
| FAO CLIMWAT 2.0 (`climwat`) | serbest | Paket veri dosyası değil, Windows kurulum programı. İçerik depoya konmadı. |
| ECA&D günlük istasyon verisi (`ecad`) | robots.txt yok (4xx) | Ham verinin kamu deposunda paylaşımı politika metninde yok. Dosya indirilmedi. |
| Embrapa (Redape veri deposu ve Alice yayın deposu) (`embrapa`) | engelli | Redape veri deposu robots.txt ile tümüyle yasak; Alice alan adı denetlenmedi. |
| Meteostat günlük istasyon dökümü (`meteostat`) | serbest | Çim minimumu, açık yüzey buharlaşması, kalite bayrağı ve güneşlenme süresi günlük dosyada yok. Ham seri depoya konmaz. |
| MODIS/Terra MOD11A1 sürüm 6.1 günlük yer yüzeyi sıcaklığı (`modis-mod11a1`) | kısmen yasak | Karo büyük, ürün sayfası 403, lisans CMR kaydında yok. İndirme kodu yazılmadı. |
| OGIMET günlük SYNOP özetleri (`ogimet`) | engelli | robots.txt otomatik erişimi yasaklıyor. Lisans açık veri lisansı değil. Çekim yok. |
| SoilGrids (küresel gridlenmiş toprak bilgisi) (`soilgrids`) | serbest | REST API belgeye göre geçici olarak duraklatılmış; toplu erişim WebDAV/WCS ile mümkün. Bu çalışmada veri indirilmedi. |
| TARBİL (Tarımsal İzleme ve Bilgi Sistemi) (`tarbil`) | engelli | Açık indirme kapısı bulunamadı. robots.txt genel kullanıcı aracına siteyi yasaklıyor. Veri alınmadı. |
| USDA NASS Quick Stats (`usda-nass`) | engelli | Quick Stats alan adının robots.txt dosyası tüm yolları yasaklıyor ve API anahtar gerektiriyor; anahtar alınmadı, istek gönderilmedi. |
| Wageningen University & Research (WUR) açık araştırma verisi (`wageningen`) | kısmen yasak | WUR verilerinin yüklendiği 4TU.ResearchData alan adı (data.4tu.nl) robots.txt ile tümüyle yasak; WUR portalı ve e-depot yolları ayrıca doğrulanmalı. |
| WMO OSCAR/Surface istasyon kataloğu (`wmo-oscar`) | engelli | robots.txt tüm siteyi yasaklıyor. Koordinat ve rakım alınmadı. |
| WOAH WAHIS (Dünya Hayvan Sağlığı Bilgi Sistemi) (`woah`) | serbest | Belgelenmiş resmî API bulunamadı; toplu ve otomatik erişim için WOAH'tan yazılı yol gerekir. Belgelenmemiş iç uç noktalar yoklanmadı. |

## Depoda envanterden önce var olanlar (yinelenmesin diye)

- `config/global_sources.json`, `config/source_candidates.json`: haber ve kurum ana sayfası düzeyinde kayıtlar (RSS keşfi, çoğu `manual_review`).
- `config/cause_sources.json`: neden araştırması kaynak kataloğu (MGM sayfaları, NASA POWER, Copernicus ERA5-Land, FAOSTAT, DergiPark, TÜİK, Bakanlık bülteni).
- `config/cost_source_catalog.json`, `config/cost_sources.json`: maliyet kaynakları (TEPGE, USK, TAGEM, TÜİK, DergiPark, USDA ERS, il müdürlükleri).
- `app/open_data.py`: USDA PSD, Eurostat apro_cpsh1 ve FAOSTAT toplu dosya denetimi; `app/tuik_sdmx.py` ve `app/official_tables.py`: TÜİK SDMX ve MEDAS tabloları.
- `app/cost_discovery.py` (OpenAlex), `app/discovery_pilot.py` ve `app/sample_audit.py` (Crossref), `app/extended_discovery.py` ve `app/fulltext_pilot.py` (Europe PMC).
- Bu envanter yeni motor, veri tabanı, bağımlılık ya da otomatik çalışma eklemez; yalnızca kayıt ve doğrulama sınamasıdır.

## Yöntem ve sınırlar

- Her alan adının robots.txt dosyası düz GET ile, 25 saniyelik zaman aşımıyla ve en çok üç denemeyle okundu. 4xx 'kural yok', 5xx ve bağlantı hatası 'erişilemedi' sayıldı (RFC 9309).
- Belge sayfaları düz GET ile ya da genel sayfa okuma aracıyla okundu. JavaScript gerektiren sayfalar (FAOSTAT ana sayfası) okunamadı ve 'doğrulanamadı' bırakıldı.
- Arama sonuçlarının özet metni tek başına kanıt sayılmadı; bu bilgiler 'kısmen doğrulandı' ya da 'doğrulanamadı' olarak işaretlendi.
- DergiPark OAI-PMH uç noktasına robots.txt okunmadan önce tek bir `Identify` isteği gönderildi (belgeli, yalnızca kimlik bilgisi döner); robots dosyası bu yolu yasakladığı için başka istek yapılmadı.
- Hiçbir kaynaktan veri indirilmedi, hesap açılmadı, anahtar alınmadı.
