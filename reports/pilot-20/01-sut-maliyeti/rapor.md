# Pilot 01 — Süt maliyeti

**Soru:** Türkiye koşullarında hayvan sağlığı ve süt verimi korunarak süt üretim maliyeti nasıl azaltılabilir?

| Alan | Değer |
|---|---|
| Başarı durumu | **tamamlandı** |
| Görev | `prototip-b-sut-ekonomisi-20261213T180547Z-0d1dd2e3` |
| Yöntem | `app.arastirma_yurutucu` 13 adım (çerçeve → hafıza adayları); ortak hazine (`research.duckdb`, data dalı) salt okunur tarandı |
| Motorlar | yem (tamam), hayvancilik (tamam), thi (tamam), pazar (tamam), bilim (tamam), teknoloji (tamam) |
| Kaynak | 10 izlenebilir kaynak (adres + SHA-256), 0 DOI; Bakanlık/TAGEM künye eşleşmesi 170 |
| Veri | yem, hayvancilik, thi, pazar, bilim, teknoloji motorlarından bulgu |
| Ekonomik hesap | yayınlanmış kaynaklı değer: 12 yayın, 2020 sonrası 10 (aşağıda; yayının kendi yılı ve yeri). AgroEngine hesabı: soru kapsamında ekonomi motoru yok |
| Bilimsel kanıt | hazine: eşleşen kayıt 17, düzey {'B3': 8, 'B2': 8, 'B1': 1} (kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış); OpenAlex özetlerinden sayısal bulgu çıkan yayın: 11 |
| Türkiye uyarlaması | öneri: local_pilot_and_expert_review_required; eksik etkenler: soil, water, farm_scale, local_prices, infrastructure, regulation, animal_welfare_or_crop_health |
| Eksikler | 12 (ayrıntı aşağıda) |
| İşlenen PDF | 0 (bu çalıştırma PDF indirmez; PDF işleme sunucuda `tob_belge` adımındadır) |
| Süre / RAM | 2.0 sn / 170.0 MB (en yüksek, alt süreç) |
| Yayın | yok (iç analiz; publish_enabled false) |

---
# Türkiye koşullarında hayvan sağlığı ve süt verimi korunarak süt üretim maliyeti nasıl azaltılabilir?

Görev: `prototip-b-sut-ekonomisi-20261213T180547Z-0d1dd2e3` · iç analiz, yayın yok · 2026-12-13T18:05:47Z

## Adımlar

| # | Adım | Durum | Süre | Not |
|---|---|---|---|---|
| 1 | Sorunun çerçevesi | tamam | 1 ms |  |
| 2 | Ürün ve coğrafya eşleştirme | tamam | 3 ms |  |
| 3 | Ortak hazine taraması | tamam | 1241 ms |  |
| 4 | Eksik bilgiler | tamam | 0 ms |  |
| 5 | Uzman motorlar | tamam | 623 ms |  |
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
| hayvancilik | tamam | 319 ms | 0 | Türkiye düzeyindedir; il düzeyi değildir.; SPB kayıtları belgedeki yıl ve birimiyle verilir; tarihsel maliyet ve fiyatlar güncel değer olarak kullanılmaz. |
| thi | tamam | 279 ms | 1 | THI eşiği ve stres sınıfı verilmedi: hayvan türü ve ırka göre değişir; aylık yaklaşım stres günü vermez.; NASA POWER günlük THI model türevidir ve yalnız rakımı ≤ 300 m hücrelerden okunur; ölçüm değildir. |
| pazar | tamam | 9 ms | 0 | İşlem olmayan günler sıfır fiyat sayılmaz; birim 'kanit_gerekli' olan fiyat kg fiyatı varsayılmaz.; TÜİK fiyatı Türkiye geneli aylık ortalama üretici fiyatıdır; il ya da borsa işlem fiyatı değildir. |
| bilim | tamam | 6 ms | 0 | DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez. |
| teknoloji | tamam | 10 ms | 1 | Pilot tasarımları gerçekleşmiş saha denemesi değildir.; CORDIS eşleşmesi yalnız proje başlığındaki ürün adıdır; proje sonucu ya da kanıt değildir, ilgisiz başlıklar (ör. arkeoloji) eşleşebilir. |

## Sıcaklık-nem indeksi (THI, 2025, aylık öğle THI yaklaşımı, il ağırlık merkezi tek hücre)

