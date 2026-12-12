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
