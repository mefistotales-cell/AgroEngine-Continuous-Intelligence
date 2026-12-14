# AgroEngine bilgi hazinesi: kapsam raporu (ilk teslimat)

Tarih: 14 Aralık 2026, 21.30 TSİ civarı. Main: `85220cf` (#481). Yalnız okuma yapıldı: data dalı (`archive/research.duckdb`, `archive/TARGET_PROGRESS.md`, `archive/server-status.json`) ve `test/server-stress-24h` dalındaki saatlik raporlar. Hiçbir dala yazılmadı, sunucuya ve canlı siteye dokunulmadı, iş akışı tetiklenmedi.

Eşlik eden tablo: `eksik_92_durum.csv` (93 satır).

## 1. Eksik listesi nerede, kaç madde

- Dosya: `config/bilgi_hazinesi_eksikleri.json` (okunur hâli `docs/BILGI_HAZINESI_EKSIKLERI.md`). PR #285 ile girdi, tarihi 10 Aralık 2026.
- Belge "92 eksik" diyor. Dosyada bugün **93 madde** var. Fark `hay-11` (il bazında hayvan sayıları): #287 ile sonradan eklenmiş, belgenin özet satırı güncellenmemiş.
- Ayrıca 7 saha kanıt talebi var (saha-01…07). Bunlar eksik sayısına girmiyor, durumları hâlâ "kanit_gerekli".
- Mustafa'nın 16.55'te saydığı liste (TÜİK, Lens, WIPO, USPTO, OpenAlex 429, Springer, Feedipedia, MGM) bu 93 maddeden ayrı. O liste erişim engellerinin listesi, karşılığı `docs/DIS_KAYNAK_ERISIM.md` içinde (bölüm 6).

## 2. 93 maddenin durumu

Kural: "tamamlandı" ancak editör ya da uzman doğrulamasıyla yazılır (`app/knowledge.py`, `_check_closure`). Satır artışı ya da anahtar kelime eşleşmesi kanıt sayılmadı.

| Durum | Sayı |
|---|---|
| Tamamlandı | 0 |
| Kısmi | 37 |
| Başlanmadı | 54 |
| Erişim engelli | 2 (hay-11 MEDAS, ikl-01 MGM ham istasyon verisi) |

Notlar:
- Başlanmadı sayılan 54 maddenin 13'ünde 11 Aralık'taki eksik araştırma turundan (#289) kalma `gap_closure: devam_ediyor` kaydı var. Bunlarda elde yalnız aday künye var, tam metin okunmadı, insan denetimi yapılmadı. Bu yüzden ilerleme sayılmadı.
- 10 Aralık'a göre "başlanmadı"dan "kısmi"ye geçenler: eko-06 (fiyat yarısı), eko-08 (destek katsayıları), bil-04 (ortalama ± hata ayrıştırıcısı), paz-02 (FAOSTAT ticaret), paz-04 (USDA PSD), pol-02 (Resmî Gazete katsayıları). Hiçbiri kapanmadı.
- Hazinede 17 `gap_closure` kaydı var, hepsi 11 Aralık tarihli. O günden beri hiçbir motor yeni kapanış kaydı yazmamış. 4'ü "kismi" (eko-02, yem-01, hay-06, ikl-09), 13'ü "devam_ediyor".

Hazineye göre durum dağılımı:

| Hazine | Madde | Kısmi | Başlanmadı | Engelli |
|---|---|---|---|---|
| Ekonomi ve maliyet | 9 | 6 | 3 | 0 |
| Hayvancılık | 11 | 3 | 7 | 1 |
| Yem | 9 | 3 | 6 | 0 |
| Toprak | 6 | 1 | 5 | 0 |
| Su | 10 | 5 | 5 | 0 |
| İklim | 12 | 6 | 5 | 1 |
| Teknoloji | 7 | 0 | 7 | 0 |
| Bilimsel kanıt | 10 | 8 | 2 | 0 |
| Pazar | 10 | 4 | 6 | 0 |
| Politika | 9 | 1 | 8 | 0 |

## 3. Alanlara göre ne var, ne yok

Sayılar data dalındaki `research.duckdb` (son eşitleme 14 Ara 20.43 TSİ) ve `TARGET_PROGRESS.md`'den. "Aday" doğrulanmış demek değil.

| Alan | Ne var | Tam metin / üstveri | Türkiye / dünya | Doğrulanmış | Ne yok |
|---|---|---|---|---|---|
| Üretim maliyetleri | cost_observations 2.565 satır (2.548 aday). 2.405'i ABD (USDA ERS CSV). ABD dışı 160 satır: DergiPark makaleleri, USK süt maliyeti, Tarsus mısır, Adana buğday. TÜİK il işçilik ücreti 35 il (#293), Tarım-GFE endeksi (#353), 1 fizibilite (mısır damla, 5 girdinin 4'ü varsayım). | Makale PDF'lerinden literal değer | Ağırlık ABD'de | Editör onaylı maliyet ürünü 0. #352 dış raporda 21 değer doğrulandı. Maliyeti olan il 1/81. | 17 üründe Türkiye maliyeti, makine amortismanı, hasat-nakliye-depolama-kurutma, başabaş, işletme ölçeği, pilot 6 ilde tam hücre |
| Hayvancılık | livestock_records 30.460 satır (tekil 19.350). FAO 28.369, USK 1.199, yem.org.tr 892. | Resmî tablo, üstveri yok | Türkiye 6.482, 7 ülke dünya | Kanıt düzeyi K3 ölçüm 18.733, K4 model 6.870, K2 tahmin 3.599. Editör doğrulaması yok. | Irk bazında verim, yem dönüşümü, buzağı kaybı, hastalık ekonomisi, ahır enerji-su, mera, il hayvan sayısı |
| Yem | feed_nutrient 603 kayıt (28 yem, 5 kaynak, hepsi TR, makale tablolarından). Dış tablolar 8.916 değer yalnız yerel kullanım (#273), Feedipedia iç kullanım (#465). | Makale tablosu | Türkiye | 0 (hepsi aday) | Bölgesel kaba yem HP/NDF/ADF, sindirilebilirlik, mikotoksin, işleme teknolojisi etkisi; narenciye posası ve full-fat soya için TR ölçümü |
| Tarımsal teknoloji | technology 20 kart (#271). Her kartta yatırım, işletme maliyeti, TRL, Türkiye uyumu "bilinmiyor". global_cozumler20 görevleri (#435). | Üstveri + pilot notu | Ülke çoğunlukla bilinmiyor | 0 | Yatırım/işletme maliyeti, saha başarısı, bakım, olumsuz sonuç, Türkiye uygunluğu |
| Patent ve Ar-Ge | Patent kaydı 0. EPO açık kanalı ve OPS/Lens istemcisi hazır (#455). CORDIS 1.389 proje, 62'si Türkiye ortaklı (#336). Ar-Ge ön tarama (#452). | Üstveri | Dünya | 0 | Patent no, aile, IPC/CPC, yasal durum; patent ile makale bağı; teknolojik boşluk listesi |
| Bilimsel kanıt | research 234 tekil kayıt: 191'i yalnız künye, 43'ünde bulgu metni. Europe PMC JATS + Docling çıkarımı (#279), bilim pilotu 20 görev (#432), tablo ayrıştırıcı (#456). | 43 tam metin, 191 üstveri | Konum yazan 43 kaydın çoğu Türkiye | Bilimsel olarak doğrulanmış kayıt sayısı ölçülmüyor (TARGET'taki 68 "doğrulandı" USDA PSD sayısal veri, makale değil) | Belirsizlik ve etki büyüklüğü, çelişen sonuç analizi, meta-analiz, DergiPark tam metin kanalı |
| İklim, su, toprak | CHIRPS yağış 1981–2025 81 il (#252), ERA5-Land 2015–2025 (#339), NASA POWER 1981–günümüz (#303), SPI/SPEI (#284), MGM 14 rapordan resmî yağış (#286), SoilGrids 250 m ve 1 km (#332, #334), DSİ tarifeleri (#333), AQUASTAT (#365). | Tablo ve ızgara | Türkiye | MGM raporları ölçüm; CHIRPS, ERA5, NASA POWER, SoilGrids model/uydu | MGM günlük istasyon verisi, ölçülmüş ışınım, toprak üstü minimum sıcaklık, tuzluluk, laboratuvar toprak analizi, kuyu seviyesi, ölçülmüş bitki su tüketimi |
| Resmî istatistik (yatay) | regional_statistics 533.668 satır (TÜİK MEDAS), 81 il × 23 ürün hücrelerinin %92,1'i eşleşti ve tutarlı | Resmî tablo | Türkiye | A1 test edilen kısım | Tam kapsanan il ve ürün yok (%0) |

Yeni araştırma alanları:

| Alan | Durum |
|---|---|
| Bitki genetiği, çeşit performansı | Envanterde madde yok. NVT "izin gerekli" (#482 ile birleşti). TTSM tescil raporları PDF'te 401 veriyor, izin yazısı gitti. Hazinede kayıt 0. |
| Yan ürün ekonomisi | `yan_urun_ekonomisi` programı tanımlı (#470), kayıt 0. yem-04 başlanmadı. |
| Hasat sonrası kayıplar | paz-08 başlanmadı. Gündemde yatay konu olarak tanımlı, kayıt 0. |
| Başarısız teknolojiler | `basarisiz_teknoloji_arsivi` programı tanımlı, kayıt 0. Teknoloji kartlarında "olumsuz sonuç" alanı 20/20 bilinmiyor. |
| Finansman, sigorta | pol-04 (TARSİM) ve pol-05 (kredi) başlanmadı. |
| Kooperatif, ortak makine | Envanterde ayrı madde yok. eko-04 ve pol-06 başlanmadı. |
| Gübre verimliliği | FAOSTAT gübre kullanımı ülke düzeyi (#323). Dekar başına gübre eko-02 içinde, kısmi. Verimlilik (kg ürün / kg N) kaydı yok. |
| Tarımsal enerji ekonomisi | EPİAŞ kaynağı kayıtta (#409), hay-07 ve sulama elektriği tarifesi yok. |
| Ölçeğe göre fizibilite | eko-07 ve tek-06 başlanmadı. Fizibilite 1 tane. |

PR durumu: 10 Aralık'tan bu yana 216 PR birleşti (#252–#481). Rapor yazıldığında açık PR yalnız #482'ydi (NVT izin gerekli); sonradan birleşti.

## 4. En önemli 20 bilgi açığı

Ölçüt: Türkiye çiftçisine faydası, araştırma ağırlıkları (%25 teknoloji, %25 hayvancılık-yem, %25 maliyet, %15 patent, %10 iklim-su-toprak) ve kaynağa erişilebilirlik. Kuyruk bağlantısı: `app/arastirma_kuyrugu.py` her açık envanter maddesi için `eks-<id>` görevi açar; alan eşlemesi `app/arastirma_gundemi.siniflandir` ile hesaplandı.

| Sıra | Açık | Durum | Kuyruk bağlantısı |
|---|---|---|---|
| 1 | eko-02 Dekar başına girdi miktarları (pilot 6 il, 9 ürün) | kısmi | eks-eko-02, alan üretim maliyetleri |
| 2 | eko-01 17 üründe Türkiye bölgesel dekar maliyeti | kısmi | eks-eko-01, üretim maliyetleri |
| 3 | hay-01 Irk bazında süt ve et verimi (TR ölçümü) | başlanmadı | eks-hay-01, hayvancılık-yem |
| 4 | yem-02 Bölgesel kaba yem kalitesi (mısır silajı, yonca) | başlanmadı | eks-yem-02, hayvancılık-yem |
| 5 | tek-01 Teknolojilerin Türkiye yatırım ve işletme maliyeti | başlanmadı | eks-tek-01, tarım teknolojisi |
| 6 | eko-04 Makine amortismanı, bakım, hizmet bedeli | başlanmadı | eks-eko-04, üretim maliyetleri |
| 7 | hay-03 Buzağı kaybı, döl verimi, laktasyon | başlanmadı | eks-hay-03, hayvancılık-yem |
| 8 | Patent kayıtları: no, aile, IPC/CPC, yasal durum, ilgili makale | yeni | Kuyrukta yok, eklenmeli. `patent_arge` alanının `kuyruk_konulari` listesi boş |
| 9 | tek-07 Türkiye'deki gerçek saha denemeleri | başlanmadı | eks-tek-07, tarım teknolojisi |
| 10 | eko-06 Başabaş fiyatı ve kâr marjı | kısmi | eks-eko-06, üretim maliyetleri |
| 11 | hay-02 Yem dönüşüm oranı | başlanmadı | eks-hay-02, hayvancılık-yem |
| 12 | tek-03 Teknolojilerin patent durumu | başlanmadı | eks-tek-03, ama alan "tarım teknolojisi" sayılıyor, patent ağırlığı almıyor |
| 13 | yem-06 Mikotoksin Türkiye örnek sonuçları | başlanmadı | eks-yem-06, hayvancılık-yem, hasat sonrası |
| 14 | Çeşit performansı (TTSM tescil raporları, çok yıllı denemeler) | yeni | Kuyrukta yok, eklenmeli |
| 15 | eko-07 İşletme ölçeğine göre maliyet | başlanmadı | eks-eko-07, üretim maliyetleri |
| 16 | hay-05 Hastalıkların ekonomik yükü | başlanmadı | eks-hay-05, hayvancılık-yem |
| 17 | Başarısız teknoloji kayıtları | yeni | Program var (`basarisiz_teknoloji_arsivi`), envanter maddesi yok, eklenmeli |
| 18 | tek-06 Teknolojinin işletme ölçeğine uygunluğu | başlanmadı | eks-tek-06, tarım teknolojisi |
| 19 | su-10 Kısıntılı sulamada verim-su fonksiyonu | başlanmadı | eks-su-10, iklim-su-toprak |
| 20 | ikl-07 Ürünlere göre sıcaklık ve don eşikleri | başlanmadı | eks-ikl-07, iklim-su-toprak |

Dağılım: maliyet 5, hayvancılık-yem 6, teknoloji 5, patent 2, iklim-su-toprak 2. Patent 2/20 ile hedefin (%15) altında kaldı, çünkü envanterde patent için tek madde var.

## 5. Ağırlıkların gerçek görev dağılımına etkisi

Kısa sonuç: **etki ölçülemiyor.** Nedenleri:

1. Sunucu testi `9239269` kodunda çalışıyor (#463, 14 Ara 16.25 TSİ). Ağırlıkları tanımlayan #470 (18.41 TSİ) ve kuyruğa bağlayan #473 (19.13 TSİ) bu kodda yok. Yani test boyunca ağırlıklar sunucuda hiç çalışmadı.
2. #473'te ağırlık yalnız eşit puanlı görevler arasında sıra belirliyor, puanı değiştirmiyor. Etkisi zaten küçük olacak.
3. Saatlik raporlar görevi iş adıyla yazıyor (tam_metin, bilim, tob_belge…), araştırma alanını yazmıyor.

Ölçülebilenler:

**a) Kuyruğun alabileceği görev havuzu (93 envanter maddesi, `siniflandir` ile):**

| Alan | Hedef | Havuzdaki pay |
|---|---|---|
| Tarım teknolojisi | %25 | 7 madde, %7,5 |
| Hayvancılık ve yem | %25 | 20 madde, %21,5 |
| Üretim maliyetleri | %25 | 13 madde, %14 |
| Patent ve Ar-Ge | %15 | 0 madde, %0 |
| İklim, su, toprak | %10 | 28 madde, %30 |
| Alanı yok (bilim, pazar, politika) | yok | 25 madde, %27 |

Havuz hedefle uyuşmuyor. Patent alanına hiçbir görev düşmüyor, iklim-su-toprak üç kat fazla.

**b) Saat 01–04'te çalışan 165 görev (test dalı, yalnız okundu):** alanı belli olan 14 görev var: teknoloji 6 (agtech), maliyet 3, hayvancılık-yem 2, iklim-su-toprak 2, patent 1. Ayrıca piyasa/borsa 3. Kalan 148 görev genel iş (tam_metin 24, tob_erisim 23, bilim 18, tob_belge 17, kuyruk_kesfi 11…). Örneklem çok küçük, sonuç çıkarılamaz.

**c) İçerik göstergesi (görev değil):** TOB belge işleyicisinin işlediği 56 belgenin konusu: hayvancılık-yem 23 (%41; yem bitkileri 17 dahil), maliyet 6 (%11), iklim-su-toprak 5 (%9), teknoloji 2 (%4), Ar-Ge 1 (%2), diğer 19 (%34).

Ölçüm için öneri (bu turda kod değişikliği yapılmadı): görev günlüğüne ve saatlik rapora "gündem alanı" sütunu eklensin; `patent_arge` için `kuyruk_konulari` ya da envantere patent maddeleri eklensin. İlk gerçek ölçüm, test bitip #473 sunucuya geçtikten sonra (15 Ara 16.27 TSİ sonrası) yapılabilir.

## 6. Erişim engelleri (16.55 listesinin karşılığı)

| Kaynak | Engel | Durum |
|---|---|---|
| TÜİK MEDAS | Bu ortamdan kapalı | Editörün Excel indirmesi gerekiyor. SDMX anahtarı sunucuda (#466). |
| Lens.org | Belirteçsiz 401 | Ücretsiz belirteç gerekli |
| WIPO | Ücretsiz API yok | PATENTSCOPE web araması; EP yayınları EPO açık kanalında (#455) |
| USPTO | Anahtarsız 401 | Ücretsiz ODP anahtarı ya da toplu dosyalar |
| OpenAlex | Günlük ortak bütçe bitince 429 | Anahtar desteği eklendi (#465, #459) |
| Springer | Tam metin ücretli | Yalnız açık erişim yolları (Europe PMC, Unpaywall, CORE) |
| Feedipedia / INRAE | Lisans | Yalnız iç kullanım, git dışında (#465, #273) |
| MGM | Ham veri başvurulu/ücretli | Dilekçe hazır, gönderilmedi; mgm.gov.tr taranmıyor |
| NVT, KTBL | Otomatik çekim yasak | İzin yazıları gönderildi, yanıt takibi kurulu |
| TTSM | PDF'ler 401 | İzin yazısı gönderildi, elle indirme bekliyor |

## 7. Sonraki adımlar

Taslağa güvenli:
- Envantere yeni maddeler: patent kayıtları, çeşit performansı, başarısız teknoloji, kooperatif makine, gübre verimliliği. (Belgedeki "92" özeti 93 olarak düzeltildi, bu PR.)
- 13 "devam_ediyor" maddesinin aday künyeleri tam metinden okunsun, sonra kapanış kaydı yazılsın.

Onay gerekir:
- MGM dilekçesi, TÜİK MEDAS Excel indirmesi, Lens/USPTO ücretsiz anahtarları.
- Sunucuda ağırlık ölçümü için kod değişikliği (test bittikten sonra).