81 ilde yılın en yüksek aylık öğle THI'si: en düşük 63.5, medyan 77.1, en yüksek 85.4. Eşik ve stres sınıfı verilmedi (türe ve ırka göre değişir).

| İl | En yüksek aylık THI | Ay |
|---|---|---|
| Adana | 85.4 | 8 |
| Osmaniye | 85.3 | 7 |
| Antalya | 84.3 | 8 |
| Şanlıurfa | 82.9 | 7 |
| Aydın | 82.6 | 7 |

**NASA POWER günlük (2025).** günlük ortalama T2M ve RH2M ile NRC 1971 THI'nin yıllık en yüksek değeri (öğle THI'si değil, ondan düşük). Rakımı ≤ 300 m olan 17 ayrı hücre (119 yüksek hücreli nokta elendi): en düşük 75.52, medyan 79.63, en yüksek 83.39.

| Nokta | İl | Hücre rakımı m | En yüksek günlük THI | Ay |
|---|---|---|---|---|
| INCIRLIK | Adana | 80.9 | 83.39 | 8 |
| IZMIR/GUZELYALI | İzmir | 127.14 | 80.58 | 7 |
| İzmir | İzmir | 249.06 | 80.34 | 7 |
| EDIRNE | Edirne | 118.81 | 80.24 | 7 |
| Trabzon | Trabzon | 155.92 | 80.02 | 7 |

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

## Eksik bilgiler (12)

- yem / Türkiye: Mısır silajı, KM ortalaması: enerji: enerji değeri kaydı yok; protein: protein oranı kaydı yok
- yem / Türkiye: Mısır silajı, KM en düşük örnek: enerji: enerji değeri kaydı yok; protein: protein oranı kaydı yok
- yem / Türkiye: Mısır silajı, KM en yüksek örnek: enerji: enerji değeri kaydı yok; protein: protein oranı kaydı yok
- yem / Türkiye: Yonca kuru otu, kaynak 1 KM: enerji: enerji değeri kaydı yok; protein: protein oranı kaydı yok
- yem / Türkiye: Süt yemi, Çelik ve ark. 2003, Marmara fabrikaları KM: enerji: enerji değeri kaydı yok; protein: protein oranı kaydı yok
- yem / Türkiye: Süt yemi, Çelik ve ark. 2003, Trakya fabrikaları KM: enerji: enerji değeri kaydı yok; protein: protein oranı kaydı yok
- yem / Türkiye: Buğday samanı, Özkan ve ark. 2020 KM: enerji: enerji değeri kaydı yok; protein: protein oranı kaydı yok
- thi / Türkiye: öğle THI'sinin günlük serisi ve stres günü sayısı yok (günlük AgERA5 nem depoda yok)
- teknoloji / Türkiye: eşleşen pilot/proje tasarımı yok
- il düzeyi süt üretimi ve hayvan sayısı (TÜİK indirmesi bekleniyor): bu konu için uzman motor ya da veri yok
- veteriner ve hayvan sağlığı maliyeti: bu konu için uzman motor ya da veri yok
- il düzeyi çiğ süt fiyatı (TÜİK serisi Türkiye geneli): bu konu için uzman motor ya da veri yok

## Ekonomi

Tam maliyet, kg/da verim ve TL/kg işlem fiyatının üçü de yoksa brüt marj, başabaş ve duyarlılık üretilmez (yeterli veri olmadan tam hesap yok). Brüt gelir yalnız kg/da verim ve TÜİK ulusal TL/kg üretici fiyatıyla verilir; maliyet içermez, marj değildir.

- **dairy** (Raw milk from dairy cattle (exclude buffalo)): 2026-10 25.83 TL/kg; bir yıl önce aynı ay 17.77. Maliyet kalemi kataloğu olmadığı için marj ve süt/yem paritesi hesaplanmadı (yem fiyatı kuru madde başına; aynı tabana çevrilmedi).

## Bilimsel kanıt

Eşleşen kayıt 17; düzey {'B3': 8, 'B2': 8, 'B1': 1}; bulgu metni okunmamış 17. Sonuç: kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış. Bağımsızlık: denetlenmedi (aynı deney verisini kullanan çalışmalar ayıklanmadı).

## Türkiye uyarlaması

Eksik etkenler: soil, water, farm_scale, local_prices, infrastructure, regulation, animal_welfare_or_crop_health. 'supported' yalnız verinin bulunduğunu gösterir; uygunluk puanı değildir.

