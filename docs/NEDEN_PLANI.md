# AgroEngine — Sıçrama nedenleri araştırması: PLAN

Hazırlayan: Zeynep · İsteyen: Mustafa Saygı · Tarih: 8 Aralık 2026 (TR) · Durum: **yalnız plan** (kod, PR, iş akışı çalıştırma ya da issue yorumu yok)
Girdi: #170'in 8 Aralık 2026 17:23 (UTC) sürümü (55 yaygın grup, 10.104 sıçrama; `55_yaygin_gruplar.csv`), repo `main` + MEDAS dalındaki belgeler.

## 1. Amaç ve ilke
Veri denetiminden tarımsal istihbarata geçiş: sistemin "olağan dışı" dediği toplu değişimlerin **kaynaklı** açıklamasını üretmek.
Kanıt zinciri: **grup → aday nedenler → kaynak (alıntı + adres + tarih) → hazineye kayıt → güven düzeyi → editör kararı.**

Kurallar (değişmez):
- Yapay zekâ neden **üretmez**; yalnız sorgu önerir ve alıntı adaylarını sıralar. Nedeni yazan cümle şablondan gelir, alıntı kaynak metninde **birebir** geçmek zorundadır (kod doğrular).
- Kaynak yoksa çıktı tek cümle: **"neden bilinmiyor"**. Kaynaksız sayı yok.
- "Veri/tanım değişikliği" her grupta **birinci sınıf aday**dır; iklim/ekonomi nedeni yazılmadan önce o da değerlendirilir.
- Zamansal örtüşme neden değildir: kaynak yılı, ürünü ve bölgeyi **açıkça** söylemiyorsa en çok "aday".
- `publish_enabled` kapalı kalır; sitede/Instagram'da kullanılmaz. Kapsam Türkiye geneli, vitrin Çukurova (Adana/Mersin/Hatay önceliği ölçülür).

## 2. Kapsam ve öncelik
55 grubun **tamamı** `55_yaygin_gruplar_siralama.csv` içinde (sıra, skor, küme). Skor = il sayısı × |ln(medyan oran)| × güncellik (≥2020: 1; 2013–2019: 0,6; ≤2012: 0,3). Skor yalnızca sıralama içindir, bulgu değildir.

Kritik gözlem: 55 grup ≈ **15 olay kümesi**. Aynı yıl, aynı ürün ailesi, aynı yön büyük olasılıkla aynı açıklamayı paylaşır; kaynak bir kez bulunur, her gruba il/ürün eşleşmesi ayrıca denetlenerek bağlanır.

| Küme | Grup sayısı | İlk bakış |
|---|---|---|
| 2025 meyve, sert kabuklu, üzüm (düşüş) | 13 | iklim adayı |
| 2025 tahıl/baklagil (arpa verim, mercimek) + 2022 arpa verim (karşı yönde artış) | 3 | iklim + baz etkisi adayı |
| 2010 yem bitkileri (yonca 42 il, korunga 24 il, aspir verim, elma) | 4 | veri/tanım adayı |
| 2007 (elma, üzüm, kanola, yonca) | 6 | veri kaynağı/yöntem + iklim adayı |
| 2012–2013 haşhaş (tohum, kapsül; alan/üretim/verim) | 8 | politika/ekonomi adayı |
| 2014 (ceviz, kayısı, zerdali, aspir) · 2020 (bezelye yemlik, lavanta) · 2022 (ayçiçeği) · diğer | 21 | sonraki partiler |

**İlk parti (10 grup, çeşitlilik için kümelerden):** sıra 1 kiraz 2025 · 3 kayısı 2025 · 4 şeftali 2025 · 11 yonca 2010 · 27 korunga 2010 · 28 arpa verim 2025 · 20 mercimek 2025 · 30 arpa verim 2022 · 14 bezelye (yemlik) hasat alanı 2020 · 15 ayçiçeği üretim 2022.
Kiraz, kayısı ve şeftalide bulunan kanıt, 2025 kümesindeki diğer 10 gruba "küme yayılımı" ile **aday** olarak taşınır (il/ürün eşleşmesi ayrıca denetlenir).

