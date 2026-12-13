# Dünya şablonu: belge ve veri seti durumu (12 Aralık 2026)

Şablon (`d.xlsx`) 248 ülke içerir; Türkiye ayrı Türkiye hazinesindedir. Bu yüzden Türkiye satırları Dünya çıktısına yazılmaz.

## FAOSTAT toplu dosyaları (2015-2024)

| Veri seti | Hedef | Durum |
|---|---|---|
| QCL üretim, alan, verim, hayvan sayısı | Üretim verim | Girildi. Yalnız A/X bayrakları alındı. |
| PP üretici fiyatı | Ürün fiyat | Girildi. LCU ve USD alındı, SLC alınmadı. Yalnız A/X bayrakları alındı. |
| PP üretici fiyat endeksi | Fiyat endeksi | Girildi. E kabul edildi, I alınmadı. |
| TCL ticaret | Ticaret | Girildi. Partner "Dünya"; yalnız A/X bayrakları alındı. |
| RFN gübre | Girdi kullanım, Üretim verim, Ticaret | Girildi. Yalnız A/X bayrakları alındı. |
| QV brüt üretim değeri | Üretim verim | Girildi. Cari bin US$; yalnız A bayrağı vardı. |
| FS gıda güvenliği | Gıda güvenliği (ek) | Girildi. Yıllık ve üç yıllık ortalamalar alındı. |
| ASTI Ar-Ge araştırmacıları | Bilimsel bulgu | Girildi. |
| FBS gıda bilançosu | Ayrı dosya (`dunya_denge.py`) | Girildi. E/X/A bayrakları alındı. |
| SUA arz-kullanım | Ayrı dosya | Girildi. I dışı bayraklar alındı; QCL'de bulunduğu için üretim satırları alınmadı. |
| CB gıda dışı bilanço | Ayrı dosya | Girildi. I dışı bayraklar alındı. |

## Belgeler

| Belge | Durum |
|---|---|
| Özüdoğru 2021 (pamuk) | T2, T3, T5-T7 girildi. T5 ile T6'daki Mali maliyet değerleri farklı (676 ve 769); fark Not sütununda yazılı. |
| Ken vd. 2026 (pamuk) | Table 3 ve Table 4 girildi. Table 2'nin sütun düzeni belirsiz (8 başlığa 9 sayı) olduğu için girilmedi. |
| Yolcu, Bayram & Aksakal 2008 | T2 organik alan ve T3 organik harcama girildi. |
| Akpan vd. (Nijerya, ARDL) | Bulgu olarak girildi. |
| Tab ve yem SPB ülke tabloları | Girildi. Tablolar ITC verisine dayanır. |
| Özden 2016, Güler & Börüban 2019, Merdan 2024 | Girilmedi. Bu belgelerde ülke bazında değer yok; yalnız gelir grubu ortalaması, model katsayısı veya dünya toplamı var. |
| SPB'lerdeki FAO kaynaklı dünya tabloları | Girilmedi. Aynı değerler doğrudan FAOSTAT'tan girildi. |

## Gıda dengesi çıktısı (12 Aralık 2026 çalıştırması)

- **Girilen satırlar:** FBS 719.498, SUA 1.454.749, CB 38.486.
- **Sayfalara dağılım:** Üretim verim 1.297.510 satır (iki sayfaya bölündü), Ticaret 915.223 satır.
- **Atlanan I bayraklı değerler (modelle doldurulmuş):** FBS 657.757, SUA 218.002, CB 2.974.
- **Türkiye satırları:** Şablonda Türkiye olmadığı için yazılmadı (SUA 10.365, FBS 4.191, CB 379). Türkiye'nin bu verileri Türkiye hazinesinde.
- **Çıktı:** Yaklaşık 144 MB olduğu için depoya konmadı. Dünya ana çıktısı (147 MB) da aynı nedenle depoda yok.

## FAOSTAT ek veri setleri (12 Aralık 2026, bulks-faostat.fao.org)

Dizin dosyası `faostat_datasets_E_2026-12-12.json` (69 veri seti). İndirilen 25 veri seti `fao_ek.py` ile işlendi.

**Dünya ek dosyası:** `AgroEngine_Dunya_FAOSTAT_ek_kaynakli.xlsx`, yaklaşık 73 MB, 1,05 milyon satır. Yaklaşık boyutu yüzünden depoya konmadı.