## Belirsizlikler ve saha kanıtı ihtiyacı

- Besin değeri tek başına güvenli rasyon için yeterli değildir; hayvan sağlığı önerisi uzman doğrulaması ister.
- CORDIS eşleşmesi yalnız proje başlığındaki ürün adıdır; proje sonucu ya da kanıt değildir, ilgisiz başlıklar (ör. arkeoloji) eşleşebilir.
- DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez.
- NASA POWER günlük THI model türevidir ve yalnız rakımı ≤ 300 m hücrelerden okunur; ölçüm değildir.
- Pilot tasarımları gerçekleşmiş saha denemesi değildir.
- SPB kayıtları belgedeki yıl ve birimiyle verilir; tarihsel maliyet ve fiyatlar güncel değer olarak kullanılmaz.
- THI eşiği ve stres sınıfı verilmedi: hayvan türü ve ırka göre değişir; aylık yaklaşım stres günü vermez.
- TÜİK fiyatı Türkiye geneli aylık ortalama üretici fiyatıdır; il ya da borsa işlem fiyatı değildir.
- Türkiye düzeyindedir; il düzeyi değildir.
- İşlem olmayan günler sıfır fiyat sayılmaz; birim 'kanit_gerekli' olan fiyat kg fiyatı varsayılmaz.
- **Saha:** Bilimsel kayıtların tam metin incelemesi ve uzman etiketi
- **Saha:** İşletme ölçeği ve altyapı bilgisi (saha görüşmesi)

## Alternatifler

- silaj ağırlıklı rasyon: 6 kayıt; yapılmadı: okunmuş bulgu yok
- sıcak stresi azaltma: 2 kayıt; yapılmadı: okunmuş bulgu yok

## Kaynaklar