## 3. Kaynak kataloğu
"Repoda": `config/global_sources.json`, `source_candidates.json`, `pdf_sources.json` durumuna göre. "Erişim": 8 Aralık 2026'da bu çalışma sırasında denendi (kutudan `curl`, olmazsa WebFetch).

**İklim**
| Kaynak | Adres | Biçim / kapsam | İl düzeyi | Repoda | Erişim |
|---|---|---|---|---|---|
| MGM Yıllık İklim Değerlendirmesi 2025 | https://www.mgm.gov.tr/FILES/iklim/yillikiklim/2025-iklim-raporu.pdf | PDF (40 s.), yıllık; yağış, sıcaklık, SPI, zirai don | harita; il adları metinde | MGM aday (etkin değil) | 200, metin okundu |
| MGM Kuraklık Analizi (SPI, PNI) | https://www.mgm.gov.tr/veridegerlendirme/kuraklik-analizi.aspx?d=yillik | HTML, yıl seçmeli, bölge/il listesi | bölge + il adları | yok | 200 |
| MGM Meteorolojik Afetler Raporu 2025 | https://www.mgm.gov.tr/FILES/genel/raporlar/2025-Afet-Degerlendirme-Raporu.pdf | PDF (82 s.), afet türü/il/ay | il sıralaması | yok | 200, metin okundu |
| MGM Aylık iklim bülteni (örn. Nisan 2025) | https://mgm.gov.tr/FILES/resmi-istatistikler/haberBulteni/2025-Nisan-iklim-Verileri.pdf | PDF, aylık | il adları | yok | 200 |
| Copernicus ERA5 / ERA5-Land (CDS) | https://cds.climate.copernicus.eu/datasets/reanalysis-era5-land-monthly-means | NetCDF/GRIB ızgara; yıllar katalog sayfasından doğrulanacak | ızgara → il ortalaması hesabı | yalnız Copernicus haber RSS'i var, veri yok | 200; veri için CDS hesabı gerekir (**kayıt = Mustafa onayı**) |
| Copernicus EDO/GDO kuraklık göstergeleri | https://drought.emergency.copernicus.eu/ | harita/gösterge | ızgara | yok | 200 |
| NASA POWER | https://power.larc.nasa.gov/docs/services/api/ | API, anahtarsız, günlük ızgara | nokta → il merkezi | yok | 200 |
| Open-Meteo Historical (ERA5 türevi) | https://open-meteo.com/en/docs/historical-weather-api | API; şartlar (ticari kullanım) doğrulanacak | nokta | yok | 200; ERA5 türevi → ERA5'ten bağımsız sayılmaz |

**Ekonomik**
| Kaynak | Adres | Biçim / kapsam | İl düzeyi | Repoda | Erişim |
|---|---|---|---|---|---|
| Tarım ve Orman Bak. İstatistik Bülteni "Bitkisel Üretim 2025" | https://istatistik.tarimorman.gov.tr/Sayfa/Detay/2197 | HTML + tablo; ulusal üretim, değişim % | hayır | Bakanlık var (etkin değil) | WebFetch 200; kutudan zaman aşımı |
| TEPGE Ürün/Piyasa Raporları (örn. Kayısı 2025) | https://arastirma.tarimorman.gov.tr/tepge/Belgeler/PDF%20%C3%9Cr%C3%BCn%20Raporlar%C4%B1/2025%20%C3%9Cr%C3%BCn%20Raporu/Kay%C4%B1s%C4%B1%20%C3%9Cr%C3%BCn%20Raporu%202025-421%20TEPGE.pdf | PDF, ürün başına yıllık | hayır | TEPGE var (`pdf_sources`) | arama dizininde metin var; kutudan zaman aşımı |
| TMO (alım fiyatı, rekolte açıklamaları) | https://www.tmo.gov.tr/ | HTML/duyuru | hayır | var (etkin değil) | **ne kutu ne WebFetch yanıt aldı** (zaman aşımı) |
| Türk Tarım Orman Dergisi (TMO Genel Müdürü söyleşisi, 22.09.2025) | https://www.turktarim.gov.tr/Haber/1292/600un-uzerinde-noktada-hububat-alimlari-yapiliyor | HTML | hayır | yok | WebFetch 200 |
| Resmî Gazete (destek/karar) | https://www.resmigazete.gov.tr/ | HTML/PDF, tarihe göre | hayır | aday listesinde | 200 |
| TÜİK Tarım Ürünleri Fiyat, Tarımsal Girdi Fiyat İstatistikleri | https://www.tuik.gov.tr/ (bülten sayfaları) | bülten + tablo | hayır | TÜİK var; SDMX'te fiyat akışı olup olmadığı **bakılacak** | ana sayfa kutudan yanıt vermedi |
| FAOSTAT (üretim, fiyat, ticaret) | https://www.fao.org/faostat/ | API/toplu dosya | hayır | **var, etkin** | 200 |
| GTB Hububat Sektör Raporu, ticaret borsaları | https://www.gtb.org.tr/dosya/pdf/gtb-2026-yili-hububat-sektor-raporu.pdf | PDF | hayır | `cost_source_catalog`'da | denenmedi |

