# Pilot 03 — Yerli soya alternatifleri

**Soru:** Türkiye'de süt ve besi sığırcılığında ithal soya küspesinin yerine hangi yerli yem kaynakları (ayçiçeği, kanola, pamuk tohumu küspesi, bakla, bezelye, fiğ, yonca, yan ürünler) besin değeri, güvenlik ve maliyet bakımından kullanılabilir?

| Alan | Değer |
|---|---|
| Başarı durumu | **tamamlandı** |
| Görev | `v7-yerli-yem-20261213T180553Z-a8cb744e` |
| Yöntem | `app.arastirma_yurutucu` 13 adım (çerçeve → hafıza adayları); ortak hazine (`research.duckdb`, data dalı) salt okunur tarandı |
| Motorlar | yem (tamam), hayvancilik (tamam), pazar (tamam), bilim (tamam) |
| Kaynak | 6 izlenebilir kaynak (adres + SHA-256), 0 DOI; Bakanlık/TAGEM künye eşleşmesi 51 |
| Veri | yem, hayvancilik, pazar, bilim motorlarından bulgu |
| Ekonomik hesap | yayınlanmış kaynaklı değer: 1 yayın, 2020 sonrası 1 (aşağıda; yayının kendi yılı ve yeri). AgroEngine hesabı: soru kapsamında ekonomi motoru yok |
| Bilimsel kanıt | hazine: eşleşen kayıt 6, düzey {'B3': 2, 'B2': 4} (kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış); OpenAlex özetlerinden sayısal bulgu çıkan yayın: 24 |
| Türkiye uyarlaması | öneri: local_pilot_and_expert_review_required; eksik etkenler: climate, soil, water, farm_scale, local_prices, infrastructure, regulation, animal_welfare_or_crop_health |
| Eksikler | 11 (ayrıntı aşağıda) |
| İşlenen PDF | 0 (bu çalıştırma PDF indirmez; PDF işleme sunucuda `tob_belge` adımındadır) |
| Süre / RAM | 2.8 sn / 176.7 MB (en yüksek, alt süreç) |
| Yayın | yok (iç analiz; publish_enabled false) |

---
# Türkiye'de süt ve besi sığırcılığında ithal soya küspesinin yerine hangi yerli yem kaynakları (ayçiçeği, kanola, pamuk tohumu küspesi, bakla, bezelye, fiğ, yonca, yan ürünler) besin değeri, güvenlik ve maliyet bakımından kullanılabilir?

Görev: `v7-yerli-yem-20261213T180553Z-a8cb744e` · iç analiz, yayın yok · 2026-12-13T18:05:53Z

## Adımlar

| # | Adım | Durum | Süre | Not |
|---|---|---|---|---|
| 1 | Sorunun çerçevesi | tamam | 1 ms |  |
| 2 | Ürün ve coğrafya eşleştirme | tamam | 3 ms |  |
| 3 | Ortak hazine taraması | tamam | 2356 ms |  |
| 4 | Eksik bilgiler | tamam | 0 ms |  |
| 5 | Uzman motorlar | tamam | 332 ms |  |
| 6 | Kaynak doğrulama | tamam | 0 ms |  |
| 7 | Bilimsel kanıt | tamam | 0 ms |  |
| 8 | Türkiye uyarlaması | tamam | 0 ms |  |
| 9 | Ekonomik hesap | tamam | 0 ms |  |
| 10 | Alternatif çözümler | tamam | 0 ms |  |
| 11 | Rapor ve grafik | bu belge | — |  |
| 12 | Belirsizlik ve saha ihtiyacı | tamam | 0 ms |  |
| 13 | Kalıcı hafıza adayları | tamam | 0 ms |  |

## Motorlar

| Motor | Durum | Süre | Eksik | Uyarı |
|---|---|---|---|---|
| yem | tamam | 1 ms | 7 | Besin değeri tek başına güvenli rasyon için yeterli değildir; hayvan sağlığı önerisi uzman doğrulaması ister. |
| hayvancilik | tamam | 317 ms | 0 | Türkiye düzeyindedir; il düzeyi değildir.; SPB kayıtları belgedeki yıl ve birimiyle verilir; tarihsel maliyet ve fiyatlar güncel değer olarak kullanılmaz. |
| pazar | tamam | 8 ms | 1 | İşlem olmayan günler sıfır fiyat sayılmaz; birim 'kanit_gerekli' olan fiyat kg fiyatı varsayılmaz.; TÜİK fiyatı Türkiye geneli aylık ortalama üretici fiyatıdır; il ya da borsa işlem fiyatı değildir. |
| bilim | tamam | 6 ms | 0 | DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez. |

## Hayvancılık (Türkiye düzeyi; her göstergenin en son kaydı)

*Tarihsel*: dönemi 2025 yılından eski. Tarihsel fiyat ve maliyetler güncel değer olarak kullanılmaz.

| Tür | Gösterge | Dönem | Güncellik | Değer | Birim | Kanıt |
|---|---|---|---|---|---|---|
| sigir | cig_sut_tavsiye_fiyati | 2026: 22 Ocak - 30 Nisan | güncel | 22.22 | TL/L | K2 |
| sigir | diger_gider_tl_gun | kasim2020-maliyet | tarihsel | 18.86 | TL/gün | K2 |
| sigir | fao_emisyon_co2eq | 2024 | tarihsel | 12415.812000 | kt | K4 |
| sigir | fao_emisyon_yogunluk | 2024 | tarihsel | 0.590100 | kg CO2eq/kg | K4 |
| sigir | fao_ihracat_deger | 2024 | tarihsel | 5824.000000 | 1000 USD | K3 |
| sigir | fao_ihracat_miktar | 2024 | tarihsel | 7149.480000 | t | K3 |
| sigir | fao_ithalat_deger | 2024 | tarihsel | 2.000000 | 1000 USD | K3 |
| sigir | fao_ithalat_miktar | 2024 | tarihsel | 2.000000 | t | K3 |
| sigir | fao_sagilan | 2024 | tarihsel | 6225000.000000 | An | K2 |
| sigir | fao_stok | 2024 | tarihsel | 16824208.000000 | An | K3 |
| sigir | fao_uretici_fiyat_endeksi | 2025 | güncel | 1626.620000 | Producer Price Index (2014-2016 = 100) | K2 |
| sigir | fao_uretici_fiyat_lcu | 2024 | tarihsel | 14707.400000 | LCU | K3 |
| sigir | fao_uretici_fiyat_usd | 2024 | tarihsel | 448.300000 | USD | K3 |
| sigir | fao_uretim | 2024 | tarihsel | 21040442.210000 | t | K4 |
| sigir | fao_verim | 2024 | tarihsel | 3380.000000 | kg/An | K2 |
| sigir | gelir_tl_gun | kasim2020-maliyet | tarihsel | 4.80 | TL/gün | K2 |
| sigir | litre_maliyeti | kasim2020-maliyet | tarihsel | 2.53 | TL/L | K2 |
| sigir | sut_verimi_lt_gun | kasim2020-maliyet | tarihsel | 20 | L/gün | K2 |
| sigir | sut_yem_paritesi | Şubat-Mart 2014 | tarihsel | 1.18 | kg/L | K2 |
| sigir | sut_yemi_fiyati | 2026-09 | güncel | 20.07 | TL/kg | K2 |
| sigir | yem_fiyati | 2026-09 | güncel | 4.38 | TL/kg | K2 |
| sigir | yem_gideri_tl_gun | ekimaralik2017maliyet | tarihsel | 17.866 | TL/gün | K2 |