- Yem besin başına maliyet (turetilmis) — datasets/hayvancilik/yem_besin_basina_maliyet.csv · sha256 eaa0453071eb · izlenebilir
- Hayvancılık kayıtları (FAOSTAT, ulusal) (resmi_istatistik) — datasets/hayvancilik/kayitlar.jsonl · sha256 cd28c471aa40 · izlenebilir
- TAGEM/TOB sektör politika belgeleri (SPB), standart kayıtlar (resmi_yayin) — datasets/bilgi_hazinesi/uretici/spb_std.csv.gz · sha256 e5c17ed3a181 · izlenebilir
- THI il aylık (AgERA5 türevi, NRC 1971 formülü) (model_yeniden_analiz_turevi) — datasets/iklim/thi_il_aylik.csv.gz · sha256 65fce599b17f · izlenebilir
- NASA POWER nokta × ay özeti (MERRA-2 türevi, 0,5° hücre) (model_yeniden_analiz_turevi) — datasets/iklim/nasa_power_nokta_aylik.csv.gz · sha256 34a6eef9afe7 · izlenebilir
- İl × ürün pazar matrisi (turetilmis_kapsam) — datasets/pazar/il_urun_pazar_matrisi.csv · sha256 356b01b237ee · izlenebilir
- TÜİK aylık üretici fiyatları (Tarım-ÜFE madde fiyatı, SDMX DF_TARIM_URUNLERI_UFE_MADDE_FIYAT_V2) (resmi_istatistik, 2024-01–2026-10) — https://nsiws.tuik.gov.tr/rest/data/TR,DF_TARIM_URUNLERI_UFE_MADDE_FIYAT_V2,1.0/all?startPeriod=2019 · sha256 9a06048d5795 · izlenebilir
- Eksik araştırma kayıtları (#289, Europe PMC künye) (bilimsel_kunye) — datasets/bilim/eksik_arastirma.json · sha256 cee25862ec31 · izlenebilir
- AgTech pilot tasarımları (tasarim_gerceklesmemis) — datasets/agtech/projects.json · sha256 ecdc440cec0c · izlenebilir
- CORDIS H2020 ve Horizon Europe tarım projeleri (editörün ara dosyasından) (proje_kaydi, 2014-2027) — https://cordis.europa.eu/ · sha256 b8ead6d65cd0 · izlenebilir

*AgroEngine iç analizi. Model türevi değerler ölçüm değildir; maliyetler türetilmiştir; yayın yapılmaz.*

## Kaynaklı maliyet ve kârlılık değerleri (Türkiye adresli yayınlar, OpenAlex özeti; kısa alıntı)

Konuya uyan **12** yayında birimli maliyet/gelir/kâr değeri bulundu (`scripts/pilot20_maliyet.py`). Değerler yayının kendi yılı, yeri ve yöntemiyle geçerlidir; birbirleriyle ya da bugünkü fiyatlarla toplanmaz, AgroEngine hesabı değildir ve editör doğrulaması bekler. Yıl farkı olan değerler güncel maliyet sayılmaz.

- **Çukurova Koşullarında Süt Sığırcılığı İşletmesi İçin Çatı Tipi GES Uygulamasının Tekno-Ekonomik Değerlendirmesi** (2026, Çukurova Üniversitesi Ziraat Fakültesi dergisi/Çukurova tarım ve gıda bilimleri dergisi :/Çukurova tarım ve gıda bilimleri dergisi; lisans: belirtilmemiş) — https://doi.org/10.36846/cjafs.2026.223
  - “GES için öngörülen toplam maliyet KDV dahil toplam 827864.91 $ değerindedir.”

- **Ration Optimization and Sensitivity Analysis via Linear Programming in Dairy Farms: A Case Study of Niğde Province** (2026, Black Sea Journal of Agriculture; lisans: belirtilmemiş) — https://doi.org/10.47115/bsagriculture.1928989
  - “The results indicated that the optimized rations provided an average daily cost saving of 61.39 TL per animal (14.98%).”

- **Entansif Koşullarda Üretim Yapan Bir Siyah Alaca Süt Sığırı İşletmesinde Süt Üretim Maliyeti ve Karlılık Durumu İçin Ekonomik Analiz** (2024, Akademik Ziraat Dergisi; lisans: belirtilmemiş) — https://doi.org/10.29278/azd.1433917
  - “Mevcut işletmede (Toplam gelir)⁄(Toplam gider) oranı ortalama 1.259 TL olarak belirlenmiş ve işletmenin yıllık karı ortalama %84.72 oranında artmıştır.”
  - “İşletmede ortalama 1 L sütün toplam maliyeti, yemleme maliyeti, satış fiyatı ve kar-zarar durumu sırasıyla 2.72 TL, 1.85 TL, 2.50 TL ve -0.22 TL olarak belirlenmiştir.”

- **Entansif Süt Sığırcılığında Buzağı Hastalıkları ve Ölümlerine Bağlı Ekonomik Kayıpların Belirlenmesi** (2023, Erciyes Üniversitesi Veteriner Fakültesi Dergisi; lisans: cc-by-nc) — https://doi.org/10.32707/ercivet.1332151
  - “Çalışmada sütten kesime kadar sağlıklı, hastalanıp iyileşen ve ölen buzağıların ortalama büyütme maliyetleri sırasıyla 6295.3TL ($340.2), 6508.6TL ($351.8) ve 2547.3TL ($137.7) olarak hesaplanmıştır.”
  - “Buzağı hastalıklarının işletmeye toplam maliyeti 122650.8TL/yıl (6629.8 $/yıl) olurken, ölümlerin toplam ekonomik kaybı 1462618.8TL/yıl (79060.5 $/yıl) olmuştur.”

- **The Technical and Economic Assessment of a Solar Rooftop Grid-Connected Photovoltaic System for a Dairy Farm** (2023, Energies; lisans: cc-by) — https://doi.org/10.3390/en16207043
  - “The net present value (NPV) of the system was calculated as $36,463.39, and the levelized cost of electricity (LCOE) was calculated as 0.065 $/kWh.”

- **Determination of Buffalo Milk Production Cost: The Case of Iğdır Province** (2022, Hayvansal Üretim; lisans: cc-by-nc-nd) — https://doi.org/10.29185/hayuretim.1060043
  - “It was calculated that the selling price of per kilogram of buffalo milk is 1.67 ,thecostis0.59,thecostis0.59and the net profit is 1.08 $.”

- **Innovation Adoption and Its Effect on the Profitability of Dairy Farms in Sahiwal District, Punjab, Pakistan** (2022, ISPEC Journal of Agricultural Sciences; lisans: cc-by-nc) — https://doi.org/10.46291/ispecjasvol6iss2id307
  - “The mean value of quarterly profit across dairy farms was 30772.71 TL with NPV and BCR values of 222.44 and 1.68 respectively.”

- **Süt Sığırcılığı İşletmelerinde Yem Tüketimi ve Yem Dönüşüm Oranının Belirlenmesi: Hatay İli Örneği** (2022, Turkish Journal of Agriculture - Food Science and Technology; lisans: cc-by-nc) — https://doi.org/10.24925/turjaf.v10i7.1214-1223.5093
  - “The average cattle stock was 11.02 heads, the number of dairy cattle was 4.87 heads, the milk yield per dairy cattle was 5.619 lt/head, and the milk income was calculated as 2.811 US$/head.”
  - “Considering the average of the enterprises; for 100 US$ of feed consumption, the gross production value of dairy cattle was calculated as 236.02 US$, and the milk income was calculated as 195.72 US$.”

- **İnek Sütü Üretiminde Maliyet Analizi: İzmir’in Foça İlçesi Örneği** (2020, Hayvansal Üretim; lisans: cc-by-nc-nd) — https://doi.org/10.29185/hayuretim.697322
  - “Üretici eline geçen ortalama süt fiyatı 1.24 TL/kg olarak hesaplanmıştır.”
  - “Ortalama birim süt maliyeti 1.19 TL/kg olarak saptanmıştır.”

- **İzmir İlinde Süt Sığırcılığı İşletmelerinin Ekonomik Analizi** (2020, Turkish Journal of Agriculture - Food Science and Technology; lisans: cc-by-nc) — https://doi.org/10.24925/turjaf.v8i10.2236-2242.3730
  - “Brüt üretim değeri 67.211$ olarak hesaplanmıştır.”
  - “İşletme başına ortalama brüt kar 22.612$, net kar 7.007$ ve oransal kar %12 olarak tahmin edilmiştir.”

## Okunan bilimsel bulgular (OpenAlex özetleri; kısa alıntı, özet metni saklanmadı)

Künye eşleşmelerinden en yeni 40 yayın seçildi; özeti olan 31, sayısal bulgu çıkan **11**. Alıntılar yayın özetindendir (tam metin değil); sayfa bilgisi özet için yoktur. Bulgular doğrulama adayıdır, editör doğrulaması yapılmadı; Türkiye koşuluna aktarımı saha kanıtı ister.

- **Investigation of Metabolites and Mineral Content in Blood Serum of Dairy Cows of the Simmental Breed in Samsun Province During the Transition Period** (2026, Biological Trace Element Research; lisans: cc-by) — https://doi.org/10.1007/s12011-026-04984-z
  - girdiler: “Cows fed optimum energy diets had significantly higher prepartum serum glucose concentrations (P < 0.008).”
  - girdiler: “LDL levels were higher in cows on low-energy diets (P < 0.001), but without adverse hepatic effects.”
  - anlamlilik: “Farm size and altitude had no significant effect on serum glucose and NEFA levels; however, dietary energy levels had a significant impact (P = 0.004).”
  - anlamlilik: “Cows fed optimum energy diets had significantly higher prepartum serum glucose concentrations (P < 0.008).”

- **Pepsin extracted from the proventriculi of geese raised under different fattening techniques and its effect on microbiological quality and cheese production** (2026, Ciência e Agrotecnologia; lisans: cc-by) — https://doi.org/10.1590/1413-7054202650019025
  - anlamlilik: “During storage, a significant decrease was observed in other bacterial counts, while an increase was noted in the counts of psychrotrophic, lipolytic, and proteolytic microorganisms (P<0.05).”
  - anlamlilik: “Differences in microbiological counts between enzyme groups and storage days were statistically significant (P<0.05).”
  - anlamlilik: “Notably, the groups containing 100% goose pepsin exhibited superior microbiological quality parameters (P<0.05).”
  - anlamlilik: “In terms of chemical parameters, apparent pH decreased during storage, while percentage of lactic acid (% l.a.) and salt content increased (P<0.05).”

- **Factors affecting university student’s milk and dairy products consumption in the Mediterranean region of Türkiye** (2026, Ciência Rural; lisans: cc-by) — https://doi.org/10.1590/0103-8478cr20250300
  - girdiler: “Milk is an important source of many nutrients, including protein, calcium, phosphorus, and vitamins B2 and B12; and needs to be consumed at all ages.”

- **Essential oil in milk and calf starter feed for Simmental calves: Growth performance, hematological, and biochemical parameters** (2026, Journal of the Hellenic Veterinary Medical Society; lisans: cc-by-nc) — https://doi.org/10.12681/jhvms.41241
  - girdiler: “Growth performance, feed intake, and health parameters were monitored over 56 days.”

- **Effect of Feeding Anionic Ration during the Late Prepartum Period on Performance and Metabolic Profile in the Early Postpartum Period in Holstein and Simmental ** (2026, International Journal of Veterinary Science; lisans: belirtilmemiş) — https://doi.org/10.47278/journal.ijvs/2026.095
  - girdiler: “Post-calving, all cows transitioned to a standard early lactation diet until 28 days postpartum.DMI, milk yield, urine pH, and serum metabolic indices were measured.”
  - anlamlilik: “11.78kg/d,P<0.0001) but tended to increase postpartum DMI (25.78 vs.”
  - anlamlilik: “25.64kg/d;P = 0.0530).”
  - anlamlilik: “8.01; P<0.0001), with a more pronounced effect observed in Simmental cows.”

