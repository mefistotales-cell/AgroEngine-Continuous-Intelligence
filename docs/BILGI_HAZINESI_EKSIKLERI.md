# Bilgi hazinesi eksikleri — merkezi envanter

Tarih: 2026-12-10 · main `47f0164` · yayın kapalı (`publish_enabled: false`).

Makine-okunur kaynak: `config/bilgi_hazinesi_eksikleri.json` (şema `config/schemas/bilgi_hazinesi_eksikleri.schema.json`, sınama `tests/test_bilgi_hazinesi_eksikleri.py`). Bu belge o dosyanın okunur hâlidir; ikisi birlikte güncellenir. Dosya **eksik listesidir, veri değildir**: sayısal kayıt taşımaz, kayıt sayımına ve hedeflere girmez.

## 1. Özet

- İncelenen: 25 dal (main, data, 23 görev dalı), PR #198–#283 (açık: #260), `data` dalı `archive/TARGET_PROGRESS.md`.
- 10 bilgi hazinesi, **93 eksik**: başlanmadı 64, kısmi 28, devam ediyor 1; ayrıca 7 saha kanıt talebi. (İlk sürüm 88; denetimde eklenen 4: ikl-10, ikl-11, ikl-12, bil-10; hay-11 (il bazında hayvan sayıları) #287 ile sonradan eklendi. Düzeltme 14 Aralık 2026: önceki özet 92 diyordu, hay-11 sayılmamıştı; hazine tablosu da eski kalmıştı.)
- Yeni motor, yeni veritabanı, yeni iş akışı yok. İş akışı dosyalarına dokunulmadı (dondurma 14 Aralık 2026 13.50 TSİ).
- Bu çalışmada **yeni veri kaydı eklenmedi** (eklenen benzersiz kayıt 0, Türkiye'ye özgü kayıt 0, doğrulanan bilimsel kanıt 0). Neden: bu oturumun ağ ayarı 57 kaynaktan 51'ini engelledi (bölüm 5). Kaynaksız sayı girilmez.

Öncelik: **P0** ekonomi · **P1** hayvancilik, yem, bilim · **P2** teknoloji, toprak, su, iklim · **P3** pazar, politika

| Hazine | Öncelik | Eksik | Başlanmadı | Kısmi | Devam |
|---|---|---|---|---|---|
| Tarımsal ekonomi ve Türkiye üretim maliyetleri | P0 | 9 | 5 | 4 | 0 |
| Hayvancılık | P1 | 11 | 8 | 3 | 0 |
| Yem | P1 | 9 | 6 | 3 | 0 |
| Toprak | P2 | 6 | 5 | 1 | 0 |
| Su ve sulama | P2 | 10 | 6 | 4 | 0 |
| İklim | P2 | 12 | 5 | 6 | 1 |
| Tarımsal teknoloji | P2 | 7 | 7 | 0 | 0 |
| Bilimsel kanıt | P1 | 10 | 5 | 5 | 0 |
| Pazar, ticaret ve lojistik | P3 | 10 | 8 | 2 | 0 |
| Tarımsal destek ve politika | P3 | 9 | 9 | 0 | 0 |

## 2. Dal denetimi ve sınıflandırma

| Dal | Durum | Not |
|---|---|---|
| `main` | birlesti | Ana dal, 47f0164 (10 Aralık 2026) |
| `data` | birlesti | Yalnız source-intake yazar; archive/research.duckdb 81 MB, tuik.duckdb 35 MB, consistency.duckdb 37 MB |
| `ai/claude/era5-land-saatlik` | devam_ediyor | Açık PR #260; tekrar edilmedi |
| `ai/chatgpt/feed-date-utc` | yerine_gecildi | 3 ileri, 200 geri; source_discovery değişikliği sonraki sürümle |
| `ai/claude/agrovoc` | yerine_gecildi | 3 ileri, 157 geri; AGROVOC config main'de |
| `ai/claude/bilgi-edinme-metinleri` | yerine_gecildi | #202 kapandı, #208 ile birleşti |
| `ai/claude/capraz-dogrulama-2` | yerine_gecildi | 1 ileri, 120 geri |
| `ai/claude/chirps-seri` | yerine_gecildi | Yalnız iş akışı dosyası; dondurma nedeniyle birleşmez |
| `ai/claude/development-gaps` | yerine_gecildi | gaps.py main'de |
| `ai/claude/ekim-takvimi-66-il` | yerine_gecildi | #248/#249 birleşti |
| `ai/claude/ekim-takvimi-tagem-dsi` | yerine_gecildi | #254 kapandı; #256 ile kapsandı |
| `ai/claude/groq-limit` | yerine_gecildi | model_draft; bilgi hazinesi dışı |
| `ai/claude/kategori-ince-ayar` | yerine_gecildi | #201 → #208 |
| `ai/claude/kc-fao56` | yerine_gecildi | #234 birleşti |
| `ai/claude/maliyet-hatti-kaynaklar` | yerine_gecildi | #200 → #211 |
| `ai/claude/maliyet-hatti-sure` | yerine_gecildi | #199 → #210 |
| `ai/claude/ollama-local` | kapsam_disi | Sunucu/model katmanı; bilgi hazinesi dışı |
| `ai/claude/resmi-veri-arsivi` | yerine_gecildi | TÜİK/FAOSTAT arşivi main'de |
| `ai/claude/tuik-sdmx` | yerine_gecildi | tuik_sdmx main'de |
| `ai/claude/tuik-sunucu` | kapsam_disi | Sunucu kurulumu |
| `ai/claude/tuik-tablolar` | yerine_gecildi | official_tables main'de |
| `ai/claude/zirai-don-k2` | yerine_gecildi | #203 → #207 |
| `ai/codex/mza-arastirma-gundemi` | yerine_gecildi | 0 ileri |
| `ai/codex/yapay-zeka-katmani` | kapsam_disi | Yol haritası belgesi |
| `ai/grok/neden-plani` | devam_ediyor | 1 ileri, 98 geri; neden araştırması (docs/NEDEN_PLANI.md main'de var, ek CSV birleşmedi) |

`yerine_gecildi`: dalın işi başka bir PR ile main'e girmiş; dal yeniden başlatılmaz. `kapsam_disi`: bilgi hazinesi dışı (sunucu, model).

## 3. Hazineler

### P0 — Tarımsal ekonomi ve Türkiye üretim maliyetleri (`ekonomi`)

**Mevcut (tekrar edilmez):**

- Açık ara kaynaklardan literal maliyet değerleri: 152 değer, 10 ürün (pamuk 44, mısır 17, limon 16, buğday 15, arpa/nohut/mercimek/soğan/şeker pancarı/patates 10'ar), 4 il + Türkiye (Yozgat 70, Adana 41, Hatay 23, Mersin 16) — `config/cost_open_sources.json` (#214, #218, #222)
- AgroEngine hesabı iskeleti, dönüşüm katmanı, 21 kaynaklı girdi fiyatı (2021 ağırlıklı) — `app/agroengine_hesap.py, config/agroengine_girdi_fiyatlari.json, config/agroengine_donusumler.json` (#214, #215, #216, #217)
- Maliyet keşif hattı, sürüm/mükerrer önleme, tahmin dönemi ayrımı — `app/cost_discovery.py` (#210, #211, #265, #266, #267)
- 23 ürün için Türkiye bağlantılı yayın talepleri (kullanım miktarı eksikleri) — `app/agtech_turkiye.py --economic-gaps` (#283)
- İl müdürlüğü maliyet çizelgeleri için bilgi edinme başvuru taslakları — `docs/BILGI_EDINME_MALIYET.md` (#198, #208)
- Ekonomik analiz motoru (NBD, İVO, Monte Carlo); 1 fizibilite (mısırda damla sulama) — `app/economics.py, config/scenario_assumptions.json`

**Tekrar olduğu için atlanan:**

- Maliyet keşif hattı ve ayrıştırıcı yeniden yazılmadı (#210, #211, #222 birleşti).
- ai/claude/maliyet-hatti-kaynaklar ve ai/claude/maliyet-hatti-sure dalları #210/#211 ile yerine geçildi; yeniden başlatılmadı.
- #283 kanıt talepleri yeniden üretilmedi; bu envanter onları referans alır.

**Ölçülen başlangıç durumu:** `{"kaynak": "python -m app.agroengine_hesap gaps (10 Aralık 2026, main 47f0164)", "urun_il_hucresi": 46, "tam_hesaplanan": 0, "bilesen_eksigi": {"mazot": 46, "işçilik": 46, "sulama": 46, "gübre": 45, "ilaç": 45, "tohum": 45, "kira": 22}, "neden": {"kullanım miktarı kaynağı yok": 265, "bölge uyumsuz": 28, "kaynaklı fiyat yok": 6, "miktarın dönemi belirsiz": 4, "dönem uyuşmuyor": 2}, "hedef_raporu": "Güncel maliyet verisi olan ürün 6/25, maliyet verisi olan il 1/81, editör onaylı maliyet ürünü 0 (data dalı archive/TARGET_PROGRESS.md, 2026-12-10)"}`

| Kimlik | Eksik | Durum | Gereken kanıt | Aday kaynaklar | Sonraki adım |
|---|---|---|---|---|---|
| eko-01 | 23 ürün için bölgesel (il/bölge) dekar başına üretim maliyeti; motordaki 23 üründen 17'sinde hiç Türkiye maliyet değeri yok (avokado, muz, narenciye dışı meyveler, zeytin, üzüm, yer fıstığı, biber, domates, karpuz, çeltik, soya, ayçiçeği ile hayvansal ürünler) *(mevcut: config/cost_open_sources.json)* | kismi | resmi_istatistik | TEPGE ürün raporları, il tarım ve orman müdürlüğü maliyet çizelgeleri (bilgi edinme), ziraat odaları, ticaret borsaları, DergiPark, YÖK Tez | Bilgi edinme başvurularının (docs/bilgi_edinme) editör tarafından gönderilmesi; DergiPark'ta ürün başına hedefli sorgu (robots kurallı). |
| eko-02 | Dekar başına girdi kullanım miktarları (gübre saf besin ve ticari, tohum, ilaç, mazot, su) — maliyet motorundaki 265 eksiğin ana nedeni *(mevcut: config/agroengine_hesap.json (Adana Bolat 2023, Hatay Semerci ve Çelik 2019))* | kismi | bilimsel_deney | DergiPark işletme anketleri, YÖK Tez Merkezi, TAGEM enstitü raporları | #283 kanıt taleplerindeki yayınlardan tablo-sayfa referanslı miktar çıkarımı (Adana, Hatay önce; sonra Konya, Şanlıurfa, İzmir). |
| eko-03 | İşçilik ücreti (saat/gün, kadın/erkek), arazi kirası, tarımsal sulama elektriği tarifesi — güncel yıl ve il bazında *(mevcut: archive/tuik.duckdb (data dalı))* | kismi | resmi_istatistik | TÜİK tarım işçisi ücret istatistiği (SDMX labor_wage 844 seri hazinede), EPDK tarifeleri, ziraat odası kira rayiçleri | Hazinedeki TÜİK SDMX labor_wage serilerini maliyet motorunun işçilik anahtarına bağlamak (yeni motor değil, eşleme). |
| eko-04 | Makine amortismanı, bakım-onarım, makine kira (hizmet) bedelleri | baslanmadi | karma | TEPGE, ziraat odaları makine kira tarifeleri, üniversite işletme analizleri | Kaynak taraması; ürün değil işlem (sürüm, hasat) bazında birim maliyet. |
| eko-05 | Hasat, nakliye ve depolama maliyetleri (TL/ton, TL/ton-km) | baslanmadi | karma | ticaret borsaları, TMO, lisanslı depo tarifeleri, DergiPark | Pazar-lojistik hazinesi (pazar-07) ile ortak kaynak listesi; tek kayıt, iki hazineden referans. |
| eko-06 | Üretici kâr marjı ve başabaş fiyatı (maliyet ile aynı dönem/il üretici fiyatı) | baslanmadi | karma | TÜİK üretici fiyatları (SDMX producer_price 2.746 seri), ticaret borsaları | Yalnız aynı yıl-il-ürün maliyet ve fiyat birlikte varsa hesap; aksi hâlde 'kanıt gerekli'. |
| eko-07 | İşletme büyüklüğüne göre maliyet farkları (küçük/orta/büyük) | baslanmadi | bilimsel_deney | DergiPark, YÖK Tez, FADN benzeri Türkiye çiftlik muhasebe veri ağı (ÇMVA) | Ölçek kaynakta yazmıyorsa 'belirlenmedi' kalır (docs/GAPS.md kuralı). |
| eko-08 | Tarımsal desteklerin dekar maliyetine etkisi (destek/maliyet oranı) | baslanmadi | resmi_istatistik | Resmî Gazete destek kararları, Tarım ve Orman Bakanlığı, OECD PSE | Politika hazinesi (pol-02/pol-03) ile ortak; destek tutarı maliyet sayılmaz (COST_OPEN_SOURCES kuralı). |
| eko-09 | Mazot, gübre, ilaç ve tohum için güncel (2024–2026) kaynaklı Türkiye girdi fiyatları — mevcut 21 fiyat 2021 ağırlıklı *(mevcut: config/agroengine_girdi_fiyatlari.json)* | kismi | resmi_istatistik | TZOB, TÜİK Tarım-GFE, TİGEM tohumluk fiyatları, EPDK | Fiyat yılı ile miktar dönemini eşleyerek ekleme; endeksleme varsayılan kapalı kalır. |

### P1 — Hayvancılık (`hayvancilik`)

**Mevcut (tekrar edilmez):**

- Dört arşiv (FAOSTAT, TÜİK aktarımı, USK, TÜRKİYEM-BİR), 30.460 türetilmiş kayıt; hazinede 19.311 tekil hayvancılık kaydı — `datasets/hayvancilik/, app/hayvancilik*.py` (#240, #259, #262, #263)
- Taksonomi: 22 alan, 19 sorun, 20 pilot (2 pilot kısmi, 2 agtech #238'de, 16 sonraki) — `config/hayvancilik_taksonomi.json` (#240)
- 81 il aylık THI — `datasets/iklim/thi_il_aylik.csv.gz` (#235)

**Tekrar olduğu için atlanan:**

- Süt maliyeti ve yem maliyeti pilotları (#240) yeniden yapılmadı.
- Robotik sağım, akıllı yemleme ve sıcak stres teknoloji kartları #238/#247'de; kopyalanmadı.

| Kimlik | Eksik | Durum | Gereken kanıt | Aday kaynaklar | Sonraki adım |
|---|---|---|---|---|---|
| hay-01 | Irk bazında süt ve et verimi (Holstein, Simental, Montofon, yerli ırklar; koyun-keçi ırkları) — Türkiye ölçümü | baslanmadi | olcum | TİGEM, Damızlık Sığır Yetiştiricileri Merkez Birliği (soy kütüğü), ICAR, Interbull, DergiPark | Pilot 'hollanda-verim' kapsamında ırk-verim tablosu; Interbull/ICAR yabancı referans olarak ayrı tutulur. |
| hay-02 | Canlı ağırlık artışı ve yem dönüşüm oranı (besi sığırı, kuzu, broyler) | baslanmadi | bilimsel_deney | DergiPark besi denemeleri, TAGEM, USDA | Pilot 'kanatli-fcr' ve besi; deneme koşulu, örneklem, ırk zorunlu alan. |
| hay-03 | Buzağı kayıpları, döl verimi, laktasyon süresi | baslanmadi | olcum | TİGEM işletme raporları, DergiPark, ICAR | Pilot 'buzagi-kayip'. |
| hay-04 | Büyükbaş ve küçükbaş işletme ölçek dağılımı (il bazında) *(mevcut: datasets/hayvancilik (FAOSTAT ülke düzeyi; il ölçeği yok))* | kismi | resmi_istatistik | TÜİK, TÜRKVET/HAYBİS istatistik sayfaları, 2001 GTS | Pilot 'kucuk-aile'; TÜİK tablo erişimi (SDMX anahtarı) editör işi. |
| hay-05 | Bölgesel hayvan hastalıkları ve ekonomik yükü (şap, brusella, LSD, PPR) | baslanmadi | resmi_istatistik | WOAH WAHIS, GKGM, DergiPark | Pilot 'hastalik-maliyet'; WAHIS ülke düzeyi, il düzeyi için bakanlık. |
| hay-06 | Isı stresinin süt verimi kaybı ve ekonomik etkisi (Türkiye ölçümü) *(mevcut: datasets/iklim/thi_il_aylik.csv.gz)* | kismi | bilimsel_deney | DergiPark, Europe PMC, THI arşivi | THI × il süt sığırı sayısı × kaynaklı verim kayıp fonksiyonu; yabancı fonksiyon Türkiye etkisi sayılmaz. |
| hay-07 | Ahır enerji ve su tüketimi (kWh/baş, L/baş/gün) | baslanmadi | olcum | DergiPark, TAGEM, üniversite tezleri | Sorun 'su-enerji'. |
| hay-08 | Süt ve besi işletmesi yatırım maliyetleri (TL/baş kapasite) | baslanmadi | karma | TKDK/IPARD hibe proje bedelleri, kalkınma ajansı fizibiliteleri, DergiPark | Ekonomi motoruna CAPEX girdisi olarak kaynaklı. |
| hay-09 | Mera kapasitesi ve ot verimi (kg KM/da, il) | baslanmadi | olcum | Mera Daire Başkanlığı, TAGEM çayır-mera enstitüleri, DergiPark | Pilot 'yeni-zelanda-mera'. |
| hay-10 | Kanatlı (yumurta, broyler) ve arıcılık ekonomisi (maliyet, il bal verimi) *(mevcut: FAOSTAT ülke düzeyi kayıtlar)* | kismi | resmi_istatistik | TÜİK, BESD-BİR, YUM-BİR, Türkiye Arı Yetiştiricileri Merkez Birliği | Pilot 'bal-il' ve 'kanatli-fcr'. |

### P1 — Yem (`yem`)

**Mevcut (tekrar edilmez):**

- Yem V3 denetimi 9.519 kayıt; 603 satır ortak hazineye — `app/yem_besin.py` (#272)
- Dış tablolar (INRAE/CVB/Feedipedia, 8.916 değer) yalnız yerel, yayımlanmaz; künye dizini depoda — `datasets/hayvancilik/yem_dis_kaynak_dizini.csv, docs/YEM_KAYNAK_ERISIM.md` (#273, #274)
- 3 DergiPark makalesinden 381 besin değeri satırı; besin başına maliyet örneği — `datasets/hayvancilik/yem_besin_degerleri.csv` (#257)
- Türkiye yem eksikleri iç değerlendirmesi — `app/yem_eksik.py` (#274)

**Tekrar olduğu için atlanan:**

- 9.519 kayıtlık denetim ve dış referans tabloları yeniden oluşturulmadı (talimat gereği).

| Kimlik | Eksik | Durum | Gereken kanıt | Aday kaynaklar | Sonraki adım |
|---|---|---|---|---|---|
| yem-01 | Türkiye menşeli yem hammaddelerinin laboratuvar analizleri (kaynak: yalnız 3 makale, 1 işletme) *(mevcut: datasets/hayvancilik/yem_besin_degerleri.csv)* | kismi | olcum | DergiPark, YÖK Tez, TAGEM, il kontrol laboratuvarları | Hedefli DergiPark sorguları (arpa, mısır silajı, yonca, ayçiçeği küspesi, pamuk tohumu küspesi, turunçgil posası). |
| yem-02 | Bölgesel kaba yem kalitesi (HP, NDF, ADF; il/bölge) | baslanmadi | olcum | DergiPark, TAGEM tarla bitkileri enstitüleri | Bölge × kaba yem matrisi. |
| yem-03 | Yerel yemlerin sindirilebilirliği (in vivo/in vitro) | baslanmadi | bilimsel_deney | DergiPark, Europe PMC | Yöntem (in vitro gaz, naylon kese) zorunlu alan. |
| yem-04 | Alternatif yem hammaddeleri (yan ürünler, böcek proteini, narenciye posası) | baslanmadi | bilimsel_deney | Feedipedia (künye), EFSA, DergiPark | Pilot 'alternatif-yem'. |
| yem-05 | Yem işleme teknolojilerinin besin değerine etkisi (peletleme, flake, silaj katkısı) | baslanmadi | bilimsel_deney | Europe PMC, DergiPark | Bilim motoru (science_fulltext) üzerinden; yeni motor yok. |
| yem-06 | Mikotoksin (aflatoksin, DON, zearalenon) araştırmaları ve Türkiye örnek sonuçları | baslanmadi | olcum | EFSA, DergiPark, RASFF | Depoda hiç kayıt yok (grep: 0). |
| yem-07 | Yem fiyatlarının tarihsel değişimi (karma yem, arpa, mısır, saman, yonca) *(mevcut: USK yem fiyatları (hayvancılık arşivi))* | kismi | resmi_istatistik | USK yem fiyat grafikleri, TÜRKİYEM-BİR, TÜİK Tarım-GFE | USK serisine TÜİK Tarım-GFE yem endeksinin eklenmesi. |
| yem-08 | Yem maliyeti ile süt/et verimi ilişkisi (süt-yem paritesi ötesi) *(mevcut: USK 138 parite)* | kismi | karma | USK parite, DergiPark | USK 138 parite kaydı var; verim tarafı hay-01'e bağlı. |
| yem-09 | Türkiye'de karşılaştırmalı besleme deneyleri | baslanmadi | bilimsel_deney | DergiPark, YÖK Tez, Europe PMC | Bilim hazinesinde 'deneme' etiketi + kontrol grubu çıkarımı (bil-02). |

### P2 — Toprak (`toprak`)

**Mevcut (tekrar edilmez):**

- SoilGrids v2.0 1000 m, 81 il × 8 özellik × 3 derinlik × 2 yöntem (1.944 kayıt) — MODEL TAHMİNİ — `datasets/su_toprak/, app/su_toprak.py` (#228, #229)
- ERA5-Land toprak nemi ve sıcaklığı (model) — `docs/IKLIM_KATMANI.md` (#237)

**Tekrar olduğu için atlanan:**

- SoilGrids il ortalaması yeniden çekilmedi.

| Kimlik | Eksik | Durum | Gereken kanıt | Aday kaynaklar | Sonraki adım |
|---|---|---|---|---|---|
| top-01 | İl ve ilçe bazında gerçek laboratuvar toprak analizleri (pH, EC, organik madde, P, K, mikro elementler) — depoda ölçüm türünde hiç kayıt yok | baslanmadi | olcum | TAGEM Toprak Gübre ve Su Kaynakları Merkez Araştırma Enstitüsü, il müdürlüğü toprak laboratuvarları, DergiPark, ÇEM | Ölçüm ve model kayıtları 'kaynak_turu' ile ayrı; bilgi edinme başvurusu taslağı. |
| top-02 | Organik madde, pH ve tuzluluk (EC) haritaları — SoilGrids'te tuzluluk yok *(mevcut: SoilGrids pH, SOC)* | kismi | model | FAO HWSD v2, ESDAC, FAO GSSmap (tuzluluk) | HWSD v2 ve GSSmap il özeti; model sınıfında. |
| top-03 | Toprak derinliği, su tutma kapasitesi, tarla kapasitesi, solma noktası | baslanmadi | model | SoilGrids WRB/hidrolik türevleri, HWSD v2, TAGEM-DSİ 2017 rehber | FAO56 su bütçesi için TAW girdisi. |
| top-04 | Erozyon ve toprak sıkışması | baslanmadi | model | ÇEM erozyon haritası, ESDAC RUSLE, DergiPark | Lisans denetimi önce. |
| top-05 | Ürünlere göre toprak uygunluk koşulları (pH, EC, bünye eşikleri; 23 ürün) | baslanmadi | bilimsel_deney | FAO ECOCROP, TAGEM, DergiPark | Eşikler kaynakla; ölçüm/model ayrımıyla il uygunluk tablosu. |
| top-06 | LUCAS benzeri nokta ölçümleri (Türkiye LUCAS kapsamında değil) | baslanmadi | olcum | LUCAS (AB, referans), üniversite nokta örneklemeleri | LUCAS yalnız yabancı referans; Türkiye ölçümü yerine geçmez. |

### P2 — Su ve sulama (`su`)

**Mevcut (tekrar edilmez):**

- DSİ 2024 seti 9 tablo (sulama alanı, sulama oranı, baraj doluluk 2010–2024, toplulaştırma), AQUASTAT, TÜİK su-atıksu, 2001 GTS sulama; 30.446 kayıt — `datasets/su_toprak/` (#229)
- FAO-56 Kc, ET0 (AgERA5 1981–2025), TAGEM–DSİ 2017 ETc dekadlık — `config/kc_fao56.json, datasets/ekim/` (#233, #234, #246, #256)

**Tekrar olduğu için atlanan:**

- DSİ 2.5/2.13/4.8 tabloları, Kc ve ET0 yeniden işlenmedi.

| Kimlik | Eksik | Durum | Gereken kanıt | Aday kaynaklar | Sonraki adım |
|---|---|---|---|---|---|
| su-01 | Havza bazında sulama kapasitesi ve su potansiyeli *(mevcut: DSİ il tabloları)* | kismi | resmi_istatistik | DSİ, SYGM havza planları | SYGM havza yönetim planları; robots denetimi. |
| su-02 | Sulanmayan alanlar ve nedenleri | baslanmadi | karma | TÜİK, DSİ, DergiPark | Sulanabilir − sulanan farkı; neden kaynaklı. |
| su-03 | Sulama yöntemlerinin dağılımı (salma, yağmurlama, damla; il) *(mevcut: 2001 GTS 2.8–2.9)* | kismi | resmi_istatistik | TÜİK, DSİ 2.9/2.10, TKDK hibe istatistikleri | 2001 GTS sonrası güncel il dağılımı yok. |
| su-04 | Yeraltı suyu seviye geçmişi (kuyu) | baslanmadi | olcum | DSİ yeraltı suyu gözlem, SYGM | Editör elle indirme (DSİ robots kapalı). |
| su-05 | Gölet doluluk geçmişi (baraj var, gölet yok) *(mevcut: DSİ 4.8)* | kismi | olcum | DSİ | 4.8 tablosu yalnız ≥3 hm³ barajlar. |
| su-06 | Sulama suyu fiyatları (DSİ ücret tarifeleri, sulama birlikleri, kooperatif) | baslanmadi | resmi_istatistik | DSİ su kullanım hizmet bedelleri (Resmî Gazete), sulama birlikleri | Maliyet motorundaki 'sulama' eksiğini (46/46) kapatacak ana kaynak. |
| su-07 | Sulama suyu kalitesi ve tuzluluk | baslanmadi | olcum | DSİ su kalitesi, SYGM | Toprak top-02 ile birlikte. |
| su-08 | Sulama randımanı (şebeke, tarla) | baslanmadi | olcum | DSİ, DergiPark | Proje/şebeke bazında ölçüm. |
| su-09 | Ürünlerin gerçek (ölçülmüş) su tüketimi — mevcut ETc model/rehber *(mevcut: TAGEM–DSİ 2017 ETc)* | kismi | bilimsel_deney | FAO WaPOR (uydu, model), TAGEM lizimetre çalışmaları, DergiPark | WaPOR model sınıfında; lizimetre ölçüm sınıfında ayrı. |
| su-10 | Su kısıtı altında üretim ekonomisi (kısıntılı sulama verim-su fonksiyonları) | baslanmadi | bilimsel_deney | DergiPark, Europe PMC, FAO 66 | Ekonomi motoruna kaynaklı girdi. |

### P2 — İklim (`iklim`)

**Mevcut (tekrar edilmez):**

- AgERA5 2015–2025 + ET0 1981–2025, CHIRPS 1981–2025, NOAA ISD/GHCN 59 istasyon, ERA5-Land toprak, THI, SPI/SPEI il aylık, Karaoğlu 2014 don takvimi, 12 kap buharlaşması yayını — `datasets/iklim/` (#219, #231, #233, #235, #237, #246, #252, #255, #258, #283)
- ERA5-Land saatlik 2015 (AÇIK PR, birleşmedi) — `ai/claude/era5-land-saatlik` (#260, #275)
- MGM veri talebi ve istasyon alternatifleri — `docs/MGM_VERI_TALEBI.md, docs/ISTASYON_ALTERNATIFLERI.md` (#237)

**Tekrar olduğu için atlanan:**

- #260 ERA5-Land saatlik ve #283 SPI/SPEI tekrar edilmedi (talimat gereği).
- ai/claude/chirps-seri ve ai/claude/kc-fao56 dalları sonraki PR'larla yerine geçildi.

| Kimlik | Eksik | Durum | Gereken kanıt | Aday kaynaklar | Sonraki adım |
|---|---|---|---|---|---|
| ikl-01 | MGM gerçek istasyon ölçümleri (81 il, günlük) *(mevcut: datasets/iklim/noaa_*)* | devam_ediyor | olcum | MGM (veri talebi), NOAA GHCN (59 istasyon mevcut) | MGM talebinin sonucu bekleniyor (editör). |
| ikl-02 | Toprak üstü minimum sıcaklık | baslanmadi | olcum | MGM | Yalnız MGM ölçer; talebe eklenmeli. |
| ikl-03 | A sınıfı tava buharlaşması (il serisi) *(mevcut: datasets/iklim/kahramanmaras_a_kabi_usta2024.csv)* | kismi | olcum | MGM, DergiPark kap çalışmaları | 12 yayın + Kahramanmaraş serisi var; 81 il yok. |
| ikl-04 | Güneşlenme süresi ve ölçülmüş radyasyon | baslanmadi | olcum | MGM, NASA POWER (model), ECA&D | NASA POWER model sınıfında ayrı. |
| ikl-05 | Dolu ve aşırı hava olayları (olay kaydı) | baslanmadi | olcum | TARSİM hasar istatistikleri, ESWD, MGM | TARSİM il/ürün hasar tabloları; ayrıca G3 ikinci kaynak adayı. |
| ikl-06 | İlçe bazında zirai don geçmişi *(mevcut: config/zirai_don_2025.json, don_takvimi_karaoglu2014.csv)* | kismi | karma | TARSİM, Karar 10396 (722 K2), MGM | İl düzeyi var; ilçe yok. |
| ikl-07 | Ürünlere göre sıcaklık ve iklim risk eşikleri (23 ürün; çiçeklenme donu, sıcak stres) | baslanmadi | bilimsel_deney | FAO ECOCROP, DergiPark, Europe PMC | Eşik tablosu kaynaklı; iklim arşivine eşik uygulaması mevcut kodla. |
| ikl-08 | Gelecek iklim senaryoları (CMIP6, SSP2-4.5/5-8.5; il özetleri) | baslanmadi | model | Copernicus CDS CMIP6, MGM iklim projeksiyonları | Depoda CMIP6 kaydı yok (grep: 0); ham veri main'e girmez, Release eki. |
| ikl-09 | Hayvancılık için THI eşik araştırmaları (Türkiye ırk ve sistemleri) *(mevcut: datasets/iklim/thi_il_aylik.csv.gz)* | kismi | bilimsel_deney | DergiPark, Europe PMC | THI hesabı var; eşik/kayıp ilişkisi yok. |

### P2 — Tarımsal teknoloji (`teknoloji`)

**Mevcut (tekrar edilmez):**

- 20 teknoloji pilotu, ortak hazinede 20 teknoloji kaydı; Türkiye eksikleri, uyarlanabilirlik, OpenAlex sayımı, 20 institutional_gap — `app/agtech*.py, config/teknoloji_eksik.json, docs/agtech/` (#238, #247, #271, #281)

**Tekrar olduğu için atlanan:**

- #281 kapsamındaki 20 teknoloji için genel tarama ve OpenAlex sayımı yeniden yapılmadı.

**Ölçülen başlangıç durumu:** `{"kaynak": "docs/agtech/TURKIYE_TEKNOLOJI_EKSIKLERI.md (#281)", "eksik_boyut_teknoloji_sayisi": {"Türkiye maliyeti": 20, "iklim-toprak uyumu": 20, "patent-lisans": 20, "bakım-servis": 20, "ticarileşme": 20, "işletme ölçeği": 20, "Türkiye saha denemesi": 20, "olumsuz sonuçlar": 19, "ekonomik etki": 18, "TRL": 17}}`

| Kimlik | Eksik | Durum | Gereken kanıt | Aday kaynaklar | Sonraki adım |
|---|---|---|---|---|---|
| tek-01 | Türkiye yatırım maliyetleri (20/20 eksik) | baslanmadi | karma | TKDK/IPARD, kalkınma ajansları, bayi teklifleri (editör) | Kaynak adresi .tr olmayan maliyet Türkiye maliyeti sayılmaz (#281 kuralı). |
| tek-02 | İklim ve toprak uyumu (20/20) | baslanmadi | karma | iklim ve toprak hazinesi, CGIAR, Wageningen | İklim/toprak hazinesindeki il değerleriyle teknoloji eşiklerinin eşlenmesi. |
| tek-03 | Patent ve fikrî mülkiyet durumu (20/20) | baslanmadi | resmi_istatistik | TÜRKPATENT, Espacenet, WIPO PATENTSCOPE | app/agtech_ip.py mevcut; yeni motor yok, yalnız sorgu kayıtları. |
| tek-04 | Teknik servis altyapısı (20/20) | baslanmadi | karma | TOBB sanayi kapasite, üretici/distribütör listeleri | Reklam ile bağımsız kanıt ayrı. |
| tek-05 | Ticarileşme durumu (20/20) | baslanmadi | karma | TÜBİTAK proje çıktıları, CORDIS, EIP-AGRI | — |
| tek-06 | İşletme ölçeğine uygunluk (20/20) | baslanmadi | bilimsel_deney | DergiPark, Wageningen, USDA ARS | — |
| tek-07 | Türkiye'deki gerçek saha denemeleri (20/20) | baslanmadi | bilimsel_deney | TAGEM, TÜBİTAK, DergiPark | Pilot tasarımı saha denemesi sayılmaz; bkz. saha_kanit_talepleri. |

### P1 — Bilimsel kanıt (`bilim`)

**Mevcut (tekrar edilmez):**

- OpenAlex açık erişim, lisans, B0–B6 düzeyi; Europe PMC JATS + Docling tam metin; 68 makale sınaması — `app/comparison/science_fulltext.py, config/bilim_tam_metin.json, docs/BILIM_TAM_METIN.md` (#270, #278, #279, #283)

**Tekrar olduğu için atlanan:**

- Yeni paralel bilim motoru kurulmadı; mevcut science_fulltext genişletilecek.

**Ölçülen başlangıç durumu:** `{"kaynak": "docs/BILIM_TAM_METIN.md (#283)", "yontem_bolumu": 86.8, "deney_tasarimi": 25.0, "orneklem": 51.5, "kontrol_grubu": 5.9, "kosullar": 69.1, "istatistik": 45.6, "tablodan_sonuc": 44.1, "sinirlilik": 47.1, "birim": "% (68 makale)", "hedef_raporu": "Bilimsel yayın kaydı (künye) 5/1000; eksik künye 90 (atıf)"}`

| Kimlik | Eksik | Durum | Gereken kanıt | Aday kaynaklar | Sonraki adım |
|---|---|---|---|---|---|
| bil-01 | Araştırma tasarımı tespiti (%25): tarla dışı (mühendislik/ML, hayvan denemesi) kalıpları *(mevcut: config/bilim_tam_metin.json)* | kismi | bilimsel_deney | mevcut 68 makale örneklemi | Elle etiketlenmiş örnekle kalıp genişletme + regresyon testi. |
| bil-02 | Deney ve kontrol grubu belirleme (%5,9) *(mevcut: app/comparison/science_fulltext.py methods.control)* | kismi | bilimsel_deney | Europe PMC JATS | Kontrol/muamele kalıpları; yanlış pozitif ölçümü. |
| bil-03 | Örneklem büyüklüğü (%51,5) ve deney koşulları (%69,1) *(mevcut: app/comparison/science_fulltext.py methods.sample/conditions)* | kismi | bilimsel_deney | Europe PMC JATS | Kalıp genişletme; 68 makale örneği regresyon kümesi. |
| bil-04 | İstatistiksel sonuç ve belirsizlik sınıflandırma (p, GA, SE) ve etki büyüklüğü karşılaştırma | baslanmadi | bilimsel_deney | Europe PMC JATS tabloları | results[].numbers alanından etki büyüklüğü; yeni alan geriye uyumlu ek. |
| bil-05 | Çelişen bilimsel sonuçların tespiti | baslanmadi | bilimsel_deney | bilim hazinesi | Aynı konu-ürün-gösterge için yön farkı listesi. |
| bil-06 | Türkiye saha çalışmalarının önceliklendirilmesi; DergiPark/TR Dizin tam metin kanalı | baslanmadi | bilimsel_deney | DergiPark (robots kurallı tekil okuma), YÖK Tez, Aperta | Toplu tarama yasak; ULAKBİM veri paylaşımı editör kararı. |
| bil-07 | Sistematik derleme ve meta-analizler | baslanmadi | bilimsel_deney | Europe PMC, OpenAlex type:review, Cochrane/Campbell | — |
| bil-08 | Bilimsel sonuçların ekonomik fizibilite ile ilişkisi *(mevcut: app/agtech_turkiye.py bilim→ekonomi bağı (#281))* | kismi | karma | #281 bilim→ekonomi bağı | economics.py girdisine yalnız B3+ kanıt. |
| bil-09 | Kaynak genişletme: AGRIS, Crossref, DOAJ, CORE, kurumsal OAI-PMH | baslanmadi | bilimsel_deney | AGRIS, DOAJ, CORE (API anahtarı: editör kararı), OAI-PMH arşivleri | Yalnız lisansı uygun belgeler; izinli alan adı listesi PR ile. |

### P3 — Pazar, ticaret ve lojistik (`pazar`)

**Mevcut (tekrar edilmez):**

- TÜİK SDMX üretici fiyatı (2.746 seri), girdi fiyat endeksi (5.427) — `archive/tuik.duckdb (data dalı), app/tuik_sdmx.py`
- FAOSTAT ticaret (hayvancılık arşivi, 8 ülke) — `datasets/hayvancilik/` (#240)
- Göstergeler: producer_price, export_volume, export_value tanımlı — `config/indicators.json`

**Tekrar olduğu için atlanan:**

- ai/claude/tuik-sdmx, ai/claude/tuik-tablolar dalları birleşmiş sürümle yerine geçildi; yeniden başlatılmadı.

| Kimlik | Eksik | Durum | Gereken kanıt | Aday kaynaklar | Sonraki adım |
|---|---|---|---|---|---|
| paz-01 | Üreticinin eline geçen fiyat ile toptancı (hal) ve perakende fiyatı arasındaki farkın büyüklüğü ve nedenleri *(mevcut: TÜİK producer_price)* | kismi | resmi_istatistik | TÜİK TÜFE madde fiyatları, fiyat farkı ve pazarlama marjı araştırmaları (DergiPark, OpenAlex), TEPGE pazar raporları | Marj ve aracı zinciri araştırmalarını okumak. Günlük borsa ve hal fiyatı toplanmaz: Çukurova Defteri deposunun işidir (22 Aralık 2026). |
| paz-02 | Ürün bazında ihracat ve ithalat (HS6) | baslanmadi | resmi_istatistik | UN Comtrade, TÜİK dış ticaret, ITC Trade Map | Comtrade ücretsiz API kotası; ücretli servis yok. |
| paz-03 | Ülke bazında ihracat pazarları | baslanmadi | resmi_istatistik | UN Comtrade, ITC | — |
| paz-04 | Arz fazlası/açığı (arz-kullanım dengesi) | baslanmadi | resmi_istatistik | TÜİK bitkisel ürün denge tabloları, USDA PSD (A2'de kullanılıyor) | — |
| paz-05 | Soğuk hava deposu kapasitesi (il) | baslanmadi | resmi_istatistik | Ticaret Bakanlığı, TOBB sanayi kapasite raporları | — |
| paz-06 | Lisanslı depo ve silo kapasitesi | baslanmadi | resmi_istatistik | Ticaret Bakanlığı lisanslı depo listesi, TMO, TÜRİB | — |
| paz-07 | Nakliye ve lojistik maliyetleri | baslanmadi | karma | UND, ticaret borsaları, Dünya Bankası LPI | eko-05 ile ortak kayıt. |
| paz-08 | Hasat sonrası ürün kayıpları | baslanmadi | bilimsel_deney | FAO Food Loss Index, DergiPark | — |
| paz-09 | Üretici–tüketici fiyat makası | baslanmadi | karma | TÜİK, TZOB fiyat farkı açıklamaları, pazarlama marjı araştırmaları | Aynı ürün-dönem eşleşmesi olmadan hesap yok. |
| paz-10 | Mevsimsel fiyat değişimi *(mevcut: TÜİK SDMX)* | kismi | resmi_istatistik | TÜİK producer_price aylık | Mevcut seriden mevsimsellik çıkarımı (hesap, ayrı etiket). |

### P3 — Tarımsal destek ve politika (`politika`)

**Mevcut (tekrar edilmez):**

- Politika analiz iskeleti (policy.py) ve support_per_farmer göstergesi; knowledge_entries içinde 'policy' türünde kayıt 0 — `app/policy.py, config/indicators.json, config/knowledge_entries.json`
- Zirai don 2025 Karar 10396 (destek/afet kararı, 722 K2) — `config/zirai_don_2025.json` (#207)

| Kimlik | Eksik | Durum | Gereken kanıt | Aday kaynaklar | Sonraki adım |
|---|---|---|---|---|---|
| pol-01 | Türkiye tarımsal desteklerinin tarihsel gelişimi (tür ve tutar, 2000–2026) | baslanmadi | resmi_istatistik | Resmî Gazete, Tarım ve Orman Bakanlığı, OECD PSE Türkiye | — |
| pol-02 | Ürün ve bölge bazında destekler (fark ödemesi, mazot-gübre, havza) | baslanmadi | resmi_istatistik | Resmî Gazete destek kararları | eko-08 ile ortak. |
| pol-03 | Desteklerin üretim maliyetine etkisi | baslanmadi | karma | TEPGE, DergiPark | — |
| pol-04 | Tarım sigortası uygulamaları (TARSİM poliçe, prim, hasar) | baslanmadi | resmi_istatistik | TARSİM, Resmî Gazete | — |
| pol-05 | Tarımsal kredi ve finansman modelleri (Ziraat Bankası, TKK faiz indirimleri) | baslanmadi | resmi_istatistik | Resmî Gazete, BDDK, TKK | — |
| pol-06 | Kooperatif destekleri | baslanmadi | resmi_istatistik | Ticaret Bakanlığı KOOP-DES, Tarım ve Orman Bakanlığı | Hayvancılık sorunu 'kooperatif' ile ortak. |
| pol-07 | AB Ortak Tarım Politikası (CAP 2023–2027) araçları | baslanmadi | resmi_istatistik | Avrupa Komisyonu, Eurostat | Yabancı model; Türkiye etkisi sayılmaz. |
| pol-08 | ABD, Kanada, Brezilya ve diğer ülkelerin destek modelleri (PSE karşılaştırması) | baslanmadi | resmi_istatistik | OECD Agricultural Policy Monitoring, USDA ERS | — |
| pol-09 | Türkiye'ye uyarlanabilir politika örnekleri (kanıtlı) | baslanmadi | karma | OECD, FAO, Dünya Bankası | Altı karar sorusu kuralı; kanıt yoksa 'kanıt gerekli'. |

## 4. Saha kanıt talepleri (madde 12)

Pilot tasarımı saha denemesi değildir. Gerçekleşmemiş deney için sonuç yazılmaz: şema, `durum` `deneme_tamamlandi` olmadıkça `sonuc` alanını `null` dışında kabul etmez.

| Kimlik | Konu | Ölçülecek | Bağlı eksik | Durum |
|---|---|---|---|---|
| saha-01 | Sulama tasarrufu (damla/kısıntılı sulama, Çukurova mısır ve pamuk) | m³/da su, kg/da verim, kWh/da | su-09, su-10, eko-02 | kanit_gerekli |
| saha-02 | Gübre kullanım etkinliği (toprak analizine dayalı gübreleme) | kg saf N/da, kg/da verim, TL/da | top-01, eko-02 | kanit_gerekli |
| saha-03 | Yem maliyetlerinin azaltılması (yerel/alternatif yem rasyonu) | TL/kg süt, kg süt/baş/gün, YDO | yem-04, yem-09, hay-02 | kanit_gerekli |
| saha-04 | Zirai don önleme uygulamaları (rüzgâr makinesi, yağmurlama) | °C fark, % hasar, TL/da | ikl-06, ikl-07 | kanit_gerekli |
| saha-05 | Hastalıkların ekonomik etkileri (şap, LSD; süt ve et kaybı) | TL/baş, % verim kaybı | hay-05 | kanit_gerekli |
| saha-06 | Yeni üretim teknolojilerinin performansı (#281 20 teknoloji) | teknolojiye özgü | tek-07 | kanit_gerekli |
| saha-07 | Hasat sonrası kayıpların azaltılması (narenciye, domates) | % kayıp, TL/ton | paz-08 | kanit_gerekli |

## 5. Kaynak erişim sınaması (10 Aralık 2026)

Yalnız `robots.txt` istendi (tek istek, kaynak başına). `000` = bu çalışma oturumunun ağ ayarı (vekil sunucu, HTTP 403 "no rule allows host") bağlantıyı reddetti; **kaynağın kendisinin erişilemez olduğu anlamına gelmez**. Üretim sunucusundan erişim ayrıca denenmelidir.

Erişilen (6): tuik (`data.tuik.gov.tr`, HTTP 302), dergipark (`dergipark.org.tr`, HTTP 200), mgm (`www.mgm.gov.tr`, HTTP 200), feedipedia (`www.feedipedia.org`, HTTP 200), faostat (`www.fao.org`, HTTP 200), copernicus-cds (`cds.climate.copernicus.eu`, HTTP 200)

Bu oturumda engellenen (51): tepge, tuik-biruni, tagem, tarimorman, yoktez, usk, tzob, tmo, tigem, dsi, tarsim, resmigazete, hal, ticaret, tobb, turkpatent, tubitak, inrae-feedtables, efsa, aquastat, wapor, woah, icar, interbull, usda-ers, usda-ars, soilgrids, esdac, noaa, ecad, nasa-power, cmip6-esgf, espacenet, wipo, cgiar, wur, fraunhofer, eip-agri, cordis, agris, openalex, europepmc, crossref, doaj, core, comtrade, itc, worldbank, oecd, eurostat, agri-ec

## 6. Ortak veri standardı (madde 13)

Talimat madde 13 alanlarının mevcut şemalarla eşlemesi. Yeni kayıt şeması açılmaz; yeni alan gerekiyorsa mevcut tabloya isteğe bağlı (geriye uyumlu) eklenir.

| Talimat alanı | Mevcut karşılığı |
|---|---|
| benzersiz kayıt kimliği | KAYIT_TANIMI anahtarı: kaynak + il + ürün/tür + dönem + gösterge; knowledge_entries (kind, key) |
| bilgi hazinesi ve konu | knowledge_entries.kind; bu dosyada hazine.id |
| ülke, il, ilçe | il (MEDAS yazımı), cost_open_sources.district; ilçe çoğu tabloda yok → isteğe bağlı 'ilce' |
| ürün veya hayvan türü | AGROVOC c_ kimliği (EVIDENCE_CONTRACT) |
| veri dönemi | yil/ay, period |
| sayısal değer ve birim | deger, birim (dönüştürülmez) |
| kaynak URL veya DOI | kaynak (https), doi |
| belge, tablo ve sayfa referansı | source_record, quote, value_text; bilim: results[].page/table_match |
| lisans ve erişim koşulları | lisans, robots (su_toprak manifest) |
| veri edinme tarihi | erisim_tarihi, checked |
| ölçüm/model/tahmin/bilimsel deney sınıfı | kaynak_turu (iklim, su-toprak), olcum_turu (hayvancılık: olcum, tahmin, model, hesap, dis_kurum) |
| kanıt düzeyi | K1–K4 (hayvancılık), B0–B6 (bilim), G3 (neden) |
| doğrulama durumu | varsayım · aday · künye · doğrulandı · editör onaylı (EVIDENCE_CONTRACT) |
| belirsizlik ve eksiklik | belirsizlik (hayvancılık), gaps[].explanation (maliyet), not |
| sürüm ve SHA-256 | knowledge_entries sürümleri; manifest sha256 |

Açık: ilçe alanı çoğu tabloda yok; ölçüm/model/tahmin sınıfının adı tablolar arasında farklı (`kaynak_turu`, `olcum_turu`). Yeniden adlandırma yapılmaz; okuma katmanında eşlenir (geriye uyumlu).

## 7. Mimari kurallar (madde 14) ve uyum

- Yeni motor yok: eksikler mevcut motorlara bağlı (agroengine_hesap, hayvancilik, yem_besin, su_toprak, iklim_*, agtech_*, science_fulltext, tuik_sdmx).
- Aynı veri iki yerde tutulmaz: ortak eksikler (eko-05/paz-07, eko-08/pol-02) tek kimlikle çapraz anılır.
- Büyük ham dosya main'e girmez; DuckDB/Parquet hazinesi (#276, #277) korunur.
- 4 GB RAM / 4 CPU: bu değişiklik yalnız JSON + belge + test; çalışma zamanı yükü yok.
- Canlı yayın, ücretli servis, Cloudflare değişikliği yok; `.github/workflows/` değişmedi.

## 8. Tamamlanma raporu (madde 16)

| Ölçüt | Sonuç |
|---|---|
| İncelenen mevcut dallar | 25 (bölüm 2) |
| Tekrar olduğu için atlanan | #260, #283, #281 genel tarama, Yem V3 9.519 denetimi, maliyet keşif hattı, 18 yerine geçilmiş dal |
| Tespit edilen bilgi açıkları | 93 eksik + 7 saha talebi (ilk teslimde 92 yazılmıştı; hay-11 sonradan eklendi) |
| Araştırılan kaynak sayısı | 57 (erişim sınaması) |
| Erişilen / erişilemeyen | 6 / 51 (oturum ağ ayarı) |
| Eklenen benzersiz kayıt | 0 |
| Türkiye'ye özgü kayıt | 0 |
| Doğrulanan bilimsel kanıt | 0 |
| Veri kapsamındaki değişim | Yok; başlangıç ölçümü kayda geçti (maliyet: 46 ürün×il hücresinin 0'ı tam; teknoloji: 7 boyut 20/20 eksik; bilim: kontrol grubu %5,9) |
| Değişen dosyalar | config/bilgi_hazinesi_eksikleri.json, config/schemas/bilgi_hazinesi_eksikleri.schema.json, docs/BILGI_HAZINESI_EKSIKLERI.md, tests/test_bilgi_hazinesi_eksikleri.py, tests/test_config_schemas.py, MODULES.md |
| Otomatik test | Yerel: 1243 passed (main 1233 + 10 yeni), ruff temiz; CI: PR kontrolleri |
| Gerçek veri pilotu | Yapılmadı (yeni veri yok) |
| Bellek, işlemci, depolama | Çalışma zamanı ek yükü yok; depoya ~60 KB metin |
| Kapatılan / açık eksik | 0 / 93 |

## 9. Sonraki dilimler (her biri ayrı `ai/claude/...` dalı, gerçek veri pilotu ve regresyon geçmeden birleşmez)

- P0-a: eko-02 kullanım miktarları — #283 kanıt taleplerindeki DergiPark/YÖK Tez yayınlarından tablo-sayfa alıntılı miktarlar (Adana, Hatay).
- P0-b: eko-03/eko-09 — hazinedeki TÜİK SDMX işçilik ve fiyat serilerinin maliyet motoru anahtarlarına eşlenmesi; su-06 DSİ su bedelleri.
- P1-a: hay-01/hay-03 ırk verimi ve buzağı kaybı; yem-01 Türkiye laboratuvar analizleri (hedefli DergiPark).
- P1-b: bil-01/bil-02 tasarım ve kontrol grubu kalıpları (68 makale regresyon kümesiyle).
- P2: top-01 bilgi edinme taslağı, ikl-05 TARSİM, ikl-08 CMIP6 il özeti (Release eki), tek-03 patent sorguları.
- P3: paz-01 Hal Kayıt Sistemi, paz-02 Comtrade, pol-01 Resmî Gazete destek kararları.


## Denetim ekleri (10 Aralık 2026)

| Kimlik | Konu | Durum | Kanıt sınıfı | Sonraki adım |
|---|---|---|---|---|
| ikl-10 | AgERA5 sıcaklık, nem, radyasyon, rüzgâr 1981–2014 (yalnız ET₀ var) *(mevcut: agera5_il_aylik 2015–2025)* | kismi | model | CDS; 14 Aralık sonrası mevcut AgERA5 iş akışı, editör onayı |
| ikl-11 | Günlük THI (il) *(mevcut: thi_il_aylik, aylık yaklaşık)* | kismi | model | Günlük Tmax ve nemden il ortalaması |
| ikl-12 | Kuraklık arşivinin 2026– sürdürülmesi ve ikinci ET₀ kaynağıyla duyarlılık *(mevcut: kuraklık arşivi sürüm 2, #284)* | kismi | model | CHC sunucusu kapalı; yeni editör izni ve iş akışı |
| bil-10 | 44 teknoloji/fizibilite/maliyet kanıt talebinin Europe PMC'de çalıştırılması | kismi | bilimsel_deney | science_fulltext seed, arşiv kopyası, tek EPMC işi |

Doğrulama: eko-01'deki "23 üründen 17'sinde Türkiye maliyet değeri yok" iddiası `config/cost_open_sources.json` ile karşılaştırıldı; değer bulunan 6 ürün buğday, mısır, pamuk, arpa, patates, limon.
Şema: saha talebinde sonuç ancak yer, tarih ve kaynak içeren gerçekleşmiş deneme kaydıyla girilebilir.

## Envanterin motorlarla kullanımı (kapanış kaydı)

Her eksik için ayrı motor kurulmaz. Envanter (`config/bilgi_hazinesi_eksikleri.json`) editörün başlangıç listesidir; motorlar onu değiştirmez.

1. **Sıra:** `app/knowledge.py` her çalışmada `eksik-sirasi.json` yazar: açık eksikler P0 → P3, hazine sırası ve kimliğe göre. Mevcut motorlar işe buradan başlar.
2. **Kapanış:** Bir motor bir eksikte ilerleme bulduğunda çıktı klasörüne `gap-closures.json` yazar: `{"closures": [{"gap_id", "status", "evidence_class", "verification": {"result", "method", "by"}, "sources", "summary", "engine", "revision"}]}`.
3. **Tek yazar:** Kayıt yalnız `knowledge.store` ile `gap_closure` türünde hazineye girer; sürümlüdür, eski sürüm silinmez.
4. **Kurallar:** Kanıt bağlantısı (geçerli https kaynak) ve doğrulama yöntemi zorunlu. Motorun kendi denetimi en çok `kismi` yazar; `kapandi` yalnız editör ya da uzman doğrulamasıyla (`verification.by`, yapay zekâ ya da "sistem" kabul edilmez) ve eksiğin istediği kanıt sınıfıyla. Envanterde olmayan eksik reddedilir. Reddedilen kayıt çalışmayı durdurmaz, `bilgi-kapsami.json` içinde nedeniyle listelenir.
5. **Kapsam ölçümü:** `bilgi-kapsami.json` hazine başına başlangıç ve güncel durum sayılarını, kapanışların kanıt bağlantısını ve doğrulama sonucunu verir. Tek toplam puan yoktur.

Motorların bu sırayı okuyup `gap-closures.json` üretmesi, üretim iş akışlarına bağlanması 14 Aralık 2026 13.50 TSİ dondurmasından sonra yapılacaktır; bu sürümde hiçbir motor kapanış yazmıyor.

## Eksik araştırma turları (10 Aralık 2026, tur 1)

Ayrı motor yok. Mevcut bilim motoru (`science_seed` → `science_fulltext`) merkezî envanteri okur ve öncelik sırasıyla çalışır
(`scripts/eksik_arastirma.py`).

- Kalıcı kayıt: `datasets/bilim/eksik_arastirma.json`, 70 çalışma. Tam metni Europe PMC açık erişiminden okundu.
  - Yalnız CC BY / CC0 lisanslı çalışmalarda alıntı durur: özet, yöntem, sonuç, sınırlılık, tablo.
  - NC/ND lisanslı 26 çalışmada alıntı çıkarıldı. Künye, kanıt düzeyi, gerekçe, SHA-256 ve kaynak bağlantısı kalır.
  - `knowledge.run` her çalışmada bu dosyayı yükler. Değişmeyen kayıt yeni sürüm üretmez.
- Konu ön elemesi: `datasets/bilim/eksik_arastirma_on_eleme.csv`.
  - Sonuç: uygun 23, kısmen 18, uygun değil 29.
  - Yapay zekânın başlık ve dergi okumasıdır. Kanıt değildir.
  - `editor_karari` sütunu doluysa ön elemenin yerine geçer.
  - Uygun değil işaretli çalışma eksiği ilerletmez.
- Envanter etkisi, motorun ilerleme kaydı:
  - 13 eksik `baslanmadi` → `devam_ediyor`.
  - 4 eksik `kismi` kalır.
  - Kapanan eksik 0. `kapandi` ve `kismi` yalnız editör ya da uzman doğrulamasıyla yazılır.
- B2 ve üstü "tam metni incelendi" demektir. Sonucun doğrulandığı anlamına gelmez. Raporda üç sayı ayrı tutulur:
  `yeni_tam_metin_incelenen_kayit`, `on_elemede_uygun`, `editor_onayli_kayit`.

## 10. Düzeltme ve güncel durum (14 Aralık 2026)

- Bu belgedeki durumlar 10 Aralık tarihlidir (`config/bilgi_hazinesi_eksikleri.json`). 14 Aralık 2026'da kanıtla yeniden değerlendirilen durumlar `docs/KAPSAM_RAPORU_2026-12-14.md` ve `docs/eksik_93_durum_2026-12-14.csv` içindedir. JSON'daki `durum` alanı değiştirilmedi.
- Sayı düzeltmesi: eksik sayısı 93'tür (başlanmadı 64, kısmi 28, devam ediyor 1). Hay-11 (il bazında hayvan sayıları) #287 ile eklenmişti, özet 92'de kalmıştı.

## 11. Tanımlı yeni maddeler (14 Aralık 2026)

Her yeni madde şu alanlarla gelir: **tanım** (sade), **gündem alanı** (sabit liste: tarim_teknolojisi, hayvancilik_yem, uretim_maliyetleri, patent_arge, iklim_su_toprak, diger), **beklenen veri** (birim ve alanlar), **kapanış ölçütü**, **kuyruk konusu** (ve varsa program) ile **erişim** durumu (acik, izin_bekleniyor, anahtar_bekleniyor, erisim_engelli). Alanı eksik madde şemadan geçmez (`dependentRequired`). Kuyrukta görev `eks-<id>` olur; kapanış ölçütü görevin başarı ölçütü, tanım ve beklenen veri gerekçesidir.

| Madde | Konu | Alan | Kuyruk | Erişim |
|---|---|---|---|---|
| pat-01 | Patent kimlik ve sınıf kaydı: yayın no, aile, başvuru tarihi, ülke, başvuru sahibi, IPC/CPC | patent_arge | patent | acik (yalnız EPO açık kanalı) |
| pat-02 | Patent yasal durumu ve tarihi | patent_arge | patent | anahtar_bekleniyor |
| pat-03 | Patent ile bilimsel çalışma bağı (atıf, aynı buluş, konu eşleşmesi = aday) | patent_arge | patent | acik |
| ces-01 | TTSM tescil raporları (çeşit verimi) | diger | cesit | izin_bekleniyor (robots kapalı, PDF 401) |
| ces-02 | TTSM dışı izinli çeşit denemesi kaynakları | diger | cesit | izin_bekleniyor |
| tek-08 | Başarısız ve etkisiz teknoloji kayıtları | tarim_teknolojisi | teknoloji, program basarisiz_teknoloji_arsivi | acik |

Kurallar: patent kaydı çalışan teknoloji ya da ticari başarı kanıtı sayılmaz; yasal durum bilgi amaçlıdır, özgür işletim (kullanım serbestisi) iddiası üretmez. Çeşit raporları için otomatik çekim yoktur. Yeni hazineler: `patent` (P2, kuyruk konusu `patent`, böylece patent_arge alanının %15 ağırlığı görev alır) ve `cesit` (P2, ağırlıksız alan 'diger'). tek-03 teknoloji kartındaki patent alanıdır; kaynak kayıtlar pat-01..03'tedir, çoğaltma yoktur.

