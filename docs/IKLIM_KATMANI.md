# İklim katmanı (Aşama 2, ilk dilim)

Kontrol tarihi: 2026-12-09 (Europe/Istanbul). Kod: `app/iklim_katmani.py`. Yapılandırma: `config/iklim_katmani.json`, `config/il_merkezleri.json` (şemaları `config/schemas/` altında). Veri: `datasets/iklim/`.

Kapsam: 81 il, 2015–2025, günlük 7 ham değişken ve il × yıl düzeyinde 14 türetilmiş gösterge; 23 ürünlük bitkisel üretim arşivine il ve yıl anahtarıyla **aday** bağ. Bu katman model ve yeniden analiz türevi veridir, **istasyon ölçümü değildir**. Korelasyon nedensellik değildir; bağ dosyası yalnızca aynı il ve yılda iki tabloyu yan yana koyar. Kök neden, çözüm, karşılaştırma ve karar içermez.

## Bu verinin kanıt rolü (editör düzeltmesi, 9 Aralık 2026)

İklim verisi **katı G3 adayı değildir** ve ikinci kaynak (**K1 sayılmaz**) olarak kullanılmaz: sıcaklık, don günü ve yağış üretim miktarını ölçmez; G3 aynı ölçünün iki bağımsız sayısal kanıtını ister (üretim düşüşü için üretimi ayrıca ölçen kaynaklar: il müdürlüğü hasar tespiti, TARSİM hasar kayıtları, TMO ve birlik alım verileri gibi). İklim kaydının rolü **nedensellik kanıtı** tarafındadır: "il X, yıl Y, ay Z, don günü sayısı" gibi ölçülmüş ya da modellenmiş bir değer, bir grubun "açıklandı" sayılması için G3'e ek olarak aranan nedensellik kanıtını destekleyebilir. Bu PR hiçbir iklim çıktısını G3 adayı diye etiketlemez.

Her iklim kaydı kaynak türünü taşır (`kaynak_turu`): `istasyon_olcumu` (MGM) ile `model_yeniden_analiz_turevi` (NASA POWER, ERA5/AgERA5) ayrı tutulur; bağımsızlık değerlendirmesi farklıdır. Bu dilimdeki tüm kayıtlar `model_yeniden_analiz_turevi` türündedir; istasyon ölçümü (MGM) yoktur.

## Anahtarlar

`il`, `yil` ve `ay` anahtarları MEDAS (`datasets/official/medas_il.csv.gz`) ve zirai don (`config/zirai_don_2025.json`) kayıtlarıyla aynı yazımdadır, Türkçe harfler dahil (ör. Hakkari, Kırıkkale, Şanlıurfa). İl adı plaka koduyla MEDAS'tan alınır (`config/il_merkezleri.json`); sınır dosyasındaki farklı yazım (Hakkâri) `kaynak_ad` alanında kalır. Sınama, iklim tablolarındaki il kümesinin MEDAS ile birebir eşit olduğunu, zirai don Ek-1 illerinin hepsinin bulunduğunu, olay aylarında (şubat–nisan 2025) her Ek-1 ili için aylık kayıt olduğunu ve MEDAS'taki her il × yıl ikilisinin iklim tablosunda karşılığı olduğunu denetler.

## Kaynaklar ve erişim