- **The Relationship Among the Hygiene Score, Bedding Type and the California Mastitis Test Score in Family-Type Dairy Farming** (2025, Harran Üniversitesi Veteriner Fakültesi Dergisi; lisans: cc-by-nc) — https://doi.org/10.31196/huvfd.1578527
  - anlamlilik: “When the bedding materials in the barn were compared with the hygiene score (HS); a significant relationship was found between the bedding material of the legs (P=0,037) and belly (P=0,025), respectively.”

- **Şavak Akkaraman Koyunlarının Yem ve Süt İçeriklerinin Besin Madde Profilinin ve Ağır Metal Risklerinin Değerlendirilmesi** (2025, Turkish Journal of Agriculture - Food Science and Technology; lisans: cc-by-nc) — https://doi.org/10.24925/turjaf.v13i7.1776-1783.7561
  - girdiler: “Süt örneklerinde kuru madde (%17,63), ham kül (%1,03), ham protein (%5,69), ham yağ (%5,62), yağsız kuru madde (%12,01), asitlik (%0,34 L.A.) ve pH (6,62) değerlerinin ortalamaları belirlenirken, yem örneklerinde ise kuru madde (%92,08), ham kül (%7,63), ham protein (%7,56), ham yağ (%2,00), ham se…”
  - girdiler: “Yem örneklerinde ise Pb, Cd, Cu ve As düzeyleri sırasıyla 0,057, 0,021, 1,916 ve 0,040 ppm olarak belirlenmiş olup, Hg varlığı tespit edilmemiştir.”
  - girdiler: “Ayrıca yem Pb ile yem As arasında (r = 0,938) ve süt ham yağ ile NDF arasında (r = 0,927) güçlü pozitif korelasyonlar tespit edilmiştir.”
  - anlamlilik: “Korelasyon analizi sonuçlarına göre, kuru madde ile ham kül (r=0,684), kuru madde ile yağsız kuru madde (r=0,989) ve ham kül ile yağsız kuru madde (r=0,664) arasında pozitif ve istatistiksel olarak anlamlı ilişkiler tespit edilmiştir.”