**Bilimsel**
| Kaynak | Adres | Not | Repoda |
|---|---|---|---|
| DergiPark (hakemli Türkçe yayın) | https://dergipark.org.tr/ (200) | hastalık/zararlı/çeşit makaleleri; arama sorgusu ürün+yıl+il | `cost_source_catalog`'da; bilimsel motor "künye" üretir |
| Bakanlık Bitki Sağlığı (BÜGEM) duyuruları, IV. Tarım Orman Şûrası çalışma belgesi | https://cdniys.tarimorman.gov.tr/api/File/GetGaleriFile/505/DosyaGaleri/8547/iv._tarim_orman_surasi__1._grup_raporu_bitkisel_uretim_calisma_belgesi.pdf | WebFetch 200 (kutudan zaman aşımı) | yok |
| TÜBİTAK, üniversite raporları | — | sorguyla bulunur | TÜBİTAK var |

**İstatistiksel / yöntem**
| Kaynak | Adres | Not | Repoda |
|---|---|---|---|
| TÜİK Geçmiş Yıl Revizyonları (seri kırılımları listesi) | https://www.tuik.gov.tr/Kurumsal/Gecmis_Yil_Revizyonlari | 200, okundu. Listede **"Bitkisel Üretim" satırı yok** (Tarımsal Girdi Fiyat, Hayvansal Üretim vb. var). Bu, kırılma olmadığının kanıtı sayılmaz | yok |
| Bakanlık bülteni "Analitik çerçeve" | Bitkisel Üretim 2025 bülteni (yukarıda) | sınıflama TAORBA 2008 rev.2; yılda 3 sonuç: Mayıs ve Ekim **tahmin**, Aralık **nihai** → tahmin/nihai farkı bir veri nedeni adayıdır | — |
| SBB/DPT 2009 "Türkiye'de Tarım İstatistikleri" | https://www.sbb.gov.tr/wp-content/uploads/2022/08/Turkiyede-Tarim-Istatistikleri-Gelisimi-Sorunlar-ve-Cozum-Onerileri.pdf | 200; bitkisel üretimin idari kayıttan işletmelerden doğrudan derlemeye geçiş çalışması (2006 başlangıç, 2007 sonuç) anlatılıyor → 2007 kümesi için **aday kaynak** | yok |
| TÜİK'e bilgi edinme / CİMER (yöntem sorusu) | — | birincil teyit yolu; **gönderim Mustafa'nın onayıyla** (mesaj önce gösterilir) | açık teklif |

Not: Kataloğa girmeden önce her kaynağın lisans/kullanım şartı sayfasından okunur; "doğrulanacak" yazanlar şimdilik varsayım değil, boş bırakılmış bilgidir.