| Veri seti | Hedef sayfa | Bayrak kuralı |
|---|---|---|
| CP tüketici fiyatları, PD deflatör | Fiyat endeksi | Endeks olduğu için E kabul |
| PE döviz kuru | Döviz kuru (ek) | A/X |
| RL arazi kullanımı | Arazi kullanımı (ek) | Alan A/X, oranlarda E kabul. Karbon stoku tahmini girilmedi. |
| RP pestisit kullanımı | Girdi kullanım | Miktar A/X, oranlarda E kabul |
| RT pestisit ticareti | Ticaret | A/X |
| RFB ürün bazında gübre | Girdi kullanım, Üretim verim, Ticaret | A/X |
| ESB toprak besin bilançosu | Toprak besin bilançosu (ek) | FAO bilançosu olduğu için E kabul |
| IC tarımsal kredi | Tarımsal kredi (ek) | Tutar A/X, oranlarda E kabul |
| IG kamu harcaması | Destek politika | Kalem adı yazılı; tarım dışı kalemler de var |
| MK makro, CS sermaye stoku, FDI | Makro ve yatırım (ek) | Tutar A/X. CS'nin I ve F (tahmin) değerleri ile FDI'nın P (geçici) değerleri girilmedi. |
| OA nüfus | Nüfus ve istihdam (ek) | 2023'e kadar; sonrası projeksiyon |
| OEA istihdam | Nüfus ve istihdam (ek) | Yalnız anket ve sayım kaynakları; ILO ve FAO modelleri girilmedi |
| WCAD dünya tarım sayımı | Tarım sayımı (ek) | Sayım turları, A/X |
| TCLI ticaret göstergeleri | Ticaret göstergesi (ek) | FAO oranı olduğu için E kabul |
| EK hayvan birimi | Hayvan birimi (ek) | Yalnız oranlar; LSU stoku girilmedi |
| GT emisyon | Emisyon (ek) | Yalnız resmî ulusal bildirim (A); FAO tahminleri (E, 497 bin) model olduğu için girilmedi |
| EA kalkınma yardımı | Kalkınma yardımı (ek) | Yalnız 'All Donors' toplamı |
| AE ASTI harcamaları | Bilimsel bulgu | A/X, oranlarda E kabul |
| TM ayrıntılı ticaret matrisi | Ticaret | Yalnız Türkiye raportör satırları (199.659 satır), ortak ülke bazında, Türkiye hazinesinde. Bütün ülkeler için on milyonlarca satır olduğu için Dünya dosyasına girmedi. |

**Girilmeyenler:**
- LC arazi örtüsü (uydu modeli).
- RY makine arşivi: 2005'te bitiyor.
- EMN ve öteki emisyon alt setleri: FAO tahmini.

**Türkiye hazinesi:** 207.410 satır eklendi, 200.366'sı TM ticaret satırı. `turkiye_hazine_doldur.py` artık her "(ek)" sayfasını kendiliğinden yazıyor. Tutarlılık denetiminde mükerrer 0, çelişki kararı 91/91.

## FAOSTAT ek, 2. tur (editör release'i `veri-faostat-ek`)

Kaynak: editörün yüklediği `FAOSTAT_A-S_E.zip` ve `FAOSTAT_T-Z_E.zip` paketleri. SHA-256 değerleri GitHub'daki release ile eşleşti. Ayıklayıcı `fao_ek2.py`, yazıcı `fao_ek2_yaz.py`, Türkiye bloğu `faoek2_blok.txt`.

**Dünya ek dosyası:** `AgroEngine_Dunya_FAOSTAT_ek2_kaynakli.xlsx`, yaklaşık 181 MB, yaklaşık 3 milyon satır. Boyutu yüzünden depoya konmadı.

| Veri seti | Hedef sayfa | Satır | Bayrak kuralı |
|---|---|---|---|
| RFM gübre ticaret matrisi | Ticaret | 9.916 | Yalnız Türkiye raportör satırları |
| ET sıcaklık değişimi | İklim değişimi (ek) | 75.971 | A/X/E |
| OER kırsal/kentsel istihdam | Nüfus ve istihdam (ek) | 50.868 | Model kaynakları girilmedi |
| SDGB SKA göstergeleri | SDG göstergeleri (ek) | 142.793 | A/X/E. "<100" gibi değerler metin olarak aynen yazıldı. |
| CAHD sağlıklı beslenme maliyeti, SUAFD arz-kullanım | Beslenme ve diyet (ek) | 7.026 / 547.388 | A/X |
| BE biyoenerji, EP pestisit göstergeleri | Çevre göstergeleri (ek) | 22.519 / 2.898 | A/X, oranlarda E |
| EL arazi göstergeleri | Arazi kullanımı (ek) | 17.800 | A/X, oranlarda E |
| ESS toprak besin göstergeleri | Toprak besin bilançosu (ek) | 12.125 | FAO bilançosu, E kabul |
| SXS cinsiyete göre göstergeler | Cinsiyet göstergeleri (ek) | 106.484 | A/X |
| CISP tarıma kamu harcaması payı, GFDI | Makro ve yatırım (ek) | 16.029 / 18.660 | A/X, oranlarda E |
| FO ormancılık üretim/ticaret, FOP orman ürünleri fiyatı | Ormancılık (ek) | 378.027 / 17.489 | FO A/X; FOP yalnız A |
| TI ticaret endeksleri | Ticaret göstergesi (ek) | 1.606.992 | Endeks, A/X/E |

**Girilmeyenler:**
- EI ve EW: model ürünleri.
- HCES, FDIQ, MDD-W, RLIS: ülke kodu sütunu yok.
- Bayrak nedeniyle atlananlar: FO'da E bayraklı 169.506 ve I bayraklı 36.426 satır, SXS'de E bayraklı 11.669 satır ve diğerleri.