## Yem: besin başına maliyet

| Senaryo | TL/kg KM | TL/MJ ME | TL/kg HP | Boş bırakılma nedeni |
|---|---|---|---|---|
| Mısır silajı, KM ortalaması | 16.16 | kanit_gerekli | kanit_gerekli | enerji: enerji değeri kaydı yok; protein: protein oranı kaydı yok |
| Mısır silajı, KM en düşük örnek | 21.18 | kanit_gerekli | kanit_gerekli | enerji: enerji değeri kaydı yok; protein: protein oranı kaydı yok |
| Mısır silajı, KM en yüksek örnek | 11.78 | kanit_gerekli | kanit_gerekli | enerji: enerji değeri kaydı yok; protein: protein oranı kaydı yok |
| Yonca kuru otu, kaynak 1 KM | 14.37 | kanit_gerekli | kanit_gerekli | enerji: enerji değeri kaydı yok; protein: protein oranı kaydı yok |
| Yonca kuru otu, kaynak 2 (KM, HP %KM, ME TSE 1991) | 14.18 | 1.51 | 75.62 |  |
| Süt yemi, Çelik ve ark. 2003, Marmara fabrikaları KM | 22.91 | kanit_gerekli | kanit_gerekli | enerji: enerji değeri kaydı yok; protein: protein oranı kaydı yok |
| Süt yemi, Çelik ve ark. 2003, Trakya fabrikaları KM | 22.84 | kanit_gerekli | kanit_gerekli | enerji: enerji değeri kaydı yok; protein: protein oranı kaydı yok |
| Buğday samanı, Özkan ve ark. 2020 KM | 4.71 | kanit_gerekli | kanit_gerekli | enerji: enerji değeri kaydı yok; protein: protein oranı kaydı yok |

## Hayvancılık (TAGEM/TOB SPB; her kaydın en son yılı, tarihsel değerler güncel değildir)