- **Determination of antibiotic resistance profiles of Bacillus cereus from subclinical mastitis of cattle in İzmir province** (2025, Journal of Advances in VetBio Science and Techniques; lisans: belirtilmemiş) — https://doi.org/10.31797/vetbio.1620730
  - ekonomik: “In Türkiye, an estimated annual economic loss of 41.5 million TL is attributed to mastitis.”

- **Milk yield, quality, udder traits and lamb growth in Lalahan sheep, a new crossbred genotype** (2025, Journal of the Hellenic Veterinary Medical Society; lisans: cc-by-nc) — https://doi.org/10.12681/jhvms.39419
  - anlamlilik: “The daily milk yield for ewes with LN 1, 2 and 3 was 0.406±0.02, 0.560±0.05 and 0.446±0.02 kg, respectively (P<0.001).”
  - anlamlilik: “Similarly, the lactation milk yield for the same groups was 61.19±3.14, 83.49±7.47 and 65.39±3.73 kg, respectively (P<0.001).”
  - anlamlilik: “The udder characteristics showed significant differences (P<0.01, P<0.001) with LM.”
  - anlamlilik: “Milk's chemical composition, including fat, protein, lactose, and dry matter, changed significantly (P<0.05, P<0.01, P<0.001) due to LN and LM.”

