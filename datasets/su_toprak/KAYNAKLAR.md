# Su ve toprak katmanı: kaynaklar (erişim 9 Aralık 2026, 14.10–14.25 TSİ)

Bu not çekim paketinden kopyalandı (Grok). Depoya alınırken yapılan değişiklikler `docs/SU_TOPRAK.md` "İçe almada yapılan düzeltmeler" bölümünde; özellikle AQUASTAT değerleri ham dosyadan birebir alındı (betik 6 ondalığa yuvarlıyordu). Değeri olmayan hücre boş bırakıldı; hiçbir değer tahmin, ara değer ya da kopyayla doldurulmadı. Ülke değerleri illere dağıtılmadı.

## Dosyalar

| Dosya | İçerik |
|---|---|
| `su_toprak_il.csv` | İl düzeyi tablo (şu an yalnız SoilGrids; 81 il × 8 gösterge × 3 derinlik × 2 yöntem = 3.888 satır) |
| `su_ulke_aquastat.csv` | Ülke düzeyi AQUASTAT (Türkiye), 6.151 satır, 160 gösterge, 1961–2023. `il` sütunu **boş** bırakıldı (alan = Türkiye; dosya adı ve bu belge belirtir). Şemaya ek iki sütun: `kaynak_sembol`, `kaynak_sembol_aciklama` (FAO'nun kendi bayrağı: A resmî, E FAO tahmini/hesabı, I FAO atfı, X dış kurum). E ve I satırları FAO'nun kendi tahminidir, bizim tahminimiz değildir. |
| `il_eslestirme.csv` | Kaynak il adı → MEDAS il adı eşleme tablosu |
| `soilgrids_tek_hucre_noktalari.csv` | Her ilin tek hücre noktası, seçilen 1 km hücrenin satır/sütunu ve merkez koordinatı |
| `soilgrids_il_ici_bos_hucreler.csv` | İl poligonu içindeki SoilGrids nodata hücre sayısı (göl, kentsel alan, kıyı); ortalamaya katılmadı |
| `ham_dosyalar_sha256.csv` | Ham dosya listesi, boyut ve SHA-256 |
| `isle.py` | Ham dosyalardan tabloları üreten betik (ağ kullanmaz) |

Anahtarlar: `il` adı MEDAS (`datasets/official/medas_il.csv.gz`) yazımıyla, plaka koduyla alındı; iklim katmanı (`config/il_merkezleri.json`, `docs/IKLIM_KATMANI.md`) ile aynı küme ve yazım (81 il, birebir eşit, sınandı). Hiçbir il adı elle yazılmadı.

## 1. ISRIC SoilGrids v2.0 (toprak) — İNDİRİLDİ

- Adres: https://files.isric.org/soilgrids/latest/data_aggregated/1000m/{özellik}/{özellik}_{derinlik}_mean_1000.tif (ISRIC'in resmî WebDAV dizini, anonim okuma)
- Ürün: **1000 m toplulaştırılmış resmî ürün** (250 m değil). Gerekçe: 250 m küresel katmanlar kutuda çok ağır; 1000 m ürünü ISRIC'in kendisi yayımlıyor.
- Katmanlar: soc, phh2o, clay, sand, silt, bdod, cec, nitrogen × 0–5, 5–15, 15–30 cm, `mean` tahmini (24 dosya, 3,9 GB). 0–30 cm ağırlıklı ortalama **hesaplanmadı**; üç derinlik ayrı satır.
- Bütünlük: 24 dosyanın SHA-256 değeri ISRIC'in `checksum.sha256.txt` dosyalarıyla birebir tuttu.
- Birim dönüşümü (ISRIC eşlem birimi ÷ çarpan): soc dg/kg÷10 → g/kg; phh2o pH×10÷10 → pH; clay/sand/silt g/kg÷10 → %; bdod cg/cm³÷100 → g/cm³; cec mmol(c)/kg÷10 → cmol(c)/kg; nitrogen cg/kg÷100 → g/kg.
- `yil` boş: SoilGrids tek dönemli statik bir model ürünüdür, gözlem yılı yoktur. `kaynak_turu = model_tahmini` (makine öğrenmesi tahmini, ölçüm değildir).
- Yöntem:
  - `tek_hucre`: `config/il_merkezleri.json` noktası (iklim katmanının kullandığı nokta; alan ağırlıklı merkez, 2 kıyı ilinde il içi en yakın nokta) Homolosine izdüşümüne çevrildi, düştüğü 1 km hücrenin değeri alındı. Nokta ve hücre: `soilgrids_tek_hucre_noktalari.csv`. Hücre nodata ise değer boş (Bitlis, Isparta, Karabük tüm katmanlarda; Antalya ve Osmaniye bazı katmanlarda; toplam 108 boş hücre).
  - `il_ortalamasi`: geoBoundaries tam çözünürlüklü il poligonu raster izdüşümüne (eşit alanlı Homolosine) çevrildi, merkezi poligon içinde kalan hücrelerin nodata dışı değerlerinin aritmetik ortalaması. Boş il ortalaması yok.
- Lisans: CC BY 4.0. Atıf: Poggio, L. ve ark. (2021) SoilGrids 2.0, SOIL 7, 217–240, https://doi.org/10.5194/soil-7-217-2021
- robots.txt (files.isric.org): `User-agent: * / Disallow:` (boş, hepsi serbest). maps.isric.org robots.txt 404 (kullanılmadı).

## 2. FAO AQUASTAT (su) — İNDİRİLDİ

- Katalog: https://data.apps.fao.org/catalog/dataset/aquastat-ds (CKAN `package_show` ile okundu; lisans alanı `CC-BY-NC-SA-4.0`)
- İndirme: kataloğun resmî "AQUASTAT Dissemination System - English" kaynağı, https://api.data.apps.fao.org/api/v2/bigquery?sql_url=…/query_en.sql parametreleri `area=Türkiye`, `variable=100,101,102,103,104` (beş değişken grubunun tamamı), `year=1960…2025`, `type=country`. Ham dosya: `ham/aquastat/aquastat_turkiye_en.csv` (6.151 satır). Sorgu, şema ve veri sözlüğü de ham klasörde.
- AQUASTAT ülke düzeyidir; il değeri yoktur. İl tablosuna hiçbir AQUASTAT satırı konmadı.
- Boş değer: 2 satır (SDG 6.4.1 Su Kullanım Verimliliği, 1992 ve 1993; kaynakta boş).
- Lisans: CC BY-NC-SA 4.0 (ticari olmayan; aynı lisansla paylaşım). Proje ticari olmadığı için kullanım editör (Mustafa) kararıyla onaylı, 9 Aralık 2026.
- robots.txt: data.apps.fao.org `Disallow: /catalog/dataset?` vb. sorgulu katalog sayfaları, `Crawl-delay: 10`; kullandığımız yollar yasak değil, istekler arası 10 sn beklendi. api.data.apps.fao.org robots.txt 404 (kural yok).

## 3. geoBoundaries Türkiye ADM1 (il sınırları) — İNDİRİLDİ

- API: https://www.geoboundaries.org/api/current/gbOpen/TUR/ADM1/ → anlık görüntü `1c423398…/gbOpen/TUR/ADM1/geoBoundaries-TUR-ADM1.geojson` (tam) ve `_simplified.geojson`. buildDate 2 Kasım 2026, kaynak yılı 2021, 81 il.
- **Lisans: Creative Commons Attribution-ShareAlike 2.0** (API `boundaryLicense`), kaynak OpenStreetMap (licenseSource https://www.openstreetmap.org/copyright, yani OSM verisi ODbL). Atıf zorunlu: geoBoundaries (Runfola ve ark., PLOS ONE 15(4): e0231866, 2020) ve © OpenStreetMap katkıcıları. Depodaki `il_merkezleri.json` "CC-BY 4.0 ya da ODbL uyumlu" diyor; bu TUR ADM1 dosyası için API'nin verdiği lisans CC BY-SA 2.0'dır, notun düzeltilmesi önerilir.
- Not: basitleştirilmiş dosyanın SHA-256 değeri (9f48c490…) depodaki `il_merkezleri.json` kaydındaki değerden (94f64008…) farklı; geoBoundaries dosyayı yeniden üretmiş. Tek hücre noktaları depodaki mevcut noktalar olarak kullanıldı, yeniden hesaplanmadı.
- Eşleme: `shapeISO` (TR-01…TR-81) plaka koduna, plaka MEDAS adına bağlandı. 81/81 eşleşti; 80 birebir, 1 yazım farkı: **Hakkâri → Hakkari** (MEDAS yazımı kullanıldı). Uyumsuz il yok.
- robots.txt (www.geoboundaries.org): `Allow: /`.

## 4. TÜİK (il düzeyi belediye su / sulama istatistikleri) — ALINAMADI

- robots.txt: data.tuik.gov.tr → veriportali.tuik.gov.tr yönlendiriyor; veriportali robots.txt `User-agent: * Allow: /` (izinli).
- Engel: Portal tek sayfalı uygulama; tablolar `/api/tr/press`, `/api/tr/data/search`, `/api/tr/data/statistical-themes` uçlarından geliyor. Bu uçlar kutudan **HTTP 403 "Erişim engellendi"** döndürdü (GET ve POST). Ayrıca tuik.gov.tr alan adlarında tekrarlanan TLS kopması ve 60 sn zaman aşımı görüldü. Engeli aşmak için başka yol denenmedi (oturum, çerez, tarayıcı taklidi yok).
- SDMX servisi (nsiws.tuik.gov.tr) API anahtarı istiyor; anahtar sunucuda, bu işte kullanılmadı.
- Sonuç: il tablosunda TÜİK satırı yok. Hedef tablolar: "Su ve Atıksu İstatistikleri 2024" (belediye su çekimi, kişi başı su, il bazında) ve varsa sulama tabloları. Editörün tarayıcıdan indirmesi (mevcut `official_tables` yolu) ya da sunucudaki SDMX anahtarıyla akış aranması gerekir.