| İl/ürün | Kayıt | Yıl | Değer | Kaynak |
|---|---|---|---|---|
| Türkiye/cattle | Tür: Sığır (sağılan); Birim: kg/baş; Dönem: yıllık | 2019 | 3158 (Süt_miktarı) | sut SPB, Docling tablo 81, PDF s.97 |
| Türkiye/cattle | Tür: Sığır / Kültür [TOB Süt SPB T25; TÜİK]; Birim: bin baş | 2022 | 8296 (Sayı) | sut SPB, Tablo 25, PDF s.34 |
| Türkiye/cattle | Tür: Sığır / Kültür melezi [TOB Süt SPB T25; TÜİK]; Birim: bin baş | 2022 | 7325 (Sayı) | sut SPB, Tablo 25, PDF s.34 |
| Türkiye/cattle | Tür: Sığır / Yerli [TOB Süt SPB T25; TÜİK]; Birim: bin baş | 2022 | 1231 (Sayı) | sut SPB, Tablo 25, PDF s.34 |
| Türkiye/cattle | Tür: Toplam Sığır [TOB Süt SPB T25; TÜİK]; Birim: bin baş | 2022 | 16852 (Sayı) | sut SPB, Tablo 25, PDF s.34 |
| Türkiye/cattle | Tür: Sığır, koyun, keçi, manda toplamı [TOB Süt SPB Ek T1]; Birim: milyon baş | 2022 | 73 (Sayı) | sut SPB, Docling tablo 70, PDF s.91 |
| Türkiye/cattle | Tür: Toplam Sığır [TOB Süt SPB Ek T11]; Birim: baş | 2022 | 1.6852e+07 (Sayı) | sut SPB, Docling tablo 80, PDF s.96 |
| Türkiye/cattle | Tür: Sığır / Sağılan hayvan sayısı (bin baş) [TOB Süt SPB Ek T12]; Birim: bin baş | 2019 | 6581 (Sayı) | sut SPB, Docling tablo 81, PDF s.97 |
| Türkiye/cattle | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Saf Kültür) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 3.249e+06 (Sayı) | sut SPB, Docling tablo 83, PDF s.98 |
| Türkiye/cattle | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Kültür Melezi) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 2.74524e+06 (Sayı) | sut SPB, Docling tablo 83, PDF s.98 |
| Türkiye/cattle | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Yerli) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 586508 (Sayı) | sut SPB, Docling tablo 83, PDF s.98 |
| Türkiye/cattle | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Toplam Sığır [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 6.58075e+06 (Sayı) | sut SPB, Docling tablo 83, PDF s.98 |
| Türkiye/cattle | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Ocak; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 4.36 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/cattle | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Şubat; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 4.48 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/cattle | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Mart; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 5.66 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/cattle | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Nisan; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 5.88 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/cattle | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Mayıs; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 6.46 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/cattle | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Haziran; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 7.41 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/cattle | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Temmuz; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 7.21 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/cattle | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Ağustos; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 7.1 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/cattle | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Eylül; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 7.16 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/cattle | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Ekim; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 7.35 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/cattle | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Kasım; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 8.09 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/cattle | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Aralık; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 8.74 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/cattle | Ürün: Sığır sütü [TOB Süt SPB Ek T12]; Üretim_birimi: bin ton | 2022 | 19912 (Üretim) | sut SPB, Docling tablo 81, PDF s.97 |
| Türkiye/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür) [TOB Süt SPB Ek T14] | 2019 | 1.25445e+07 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Türkiye/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür Melezi) [TOB Süt SPB Ek T14] | 2019 | 7.47384e+06 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Türkiye/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Yerli) [TOB Süt SPB Ek T14] | 2019 | 764031 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Türkiye/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Toplam Sığır Sütü [TOB Süt SPB Ek T14] | 2019 | 2.07824e+07 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Türkiye/dairy | Tür: Süt ineği [TOB Süt SPB T2; FAO]; Birim: bin baş | 2022 | 7136 (Sayı) | sut SPB, Tablo 2, PDF s.14 |
| Türkiye/dairy | Tür: Sığır / Kültür [TOB Süt SPB T25; TÜİK]; Birim: bin baş | 2022 | 8296 (Sayı) | sut SPB, Tablo 25, PDF s.34 |
| Türkiye/dairy | Tür: Sığır / Kültür melezi [TOB Süt SPB T25; TÜİK]; Birim: bin baş | 2022 | 7325 (Sayı) | sut SPB, Tablo 25, PDF s.34 |
| Türkiye/dairy | Tür: Sığır / Yerli [TOB Süt SPB T25; TÜİK]; Birim: bin baş | 2022 | 1231 (Sayı) | sut SPB, Tablo 25, PDF s.34 |
| Türkiye/dairy | Tür: Toplam Sığır [TOB Süt SPB T25; TÜİK]; Birim: bin baş | 2022 | 16852 (Sayı) | sut SPB, Tablo 25, PDF s.34 |
| Türkiye/dairy | Tür: Manda [TOB Süt SPB T25; TÜİK]; Birim: bin baş | 2022 | 172 (Sayı) | sut SPB, Tablo 25, PDF s.34 |
| Türkiye/dairy | Tür: Koyun / Yerli [TOB Süt SPB T25; TÜİK]; Birim: bin baş | 2022 | 40729 (Sayı) | sut SPB, Tablo 25, PDF s.34 |
| Türkiye/dairy | Tür: Koyun / Merinos [TOB Süt SPB T25; TÜİK]; Birim: bin baş | 2022 | 3959 (Sayı) | sut SPB, Tablo 25, PDF s.34 |
| Türkiye/dairy | Tür: Toplam koyun [TOB Süt SPB T25; TÜİK]; Birim: bin baş | 2022 | 44688 (Sayı) | sut SPB, Tablo 25, PDF s.34 |
| Türkiye/dairy | Tür: Keçi / Kıl [TOB Süt SPB T25; TÜİK]; Birim: bin baş | 2022 | 11320 (Sayı) | sut SPB, Tablo 25, PDF s.34 |
| Türkiye/dairy | Tür: Keçi / Tiftik [TOB Süt SPB T25; TÜİK]; Birim: bin baş | 2022 | 258 (Sayı) | sut SPB, Tablo 25, PDF s.34 |
| Türkiye/dairy | Tür: Toplam keçi [TOB Süt SPB T25; TÜİK]; Birim: bin baş | 2022 | 11578 (Sayı) | sut SPB, Tablo 25, PDF s.34 |
| Türkiye/dairy | Tür: Sığır, koyun, keçi, manda toplamı [TOB Süt SPB Ek T1]; Birim: milyon baş | 2022 | 73 (Sayı) | sut SPB, Docling tablo 70, PDF s.91 |
| Türkiye/dairy | Tür: Toplam Sığır [TOB Süt SPB Ek T11]; Birim: baş | 2022 | 1.6852e+07 (Sayı) | sut SPB, Docling tablo 80, PDF s.96 |
| Türkiye/dairy | Tür: Manda [TOB Süt SPB Ek T11]; Birim: baş | 2022 | 171835 (Sayı) | sut SPB, Docling tablo 80, PDF s.96 |
| Türkiye/dairy | Tür: Koyun [TOB Süt SPB Ek T11]; Birim: baş | 2022 | 4.46879e+07 (Sayı) | sut SPB, Docling tablo 80, PDF s.96 |
| Türkiye/dairy | Tür: Keçi [TOB Süt SPB Ek T11]; Birim: baş | 2022 | 1.15779e+07 (Sayı) | sut SPB, Docling tablo 80, PDF s.96 |
| Türkiye/dairy | Tür: Toplam hayvan sayısı [TOB Süt SPB Ek T11]; Birim: baş | 2022 | 7.32895e+07 (Sayı) | sut SPB, Docling tablo 80, PDF s.96 |
| Türkiye/dairy | Tür: Koyun / Sağılan hayvan sayısı (bin baş) [TOB Süt SPB Ek T12]; Birim: bin baş | 2019 | 19837 (Sayı) | sut SPB, Docling tablo 81, PDF s.97 |
| Türkiye/dairy | Tür: Keçi / Sağılan hayvan sayısı (bin baş) [TOB Süt SPB Ek T12]; Birim: bin baş | 2019 | 5471 (Sayı) | sut SPB, Docling tablo 81, PDF s.97 |
| Türkiye/dairy | Tür: Sığır / Sağılan hayvan sayısı (bin baş) [TOB Süt SPB Ek T12]; Birim: bin baş | 2019 | 6581 (Sayı) | sut SPB, Docling tablo 81, PDF s.97 |
| Türkiye/dairy | Tür: Manda / Sağılan hayvan sayısı (bin baş) [TOB Süt SPB Ek T12]; Birim: bin baş | 2019 | 79 (Sayı) | sut SPB, Docling tablo 81, PDF s.97 |
| Türkiye/dairy | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Saf Kültür) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 3.249e+06 (Sayı) | sut SPB, Docling tablo 83, PDF s.98 |
| Türkiye/dairy | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Kültür Melezi) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 2.74524e+06 (Sayı) | sut SPB, Docling tablo 83, PDF s.98 |
| Türkiye/dairy | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Yerli) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 586508 (Sayı) | sut SPB, Docling tablo 83, PDF s.98 |
| Türkiye/dairy | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Toplam Sığır [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 6.58075e+06 (Sayı) | sut SPB, Docling tablo 83, PDF s.98 |
| Türkiye/dairy | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Ocak; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 4.36 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/dairy | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Şubat; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 4.48 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/dairy | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Mart; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 5.66 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/dairy | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Nisan; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 5.88 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/dairy | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Mayıs; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 6.46 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/dairy | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Haziran; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 7.41 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/dairy | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Temmuz; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 7.21 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/dairy | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Ağustos; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 7.1 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/dairy | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Eylül; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 7.16 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/dairy | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Ekim; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 7.35 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/dairy | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Kasım; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 8.09 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/dairy | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Aralık; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 8.74 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/dairy | Ürün: Süt (toplam) [TOB Süt SPB T6; FAO]; Üretim_birimi: bin ton | 2022 | 21563 (Üretim) | sut SPB, Tablo 6, PDF s.16 |
| Türkiye/dairy | Ürün: İnek sütü [TOB Süt SPB T7; FAO]; Üretim_birimi: bin ton | 2022 | 19912 (Üretim) | sut SPB, Tablo 7, PDF s.17 |
| Türkiye/dairy | … ve 51 kayıt daha (kayit.json) | | | |

## Ulusal üretici fiyatı (TÜİK, Türkiye geneli aylık; il ya da borsa fiyatı değil)

| Ürün | Madde | Son dönem | Son değer | Son 12 kayıt aralığı | Bir yıl önce aynı ay | Birim |
|---|---|---|---|---|---|---|
| dairy | Raw milk from dairy cattle (exclude buffalo) | 2026-10 | 25.83 | 18.58–25.83 (2025-11–2026-10) | 17.77 | TL/kg |

Sezonluk üründe kayıt olmayan ay boştur (sıfır değil); son 12 kayıt 12 takvim ayından uzun bir döneme yayılabilir.

## Eksik bilgiler (11)

- yem / Türkiye: Mısır silajı, KM ortalaması: enerji: enerji değeri kaydı yok; protein: protein oranı kaydı yok
- yem / Türkiye: Mısır silajı, KM en düşük örnek: enerji: enerji değeri kaydı yok; protein: protein oranı kaydı yok
- yem / Türkiye: Mısır silajı, KM en yüksek örnek: enerji: enerji değeri kaydı yok; protein: protein oranı kaydı yok
- yem / Türkiye: Yonca kuru otu, kaynak 1 KM: enerji: enerji değeri kaydı yok; protein: protein oranı kaydı yok
- yem / Türkiye: Süt yemi, Çelik ve ark. 2003, Marmara fabrikaları KM: enerji: enerji değeri kaydı yok; protein: protein oranı kaydı yok
- yem / Türkiye: Süt yemi, Çelik ve ark. 2003, Trakya fabrikaları KM: enerji: enerji değeri kaydı yok; protein: protein oranı kaydı yok
- yem / Türkiye: Buğday samanı, Özkan ve ark. 2020 KM: enerji: enerji değeri kaydı yok; protein: protein oranı kaydı yok
- pazar / cattle: TÜİK ulusal üretici fiyatında bire bir eşleşen madde yok
- hayvan sağlığı ve besleme sonucu uzman doğrulaması (veteriner/zootekni): bu konu için uzman motor ya da veri yok
- yerli küspe tedarik sürekliliği ve mevsimsel bulunabilirlik: bu konu için uzman motor ya da veri yok
- yem mevzuatı uygunluğu: bu konu için uzman motor ya da veri yok

## Ekonomi

Tam maliyet, kg/da verim ve TL/kg işlem fiyatının üçü de yoksa brüt marj, başabaş ve duyarlılık üretilmez (yeterli veri olmadan tam hesap yok). Brüt gelir yalnız kg/da verim ve TÜİK ulusal TL/kg üretici fiyatıyla verilir; maliyet içermez, marj değildir.

- **dairy** (Raw milk from dairy cattle (exclude buffalo)): 2026-10 25.83 TL/kg; bir yıl önce aynı ay 17.77. Maliyet kalemi kataloğu olmadığı için marj ve süt/yem paritesi hesaplanmadı (yem fiyatı kuru madde başına; aynı tabana çevrilmedi).

## Bilimsel kanıt

Eşleşen kayıt 6; düzey {'B3': 2, 'B2': 4}; bulgu metni okunmamış 6. Sonuç: kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış. Bağımsızlık: denetlenmedi (aynı deney verisini kullanan çalışmalar ayıklanmadı).

## Türkiye uyarlaması

Eksik etkenler: climate, soil, water, farm_scale, local_prices, infrastructure, regulation, animal_welfare_or_crop_health. 'supported' yalnız verinin bulunduğunu gösterir; uygunluk puanı değildir.

## Belirsizlikler ve saha kanıtı ihtiyacı

- Besin değeri tek başına güvenli rasyon için yeterli değildir; hayvan sağlığı önerisi uzman doğrulaması ister.
- DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez.
- SPB kayıtları belgedeki yıl ve birimiyle verilir; tarihsel maliyet ve fiyatlar güncel değer olarak kullanılmaz.
- TÜİK fiyatı Türkiye geneli aylık ortalama üretici fiyatıdır; il ya da borsa işlem fiyatı değildir.
- Türkiye düzeyindedir; il düzeyi değildir.
- İşlem olmayan günler sıfır fiyat sayılmaz; birim 'kanit_gerekli' olan fiyat kg fiyatı varsayılmaz.
- **Saha:** Bilimsel kayıtların tam metin incelemesi ve uzman etiketi
- **Saha:** İşletme ölçeği ve altyapı bilgisi (saha görüşmesi)

## Alternatifler

- ayçiçeği küspesi: 0 kayıt; yapılmadı: okunmuş bulgu yok
- baklagil daneleri: 0 kayıt; yapılmadı: okunmuş bulgu yok
- gıda sanayi yan ürünleri: 0 kayıt; yapılmadı: okunmuş bulgu yok

## Kaynaklar

- Yem besin başına maliyet (turetilmis) — datasets/hayvancilik/yem_besin_basina_maliyet.csv · sha256 eaa0453071eb · izlenebilir
- Hayvancılık kayıtları (FAOSTAT, ulusal) (resmi_istatistik) — datasets/hayvancilik/kayitlar.jsonl · sha256 cd28c471aa40 · izlenebilir
- TAGEM/TOB sektör politika belgeleri (SPB), standart kayıtlar (resmi_yayin) — datasets/bilgi_hazinesi/uretici/spb_std.csv.gz · sha256 e5c17ed3a181 · izlenebilir
- İl × ürün pazar matrisi (turetilmis_kapsam) — datasets/pazar/il_urun_pazar_matrisi.csv · sha256 356b01b237ee · izlenebilir
- TÜİK aylık üretici fiyatları (Tarım-ÜFE madde fiyatı, SDMX DF_TARIM_URUNLERI_UFE_MADDE_FIYAT_V2) (resmi_istatistik, 2024-01–2026-10) — https://nsiws.tuik.gov.tr/rest/data/TR,DF_TARIM_URUNLERI_UFE_MADDE_FIYAT_V2,1.0/all?startPeriod=2019 · sha256 9a06048d5795 · izlenebilir
- Eksik araştırma kayıtları (#289, Europe PMC künye) (bilimsel_kunye) — datasets/bilim/eksik_arastirma.json · sha256 cee25862ec31 · izlenebilir

*AgroEngine iç analizi. Model türevi değerler ölçüm değildir; maliyetler türetilmiştir; yayın yapılmaz.*

## Kaynaklı maliyet ve kârlılık değerleri (Türkiye adresli yayınlar, OpenAlex özeti; kısa alıntı)

Konuya uyan **1** yayında birimli maliyet/gelir/kâr değeri bulundu (`scripts/pilot20_maliyet.py`). Değerler yayının kendi yılı, yeri ve yöntemiyle geçerlidir; birbirleriyle ya da bugünkü fiyatlarla toplanmaz, AgroEngine hesabı değildir ve editör doğrulaması bekler. Yıl farkı olan değerler güncel maliyet sayılmaz.

- **Pollutant Gases to Algal Animal Feed: Impacts of Poultry House Exhaust Air on Amino Acid Profile of Algae** (2024, Animals; lisans: cc-by) — https://doi.org/10.3390/ani14050754
  - “The overall operating costs for producing 1.0 g L-1 d-1 of dry algal biomass with the existing PBR system were $0.12-0.35 L-1 d-1, $0.10-0.26 L-1 d-1, and $0.11-0.24 L-1 d-1 for Scenedesmus sp., Ankistrodesmus sp., and Synechococcaceae, respectively.”

## Okunan bilimsel bulgular (OpenAlex özetleri; kısa alıntı, özet metni saklanmadı)

Künye eşleşmelerinden en yeni 40 yayın seçildi; özeti olan 35, sayısal bulgu çıkan **24**. Alıntılar yayın özetindendir (tam metin değil); sayfa bilgisi özet için yoktur. Bulgular doğrulama adayıdır, editör doğrulaması yapılmadı; Türkiye koşuluna aktarımı saha kanıtı ister.

- **Peas, natural resources for a sustainable future: a multifaceted review of nutritional, health, environmental, and market perspectives** (2026, Frontiers in Nutrition; lisans: cc-by) — https://doi.org/10.3389/fnut.2025.1703760
  - girdiler: “Pea seeds typically contain 20%-40% protein, 45%-55% starch, and 10%-15% dietary fiber, alongside essential micronutrients such as vitamin C (40-60 mg/100 g), folate (60-70 μg/100 g), vitamin K (30-45 μg/100 g), iron (1.5-2.0 mg/100 g), and manganese (0.4-0.6 mg/100 g).”
  - girdiler: “Agronomically, pea cultivation enhances soil fertility through biological nitrogen fixation (up to 150 kg N/ha), supporting reduced fertilizer inputs and improved crop rotation performance, aligning with circular economy and climate-resilience strategies.”

- **Path and Correlation Analysis of Yield Its Components in Dry Pea (Pisum sativum L.) Lines Eastern Mediterranean, Türkiye** (2026, Black Sea Journal of Agriculture; lisans: belirtilmemiş) — https://doi.org/10.47115/bsagriculture.1763403
  - girdiler: “According to the results of the path analysis in the study, the highest negative and direct effect on yield was found to be through 100-seed weight (-0.217), while the highest positive and direct effect was through plant height (+0.063).”
  - anlamlilik: “The interaction effect between year and genotype (Variety*Year) was found to be statistically non-significant (P=0.9993), indicating that genotype responses were consistent across years.”

- **Evaluating some local grass pea (Lathyrus sativus L.) varieties under warm humid continental climate conditions for agricultural sustainability with a special r** (2026, Frontiers in Plant Science; lisans: cc-by) — https://doi.org/10.3389/fpls.2026.1750659
  - verim: “The grass pea varieties evaluated in this study exhibited substantial morphological and chemical diversity and showed acceptable average seed yield (3.11 t ha-¹), protein content (28.52%), and phenotypic performance.”
  - girdiler: “The grass pea varieties evaluated in this study exhibited substantial morphological and chemical diversity and showed acceptable average seed yield (3.11 t ha-¹), protein content (28.52%), and phenotypic performance.”

- **Sugar beet residue outperforms foliar nano-MoO₃ and proline under deficit irrigation in a soybean–faba bean rotation on calcareous soil** (2026, Plant and Soil; lisans: cc-by) — https://doi.org/10.1007/s11104-026-08974-x
  - verim: “SB₂₄ at 100% ETc produced the highest seed yield and soybean oil content (21.45%), whereas SB₂₄ at 75% ETc achieved the highest water productivity (0.56 and 0.32 kg m⁻ 3).”
  - ekonomik: “Conclusions SB₂₄ at 100% ETc was the most profitable option (BCR = 3.53 in faba bean; 2.32 in soybean), while SB₂₄ at 75% ETc is recommended as the most water-efficient strategy for newly reclaimed calcareous soils.”
  - girdiler: “Results SB₂₄ delivered the highest leaf and seed N, P, and K in both crops, while N-Mo₄₀₀ maximized leaf and seed Mo, raising soybean leaf Mo by ~ 89% above the deficit control.”
  - girdiler: “SB₂₄ at 100% ETc produced the highest seed yield and soybean oil content (21.45%), whereas SB₂₄ at 75% ETc achieved the highest water productivity (0.56 and 0.32 kg m⁻ 3).”

- **Assessment of Seed Viability Before and After Storage in Forage Pea (Pisum sativum L. var. arvense) Using Field and Laboratory Methods** (2025, Plants; lisans: cc-by) — https://doi.org/10.3390/plants14182872
  - girdiler: “Seeds were evaluated before and after a three-month storage period under two conditions: room temperature and cold storage (5 °C, 60% RH).”

- **Nitrogen Application and Seed Inoculation with Bradyrhizobium japonicum Bacteria Improved Yield and Quality Traits of Soybean [Glycine max (L.) Merrill] Grown a** (2024, Polish Journal of Environmental Studies; lisans: cc-by-nc) — https://doi.org/10.15244/pjoes/192372
  - verim: “The highest (3645 kg ha-1) and the lowest (3072 kg ha-1) grain yield was recorded for bacteria-inoculated and non-inoculated seeds, respectively.”
  - verim: “Similarly, N7 (3628 kg ha-1) and N0 (2791 kg ha-1) produced the highest and the lowest grain yield, respectively.”
  - verim: “Regression analysis revealed that 144 kg ha-1 pure N should be applied for the cultivation of the second crop soybean under the climatic conditions of Şanlıurfa, Türkiye, and seeds should be inoculated with B. japonicum for better yield and economic returns.”
  - ekonomik: “Regression analysis revealed that 144 kg ha-1 pure N should be applied for the cultivation of the second crop soybean under the climatic conditions of Şanlıurfa, Türkiye, and seeds should be inoculated with B. japonicum for better yield and economic returns.”

- **Yavru gökkuşağı alabalıkların beslenmesinde fındık küspesi ve zeolit kullanımının büyüme performansı, sindirim oranı ve besin kalitesi üzerine etkilerinin araşt** (2023, Balıkesir Üniversitesi Fen Bilimleri Enstitüsü Dergisi; lisans: belirtilmemiş) — https://doi.org/10.25092/baunfbed.1192048
  - girdiler: “Sonuçlara göre, fındık küspesinin % 25 ve zeolitin % 6 oranında kullanıldığı rasyon ile beslenen yavru balıkların kontrol grubuna göre daha iyi büyüme gösterdikleri belirlenmiştir Yavru Gökkuşağı alabalıklarının diyetlerinde balık unu yerine fındık küspesi ve zeolit kullanımının büyüme, yem değerle…”

- **Stabilities of Some Local Pea Lines** (2022, Tarım Bilimleri Dergisi; lisans: cc-by) — https://doi.org/10.15832/ankutbd.780664
  - girdiler: “The seeds of pea lines were sowed in 4 different locations in 2 sowing times.”
  - girdiler: “The average of varieties’ fresh seed yield was 693.8 kg da-1, Klein variety showed medium adaptation for all regions.”
  - girdiler: “The average of dry seed yield was 267.1 kg da-1 in the experiment, and Klein, Further, Green Pearl, and Lancet varieties were identified as stable varieties in the conclusion of stability analysis.”

- **Response and yield stability of canola (Brassica napus L.) genotypes to multi-environments using GGE biplot analysis** (2021, Bioagro; lisans: cc-by-nc-sa) — https://doi.org/10.51372/bioagro332.4
  - verim: “The variance analysis exhibited that genotypes, environments, and GEI explained 21.6, 21.7, and 25.7 % of the total sum of squares for seed yield, respectively.”
  - girdiler: “The variance analysis exhibited that genotypes, environments, and GEI explained 21.6, 21.7, and 25.7 % of the total sum of squares for seed yield, respectively.”

- **Determining the Yield and the Quality Paramaters for Some Local Pea (Pisum sativum L.) Varieties in Eastern Mediterranean Region** (2021, International journal of food science and agriculture; lisans: belirtilmemiş) — https://doi.org/10.26855/ijfsa.2021.09.002
  - verim: “According to the results of the analyses from this study, the highest and the lowest values are following, 273.6-142.2 kg/da for the yield, 57-38 days for the flowering time, 121.0-62.7 cm for the plant height, 28.4-15.1 gr for the 100-grain weight in the winter sowing conditions.”
  - girdiler: “This research was carried out to determine the seed yield and quality components of some pea genotypes under eastern mediterranean ecological conditions during 2015 and 2016 at East Mediterranean Agricultural Research Institute, Adana location.”

- **Determination of Pneumatic Conveying Characteristics of Canola** (2021, Tarım Bilimleri Dergisi; lisans: cc-by) — https://doi.org/10.15832/ankutbd.794097
  - girdiler: “The lowest power consumption was achieved with the conveying of the canola at 6.36% moisture, 7.49 t/h material feed flow rate and 1150 rpm compressor speed.”

- **Effects of Applying Nitrogen on Yield of Silage Maize Grown after Forage Legumes** (2020, Kahramanmaraş Sütçü İmam Üniversitesi Tarım ve Doğa Dergisi; lisans: belirtilmemiş) — https://doi.org/10.18016/ksutarimdoga.vi.646221
  - verim: “However, narbon vetch affected all other yield components of silage maize except dry matter ratio more positively than the other legumes and increased the green yield by 30.3% compared yields achieved in control plots.”
  - girdiler: “In a 2-year study, it was determined how winter planting various forage legumes (Hungarian vetch, narbon vetch and forage pea) before applying nitrogen (0, 5, 10, 15 and 20 kg N da-1) affected the yield components of silage maize grown afterward.”
  - girdiler: “Later, applying nitrogen positively affected the green yields of silage maize by up to 15 kg N da-1.”

- **Effects of sunflower meal supplementation in the diet on productive performance, egg quality and gastrointestinal tract traits of laying hens** (2020, British Poultry Science; lisans: belirtilmemiş) — https://doi.org/10.1080/00071668.2020.1814202
  - girdiler: “The hens were fed either the control diet based on corn and SBM, which contained 30 g/kg crude fibre (CF) without SFM, or test diets containing 40 g more CF/kg from adding 47 g/kg SFM or 50 g more CF/kg from adding 97 g SFM/kg.”
  - girdiler: “Body weight (P < 0.05), egg production rate (P < 0.05), egg weight (P < 0.01) and egg mass (P < 0.01) linearly increased but feed conversion ratio linearly decreased (P < 0.01) with increasing SFM supplementation.”
  - girdiler: “Productive performance of laying hens improved with 40 or 50 g/kg more CF in feed, mostly from SFM supplementation.”
  - anlamlilik: “Body weight (P < 0.05), egg production rate (P < 0.05), egg weight (P < 0.01) and egg mass (P < 0.01) linearly increased but feed conversion ratio linearly decreased (P < 0.01) with increasing SFM supplementation.”

- **Influence of sunflower meal utilisation on growth performance and digestive tract traits of white strain pullets fed from 29 to 112 d of age** (2020, British Poultry Science; lisans: belirtilmemiş) — https://doi.org/10.1080/00071668.2020.1851353
  - girdiler: “The birds were fed a practical diet with a low level of crude fibre (CF; LF) or test diets containing a medium or high level of CF (MF and HF) by partial (50% to 75%) replacement of SBM with SFM.”
  - girdiler: “Accordingly, the grower diets contained 29, 40 and 51 g CF/kg, which corresponded to 31, 45 and 59 g CF/kg in developer diets.”
  - girdiler: “From 29 to 112 d of age, daily feed and energy intake linearly increased (P < 0.01) with SFM supplementation, but body weight gain and feed conversion ratios were comparable amongst the groups.4.”
  - girdiler: “Digestive organ size was not affected by the dietary treatments, but gizzard weight increased in pullets fed MF and HF diets (P < 0.01).”

- **The Preliminary Study on Effects of Pollinating Insects in Canola (Brassica napus L.) Production** (2020, Anadolu Ege Tarımsal Araştırma Enstitüsü Dergisi; lisans: belirtilmemiş) — https://doi.org/10.18615/anadolu.834983
  - verim: “It was determined that flowering period significantly shortened (5.8 days) in plots with bee compared with caged without bee, while seed number per pod (4.6), thousand seed weight (0.25 g), seed yield (1398 kg ha-1), oil yield (776 kg ha-1) and oil rate (1.24%) increased.”
  - girdiler: “It was determined that flowering period significantly shortened (5.8 days) in plots with bee compared with caged without bee, while seed number per pod (4.6), thousand seed weight (0.25 g), seed yield (1398 kg ha-1), oil yield (776 kg ha-1) and oil rate (1.24%) increased.”

- **THE EFFECT OF RHIZOBIUM INOCULATION AND NITROGEN APPLICATION ON VARIOUS AGRONOMICAL AND QUALITY CHARACTERISTICS OF PEANUT GROWN AS A MAIN CROP** (2020, Turkish Journal of Field Crops; lisans: belirtilmemiş) — https://doi.org/10.17557/tjfc.500031
  - verim: “As a result of study, the pod yield varied between 4702-6009 kg ha-1.”
  - verim: “The highest pod yield was obtained from 200 kg ha-1 (6009 kg ha-1) nitrogen and 200 kg ha-1 nitrogen + bacteria (6001 kg ha-1) applied plots.”
  - verim: “The lowest pod yield (4702 kg ha-1) was obtained from control plots (without N and B).”
  - verim: “Pod number per plant, pod weight per plant, 100 pod weight, protein, oil ratio and pod yield per ha were affected by the160 and 200 kg ha-1 nitrogen applications.”

- **Effects of the Feeds Containing Different Amounts of Hazelnut Meal, Soybean Meal, Fish Meal and Phytase on the Growth of Rainbow Trout (Oncorhynchus mykiss) Juv** (2019, Acta Aquatica Turcica; lisans: belirtilmemiş) — https://doi.org/10.22392/actaquatr.514764
  - verim: “Live weight gain, feed consumption, feed conversion ratio, specific growth ratio and the protein efficiency ratio of the trial groups were calculated as 52.8-64.3g, 64.1-72.1g/fish, 1.12-1.22, 1.42-1.6% and 1.79-2.0, respectively (P<0.05).”
  - girdiler: “This study aimed to examine the effects of six trial diets (containing different amounts of fish meal, hazelnut, and soybean meal protein, also without the enzyme phytase “0 FTU” and with “1000 FTU”) on the rainbow trout (Oncorhynchus mykiss) juveniles.”
  - girdiler: “Live weight gain, feed consumption, feed conversion ratio, specific growth ratio and the protein efficiency ratio of the trial groups were calculated as 52.8-64.3g, 64.1-72.1g/fish, 1.12-1.22, 1.42-1.6% and 1.79-2.0, respectively (P<0.05).”
  - girdiler: “The dietary factors did not produce a significant effect on the organ indexes, body chemical composition, digestibility ratios of diets in the fish (P>0.05).”

- **Japon Bıldırcınlarında (Coturnix coturnix japonica) Rasyona Fındık Küspesi İlavesinin Büyüme Performansı ve Karkas Özelliklerine Etkisi** (2019, DergiPark; lisans: belirtilmemiş) — https://openalex.org/W3012020230
  - girdiler: “A diet based on corn-soybean meal was prepared for the control group (0FK).”
  - girdiler: “Other groups consisted of diets (20FK, 40FK, 60FK and 80FK) substituted with hazelnut meal in amounts sufficient to provide 20, 40, 60 and 80% of the protein obtained from soybean meal.”
  - girdiler: “All diets were formulated as isonitrogenic (24% crude protein) and isocaloric (2900 kcal / kg metabolic energy) according to the nutrient requirements recommended for the growth period of Japanese quails.”
  - girdiler: “According to the study that, there was no statistically significant difference between the treatment groups in terms of mean body weight, average body weight gain, feed conversion ratio, carcass weight, carcass yield, thigh and breast weight and, crude protein level in excreta (P>0.05).”

- **Assessment of Micro and Macro Nutrients Contents in the Turkish Faba Bean Germplasm** (2018, “Agriculture for Life Life for Agriculture” Conference Proceedings; lisans: cc-by-nc-nd) — https://doi.org/10.2478/alife-2018-0011
  - girdiler: “Result of this study reflected higher level of diversity for studies nutrients; (N) (5.21-8.15 %), phosphorus (P) (0.1-0.98 %), potassium (K) (0.94-5.6 %), magnesium (mg) (0.32-0.42), calcium (Ca) (0.50-1.50), copper (Cu) (8.13-34.23 mg kg-1), zinc (Zn) (28.42-64.33 mg kg-1), iron (Fe) (44.86-128.5…”

- **Growth Performance, Body Composition, Haematological and Serum Parameters to Fish Meal Replacement by Soybean Meal and Cottonseed Meal in Russian Sturgeon (Acip** (2018, Journal of Limnology and Freshwater Fisheries Research; lisans: belirtilmemiş) — https://doi.org/10.17216/limnofish.460773
  - girdiler: “Five experimental diets were formulated to be isonitrogenous (49 % protein) and isolipidic (20 % lipid).”
  - girdiler: “Diets were prepared with graded levels (20 % and 40 %) of soybean (SM) and cottonseed (CM) meals as SM20, SM40, CM20, CM40 and a control diet (FM, only fish meal with no SM and CM inclusion).”
  - girdiler: “Sturgeon fed CM20 and CM40 diets displayed higher specific growth rate (SGR) and lower feed conversion ratio (FCR) when compared with fish fed SM40 and FM (P<0.05).”
  - anlamlilik: “Sturgeon fed CM20 and CM40 diets displayed higher specific growth rate (SGR) and lower feed conversion ratio (FCR) when compared with fish fed SM40 and FM (P<0.05).”

- **Samsun İlinde Değişik Nodozite Bakteri Kültürü İle Aşılamanın Sera ve Tarla Koşullarında Soya Fasulyesi (Glycine max L.) Verimine ve Azot Kapsamına Etkisi ve Yö** (2017, Türkiye Tarımsal Araştırmalar Dergisi; lisans: cc-by-nc-nd) — https://doi.org/10.19159/tutad.289147
  - girdiler: “According t o field experiments, all strains were found to be effective in terms of grain yield, grain nitrogen content and nitrogen values removed with the grain, while the most effective strains were determined to be TGAE.Sam.60 -c and TGAE.S.1809.”
  - uygulanabilirlik: “The use of TGAE.Sam.60-c and TGAE.S.1809 strains has been recommended for the areas of Samsun province where soybean farming is conducted.”

- **Bakla (Vicia faba L.)’da Farklı Ekim Sıklıklarının Yaprak Alanı ve Verim Unsurlarına Etkisi** (2016, Tarla Bitkileri Merkez Araştırma Enstitüsü Dergisi; lisans: belirtilmemiş) — https://doi.org/10.21566/tarbitderg.280389
  - girdiler: “When there was no relationship between leaf area and other features at 25 cm row spacing, a positive correlation was determined between leaf area and stem diameter at 50 cm row spacing and also for 75 cm row spacing leaf area had a positive correlation with leaflet number and a negative correlation…”

- **THE CHANGE OF SOME PHYSICOCHEMICAL PROPERTIES DEPENDING ON THE SOWING TIMES IN LOCAL PEA GENOTYPES** (2015, Bulgarian Journal of Agricultural Science; lisans: cc-by-nc-sa) — https://openalex.org/W2551527279
  - girdiler: “Because dark-coloured genotypes darken the cooking water and their hard seed ratio (24.84%) and starch ratio (33.39%) are high, it was determined that they can be utilized as feed.”
  - girdiler: “It was determined that dark-coloured genotypes can evaluated as fodder, because they darken their cooking water, their high number of seed that not absorb water (24.84) and their high starch ratio (33.39%).”

- **Analysis of Effective Factors on Legumes Production in Terms of Sustainability in Turkey** (2015, Uluslararası Avrasya ekonomileri konferansı; lisans: belirtilmemiş) — https://doi.org/10.36880/c06.01405
  - verim: “On the other hand, while cereal production has increased by 6.1%, oil seed production has increased by 100.2%, legumes production has decreased by 28.8% in Turkey.”
  - girdiler: “On the other hand, while cereal production has increased by 6.1%, oil seed production has increased by 100.2%, legumes production has decreased by 28.8% in Turkey.”

## Bakanlık/TAGEM yayınları (OpenAlex künyesi; künye ≠ bulgu)

Bakanlık ve bağlı kuruluş künye listesinde (7585 benzersiz yayın, `datasets/bilim/tob_kunyeler.jsonl.gz`) başlık ya da konu eşleşmesi: **51** yayın; 2010 sonrası 44, açık erişim 42. Bu yayınların bulgu metni bu raporda okunmadı; sayılar yalnız künye sayımıdır.

En yeni 10 yayın:

| Yıl | Başlık | Dergi | Lisans | Bağlantı |
|---|---|---|---|---|
| 2026 | Peas, natural resources for a sustainable future: a multifaceted review of nutritional, health, environmental, and market perspectives | Frontiers in Nutrition | cc-by | https://doi.org/10.3389/fnut.2025.1703760 |
| 2026 | Path and Correlation Analysis of Yield Its Components in Dry Pea (Pisum sativum L.) Lines Eastern Mediterranean, Türkiye | Black Sea Journal of Agriculture | belirtilmemiş | https://doi.org/10.47115/bsagriculture.1763403 |
| 2026 | First Comprehensive Study of Fusarium Oxysporum F. Sp. Pisi Races in Türkiye and Reactions of Some Pea Genotypes to the Most Prevalent Race | Journal of Plant Diseases and Protection | belirtilmemiş | https://doi.org/10.1007/s10343-026-01303-3 |
| 2026 | Evaluating some local grass pea (Lathyrus sativus L.) varieties under warm humid continental climate conditions for agricultural sustainabil | Frontiers in Plant Science | cc-by | https://doi.org/10.3389/fpls.2026.1750659 |
| 2026 | A multifaceted review of peas as natural resources for a sustainable future | UWL Repository (University of West London) | belirtilmemiş | https://openalex.org/W7161455775 |
| 2026 | Sugar beet residue outperforms foliar nano-MoO₃ and proline under deficit irrigation in a soybean–faba bean rotation on calcareous soil | Plant and Soil | cc-by | https://doi.org/10.1007/s11104-026-08974-x |
| 2026 | Carbon quantum dots and Bacillus subtilis effects on salt-stressed forage pea (Pisum sativum var. arvense) | Pedosphere | belirtilmemiş | https://doi.org/10.1016/j.pedsph.2026.12.001 |
| 2025 | Assessment of Seed Viability Before and After Storage in Forage Pea (Pisum sativum L. var. arvense) Using Field and Laboratory Methods | Plants | cc-by | https://doi.org/10.3390/plants14182872 |
| 2024 | Nitrogen Application and Seed Inoculation with Bradyrhizobium japonicum Bacteria Improved Yield and Quality Traits of Soybean [Glycine max ( | Polish Journal of Environmental Studies | cc-by-nc | https://doi.org/10.15244/pjoes/192372 |
| 2023 | Yavru gökkuşağı alabalıkların beslenmesinde fındık küspesi ve zeolit kullanımının büyüme performansı, sindirim oranı ve besin kalitesi üzeri | Balıkesir Üniversitesi Fen Bilimleri Enstitüsü Der | belirtilmemiş | https://doi.org/10.25092/baunfbed.1192048 |