| Kaynak | Köken türü | Durum | Erişim |
|---|---|---|---|
| Copernicus AgERA5 v2.0 (`copernicus-agera5`) | model (yeniden analiz türevi), 0,1° | **çekildi** | Lisanslı CDS API, resmî `cdsapi` istemcisi |
| NASA POWER (`nasa-power`) | model, 0,5° | **kullanılıyor** (editör #303'ü birleştirdi, iş akışını 11 Aralık 2026'da çalıştırdı) | REST API; robots.txt `/api/` yolunu yasaklıyor; indirme GitHub iş akışıyla, manifestte istek adresleriyle |

Editör kararı 2026-12-09 11:11: robots /api/ tarayıcılar içindir, lisanslı API kullanımı onaylandı (yalnız AgERA5 için; NASA POWER için karar yok). NASA POWER: editör 11 Aralık 2026'da indiriciyi (#303) birleştirip iş akışını elle çalıştırdı; bu, NASA POWER API kullanım kararı olarak kaydedildi.

NASA POWER (9 Aralık durumu, kayıt için korunur): `power.larc.nasa.gov` robots.txt dosyasında `User-agent: *` için `Disallow: /api/` var, yalnızca `/api/pages/` serbest. Kod bu yüzden robots kapısından geçmeden ve editör kararı verilmeden çalışmaz (`RobotsBlocked`); hiçbir NASA POWER isteği gönderilmedi. Not: Aşama 1 envanterinde NASA POWER "robots serbest" yazıyordu; o kayıt yalnızca kök yolu kapsıyordu ve bu PR'da düzeltildi.

AgERA5 isteği: yıllık parça, tek değişken ve tek istatistik, Türkiye sınır kutusu (K 42,2, B 25,5, G 35,7, D 45,0), sürüm 2_0. Üç istatistiği tek istekte istemek 403 `cost limits exceeded` döndürdü; bu yüzden istekler bölündü. Yıl aralıkları ayrık en çok altı eşzamanlı süreç; her süreçte istekler sırayla, yaklaşık bir dakikada bir parça. API anahtarı yalnızca `CDSAPI_KEY` ortam değişkeninden okunur; yazdırılmaz, dosyaya ya da komut satırına yazılmaz; hata iletilerinde değeri maskelenir.

## İl noktaları

`config/il_merkezleri.json`: 81 il merkezi, geoBoundaries gbOpen TUR ADM1 (basitleştirilmiş) sınırlarından alan ağırlıklı merkez olarak hesaplanır; merkez ilin dışına düşerse il içindeki en yakın nokta alınır (2 il). Kaynak dosyanın SHA-256 değeri kayıtlıdır. Lisans: geoBoundaries API'si TUR ADM1 için CC BY-SA 2.0 bildiriyor (kaynak OpenStreetMap, ODbL); atıf zorunlu (geoBoundaries, Runfola ve ark., PLOS ONE 15(4): e0231866, 2020; © OpenStreetMap katkıcıları). Önceki "CC-BY 4.0 ya da ODbL" ifadesi gbOpen'ın genel notuydu (düzeltme 9 Aralık 2026). Her il için en yakın 0,1° AgERA5 hücresi alınır; hücre koordinatları `agera5_manifest.json` içinde. **Tek hücre il ortalaması değildir**; dağlık ve kıyı illerinde il içi değişim bu serilerde görünmez.

## Değişkenler ve birimler (günlük)

| Sütun | Kaynak değişken | Birim |
|---|---|---|
| `tmax_c`, `tmin_c`, `tmean_c` | 2m_temperature, 24 saat en yüksek, en düşük, ortalama | °C (kaynak K) |
| `yagis_mm` | precipitation_flux | mm/gün |
| `radyasyon_mj_m2` | solar_radiation_flux | MJ/m²/gün (kaynak J/m²/gün) |
| `nem12_yuzde` | 2m_relative_humidity, 12:00 yerel saat | % (günlük ortalama değil) |
| `ruzgar_ms` | 10m_wind_speed, 24 saat ortalama | m/s |

## İl × yıl göstergeleri (14)

Sıcaklık ortalamaları (3), toplam yağış, ortalama ışınım, 12:00 nem ortalaması, rüzgâr ortalaması, don günü (Tmin < 0 °C, ETCCDI FD), yaz günü (Tmax > 25 °C, ETCCDI SU), Tmax ≥ 35 °C gün sayısı (sabit eşik, bilimsel tanım değil), büyüme derece günü (taban 10 °C sabit, ürüne özgü değil), yağışlı gün (≥ 1 mm, ETCCDI R1mm), en uzun kurak dizi (ardışık < 1 mm, ETCCDI CDD), günlük yağış maksimumu (ETCCDI Rx1day). Copernicus AgERA5 v2 günlük FAO-56 referans evapotranspirasyonunu (`reference_evapotranspiration`, mm/gün) sunar. Yedi değişkenli mevcut il serisinde ET₀ ve su dengesi henüz yer almıyor. `.github/workflows/agera5-et0.yml` önce Tarsus çevresinde bir günlük NetCDF örneğini doğrular. Ardından 2015–2025 için yıllık Türkiye ızgarasını ve 81 ilin günlük serisini üretir. Nokta sütunu en yakın hücreyi, il sütunu il sınırıyla kesişen geçerli hücrelerin EPSG:6933 alan ağırlıklı ortalamasını gösterir. İl ortalaması basitleştirilmiş geoBoundaries sınırıyla hesaplandı; kıyı ve sınır illerinde küçük alan farkı olabilir. Geçerli ızgara alan payı her satırda verilir. Yıllık ve birleşik dosyalar yalnızca iş akışı çıktısıdır.

## Kayıt sayımı

Anahtar: kaynak + il + gösterge + dönem (`KAYIT_ANAHTARI`, `kayit_anahtarlari`; ayrıntı `docs/KAYIT_TANIMI.md`). Kayıt = kaynak × il × yıl × gösterge (aylık tabloda kaynak × il × ay × gösterge). Günlük satırlar ham dosyada kalır ve sayılmaz. Ölçülmüş günlük değerlerin toplulaştırması (don günü, ortalamalar, toplamlar) kayıttır. Sabit eşikli türetilmiş değerler (`gdd_taban10`, `tmax_ge35_gun`) tabloda durur ama kayıt sayılmaz; değeri boş hücre de kayıt değildir. Sayılan gösterge: 12 (14 göstergeden sabit eşikli iki tanesi hariç). Yıllık kayıt sayısı: 10,692; aylık: 128,304. Kaynak anahtarda olduğu için ikinci bir kaynak (ör. NASA POWER) eklenirse aynı il × yıl × gösterge ayrı kayıt olur.

## Depodaki dosyalar ve tam verinin yeri

| Dosya | İçerik | Boyut |
|---|---|---|
| `datasets/iklim/agera5_il_yillik.csv.gz` | il × yıl, 14 gösterge, kaynak türü alanıyla (891 satır) | 30 KB |
| `datasets/iklim/agera5_il_aylik.csv.gz` | il × ay, aynı göstergeler (10.692 satır); zirai don olay aylarına bağlanır | 297 KB |
| `datasets/iklim/iklim_urun_aday_bagi.csv.gz` | il × yıl × ürün grubu aday bağı (14.535 satır) | 151 KB |
| `datasets/iklim/agera5_il_gunluk_ornek.csv.gz` | 4 il (Adana, Ankara, Hatay, Mersin) günlük örnek | 299 KB |
| `datasets/iklim/agera5_manifest.json` | köken, sürüm, hücre koordinatları, kapsam, SHA-256, kayıt kuralı, süre | 27 KB |

Tam günlük dosya (`agera5_il_gunluk.csv.gz`, 325,458 il × gün satırı) ve indirilen ham zip dosyaları depo dışındadır: `/workspace/agroengine-iklim/out/` (çalışma ortamı, SHA-256 değeri manifestte). `main` ve `data` dallarına büyük veri yazılmadı. Yeniden üretim: `CDSAPI_KEY` ortam değişkenini tanımlayıp `python -m app.iklim_katmani agera5-fetch --out DIZIN --years 2015-2025`, ardından `python -m app.iklim_katmani agera5-extract --dir DIZIN --out ÇIKTI`.

## Ürün bağı

`iklim_urun_aday_bagi.csv.gz`: il × yıl × ürün grubu satırları; TÜİK MEDAS il tablosundan (`datasets/official/medas_il.csv.gz`) üretim (ton), hasat alanı ve ekilen alan (dekar), `config/consistency_checks.json` kapsam listesindeki 23 ürün grubu için; alt kalemler (ör. buğday ve durum buğdayı) toplanır. Her satır `baglanti = aday`. Bağ, iklimin üretimi açıkladığı anlamına gelmez.

## Ölçütler (2026-12-09)

- Erişim: 77 yıllık parça isteği (7 değişken grubu × 11 yıl), 77 başarılı, 0 hata; son loglarda yeniden deneme yok. Çekim süresi 77 parça için toplam yaklaşık 18.340 sn süreç süresi, ayrık yıl aralıklarında en çok altı süreç eşzamanlı, saat süresi yaklaşık 1,5 saat. (İlk denemede üç istatistiği tek istekte istemek 403 `cost limits exceeded` verdi; istekler bölündü, sayıma girmedi.)
- Kapsam: 81 il × 11 yıl × 365/366 gün = 325,458 il × gün satırı; hiçbir değişkende boş değer yok (rüzgâr değişken adı hatası ilk çıkarmada boş değerle görüldü ve düzeltildi).
- Kayıt sayısı (kayıt kuralına göre): yıllık 10,692 (il × yıl × 12 gösterge), aylık 128,304 (il × ay × 12 gösterge); günlük satırlar ve türetilmiş sabit eşikli değerler (`gdd_taban10`, `tmax_ge35_gun`) sayılmaz.
- Çıkarma: 92.7 sn, en çok yaklaşık 377 MB RAM, CPU süresi yaklaşık 93 sn (kullanıcı 88 + sistem 5,5), tek süreç.
- Sınamalar: iklim katmanı 22 sınama geçti (gerçek veri: 81 × 11 fiziksel makullük, bölgesel karşılaştırma, MEDAS ve zirai don anahtar eşleşmesi, kaynak türü, kayıt sayımı, boş değer yok; birim sınamaları); tam takım (rebase sonrası) sonucu PR gövdesinde. Bilinen tek hata: test_review_queue içindeki duckdb eksikliği, temiz main'de de aynı
- Çift kayıt: il × yıl, il × ay ve il × yıl × ürün grubu anahtarlarında yinelenen satır yok (sınama kapsamında). Kaynak izlenebilirliği: her satırda `kaynak_id` ve `kaynak_turu`, manifestte sürüm, DOI, lisans, alma tarihi ve SHA-256.
- Sınırlılık: model değerleri 0,1° tek hücre; örneğin Malatya, nisan 2025 için model `don_gunu_tmin_lt0` = 1 gün çıktı. Yerel kırağı ve dağlık alan modelde seyrelir; aynı olay için istasyon ölçümü (MGM) bu dilimde yoktur ve ayrı bir kaynak olarak değerlendirilmelidir.

## Sonraki dilim önerileri: su ve toprak (henüz başlanmadı)

Her kaynak için lisans ve robots.txt, çekimden önce yeniden okunur; aşağıdaki bilgiler 9 Aralık 2026 kontrolüdür.

- **Su, AQUASTAT** (`data.apps.fao.org`): robots.txt serbest, `Crawl-delay: 10`; lisans CC BY-NC-SA 4.0 (ticari olmayan, aynı lisansla paylaşım): sitenin ticari kullanımıyla çakışabilir, editör kararı gerekir.
- **Su, TÜİK** sulama ve su istatistikleri: resmî tablo (Excel/CSV öncelikli), mevcut `official_tables` motoruyla; il × yıl anahtarı.
- **Su dengesi:** AgERA5 bu veri kümesinde ET₀ vermiyor; NASA POWER nem, rüzgâr ve ışınımı 11 Aralık'tan beri var (nokta × ay özeti, aşağıda).
- **Toprak, SoilGrids/ISRIC:** CC BY 4.0; WebDAV/WCS ile alınır, REST arayüzü duraklatılmış; il merkez noktası için hücre değeri.
- **Toprak, HWSD** (`gaez.fao.org`): robots.txt `Crawl-delay: 60`; dosya barındırma yeri doğrulanmadı.
- **Toprak, LUCAS/ESDAC:** düz GET 403 döndü; erişim yolu belirsiz, izinsiz denenmez.

Bu kaynaklar da iklim gibi nedensellik kanıtı rolündedir; G3 adayı ya da K1 sayılmaz.

## Açık editör soruları

1. NASA POWER API'si için `/api/` robots engeli: lisanslı API kararı yalnız AgERA5 için verildi. NASA POWER için de benzer bir karar verilecek mi, yoksa NASA'nın belgelediği başka bir toplu erişim yolu mu aranacak? **Yanıt (11 Aralık 2026):** editör #303'ü birleştirip iş akışını çalıştırdı; API iş akışından kullanılıyor.
2. AgERA5 tek hücre (0,1°) il temsili olarak kabul edilebilir mi, yoksa il içi alan ortalaması (ilin birden çok hücresi) mi istenir?
3. Ürüne özgü derece gün tabanları ve sıcak hava dalgası tanımı (yüzdelik temelli) için kaynaklı eşikler gerekir; şimdilik sabit eşikler açıkça "bilimsel tanım değil" diye işaretlendi.

## ET₀ (referans evapotranspirasyon), 81 il, 2015–2025

- Kaynak: AgERA5 v2.0 `reference_evapotranspiration` (FAO-56 Penman–Monteith), lisanslı CDS API (editör kararı AgERA5 için geçerli). Üretim: `scripts/agera5_et0.py`, GitHub Actions çalışması 48306875070 (PR #230); paket editörce indirildi (9 Aralık 2026).
- Depoda: `datasets/iklim/agera5_et0_il_aylik.csv.gz` (81 il × 132 ay × 2 yöntem = 21.384 satır) ve `agera5_et0_il_yillik.csv.gz` (81 × 11 × 2 = 1.782 satır); manifest `agera5_et0_manifest.json`. Günlük il tablosu (325.458 satır) ve ham NetCDF ızgaraları depoda değil, SHA-256'ları manifestte. Kod: `python -m app.iklim_et0 isle <paket dizini>`.
- **Yöntem, yan yana:** `tek_hucre` (il merkezi noktası, iklim katmanıyla aynı hücre) ve `il_ortalamasi` (il sınırıyla kesişen hücrelerin eşit alanlı alan ağırlıklı ortalaması). Geçerli alan payı her il ve günde 1,0 (Van dahil).
- **Kayıt:** kaynak × il × dönem × gösterge; iki yöntem tek kayıt (aylık 10.692, yıllık 891). Henüz hedef raporuna bağlı değil.
- **Denetim:** 2024 il ortalaması ham ızgaradan, tam çözünürlüklü sınırla bağımsız olarak yeniden hesaplandı (Mersin 1.251 / 1.250, Van 1.027 / 1.028, Adana 1.255 / 1.255 mm). Tarsus hücresi Open-Meteo ERA5 ET₀ ile günlük r 0,986.
- **Tek hücre ile il ortalaması farkı (yıllık, 2015–2025 ortalaması):** 8 ilde 100 mm'den büyük; en büyük Antalya (+286 mm), Konya (+134), Karaman (+127), Malatya (+125); ters yönde Giresun (−109), Kahramanmaraş (−106).
- **Sınırlılık:** ET₀ referans çim yüzeyi içindir; ürün su ihtiyacı için bitki katsayısı (Kc) gerekir ve bu hesap yapılmadı. Model türevidir, ölçüm değildir. İl ortalaması basitleştirilmiş sınırla hesaplandı.

## Bitki katsayıları (FAO-56)

`config/kc_fao56.json`, ET₀'ı ürün su ihtiyacına çevirmek için gereken katsayıları tutar: ETc = Kc × ET₀ (FAO-56 Denklem 58).

- Kaynak: Allen ve ark. (1998), FAO Irrigation and drainage paper 56, Tablo 11 ve 12 (https://www.fao.org/4/x0490e/x0490e0b.htm), erişim 2026-12-09.
- Değerler tablodan birebir alınır; aralıklar metin olarak korunur, dipnot numaraları ayrı alanda tutulur.
- Kc ini birçok tarla bitkisinde satırda değil grup başlığında verilir (tahıllar 0.3, lif ve yağ bitkileri 0.35, baklagiller 0.4, yumrular 0.5, patlıcangiller 0.6); bu değerler `kc_ini_grup` alanındadır. FAO-56, Kc ini için ıslanma sıklığından ayrı hesap önerir.
- Kc mid ve Kc end alt nemli standart koşul içindir (RHmin ≈ %45, u2 ≈ 2 m/s). Türkiye'nin kurak yazları için Denklem 62 düzeltmesi henüz uygulanmadı; bu yüzden ETc hesaplanmıyor.
- 51 ürün satırı var: ilk 20 sayfadan iki okumayla, kalan 31 editör paketinin Tablo 12 dökümünden alındı ve FAO sayfa kopyasıyla satır satır karşılaştırıldı. Tam tablo ve sayfa kopyası depoya konmadı (FAO yayını "All rights reserved"); kopyanın SHA-256'sı config'te.
- Evre süreleri yalnız Akdeniz, Mısır, İspanya ve Kaliforniya satırlarıdır; Türkiye'ye özgü ekim tarihleri için yerel kaynak gerekir.

## Tarım alanı ağırlıklı ET₀ (ESA WorldCover)

ET₀ tablolarında üçüncü yöntem `tarim_agirlikli`: AgERA5 hücreleri, ildeki ESA WorldCover 2021 "Cropland" (sınıf 40) alanıyla ağırlıklandırılır.

- Kaynak: ESA WorldCover 10 m 2021 v200, Zanaga ve ark. (2022), https://doi.org/10.5281/zenodo.7254221, CC BY 4.0 (atıf zorunlu).
- Türkiye toplamı: 775.947 km² il alanı, 194.529 km² tarım alanı (%25,1). İl tablosu `datasets/iklim/worldcover_il_tarim_alani.csv`, hücre ağırlıkları `worldcover_agera5_hucre_agirlik.csv.gz`. Bu ağırlıklar AgERA5'in başka değişkenlerine de uygulanabilir.
- Denetim: 2024'ün bütün il-günleri ham ızgaradan yeniden hesaplandı, fark en fazla 0,0005 mm/gün. Alan ağırlıklı aylık değerler mevcut `il_ortalamasi` ile 0,05 mm içinde.
- Sonuç: 11 yıllık ortalamada 25 ilde tarım ağırlıklı ET₀ il ortalamasından 50 mm/yıl'dan fazla ayrışıyor (en yüksek Şırnak +180, Giresun +175, Hatay +166 mm/yıl).
- Sınırlar: Cropland yalnız tek yıllık ekili alandır. Bağ, bahçe, zeytin, çay, fındık ağaç ya da çalı sınıfında, seralar yapılaşmış alan sınıfındadır. Bu yüzden Rize (%0,01), Artvin, Trabzon, Mersin ve Antalya'da ağırlık gerçek tarım alanını eksik temsil eder. 2021 haritası bütün yıllara uygulanır.

## Sıcaklık-nem indeksi (THI)

`app/iklim_thi.py`, `datasets/iklim/thi_il_aylik.csv.gz`. Formül NRC (1971): THI = (1,8·T + 32) − (0,55 − 0,0055·RH)·(1,8·T − 26).

- T aylık ortalama günlük en yüksek sıcaklık, RH aylık ortalama 12.00 bağıl nemidir (il merkezi tek hücre, `agera5_il_aylik`).
- Aylık yaklaşımdır: günlük THI ortalaması değildir, stres günü vermez. Eşik ve sınıf yazılmadı; hayvan türü ve ırka göre değişir.
- Günlük THI için günlük AgERA5 sıcaklık ve nem gerekir; şu an depoda yok.

## CHIRPS v3.0 günlük yağış, 81 il, 1981–2025

`scripts/chirps_il.py`, `.github/workflows/chirps-il.yml` (yalnız elle), `config/iklim_ham_veri.json`.

- Kaynak: CHIRPS v3.0 nihai günlük ürün, `rnl` (ERA5 ile günlüğe bölünmüş; 1981'den), 0,05°, yıllık NetCDF (`daily/final/rnl/netcdf/byYear/chirps-v3.0.rnl.YYYY.days_p05.nc`, ~3,9 GB). `sat` (IMERG ile) 1998'de başladığı için kullanılmadı. Köken: uydu tahmini + istasyon birleşimi; ölçüm değildir.
- Lisans: CHIRPS3 kamu malı / CC BY 4.0 (https://www.chc.ucsb.edu/data/chirps3, okundu 2026-12-09). Veri DOI https://doi.org/10.15780/G2JQ0P. README-CHIRPSv3.0.txt lisans cümlesi içermiyor.
- Erişim: `data.chc.ucsb.edu` robots.txt bütün yolları yasaklıyor. İndirme editör kararıyla (2026-12-09 19.50 TSİ; eşzamanlılık güncellemesi 20.56) yapılır: robots.txt her çalışmada okunup manifeste yazılır, istekler arasında en az 10 sn, HTTP 429/503'te Retry-After'a uyulur, her yıl bir kez indirilir, dizin taraması yapılmaz. Tam dönem en çok 3 eşzamanlı iş.
- İl değeri: her il için iki seri yan yana. `alan`: ilin 0,05° hücrelerle kesişen alanıyla ağırlıklı. `tarim`: ESA WorldCover 2021 sınıf 40 ekili alanıyla ağırlıklı. Ağırlıklar `datasets/iklim/chirps_hucre_agirlik.csv.gz` (38.224 il×hücre; `scripts/izgara_agirlik.py`, WorldCover ara ızgarası 0,002°). **WorldCover 2021 geçmiş ve sonraki bütün yıllar için sabit referanstır**; ekili alan değişimi yansımaz.
- Eksik değer: eksik hücre ortalamadan çıkarılır, `kapsama_*` kullanılan ağırlık payıdır. İlin bütün hücreleri eksikse değer boş bırakılır. Aylık toplam, ayın tek günü bile eksikse boştur. 1991–2020 normali yalnız 30 yılın tamamı varsa yıllık değer verir.
- Ham veri: küresel yıllık dosyalar saklanmaz; URL ve SHA-256 yıl manifestinde. Türkiye kesiti (35,5–42,5 K, 25,5–45,0 D; ~27 MB/yıl, NetCDF zlib) ve il serileri Actions artifact'ı (90 gün) ve Zenodo taslağında (ana arşiv; yayımlama editör kararı). Yedek Google Drive.
- 2020 denemesi (çalışma 48356869756): 366 gün × 81 il, eksik yok; alan ağırlıklı yıllık toplam Rize 1.899, Trabzon 1.077, Antalya 691, Adana 593, Ankara 360, Konya 346, Aksaray 285 mm. Ham dosya sha256 8ca29568…9e8bac.
- Sınır: Rize, Artvin gibi illerde sınıf 40 yok denecek kadar az; `tarim` serisi bu illerde birkaç hücreye dayanır, yorumlanırken il ekili alanı (`worldcover_il_tarim_alani.csv`) birlikte okunmalıdır.

## ERA5-Land toprak nemi ve sıcaklığı

`scripts/era5_land_toprak.py`. Veri kümesi `derived-era5-land-daily-statistics`. İstek alanları 2026-12-09'da CDS süreç şemasından okundu: `daily_mean`, `daily_minimum`, `frequency` `1_hourly`, saat dilimi `utc+00:00` (Türkiye yerel günü değil).

- Değişkenler: dört katman hacimsel toprak nemi (m³/m³; 0–7, 7–28, 28–100, 100–289 cm), dört katman toprak sıcaklığı (K, çıktıda °C), kabuk sıcaklığı (don için vekil; çim minimumu değildir).
- Anahtar yalnız `CDSAPI_KEY`. Başındaki ve sonundaki boşluk atılır; boşsa indirme durur. Varsa `CDSAPI_URL` aynı şekilde temizlenir. Anahtar yazdırılmaz. Editör kararı `config/iklim_ham_veri.json` içinde (9 Aralık 2026 19.50, #236 dalındaki kayıt).
- İl değeri: tek hücre, il alanı ve WorldCover 2021 tarım ağırlığı. Hücre merkezi ağırlık tablosunda yoksa o hücre atılır, değer uydurulmaz.
- Ham NetCDF depoya girmez. Manifestte URL, SHA-256, lisans ve eksik hücre alanı zorunlu.
- ERA5-Land saatlik ham ZIP'leri (`datasets/iklim/era5land_saatlik/manifest.json`) `veri-era5-land-saatlik` GitHub Release ekidir; main dalına girmez. İndirme ve SHA-256 denetimi: `python scripts/era5land_saatlik_getir.py getir ÇIKTI`.
- İş akışı `.github/workflows/era5-land-toprak.yml`, yalnız elle. Varsayılan duman: Tarsus çevresinde bir gün, katman 1 nem. Tam 2015–2025 bu ortamda indirilmedi; anahtar yok.


**Parçalı indirme (10 Aralık).** 9 Aralık'taki yıllık çalışma (48382443377) 3 saatlik sürede ilk isteği bile bitiremeden iptal oldu ve inen hiçbir şey kaydedilmedi: CDS günlük istatistiği istek anında saatlik veriden hesaplıyor. Artık `kapsam: yil` dört paralel iş açar (parça 1 nem, 2 sıcaklık ortalaması, 3 sıcaklık minimumu, 4 kabuk minimumu); her parça 12 aylık istek atar ve biten her ay ayrı dosya olarak kalır. İndirme adımı 315 dakikada kesilir, kaydetme adımı her durumda çalışır (`era5-land-yil-<yıl>-p<parça>`). Aynı yıl yeniden çalıştırılınca önceki çıktıdaki aylar indirilip atlanır. Bir yılı tamamlamak birkaç çalışma gerektirebilir; süre CDS kuyruğuna bağlıdır. Yıllar aynı anda çok sayıda başlatılmamalıdır (ET₀ 1981–2014'te bir dakikada 34 başlatma 7 yılı düşürdü).
## ET₀, 1981–2014

SPEI için 2015 öncesi ET₀ gerekir. AgERA5'in kendi değişkeni yoktur; depo FAO-56 ET₀'ı CDS'ten alır. `scripts/agera5_et0.py` artık 1979–2025 yıllarını kabul eder. 2015–2025 iş akışı dosyasına dokunulmadı. Yeni dosya `.github/workflows/agera5-et0-1981-2014.yml` tek yıl ister, yalnız elle başlar. `python -m app.iklim_et0 ozet` eksik ayın toplamını yazmaz ve `datasets/iklim` altındaki 2015–2025 özetinin üzerine yazmaz. 1981–2014 arşivi bu PR'da üretilmedi.

**Arşivi toplama.** Yıllık çıktılar ayrı çalışmalarda üretilir ve 14 gün (CHIRPS 90 gün) saklanır. `.github/workflows/iklim-arsiv-topla.yml` (yalnız elle; `kume`: `agera5-et0-1981-2014` ya da `chirps`) her yıl için süresi dolmamış en yeni çıktıyı indirir (`scripts/iklim_arsiv_topla.py`), eksik yıl varsa durur. ET₀ için `python -m app.iklim_et0 donem` 81 il × 12.418 günü denetler, `datasets/iklim/agera5_et0_1981_2014_il_aylik.csv.gz`, `_il_yillik.csv.gz` ve manifest yazar; CHIRPS için `scripts.chirps_il birlestir` aylık tabloyu ve 1991–2020 normalini yazar. Birleşik günlük tablo depoya girmez (90 günlük çıktı + manifestte SHA-256). Sonuç `ai/claude/arsiv-<küme>-<çalışma>` dalına itilir; ana dala yazılmaz, PR ile girer.

**ET₀ 1981–2014 üretildi** (çalışma 48388187751, 9 Aralık 2026): 81 il × 12.418 gün = 1.005.858 il-gün, eksik yok, geçerli alan payı her gün 1. `datasets/iklim/agera5_et0_1981_2014_il_aylik.csv.gz` (66.096 satır) ve `_il_yillik.csv.gz` (5.508 satır), iki yöntem (tek hücre, il ortalaması). Kayıt aylık 33.048, yıllık 2.754. Manifestte 102 ham dosyanın (34 yıl × ızgara, il tablosu, metaveri) SHA-256'sı. Birleşik günlük tablo 90 günlük `iklim-arsiv-agera5-et0-1981-2014` çıktısında. Tarım ağırlıklı seri bu dönemde yok. Süreklilik denetimi (il ortalaması, 10 yıllık ortalama, mm/yıl): Adana 1162 → 1205 → 1243 (2015–2025), Konya 1185 → 1241 → 1254, Şanlıurfa 1535 → 1633 → 1650; 2014–2015 geçişinde kırılma yok. SPEI için ET₀ 1981–2025 artık tamam.

**CHIRPS 1981–2025 üretildi** (10 Aralık 2026): 45 yılın hepsi, 81 il × 16.436 gün = 1.331.316 il-gün, eksik alan günü 0, negatif değer yok. `datasets/iklim/chirps_il_aylik.csv.gz` (43.740 satır; il alanı ve tarım alanı ağırlıklı), `chirps_il_normal_1991_2020.csv.gz` (1.053 satır; 12 ay + yıllık, 30 yıl), `chirps_manifest.json` (45 ham dosyanın ve Türkiye kesitinin SHA-256'sı; çıktı SHA'ları dosyalarla tutuyor). Aylık değerler günlük toplamla 0,05 mm içinde. Birleşik günlük tablo depoya girmez (SHA manifestte). 9 Aralık gecesi 9 yıl (1992, 1997, 2006, 2010, 2012, 2018, 2021, 2024, 2025) bağlantı zaman aşımı ve HTTP 403 ile düştü; bu yıllar 10 Aralık 04.44–05.53 TSİ arasında yeniden indirildi (yıl manifestlerinde indirme saati), robots.txt her indirmede okundu, erişim editör kararına dayanır.

**Bağımsız denetim, CHIRPS – istasyon:** NOAA GHCN-Daily istasyon yağışı (`noaa_ghcn_gunluk_2015_2025.csv.gz`, yalnız tam aylar) ile istasyonun ilindeki CHIRPS il alanı ortalaması, 37 istasyonda 1.680 istasyon-ay: aylık korelasyon medyanı 0,85, toplam sapma medyanı +%11 (CHIRPS il ortalaması istasyondan yüksek). 7 istasyonda korelasyon 0,7'nin altında, en düşük Giresun (0,43; −%37), Sakarya, Bolu, Sinop, Erzurum: Karadeniz kıyısı ve dağlık iller. Karşılaştırma nokta ile il ortalaması arasındadır; ölçek farkı sapmanın bir kısmını açıklar. CHIRPS'in kendisi istasyon verisi kullandığı için GHCN istasyonlarıyla tam bağımsız değildir.

## ETc, SPI, SPEI, toprak suyu, GDD, don

`app/iklim_gostergeler.py`.

- ETc = Kc × ET₀. Kc aralıksa veya ekim tarihi yoksa sonuç "kanıt gerekli". Denklem 62 (kurak iklim) uygulanmaz.
- SPI: gama ve standart normal. 30 yıldan kısa veya boş değerli dizide indeks yok. ET₀ (AgERA5) ve yağış (CHIRPS) 1981–2025 arşivi artık tam (45 yıl): il arşivi aşağıda.
- SPEI: D = P − ET₀, genelleştirilmiş lojistik, Vicente-Serrano, Beguería ve López-Moreno (2010), https://doi.org/10.1175/2009JCLI2909.1 . Aynı 30 yıl eşiği. Oturtulan sınırlı dağılımın dışındaki değer ±6,4'e kırpılmaz, boş bırakılır.
- Toprak suyu: FAO-56 Denklem 85, https://www.fao.org/4/x0490e/x0490e0e.htm . Kapiler yükseliş ve TAW verilmezse hesap yok.
- GDD: taban çağırandan gelir. Ürüne özgü taban kaynaklı girilmedi; `gdd_taban10` eski yerinde durur, kayıt sayılmaz.
- Don: hava sıcaklığı eşiği sayılır. Çim minimumu yoksa zirai don alanı boş kalır.

Ekim takvimi iki dosyada. `config/ekim_takvimi.json` Akhisar, Manisa satırlarını bir makalenin Tablo 4'ünden tutar. Yeni katman `config/ekim_dikim_takvimi.json` 81 il içindir (`docs/EKIM_DIKIM_TAKVIMI.md`). Sorgu il adı veya plaka ile yapılır. ETc sırası akademik, JRC, TKK, en sonda uzman beyanıdır. Ay aralığı tek güne çevrilmez. FAO-56 Tablo 11 Türkiye bakanlık tarihi değildir.

CLIMWAT: `docs/CLIMWAT.md`. İstasyon alternatifleri: `docs/ISTASYON_ALTERNATIFLERI.md`. MGM talebi: `docs/MGM_VERI_TALEBI.md`.


## ET₀ bağımsız sınaması: istasyon ve kap buharlaşması (10 Aralık 2026)

**1. TAGEM–DSİ 2017 rehberi, istasyon ET₀ (Bölüm 10).** Rehber 259 MGM istasyonunun son 30 yıllık günlük verisinden ASCE-EWRI (2004) Penman-Monteith ile on günlük ET₀ verir (editör yüklemesi, SHA-256 `1c3033d3…`). 257 istasyon satırı çıkarıldı. İl merkezi adını taşıyan 78 istasyonun yıllık toplamı AgERA5 tek hücre ET₀'ın 1985–2014 ortalamasıyla karşılaştırıldı (`datasets/iklim/et0_istasyon_karsilastirma_tagem_dsi.csv`):

- Sapma medyanı +%2,4, ortalama +%2,9; 49 istasyonda ±%10, 72'sinde ±%20 içinde. İstasyonlar arası korelasyon 0,85.
- AgERA5 düşük: Karadeniz kıyısı ve dağlık kuzey (Trabzon −%21, Tokat −%15, Gümüşhane, Rize, Giresun, Artvin −%12…−%13).
- AgERA5 yüksek: iç ve güneydoğu (Gaziantep +%36, Yozgat +%27, Konya +%26, Edirne +%25, Tekirdağ +%22, Şanlıurfa +%17).
- Rehberin dönem yılları yazılı değil ("son 30 yıl", yayın 2017); 1985–2014 yaklaşık eşleşmedir. Yöntem farkı: AgERA5 FAO-56 PM, rehber ASCE-EWRI PM.

**2. MGM ET₀ normalleri (Şimşek ve ark., MGM–TAGEM; 257 istasyon, 1981–2011, AgroMetShell).** Yalnız ülke ortalaması tablosu var: yıllık 901,8 mm. Aynı MGM istasyonlarından rehberin ortalaması 1.067,8 mm, AgERA5'in 81 il merkezi ortalaması (1981–2010) 1.059,6 mm. İki resmî kaynak arasında yaklaşık %16 fark var; AgERA5 rehbere yakın. Fark çözülmedi (yöntem ve dönem farkı olabilir).

**3. MGM kap buharlaşması, ülke ortalaması (2024 ve 2025 raporları, 85 istasyon, Mayıs–Ekim, 1985–2025).** Günlük ortalama Mayıs 4,8, Haziran 6,6, Temmuz 8,1, Ağustos 7,6, Eylül 5,5, Ekim 3,2 mm. AgERA5 ET₀ (81 il merkezi, 1981–2010) aynı aylarda 4,03–5,63 mm/gün; ET₀/kap oranı 0,67–0,84, mevsim için 0,72. FAO-56'nın A sınıfı kap katsayısı aralığında (Tablo 5) ve Kahramanmaraş ölçümündeki 0,60–0,65 sezonluk Kp'ye yakın. İstasyon ve dönem eşleşmediği için bu yalnız büyüklük sağlamasıdır.

İstasyon düzeyinde kap verisi açık kaynakta yok: MGM 2015–2016 raporları yalnız harita, 2024–2025 raporları yalnız ülke ortalaması verir.

**4. Kahramanmaraş saha ölçümü (Usta 2024, PeerJ 12:e17685, CC BY 4.0).** KSÜ kampüsü, 37°35′36″K 36°49′20″D, 508 m; Temmuz–Ekim 2020 ve 2021, 246 gün. Yazarın kendi A sınıfı kabıyla günlük Epan ve aynı yerdeki iklim ölçümlerinden FAO-56 PM ETo (Ek 1–2, editör elle indirdi). Veri `datasets/iklim/kahramanmaras_a_kabi_usta2024.csv`, sonuç `kahramanmaras_a_kabi_karsilastirma.json`. MGM'den bağımsız tek günlük kap serisidir.

- AgERA5 ET₀ (sahaya en yakın hücre 37,6 K 36,8 D) sahadaki FAO-56 ETo'dan **%14 düşük**: ortalama 5,12'ye karşı 5,97 mm/gün, sapma −0,85 mm/gün, MAE 1,00, RMSE 1,16, günlük korelasyon 0,93. 2020'de −%12, 2021'de −%16,5; her ay düşük (Temmuz −%12…−%16, Ekim −%5…−%11).
- İl merkezi hücresi −%24, il ortalaması −%18: Kahramanmaraş'ta il tablosundaki tek hücre sahayı temsil etmiyor.
- Kap: saha sezon Kp'si (ETo/Epan) 0,62 (2020: 0,60, 2021: 0,64); AgERA5 ET₀/Epan 0,53.
- Neden çözülmedi. Saha ölçümleri Temmuz–Ekim ortalaması Tmax 32,5 °C, U2 2,2–2,3 m/s, Rs 22 MJ/m²/gün; AgERA5 girdileri günlük olarak bu turda karşılaştırılmadı. Tek nokta, iki sezon: genelleme yapılmaz. TAGEM–DSİ istasyon karşılaştırmasında AgERA5 Güneydoğu'da yüksekti; bu saha onun tersini gösteriyor.

## Don takvimi: Karaoğlu 2014 (10 Aralık 2026)

Kaynak: Karaoğlu, M. (2014). Frost Calendar of Turkey. Italian Journal of Agrometeorology 2/2014: 61–67, Tab. 1. Veri MGM'nin, 81 il istasyonu, 1978–2012. Tablo `datasets/iklim/don_takvimi_karaoglu2014.csv` dosyasında, kaynakta yazıldığı gibi (GG/AA). PDF depoda yok, lisans doğrulanmadı; depoda yalnız tablo tarihleri var.

- **Eşikler.** Hava minimumu −4, −2, 0 °C (2 m, siper içinde); çim minimumu 0 °C (10 cm, açık hava; hava 0 °C'nin üstündeyken yüzeyde "gizli don"); günlük ortalama 5 °C (gelişme dönemi başı ve sonu). Her eşik için ilkbaharda ve sonbaharda dönemin en erken ve en geç tarihi var.
- **Okuma.** Bunlar 35 yılın uç tarihleridir. Olasılık ya da ortalama değildir; yıllık seri yok.
- **Kontrol.** Tablo sayfa görüntüsüyle karşılaştırıldı (Adana, İçel, Osmaniye, Van, Zonguldak satırları). İl adlarında Ğ, İ ve Ş metinden düşmüştü; eşleme plakalı il tablosuyla yapıldı.
- **Kaynakta çelişkili iki değer.** İkisi de `kaynak_notu` sütununda işaretli ve hesaba katılmıyor:
  - Elazığ'ın sonbahar 5 °C en erken tarihi 29/01 basılı.
  - Şırnak'ın ilkbahar çim minimumu son tarihi (14/04), hava minimumu son tarihinden (19/04) erken.
- `app/don_takvimi.py`:
  - `takvim(il)`: eşik tarihleri, son ilkbahar ve ilk sonbahar donu aralıkları, en güvenli dönem (gün).
  - `ekim_don_kontrolu(il, "GG-AA")`: ekim gününün son don tarihlerine göre yerini verir: `hic_bir_yil_sonrasinda_don_yok`, `bazi_yillarda_sonrasinda_don` ya da `her_yil_sonrasinda_don`.

**Rehber ekim günü ile karşılaştırma.** `datasets/iklim/don_rehber_ekim_karsilastirma.csv`, `python -m app.don_takvimi uret` ile üretilir. Dört dona duyarlı yazlık ürünün TAGEM–DSİ 2017 ekim günü (il merkezinin bölgesi, on günlük dilimin ilk günü) karşılaştırıldı:

| Ürün | İl | Hava 0 °C: hiçbir yıl sonrasında yok | Çim 0 °C: hiçbir yıl sonrasında yok |
|---|---:|---:|---:|
| Mısır (dane) | 81 | 36 | 15 |
| Pamuk | 39 | 15 | 5 |
| Domates (yer) | 81 | 44 | 22 |
| Karpuz | 77 | 17 | 3 |

Rehberin ekim günü çoğu ilde son don penceresinin içinde kalıyor; yani 1978–2012'de en az bir yıl o günden sonra 0 °C görülmüş. Örnek: Adana'da pamuk ekim günü 11 Nisan, son don en geç 11/04. Bu bir hata değil, rehber ekimi ortalama koşula göre veriyor. Ama uç yılda don riskini gösteriyor. Çim minimumunda pencere daha geç kapanıyor: karpuzda 6 ilde ekim günü, çim donunun görüldüğü en erken son tarihten de önce.


## İl kuraklık arşivi: SPI ve SPEI, 1981–2025 (10 Aralık 2026)

`python -m app.iklim_gostergeler` komutu iki dosya yazar: `datasets/iklim/kuraklik_spi_spei_il_aylik.csv.gz` (2,9 MB) ve manifest.

**Girdiler**
- Yağış: CHIRPS il alanı ortalaması.
- ET₀: AgERA5 FAO-56 il ortalaması.
- İki kaynak bağımsızdır (uydu+istasyon ile yeniden analiz) ve aynı il sınırına dayanır.
- Manifest üç girdi dosyasının SHA-256'sını tutar; test, dosya ile manifesti karşılaştırır.

**Kapsam**
- 81 il, 1981–2025, 1/3/6/12 aylık ölçek: 173.502 satır.
- SPI 173.502 değer, SPEI 173.456 değer.

**Kalibrasyon**
- Her il, ölçek ve takvim ayı için 45 yılın tamamı kullanılır (WMO eşiği en az 30 yıl).
- Boş ay doldurulmaz: o ay ve ölçek için indeks yazılmaz, neden satıra girer. Gerçek arşivde boş ay yok.

**Sınırlar**
- SPEI'nin 46 değeri, oturtulan genelleştirilmiş lojistik dağılımın sınırı dışında kalıyor. Bu değerler boş bırakıldı, satıra neden yazıldı.
- Her seri için uyum işareti var (`spi_uyum`, `spei_uyum`). Kalibrasyon dizisinde indeks ortalaması 0±0,25 ve standart sapması 0,8–1,25 ise seri "iyi", değilse "zayıf" olarak işaretlenir. Değer silinmez.
  - SPEI'de 112 seri (5.040 satır, %2,9) zayıf. Bunlar ağırlıkla Güneydoğu ve Doğu illerinin Temmuz–Ekim, 1 ve 3 aylık serileri: yağış neredeyse sıfır, denge ≈ −ET₀, dağılım dar ve çok tepeli.
  - SPI'de zayıf seri 90 satır.
  - Bu illerde yaz kuraklığı için 6 ve 12 aylık ölçek ya da SPI kullanılmalı.

**Makullük denetimi**
- Ülke ortalaması SPEI-12 (Aralık) en kurak yıllar: 2025 (−2,17), 2008 (−1,55), 2020 (−1,32), 1989, 1990.
- En nemli yıllar: 2009, 1988, 1981, 2018.
- Konya SPEI-12 değerleri: 2008 −2,00; 2025 −2,36. Adana 2025: −3,16.
- Bunlar Türkiye'nin bilinen kurak dönemleriyle tutarlıdır; ancak resmî kuraklık ilanı ya da uygunluk kararı değildir.

**Kaynak türü:** model ve uydu türevi; istasyon ölçümü değildir.

### İl kuraklık arşivi, sürüm 2 (10 Aralık 2026)

Kullanıcının getirdiği dış kuraklık paketi (CHIRPS v3 + Hobbins ETos ile SPI/SPEI) incelendi. Paket depoya eklenmedi; işe yarayan yöntem fikirleri mevcut modüle (`app/iklim_gostergeler.py`) alındı. İnceleme sırasında bizim kodda bir hata da bulundu.

- **Hata (L-moment kestiricisi):** SPEI'nin genelleştirilmiş lojistik dağılımı, çizim konumlu α-PWM (`(i − 0,35)/n`) ile kuruluyordu. Bu kestiricinin ağırlıkları toplamı sıfır değil; denge (P − ET₀) sıfırdan uzak olduğunda (kurak yaz aylarında −170 mm gibi) λ2 olduğundan küçük çıkıyor, dağılım dar kuruluyor, indeks uçlara kaçıyordu (örnek: Karaman, Ağustos, 1 aylık: ss 1,44, 1998'de −4,1). Sürüm 1'deki 5.040 "zayıf uyum" işaretinin nedeni buydu. Yansız PWM'e (Hosking 1990; SPEI R paketinin varsayılanı) geçildi: zayıf uyum 5.040 → 0, sınır dışı boş 46 → 0. Kaydırmaya duyarsızlık testi eklendi.
- **Kalibrasyon 1991–2020 (WMO standart normali):** Dağılım bu yıllarla kurulur, 1981–2025'in bütünü bu dağılımla dönüştürülür. 2025 gibi uç bir yıl artık kendi ölçüsünü etkilemez.
- **Yedek dağılımlar:** Lojistik zayıf oturur ya da bir değeri kapsamazsa Pearson III ve GEV (L-moment) denenir; seçilen `spei_dagilim` sütununda. 173.502 satırın 1.302'sinde GEV seçildi.
- **Boş kalanlar (24):** 20 SPI değeri, kalibrasyon döneminde hiç sıfır yağış yokken o yıl sıfır olduğu için (olasılık tanımsız), 4 SPEI değeri hiçbir dağılımın kapsamadığı için boş; nedenleri satırda. Değer uydurulmadı. 90 SPI serisi hâlâ "zayıf" (kurak ayda neredeyse sabit yağış).
- **Sonuç değişimi:** Konya 12 aylık Aralık SPEI 2025: −2,36 → −2,18; 2008: −2,00 → −1,85. İl ortalaması en kurak yıllar: 2025 (−2,22), 2008 (−1,59), 2020 (−1,36).
- **Alınmayanlar:** Hobbins ETos ve 2026 ayları (CHC sunucusu bu ortamda kapalı; editör izni yalnız 1981–2025 CHIRPS indirmesini kapsıyor), ±3,09 kırpma ("hiçbir değer boş bırakılmaz" ilkesi bizim boş bırakma kuralıyla çelişir), uyum testine (KS) göre dağılım seçimi (aynı veriyle iyimser).
- Sürüm 1'in SHA-256'sı manifestte `onceki_surum_sha256` alanında; eski dosya git geçmişinde.

### MGM resmî yağış doğrulaması (10 Aralık 2026)

Editörün yüklediği MGM raporları (14 PDF, 78 MB) `datasets/iklim/mgm_raporlar/` altında, `manifest.json` ile (SHA-256, bayt, sayfa sayısı). Editör kararı (`config/iklim_ham_veri.json`, sürümlü): raporlar bilgi amaçlı, atıfla açık depoda; istasyon ham verisi için yazılı izin kuralı sürer. Mükerrerlik: 14 rapor SHA-256'ya göre tekil; ilk zip'teki 4 PDF, tek tek yüklenenlerle birebir aynı çıktı ve bir kez sayıldı. PDF üst verisindeki başlık güvenilmez (birçoğunda şablondan kalma "2013 Yılı İklim Değerlendirmesi"); başlık metinden okunur.

- **Resmî değerler** (`mgm_resmi_yagis.csv`, 36 satır, `kaynak_turu = resmi_istasyon_alansal`): Türkiye yıllık alansal yağışı 2015–2019, 2023–2025; su yılı 2020/21, 2021/22, 2022/23, 2024/25, 2025/26; 2026 Ocak–Ağustos; 2025 bölge değerleri ve bölge uç illeri. Her satır rapor, SHA-256, sayfa ve kısa alıntı taşır; iki raporda geçen değer bir kez yazılır, ikincisi `teyit` alanına girer. Üretim: `python scripts/mgm_raporlar.py`.
- **Eksik:** 2020, 2021, 2022 takvim yılı raporları verilmedi; editörün tablosundaki değerler (500; 524,8; 503,8 mm) PDF ile doğrulanamadığı için yazılmadı.
- **Karşılaştırma** (`mgm_chirps_karsilastirma.csv`; motor: `iklim_gostergeler.resmi_dogrulama`): CHIRPS alan ağırlıklı Türkiye yağışı MGM'den 2015–2024'te %7,8–31,7 yüksek, 2025'te yalnız %2,2 yüksek (424,0 / 414,9 mm). Korelasyon 0,93 (8 yıl). CHIRPS 1991–2020 normali 653,3 mm, MGM 573,4 mm. Bu yüzden 2025 açığı CHIRPS türevi indekslerde MGM'den büyük: −%35,1'e karşı −%27,6. Mutlak mm ve yüzde için MGM, iller arası ve ay ay göreli izleme için CHIRPS türevi indeksler.
- **462/424 ve 706/653 mm farkı:** 462 ve 706 mm 81 ilin ağırlıksız ortalaması (Rize ile Konya eş ağırlıkta); 424 ve 653 mm il alanıyla ağırlıklı. MGM'nin alansal ortalamasıyla karşılaştırılabilir olan ağırlıklı değerdir. Paketin kendi girdisi de aynı ağırlıkla 425,5 / 655,1 mm verir; yani veri değil ortalama yöntemi farklıydı.
- **Dış kuraklık paketiyle anahtar karşılaştırması** (`kuraklik_dis_paket_karsilastirma.json`): paket 177.940 satır; AgroEngine 173.502. Fark 4.438 satır, hepsi pakette: 2.170 Türkiye geneli, 2.268 2026 ayı. AgroEngine'de olup pakette olmayan anahtar yok. Sürüm 2 ile: SPI r 0,997, SPEI r 0,973. SPEI farkı ET₀ kaynağından (AgERA5/Hobbins: Ocak 1,24, Temmuz–Ağustos 0,89); yağış girdisi aynı (oran 0,996–1,002). Sürüm 1 (#283) ile SPEI r 0,962 idi.

## NASA POWER (11 Aralık 2026)

FAO-56 ET₀ için istasyonlarda eksik olan nem, rüzgâr ve ışınım, ücretsiz ve anahtarsız NASA POWER'dan alınacak. `.github/workflows/nasa-power-indir.yml` yalnız elle çalışır. 81 il ağırlık merkezi, NOAA GHCN istasyonları ve Kahramanmaraş A kabı sahası için günlük T2M, T2M_MAX, T2M_MIN, T2MDEW, RH2M, WS2M, ALLSKY_SFC_SW_DWN (MJ/m²/gün), PRECTOTCORR ve PS indirir (varsayılan 1981–2025). Sonuç `veri-nasa-power` Release ekine konur; main ve data dallarına yazmaz. `.github/workflows/nasa-power-aylik.yml` her ayın 8'inde 06.41 TSİ'de bütün seriyi 1981'den dünkü güne kadar tazeler; aynı adlı ek yenilenir.

Bu oturumun ağı `power.larc.nasa.gov` adresine izin vermediği için indirme GitHub makinesinde yapılır. Veri model ve uydu türevidir (MERRA-2, CERES), ölçüm değildir. İlk iş: Kahramanmaraş sahasında saha sıcaklığını NASA POWER nem, rüzgâr ve ışınımıyla birleştirip saha FAO-56 ET₀'ıyla karşılaştırmak. AgERA5 aylık karması sahaya göre %13 düşük kalmıştı.

### NASA POWER nokta × ay özeti (11 Aralık 2026)

`scripts/nasa_power_ozet.py` ham günlük dosyayı nokta × ay özetine çevirir.
- Girdi: `veri-nasa-power` Release eki, `nasa_power_gunluk_1981_2025.csv.gz` (53 MB, SHA-256 manifestle tuttu).
- Çıktı: `datasets/iklim/nasa_power_nokta_aylik.csv.gz` ve künye manifesti. 141 nokta × 540 ay = 76.140 satır, 2,5 MB.
- Ham günlük dosya depoya konmaz.

Özetin kuralları:
- Ayın bir gününde değeri olmayan değişkenin o ay özeti boştur. Örneğin ışınım 1981–1983'te büyük ölçüde boştur.
- `don_gunu`: T2M_MIN < 0 °C olan günlerin sayısı. Bu suyun donma noktasıdır, ürüne özgü zarar eşiği değildir.
- `thi_gunluk_ort_*`: günlük ortalama sıcaklık ve nemle hesaplanan NRC (1971) THI (`app.iklim_thi.thi`). Öğle THI'si değildir; stres eşiği yazılmaz.

**Çapraz kontrol** (ölçülmüş, depodaki veriyle):
- Aylık ortalama en yüksek sıcaklık, NASA − AgERA5 il tek hücresi, 81 il, 2015–2025, n = 10.692: ortalama +0,99 °C, medyan +0,94 °C. Mutlak farkın 90. yüzdeliği 4,03 °C.
- 1991–2020 yağış toplamı, NASA nokta / CHIRPS il alanı ortalaması: medyan 0,81, aralık 0,43–1,22. Nokta ile alan ortalaması aynı şey değildir.

**Temsil sınırı (Çukurova).** NASA POWER değeri 0,5°'lik hücrenin değeridir; istasyon noktası yalnız konumu belirler. Aralık–Mart don günü, 1992–2025 kış medyanı:

| Nokta | Hücre rakımı | Don günü (medyan / en çok) |
|---|---|---|
| Mersin istasyonu (kıyı) | 1.332 m | 62 / 108 |
| İncirlik (Adana ovası) | 81 m | 11 / 50 |
| Adana il ağırlık merkezi | 654 m | 29,5 / 82 |

Mersin kıyısını bu hücre temsil etmez. Bu yüzden NASA POWER narenciye donu için kullanılmaz. Ovada da don sayısı istasyon ölçümüyle karşılaştırılmadan yorumlanmaz; MGM istasyon kaydı hâlâ eksiktir. Kullanım alanı: rakımı ovaya yakın hücrelerde nem, rüzgâr, ışınım ve THI.

**Karar kaydı.** Yukarıdaki kaynak tablosu ve açık soru 1, editörün 11 Aralık 2026 kararıyla (#303 birleştirildi, iş akışı çalıştırıldı) güncellendi.
## ERA5-Land saatlik: karşı uçtan indirme (11 Aralık 2026)

#260 ham veriyi 2015-01'den ileri doğru indiriyor (11 Aralık 11.50'de 2022-08'deydi; Release'te 2015-01 – 2022-04). Kalan ayları hızlandırmak için `.github/workflows/era5-land-saatlik-geri.yml` 2025-12'den geriye doğru indirir.
- İstek #260 ile aynı. Dosyalar doğrudan `veri-era5-land-saatlik` Release ekine konur, yanında `.sha256` ile.
- Her aydan önce Release ve #260 dalı okunur. Ay zaten varsa ya da #260'ın vardığı son aya iki ay kalınca durulur; böylece iki taraf aynı ayı indirmez.
- Bir çalıştırma en çok yaklaşık 5,5 saat sürer; kalan aylar için başlangıç ayı girdisiyle yeniden çalıştırılır.
- ECMWF kullanıcı başına aynı anda 10 isteğe izin verir ve ERA5-Land için ayda bir istek önerir. #260 ile birlikte aynı anda iki istek olur.
- Bu yolla gelen aylar main'deki manifestte yok; manifest, iki taraf buluşunca Release eklerinden tek seferde güncellenecek.

### Sunucuda tazeleme (23 Aralık 2026)

`app/veri_tazele.py` haftada bir depodaki NASA POWER özetinden sonraki yılları okur ve tamamlanan ayları ekler. Depo dosyası değişmez; birleşik kopya sunucuda `$STATE/veri-taze` klasöründedir ve motorlar onu okur. 141 noktanın hepsi okunamazsa `veri-nasa-power` Release kopyasına bakılır; o da olmazsa eldeki kopya kalır. CHIRPS, ERA5-Land ve MEDAS dosyaları yılda bir elle yenilenir; süreleri `config/veri_takvimi.json` içindedir ve geçince motor bekçisi bildirir.