## 4. Veri modeli
Mevcut düzene uyum: sürümlü tablolar (silinmez), `docs/EVIDENCE_CONTRACT.md` alanları, kaynak kökeni `config/source_provenance.json`, editör kararı #170'teki `doğru:` / `hatalı:` biçimi, karar hazineye kendiliğinden yazılmaz.

**Yeni yapılandırma (şemalı):**
- `config/cause_sources.json` + `config/schemas/cause_sources.schema.json`: yukarıdaki katalog (kimlik, ad, https adres, kategori, biçim, yıl kapsamı, il düzeyi, lisans notu, köken).
- `config/cause_evidence.json` + şema: elle/küratörlü kanıt (`indicator_observations.json` örneği). Satır: `group_key`, `category`, `subtype`, `source_url`, `quote`, `locator` (sayfa/şekil/tablo), `doc_date`, `match`.
- `config/cause_rules.json` + şema: küme kuralları, eşikler, sorgu şablonları.

**Yeni hazine tabloları (`research.duckdb`, hepsi sürümlü):**
- `cause_groups`: `group_key` (#170'teki anahtar), yıl, ürün, ölçü, yön, il sayısı, medyan oran, `cluster_id`, iç kanıtlar (JSON).
- `cause_hypotheses`: `hyp_id`, `group_key`, `category` ∈ {iklim, ekonomi, bilimsel, veri_tanim, bilinmiyor}, `subtype` (don, kuraklık, fiyat, destek, sınıflama, tahmin/nihai…), `confidence`, `status`, `digest`.
- `cause_evidence`: `evidence_id`, `hyp_id`, `source_url`, `source_id`, `publisher`, `publisher_origin`, `doc_date`, `retrieved_at`, `locator`, `quote` (≤400 karakter, birebir), `quote_sha256`, `match` {yıl, ürün, bölge: tam/kısmi/yok}, `stance` {destekler, çürütür, bağlam}, `verification`.
- İklim göstergeleri: `climate_indicators` (il × yıl × gösterge; yalnız özet değerler: SPI-12, yağış anomalisi, Nisan min. sıcaklık…). **Ham ızgara hazineye girmez.**

**Güven düzeyleri** (kanıt sözleşmesi ve hedef sayımıyla uyumlu):
| Düzey | Koşul | Sözleşme durumu |
|---|---|---|
| G0 Neden bilinmiyor | kaynak yok | — |
| G1 Aday | yalnız ikincil kaynak (haber, oda, dernek) **ya da** birincil kaynakta yıl/ürün/bölge eşleşmesi kısmi | aday |
| G2 Destekli | ≥1 birincil kaynak (resmî kurum, hakemli yayın), alıntı doğrulandı, yıl + (ürün veya bölge) tam eşleşir | aday |
| G3 Güçlü | ≥2 **köken-bağımsız** birincil kaynak (`source_provenance`; TÜİK'e dayanan iki yayın bağımsız sayılmaz), yıl+ürün+bölge eşleşir, kaynaktaki yön ve büyüklük hazineyle tutarlı | doğrulandı |
| G4 Editör onaylı | Mustafa kararı | editör onaylı |
Hedef ve raporlarda "nedeni açıklanan" yalnız G3 ve G4 sayılır.

**Görünüm:** #170'in gövdesi 64.802 / 65.536 karakter; **yeni sütun sığmaz**. Bu yüzden ayrı `neden-incelemesi` issue'su (grup başına: kısa neden, güven, kaynak bağlantısı, karar anahtarı) ve data dalında `archive/NEDEN_RAPORU.md`. #170'e en çok tek satırlık bağlantı eklenir (gerekirse "kalan sıçramalar" bölümü biraz kısaltılır).

## 5. Boru hattı: otomatik ve elle
1. **Otomatik, yalnız hazineden (dış istek yok):** olay kümesi; **kalıcılık testi** (sıçramadan sonra seviye kalıyor mu, ertesi yıl geri dönüyor mu: kalıcı kayma → veri/tanım adayı, geri dönüş → olay adayı); **karşı sıçrama/baz etkisi** (önceki yıl ters yönde işaretli mi, örn. 2022 arpa artışı ↔ önceki yıl düşüşü); ulusal seriyle karşılaştırma (`official_tables`, il toplamı testi); il düzeyinde ortak şok (aynı yıl çok ürün/aynı iller); Çukurova il sayısı. Bunlar neden değil, **betimleme**dir; "gözlem" etiketiyle yazılır.
2. **Aday kaynak bulma (yarı otomatik):** kural tabanlı sorgu şablonu (yıl × ürün × kategori) → önce katalogdaki kaynaklar, sonra SearXNG (sunucuda var) ve DergiPark; robots ve hız sınırına uyulur. Sonuç hazineye **aday** yazılır, `source_files` önbelleğinde etag/özet saklanır.
3. **Alıntı çıkarma:** sayfa/PDF metninde ürün adı + yıl + olay sözcüğü geçen cümleler **aynen** alınır. Modelden yalnız ilgi sıralaması istenir (`analysis_queue`, "aday" üst sınırı); model alıntıyı yazmaz, düzeltmez. Alıntı kaynak metninde birebir bulunmazsa satır reddedilir.
4. **Eşleşme denetimi (kod):** kaynak yılı, ürünü, bölgesi hazine grubuyla karşılaştırılır → `match`. Kaynaktaki sayı (örn. %70,6) yalnız alıntıyla birlikte ve kaynağa atıfla gösterilir.
5. **Elle:** kaynak seçimi onayı, G2→G3 yükseltme, "çürütür" kaynakları, birincil teyit (TÜİK sorusu), karar `doğru:` / `hatalı:`. İlk 2 partide her kayıt elle gözden geçirilir; sonra yalnız G3 adayları.
6. **Çıktı cümlesi (şablon):** "{yıl}'da {il sayısı} ilde {ürün} {ölçü} {yön} (hazine: MEDAS). Aday neden: {alt tür}. Kaynak: {yayıncı}, {belge}, {sayfa}: «{alıntı}» (erişim {tarih}). Güven: {G}." Kaynak yoksa: "Neden bilinmiyor."

## 6. PR dilimleri ve sunucu etkisi
Her PR: ayrı `ai/grok/<görev>` dalı, testler, şema (yeni config varsa), MODULES.md, GitHub'da yeşil CI, birleştirme yalnız Mustafa'nın isteğiyle.
| PR | İçerik | Etki |
|---|---|---|
| N1 | `cause_sources.json` + şema + `docs/NEDEN_ARASTIRMASI.md`; katalog doğrulayıcı (adres https, kategori, lisans alanı); erişim testi **ayrı, elle** komut | server-sync etkisi yok |
| N2 | `app/cause_groups.py`: 55 grup → küme + iç kanıtlar (kalıcılık, karşı sıçrama, ulusal seri); `cause_groups` tablosu | yalnız hazine okuma; <10 sn, <1 MB |
| N3 | `cause_hypotheses`/`cause_evidence` tabloları + `cause_evidence.json` + şema + doğrulayıcı (alıntı/adres/tarih zorunlu, birebir alıntı, https); kanıt sözleşmesi uyumu ölçümü; **ilk parti (10 grup) elle** | <1 MB |
| N4 | İklim özeti toplayıcı (MGM/POWER; ERA5 hesabı onaylanırsa) → `climate_indicators`; **ayrı iş akışı** | il×yıl özet; sınır ≤2 MB, ≤10 dk |
| N5 | Aday kaynak bulucu + alıntı çıkarıcı (SearXNG, `analysis_queue`) | ayrı iş akışı; hız sınırı |
| N6 | `neden-incelemesi` issue'su + `NEDEN_RAPORU.md` + karar işleme + hedef metriği ("G3/G4 açıklanan grup / 55") | server-sync'e yalnız okuma/render (<30 sn) |
| N7+ | Sonraki partiler (2007, haşhaş, 2014, 2020…), ekonomik kaynaklar (TMO, fiyat, destek) | — |

**Boyut/süre bütçesi:** hazine şu an 75,8 MB (sınır 90 MB, boşluk ≈14 MB); neden tabloları toplam **≤5 MB** sınırıyla (testte ve çalışma anında kontrol). Tutarlılık dosyası ayrı (18,4 MB). server-sync 25 dk sınırında ≈4,5 dk sürüyor; neden işleri onun içine **girmez**: ayrı `neden-arastirmasi.yml` (elle/haftalık, server-sync ile aynı eşzamanlılık grubu, yalnız iş akışı data dalına yazar). Sunucu erişimi: bazı .gov.tr siteleri kutudan yanıt vermedi (TMO, tarimorman, TEPGE); sunucu IP'sinden erişim **N5 öncesi ölçülecek**, yanıt vermemek "kaynak yok" diye raporlanmaz.

## 7. Riskler ve açık sorular
**Riskler**
- Nedensellik riski: yıl örtüşmesi ≠ neden. Önlem: eşleşme alanları, G düzeyleri, her grupta ≥2 kategori hipotezi (veri/tanım dahil), "çürütür" kaynak arama.
- Otomatik özetler aşırı iddia eder (bu çalışmada bir arama özeti yonca için "yalnızca yöntem değişikliği" dedi; kaynakta bunu söyleyen birincil belge bulunamadı). Bu yüzden yalnız birebir alıntı kabul edilir.
- Ürün/ölçü uyumsuzluğu: Bakanlık bülteni arpa **üretimini** (%25,9) verir; hazine grubu arpa **verimi**. Kısmi eşleşme, G1.
- Tanım farkları: kuraklık göstergeleri kurumlara göre farklı (MGM takvim yılı 414,9 mm, "61 yılın en düşüğü"; DW'nin andığı Bakanlık su yılı bülteni 422,5 mm, "52 yıl"). Tanım ve dönem kayıtta saklanır, karıştırılmaz.
- MEDAS 2025 değerlerinin tahmin mi nihai mi olduğu ve sonraki revizyonlar: kayıtta sürüm tutulur.
- Hazine/issue sınırları: hazine boşluğu ≈14 MB; #170 gövdesi dolu.
- Erişim: bazı resmî siteler yanıt vermiyor; ERA5 hesabı gerektirir; Open-Meteo şartları.
- Telif: alıntı ≤400 karakter + bağlantı; tam metin saklanmaz (özet/sha256).

**Mustafa'ya sorular**
1. İlk parti 10 grup (3 küme) ve "kümeyi bir kez araştır, gruplara aday olarak yay" yaklaşımı uygun mu?
2. İklim için önce MGM yayınları + anahtarsız NASA POWER yeterli mi, yoksa Copernicus CDS hesabı açılsın mı? (Kayıt senin onayına bağlı.)
3. Yonca 2010 için TÜİK'e yöntem sorusu (bilgi edinme/CİMER) hazırlayayım mı? Metni önce sana gösteririm; gönderim senin onayınla.
4. "Açıklandı" saymak için G3 (iki bağımsız birincil kaynak) şartı katı mı kalsın, yoksa G2 de sayılsın?
5. Haber kaynakları (AA, Bloomberg HT, vb.) en çok G1 olsun mu?
6. Rapor #170'e değil ayrı `neden-incelemesi` issue'suna gitsin mi?
7. Çukurova önceliği: grup sıralamasına bonus verilsin mi? (Şu an il listesi #170'te yalnız 3 örnek il; tam liste `consistency_checks`'ten alınır.)
8. Çalışma sıklığı: elle mi, haftalık mı?

## 8. Üç örnek: aday kaynaklar (neden iddiası değil)
Doğrulama 8 Aralık 2026'da yapıldı: adresler açıldı, aşağıdaki alıntılar sayfadan **birebir** alındı. Hazine tarafı #170'ten. "Eşleşme" kaynağın bu grubu ne kadar kapsadığını gösterir.

**A. 2025 kiraz üretimi, düşüş, 24 il, medyan oran 0,14** (#170 sıra 1; kümede kayısı, şeftali, vişne…)
- Aday kategori: iklim (ilkbahar geç donu). Karşı kategoriler de aranır: tahmin/nihai farkı, ağaç sayısı değişimi.
- Aday kaynak 1: MGM 2025 İklim Değerlendirmesi, PDF s. 38, "4.2 Zirai Don": «7 Nisan'da başlayıp 15 Nisan'a kadar süren İlkbaharın geç donu, batı, güneydoğu ve kıyı bölgeleri hariç Türkiye'nin büyük bir bölümünü etkiledi.» Yıl: tam. Ürün: **kiraz geçmiyor** (kayısı ve fındık geçiyor). Bölge: kısmi. → G1 düzeyine yeter, G2 değil.
- Aday kaynak 2: MGM Afet Değerlendirme Raporu 2025, PDF s. 68: «2025 yılında don afeti en fazla Elazığ, Çorum, Tunceli, Siirt, Şırnak, Konya, Kütahya, Manisa ve İzmir illerinde yaşanmıştır». Gruptaki 24 ilin hangileri bu listede, kodla denetlenir.
- Aday kaynak 3: MGM Nisan 2025 iklim bülteni (en düşük sıcaklık, don olayı payı) ve MGM aylık "State of the Climate April 2025".
- Ulusal doğrulama: Bakanlık İstatistik Bülteni (kiraz satırı birincil tabloda aranacak; sayfa metninde vişne %63,4, elma %48,3, şeftali %46,1 geçiyor); kiraz %70,6 değeri şu an yalnız haber sitelerinde görüldü (Bloomberg HT, Kanal 6) → ikincil, G1. TÜİK bülteninin kendisi bulunacak (data.tuik.gov.tr bağlantısı 302 verdi, izlenemedi).
- Dikkat: grup medyanı 0,14; haberlerdeki ulusal oran 213,3/726,5 ≈ 0,29. Fark, #170'in yalnız işaretli illeri göstermesinden olabilir; karşılaştırma kod ile yapılır, yorum yazılmaz.
- Şimdilik durum: **aday** (iklim/don), güven G1; doğrulanmış neden değildir.

**B. 2025 arpa verimi, düşüş, 16 il, medyan oran 0,44** (#170 sıra 28; karşıt: 2022 arpa verimi artış, 14 il, 2,42)
- Aday kategori: iklim (kuraklık). Karşı: alan/hasat revizyonu (MEDAS verimi üretim/alan bölümünden türetilir; yani verim "bağımsız ölçüm" değildir).
- Aday kaynak 1: MGM 2025 İklim Değerlendirmesi, s. 32: «2025 yılı 1964 yılından günümüze kadar görülen en kurak yıl olurken (414.9 mm)». Yıl: tam; ürün: yok (genel iklim); bölge: ülke geneli → bağlam (G1).
- Aday kaynak 2: MGM Kuraklık Analizi (SPI/PNI) sayfası: Akdeniz, Marmara ve Güneydoğu Anadolu'nun tamamı kurak olarak sıralanıyor; 16 ilin SPI sınıfıyla eşleştirilebilir (N4).
- Aday kaynak 3: Türk Tarım Orman Dergisi, TMO Genel Müdürü söyleşisi (22.09.2025): «Ülke genelinde verim kaybının normale göre arpada yüzde 25-30, buğdayda yüzde 15-20 aralığında olacağı öngörülüyor.» (**öngörü**, gerçekleşme değil) ve «üretim dönemindeki (Ekim 2024-Mayıs 2025) yağışlar uzun yıllar ortalamasının yüzde 23 altında gerçekleşti». Ürün: arpa, yıl: tam, ölçü: verim → G2 adayı (birincil kurum açıklaması), il düzeyi yok.
- Aday kaynak 4: Bakanlık Bülteni: «arpa üretimi %25,9 oranında azalarak 6,0 milyon ton» (üretim, verim değil: kısmi). İkincil: AA 23.07.2025 (Konya, ZMO şube başkanı).
- G3 için: ikinci bağımsız köken (MGM SPI il eşleşmesi + TMO açıklaması bağımsızdır) ve il düzeyi eşleşme gerekir.
- 2022 artışı için ayrı aday: baz etkisi (önceki yıl). Önce hazineden "2021 aynı il, ters yön işaretli mi" sorgusu; kaynak sonra aranır.

**C. 2010 yonca (yeşilot) üretimi, artış, 42 il, medyan oran 8,90** (#170 sıra 11; korunga 24 il 6,48; 2007 yonca 12 il 5,84)
- Aday kategori: **veri/tanım değişikliği** (birinci sınıf). İklim/ekonomi nedenleri de aranır, ama 42 ilde aynı yıl birden görülen kalıcı bir artış için önce veri/tanım adayı sınanır (kalıcılık testi).
- Gözlem (kaynaktaki sayılar, neden söylemez): IV. Tarım Orman Şûrası belgesi, Tablo 5, ulusal yem bitkileri: alan 2009 14.835 → 2010 14.615 bin da; üretim 20.698 → 30.074 bin ton. Alan hemen hiç değişmedi, üretim %45 arttı.
- Aday kaynak (ikincil): ziraatciyiz.net/yonca.html: «TÜİK'in 2010 öncesi yem bitkisi verileri farklı bir yöntemle derlendiği için grafik 2010'dan başlar.» Yazar ve dayanak belirtilmemiş → G1.
- TÜİK "Geçmiş Yıl Revizyonları" listesinde Bitkisel Üretim satırı **yok**; bu **ne yöntem değişikliğini kanıtlar ne çürütür**, yalnızca TÜİK'in kendi kırılım listesinde bu seri görünmediğini kaydeder.
- Birincil teyit yolu: TÜİK Bitkisel Üretim metaverisi/kalite raporu aranır; bulunmazsa Soru 3 (bilgi edinme).
- Karar şimdilik: **"Neden bilinmiyor"**; "veri/tanım değişikliği" yalnız aday, güven G1. Hazinede bu grup, A1 "kaynakla eşleşti ve tutarlı" sayısından zaten dışarıda.

---
Dosyalar (bu klasörde): `PLAN.md`, `55_yaygin_gruplar.csv` (issue gövdesinden olduğu gibi), `55_yaygin_gruplar_siralama.csv` (skor + küme), `issue170_body.md`, `url_check.txt` (erişim sınaması), `kanit_kopya/` (MGM PDF metin kopyaları, doğrulama için).

## 9. Kararlar (8 Aralık 2026, Mustafa: "en uygun, en verimli yap")
1. İlk parti 10 grup; kanıt kümede bir kez aranır, gruplara il/ürün/ölçü eşleşmesi kodla denetlenerek aday olarak bağlanır.
2. İklim: MGM yayınları + anahtarsız NASA POWER (il merkezleri, aylık yağış/sıcaklık, don günü). Copernicus CDS hesabı açılmaz (kayıt yok).
3. TÜİK yöntem sorusu: yalnız taslak metin hazırlanır, gönderilmez; Mustafa'ya gösterilir.
4. "Açıklandı" yalnız G3 (iki köken-bağımsız birincil kaynak) veya G4 (editör onayı). G2 "güçlü aday" olarak gösterilir, açıklandı sayılmaz.
5. Haber siteleri en çok G1.
6. Rapor ayrı `neden-incelemesi` issue'suna ve archive/NEDEN_RAPORU.md'ye gider; #170'e dokunulmaz.
7. Sıralamada Çukurova bonusu yok (tarafsız sıralama); raporda ayrı "Çukurova vitrini" bölümü olur.
8. Ayrı iş akışı: haftalık zamanlama + elle tetikleme (workflow_dispatch). server-sync içine girmez. Yeni tablolar toplam ≤5 MB.
Genel: kaynak alıntısı birebir doğrulanmazsa kayıt reddedilir; YZ neden yazmaz; publish_enabled kapalı kalır; kaynaksız sayı yok.