**Türkiye hazinesi:** 28.276 satır eklendi. Ticaret 270.595 satıra çıktı. Tutarlılık denetiminde mükerrer 0, çelişki kararı 91/91.

`fao_ek.py` düzeltmesi: `sayi()` sayıya çevrilemeyen değeri ("<100" gibi) artık hata vermeden olduğu gibi metin olarak döndürüyor.

## FAO AQUASTAT toplu verisi (12 Aralık 2026, editör yüklemesi)

Kaynak: `AQUASTAT_Statistics_Bulk_Download_-_Review_English.zip` (SHA-256 0b8f462d…). Zip'in içinde uzantısız tek bir CSV var (1.024.579 satır, 270 ülke ve bölge, 1958-2023). İşleyen kod: `aquastat.py`, yazıcı: `aquastat_yaz.py`.

| Bayrak | Kural | Satır |
|---|---|---|
| A (resmî) | Girildi | 138.509 |
| X (uluslararası kuruluş) | Girildi | 197.484 |
| E (AQUASTAT tahmini) | Yalnız yüzde, oran, kişi başı ve endekste girildi | 160.158 girildi, 201.532 atlandı |
| I (taşıma, enterpolasyon) | Girilmedi | 224.887 |
| W (WaPOR uydu modeli türevi) | Girilmedi | 9.660 |
| Bölge toplamı (ülke kodu yok) | Girilmedi | 92.348 |

- **Dünya dosyası:** `AgroEngine_Dunya_AQUASTAT_kaynakli.xlsx`, "Su kaynakları AQUASTAT (ek)" sayfası. 176 ülke, 492.494 satır, yaklaşık 40 MB. Depoya konmadı.
- **Türkiye:** 3.657 satır `aquastat_blok.txt` ile Türkiye hazinesine girildi.
- **TUR olgu kartı (TUR-CF.pdf):** Değerleri ayrıca girilmedi. Kartta 2023 olarak verilen değerlerin çoğu toplu veride I bayraklı, yani önceki yıldan taşınmış.
- **AQUASTAT Türkiye ülke profili 2008:** Tablo 2 (26 havza), Tablo 7, 8 ve 9 Türkiye hazinesine girildi.
- **Çelişki 1:** Sulama donanımlı alan 2022'de 3.564 bin ha (A), 2023'te 1.958 bin ha (E). 2023 değeri girilmedi.
- **Çelişki 2:** AQUASTAT'ın 2020 değeri 3.463 bin ha. DSİ'nin "sulamaya açılan brüt alan" değeri 6,7 milyon ha. Bu bir tanım farkı (KT).

## TAGEM yayınları (12 Aralık 2026, editör yüklemesi; yalnız Türkiye hazinesi)

13 belge işlendi: 11 SPB (Tarımsal Sulama, Biyolojik Çeşitlilik, Bağcılık, Zeytin, Süt 2023-2027, Kanatlı 2023-2027, Tarım Makineleri, Antep Fıstığı, Turunçgil, İncir, Su Ürünleri 2025-2029), TOPRAKSU Gübre Tavsiye Verileri ve Bitki Su Tüketimleri (TAGEM-DSİ 2017).

- **`spb_tablo.py`:** Belgedeki tablo satırlarını ham hâliyle ayıklar ve "SPB tablo satırı (ek)" sayfasına yazar.
  - Çıktı: 6.631 satır, `spb_tablo.json`.
  - Girilmeyenler: projeksiyon, tahmin, hedef, eylem ve form tabloları.
- **Seçilmiş sayfalara aktarılanlar:**
  - Sulama, Biyoçeşitlilik, Bağcılık ve Zeytin: üretim, fiyat, maliyet, destek ve su altyapısı.
  - 16 çelişki kaydı, hepsi kararlı.
  - Öteki 7 belge "Bilgi açığı" olarak kaydedildi; sonraki turda işlenecek.
- **`topraksu_ayikla.py`:** 27 çizelgeden 4.629 değer çıkardı ve "Gübre tavsiye (ek)" sayfasına yazdı. 7 satır girilmedi, çünkü hücre ile sınıf eşleşmesi belirsiz.
- **Bitki Su Tüketimleri:**
  - Bu belgenin verisi depoda (`datasets/ekim/tagem_dsi_2017_*`) zaten vardı.
  - `bsu_ayikla.py` belgeyi bağımsız olarak yeniden okudu. `bsu_kiyas.py` iki okumayı karşılaştırdı: 7.408 istasyon×ürün satırı birebir aynı, fark 0.
  - PDF'in 59 ETc sayfasında görünmeyen ikinci bir metin katmanı var. Bağımsız okuma bu sayfaları atladı. Depo verisi bu sayfalarda görünen istasyonu doğru almış.
  - Onluk değerler ilk kez "Onluk ETc ETo yağış (ek)" sayfasına girildi (9.647 satır).
  - `bsu_istasyon.py` istasyon listesini 259/259 okudu.
