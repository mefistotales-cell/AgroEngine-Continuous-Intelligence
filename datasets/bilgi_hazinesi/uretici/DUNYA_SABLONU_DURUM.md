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