- **Şavak Akkaraman Koyunlarının Yemlerinde ve Sütlerinde Aflatoksin Düzeylerinin Belirlenmesi: Halk Sağlığı Açısından Bir Değerlendirme** (2025, Turkish Journal of Agriculture - Food Science and Technology; lisans: cc-by-nc) — https://doi.org/10.24925/turjaf.v13i12.4034-4040.7856
  - girdiler: “2, 6 ve 7. işletmelerden alınan yem örneklerinde AFB1 seviyeleri sırasıyla 0,0008, 0,0009 ve 0,001 ppm olarak belirlenmiştir.”
  - girdiler: “Yem örneklerinde aflatoksin B2 (AFB2), aflatoksin G1 (AFG1) ve aflatoksin G2 (AFG2) tespit edilmemiştir.”

- **Association between metabolic parameters and embryo production in superovulated dairy cattle** (2024, Reproduction in Domestic Animals; lisans: cc-by-nc-nd) — https://doi.org/10.1111/rda.14629
  - girdiler: “Plasma insulin-like growth factor (IGF1), glucose (GLU), beta-hydroxybutyric acid (BHB), non-esterified fatty acid (NEFA), blood urea nitrogen (BUN) and total protein (TP) levels were determined by using an autoanalyzer.”
  - anlamlilik: “As a result, plasma IGF1, BHB and BUN had significant interactions with both groups and days (p < .05).”
  - anlamlilik: “Additionally, plasma TP-days interactions were significant (p < .05).”
  - anlamlilik: “Furthermore, there was a negative correlation between the number of embryos and plasma BHB levels (p < .05).”

## Bakanlık/TAGEM yayınları (OpenAlex künyesi; künye ≠ bulgu)

Bakanlık ve bağlı kuruluş künye listesinde (7585 benzersiz yayın, `datasets/bilim/tob_kunyeler.jsonl.gz`) başlık ya da konu eşleşmesi: **170** yayın; 2010 sonrası 162, açık erişim 132. Bu yayınların bulgu metni bu raporda okunmadı; sayılar yalnız künye sayımıdır.

En yeni 10 yayın:

| Yıl | Başlık | Dergi | Lisans | Bağlantı |
|---|---|---|---|---|
| 2026 | The effect of dry-period heat stress on inflammatory, oxidative and metabolic alterations, and acquired immunity in dairy cows and offspring | The Veterinary Journal | belirtilmemiş | https://doi.org/10.1016/j.tvjl.2026.106550 |
| 2026 | Candidate genes related to growth and milk production in three Anatolian goats revealed by GWAS | Mammalian Genome | cc-by | https://doi.org/10.1007/s00335-026-10203-w |
| 2026 | Investigation of Metabolites and Mineral Content in Blood Serum of Dairy Cows of the Simmental Breed in Samsun Province During the Transitio | Biological Trace Element Research | cc-by | https://doi.org/10.1007/s12011-026-04984-z |
| 2026 | Stabilization of Milk and Dairy Products by Microfluidization | Springer eBooks | cc-by-nc-nd | https://doi.org/10.1007/978-3-032-12323-7_10 |
| 2026 | Investigation of Toxoplasma gondii seroprevalence and associated risk factors in dairy cattle in the Eastern Anatolia region of Türkiye | Veterinary Parasitology Regional Studies and Repor | belirtilmemiş | https://doi.org/10.1016/j.vprsr.2026.101453 |
| 2026 | Investigation of tick-borne encephalitis virus in raw ruminant milk in Turkiye using real-time PCR | Archives of Virology | belirtilmemiş | https://doi.org/10.1007/s00705-026-06585-6 |
| 2026 | Molecular Identification, Biofilm Formation Ability and Antimicrobial Resistance of Staphylococcus warneri Isolates Obtained from Mastitic C | Van veterinary journal | cc-by | https://doi.org/10.36483/vanvetj.1849676 |
| 2026 | Pepsin extracted from the proventriculi of geese raised under different fattening techniques and its effect on microbiological quality and c | Ciência e Agrotecnologia | cc-by | https://doi.org/10.1590/1413-7054202650019025 |
| 2026 | Factors affecting university student’s milk and dairy products consumption in the Mediterranean region of Türkiye | Ciência Rural | cc-by | https://doi.org/10.1590/0103-8478cr20250300 |
| 2026 | Essential oil in milk and calf starter feed for Simmental calves: Growth performance, hematological, and biochemical parameters | Journal of the Hellenic Veterinary Medical Society | cc-by-nc | https://doi.org/10.12681/jhvms.41241 |
