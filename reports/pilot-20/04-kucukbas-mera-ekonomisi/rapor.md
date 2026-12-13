# Pilot 04 — Küçükbaş mera ekonomisi

**Soru:** Türkiye'de koyun ve keçi yetiştiriciliğinde mera kullanımı, yem maliyeti ve sıcak stresi işletme ekonomisini nasıl etkiliyor; mera ıslahı ve rotasyonlu otlatma kârlılığı artırır mı?

| Alan | Değer |
|---|---|
| Başarı durumu | **tamamlandı** |
| Görev | `pilot20-kucukbas-mera-20261213T180558Z-bbd1255c` |
| Yöntem | `app.arastirma_yurutucu` 13 adım (çerçeve → hafıza adayları); ortak hazine (`research.duckdb`, data dalı) salt okunur tarandı |
| Motorlar | yem (tamam), hayvancilik (tamam), thi (tamam), pazar (tamam), bilim (tamam), teknoloji (tamam) |
| Kaynak | 10 izlenebilir kaynak (adres + SHA-256), 0 DOI; Bakanlık/TAGEM künye eşleşmesi 264 |
| Veri | yem, hayvancilik, thi, pazar, bilim, teknoloji motorlarından bulgu |
| Ekonomik hesap | yayınlanmış kaynaklı değer: 9 yayın, 2020 sonrası 8 (aşağıda; yayının kendi yılı ve yeri). AgroEngine hesabı: soru kapsamında ekonomi motoru yok |
| Bilimsel kanıt | hazine: eşleşen kayıt 3, düzey {'B2': 3} (kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış); OpenAlex özetlerinden sayısal bulgu çıkan yayın: 14 |
| Türkiye uyarlaması | öneri: local_pilot_and_expert_review_required; eksik etkenler: soil, water, farm_scale, local_prices, infrastructure, regulation, animal_welfare_or_crop_health |
| Eksikler | 8 (ayrıntı aşağıda) |
| İşlenen PDF | 0 (bu çalıştırma PDF indirmez; PDF işleme sunucuda `tob_belge` adımındadır) |
| Süre / RAM | 2.7 sn / 167.0 MB (en yüksek, alt süreç) |
| Yayın | yok (iç analiz; publish_enabled false) |

---
# Türkiye'de koyun ve keçi yetiştiriciliğinde mera kullanımı, yem maliyeti ve sıcak stresi işletme ekonomisini nasıl etkiliyor; mera ıslahı ve rotasyonlu otlatma kârlılığı artırır mı?

Görev: `pilot20-kucukbas-mera-20261213T180558Z-bbd1255c` · iç analiz, yayın yok · 2026-12-13T18:05:58Z

## Adımlar

| # | Adım | Durum | Süre | Not |
|---|---|---|---|---|
| 1 | Sorunun çerçevesi | tamam | 1 ms |  |
| 2 | Ürün ve coğrafya eşleştirme | tamam | 3 ms |  |
| 3 | Ortak hazine taraması | tamam | 1927 ms |  |
| 4 | Eksik bilgiler | tamam | 0 ms |  |
| 5 | Uzman motorlar | tamam | 616 ms |  |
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
| hayvancilik | tamam | 314 ms | 0 | Türkiye düzeyindedir; il düzeyi değildir.; SPB kayıtları belgedeki yıl ve birimiyle verilir; tarihsel maliyet ve fiyatlar güncel değer olarak kullanılmaz. |
| thi | tamam | 277 ms | 1 | THI eşiği ve stres sınıfı verilmedi: hayvan türü ve ırka göre değişir; aylık yaklaşım stres günü vermez.; NASA POWER günlük THI model türevidir ve yalnız rakımı ≤ 300 m hücrelerden okunur; ölçüm değildir. |
| pazar | tamam | 10 ms | 0 | İşlem olmayan günler sıfır fiyat sayılmaz; birim 'kanit_gerekli' olan fiyat kg fiyatı varsayılmaz.; TÜİK fiyatı Türkiye geneli aylık ortalama üretici fiyatıdır; il ya da borsa işlem fiyatı değildir. |
| bilim | tamam | 5 ms | 0 | DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez. |
| teknoloji | tamam | 9 ms | 0 | Pilot tasarımları gerçekleşmiş saha denemesi değildir.; CORDIS eşleşmesi yalnız proje başlığındaki ürün adıdır; proje sonucu ya da kanıt değildir, ilgisiz başlıklar (ör. arkeoloji) eşleşebilir. |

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
| keci | fao_emisyon_co2eq | 2024 | tarihsel | 1133.218600 | kt | K4 |
| keci | fao_emisyon_yogunluk | 2024 | tarihsel | 2.349900 | kg CO2eq/kg | K4 |
| keci | fao_ihracat_deger | 2024 | tarihsel | 463.000000 | 1000 USD | K3 |
| keci | fao_ihracat_miktar | 2024 | tarihsel | 3297.000000 | An | K3 |
| keci | fao_ithalat_deger | 2024 | tarihsel | 0.000000 | 1000 USD | K3 |
| keci | fao_ithalat_miktar | 2024 | tarihsel | 0.000000 | t | K3 |
| keci | fao_sagilan | 2024 | tarihsel | 4882463.000000 | An | K2 |
| keci | fao_stok | 2024 | tarihsel | 10822084.000000 | An | K3 |
| keci | fao_uretici_fiyat_endeksi | 2025 | güncel | 1520.090000 | Producer Price Index (2014-2016 = 100) | K2 |
| keci | fao_uretici_fiyat_lcu | 2024 | tarihsel | 23450.000000 | LCU | K3 |
| keci | fao_uretici_fiyat_usd | 2024 | tarihsel | 714.800000 | USD | K3 |
| keci | fao_uretim | 2024 | tarihsel | 482247.210000 | t | K4 |
| keci | fao_verim | 2024 | tarihsel | 99.000000 | kg/An | K2 |
| koyun | fao_emisyon_co2eq | 2024 | tarihsel | 4088.235200 | kt | K4 |
| koyun | fao_emisyon_yogunluk | 2024 | tarihsel | 4.507700 | kg CO2eq/kg | K4 |
| koyun | fao_ihracat_deger | 2024 | tarihsel | 3563.000000 | 1000 USD | K3 |
| koyun | fao_ihracat_miktar | 2024 | tarihsel | 49664.000000 | An | K3 |
| koyun | fao_ithalat_deger | 2024 | tarihsel | 5551.000000 | 1000 USD | K3 |
| koyun | fao_ithalat_miktar | 2024 | tarihsel | 88925.000000 | An | K3 |
| koyun | fao_sagilan | 2024 | tarihsel | 19125682.000000 | An | K2 |
| koyun | fao_stok | 2024 | tarihsel | 44080584.000000 | An | K3 |
| koyun | fao_uretici_fiyat_endeksi | 2025 | güncel | 1797.340000 | Producer Price Index (2014-2016 = 100) | K2 |
| koyun | fao_uretici_fiyat_lcu | 2024 | tarihsel | 27118.300000 | LCU | K3 |
| koyun | fao_uretici_fiyat_usd | 2024 | tarihsel | 826.600000 | USD | K3 |
| koyun | fao_uretim | 2024 | tarihsel | 906944.870000 | t | K4 |
| koyun | fao_verim | 2024 | tarihsel | 47.000000 | kg/An | K2 |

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
| Türkiye/goat | Tür: Keçi (sağılan); Birim: kg/baş; Dönem: yıllık | 2019 | 106 (Süt_miktarı) | sut SPB, Docling tablo 81, PDF s.97 |
| Türkiye/goat | Tür: Keçi / Kıl [TOB Süt SPB T25; TÜİK]; Birim: bin baş | 2022 | 11320 (Sayı) | sut SPB, Tablo 25, PDF s.34 |
| Türkiye/goat | Tür: Keçi / Tiftik [TOB Süt SPB T25; TÜİK]; Birim: bin baş | 2022 | 258 (Sayı) | sut SPB, Tablo 25, PDF s.34 |
| Türkiye/goat | Tür: Toplam keçi [TOB Süt SPB T25; TÜİK]; Birim: bin baş | 2022 | 11578 (Sayı) | sut SPB, Tablo 25, PDF s.34 |
| Türkiye/goat | Tür: Sığır, koyun, keçi, manda toplamı [TOB Süt SPB Ek T1]; Birim: milyon baş | 2022 | 73 (Sayı) | sut SPB, Docling tablo 70, PDF s.91 |
| Türkiye/goat | Tür: Keçi [TOB Süt SPB Ek T11]; Birim: baş | 2022 | 1.15779e+07 (Sayı) | sut SPB, Docling tablo 80, PDF s.96 |
| Türkiye/goat | Tür: Keçi / Sağılan hayvan sayısı (bin baş) [TOB Süt SPB Ek T12]; Birim: bin baş | 2019 | 5471 (Sayı) | sut SPB, Docling tablo 81, PDF s.97 |
| Türkiye/goat | Ürün: Keçi sütü [TOB Süt SPB Ek T12]; Üretim_birimi: bin ton | 2022 | 540 (Üretim) | sut SPB, Docling tablo 81, PDF s.97 |
| Türkiye/sheep | Tür: Koyun (sağılan); Birim: kg/baş; Dönem: yıllık | 2019 | 77 (Süt_miktarı) | sut SPB, Docling tablo 81, PDF s.97 |
| Türkiye/sheep | Tür: Koyun / Yerli [TOB Süt SPB T25; TÜİK]; Birim: bin baş | 2022 | 40729 (Sayı) | sut SPB, Tablo 25, PDF s.34 |
| Türkiye/sheep | Tür: Koyun / Merinos [TOB Süt SPB T25; TÜİK]; Birim: bin baş | 2022 | 3959 (Sayı) | sut SPB, Tablo 25, PDF s.34 |
| Türkiye/sheep | Tür: Toplam koyun [TOB Süt SPB T25; TÜİK]; Birim: bin baş | 2022 | 44688 (Sayı) | sut SPB, Tablo 25, PDF s.34 |
| Türkiye/sheep | Tür: Sığır, koyun, keçi, manda toplamı [TOB Süt SPB Ek T1]; Birim: milyon baş | 2022 | 73 (Sayı) | sut SPB, Docling tablo 70, PDF s.91 |
| Türkiye/sheep | Tür: Koyun [TOB Süt SPB Ek T11]; Birim: baş | 2022 | 4.46879e+07 (Sayı) | sut SPB, Docling tablo 80, PDF s.96 |
| Türkiye/sheep | Tür: Koyun / Sağılan hayvan sayısı (bin baş) [TOB Süt SPB Ek T12]; Birim: bin baş | 2019 | 19837 (Sayı) | sut SPB, Docling tablo 81, PDF s.97 |
| Türkiye/sheep | Ürün: Koyun sütü [TOB Süt SPB Ek T12]; Üretim_birimi: bin ton | 2022 | 1067 (Üretim) | sut SPB, Docling tablo 81, PDF s.97 |

## Ulusal üretici fiyatı (TÜİK, Türkiye geneli aylık; il ya da borsa fiyatı değil)

| Ürün | Madde | Son dönem | Son değer | Son 12 kayıt aralığı | Bir yıl önce aynı ay | Birim |
|---|---|---|---|---|---|---|
| sheep | Raw milk from sheep | 2026-10 | 52.01 | 38.27–52.01 (2025-11–2026-10) | 37.35 | TL/kg |
| goat | Raw milk from goats | 2026-10 | 42.69 | 31.84–42.69 (2025-11–2026-10) | 31.74 | TL/kg |

Sezonluk üründe kayıt olmayan ay boştur (sıfır değil); son 12 kayıt 12 takvim ayından uzun bir döneme yayılabilir.

## Eksik bilgiler (8)

- yem / Türkiye: Mısır silajı, KM ortalaması: enerji: enerji değeri kaydı yok; protein: protein oranı kaydı yok
- yem / Türkiye: Mısır silajı, KM en düşük örnek: enerji: enerji değeri kaydı yok; protein: protein oranı kaydı yok
- yem / Türkiye: Mısır silajı, KM en yüksek örnek: enerji: enerji değeri kaydı yok; protein: protein oranı kaydı yok
- yem / Türkiye: Yonca kuru otu, kaynak 1 KM: enerji: enerji değeri kaydı yok; protein: protein oranı kaydı yok
- yem / Türkiye: Süt yemi, Çelik ve ark. 2003, Marmara fabrikaları KM: enerji: enerji değeri kaydı yok; protein: protein oranı kaydı yok
- yem / Türkiye: Süt yemi, Çelik ve ark. 2003, Trakya fabrikaları KM: enerji: enerji değeri kaydı yok; protein: protein oranı kaydı yok
- yem / Türkiye: Buğday samanı, Özkan ve ark. 2020 KM: enerji: enerji değeri kaydı yok; protein: protein oranı kaydı yok
- thi / Türkiye: öğle THI'sinin günlük serisi ve stres günü sayısı yok (günlük AgERA5 nem depoda yok)

## Ekonomi

Tam maliyet, kg/da verim ve TL/kg işlem fiyatının üçü de yoksa brüt marj, başabaş ve duyarlılık üretilmez (yeterli veri olmadan tam hesap yok). Brüt gelir yalnız kg/da verim ve TÜİK ulusal TL/kg üretici fiyatıyla verilir; maliyet içermez, marj değildir.

- **sheep** (Raw milk from sheep): 2026-10 52.01 TL/kg; bir yıl önce aynı ay 37.35. Maliyet kalemi kataloğu olmadığı için marj ve süt/yem paritesi hesaplanmadı (yem fiyatı kuru madde başına; aynı tabana çevrilmedi).
- **goat** (Raw milk from goats): 2026-10 42.69 TL/kg; bir yıl önce aynı ay 31.74. Maliyet kalemi kataloğu olmadığı için marj ve süt/yem paritesi hesaplanmadı (yem fiyatı kuru madde başına; aynı tabana çevrilmedi).

## Bilimsel kanıt

Eşleşen kayıt 3; düzey {'B2': 3}; bulgu metni okunmamış 3. Sonuç: kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış. Bağımsızlık: denetlenmedi (aynı deney verisini kullanan çalışmalar ayıklanmadı).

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

- rotasyonlu otlatma: 0 kayıt; yapılmadı: okunmuş bulgu yok
- mera ıslahı: 0 kayıt; yapılmadı: okunmuş bulgu yok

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

Konuya uyan **9** yayında birimli maliyet/gelir/kâr değeri bulundu (`scripts/pilot20_maliyet.py`). Değerler yayının kendi yılı, yeri ve yöntemiyle geçerlidir; birbirleriyle ya da bugünkü fiyatlarla toplanmaz, AgroEngine hesabı değildir ve editör doğrulaması bekler. Yıl farkı olan değerler güncel maliyet sayılmaz.

- **Estimating the total cost of fasciolosis in sheep and goats in Türkiye with a stochastic simulation model** (2025, Journal of Advances in VetBio Science and Techniques; lisans: belirtilmemiş) — https://doi.org/10.31797/vetbio.1651857
  - “As a result, annual total cost of fasciolosis for sheep was estimated to be $95.2 million (95% CI, $86.7-$104.2) and for goats $5.7 million (95% CI, $3.6-$7.9).”
  - “The annual total cost of the disease in small ruminants was estimated to be $100.9 million (95% CI, $91.8-$110.2) and this amount is equally to 0.8% of total livestock production value in Türkiye.”

- **Koyun yetiştiriciliğinde maliyet ve kârlılık analizi: Yozgat ili örneği** (2025, Mustafa Kemal Üniversitesi Tarım Bilimleri Dergisi; lisans: belirtilmemiş) — https://doi.org/10.37908/mkutbd.1747319
  - “Bölgede işletmelerin koyun yetiştiriciliğinden elde ettikleri gayri safi üretim değeri 31 989.74 TL/BBHB, mutlak kar 15 086.52 TL/BBHB, brüt kar ise 19 363.24 TL/BBHB olarak hesaplanmıştır.”

- **Economic Sustainability and Future Prospects of Mohair (Angora) Goat Breeding: The Case of Nallıhan District of Ankara Province** (2025, Livestock Studies; lisans: belirtilmemiş) — https://doi.org/10.46897/livestockstudies.1845164
  - “The production cost was calculated as 29,229.48 TRY per AU, with 77.60% attributed to variable costs and 22.40% to fixed costs.”
  - “Profitability indicators showed an average gross profit of 11,066.36 TRY per AU, absolute profit of 4,519.88 TRY per AU, and a relative profit ratio of 1.15.”

- **“Köyümde Yaşamak İçin Bir Sürü Nedenim Var” Projesine Katılan Hayvancılık İşletmelerinin Genel Yapısı ve Proje Başarı Beklentisine Etkili Faktörler: Tokat Örneğ** (2024, Dicle Üniversitesi Veteriner Fakültesi Dergisi; lisans: belirtilmemiş) — https://doi.org/10.47027/duvetfd.1437107
  - “Araştırmada ortalama koyun sayısı 180 baş, tarımsal arazi büyüklüğü 38 da, borç miktar ve vadesi 136835TL ve 57 ay, ilk sıradaki maliyet ve gelir kalemleri sırasıyla yem ve kasaplık satışlar olarak bulunmuştur.”

- **Economic evaluation of livestock enterprises supported by the expert hands project in rural areas** (2023, Eurasian journal of veterinary sciences; lisans: cc-by-nc) — https://doi.org/10.15312/eurasianjvetsci.2023.396
  - “Büyükbaş işletmelerin ortalama 1.781 TL, küçükbaş işletmelerin ise ortalama 17.281 TL kar elde ettiği tespit edilmiştir.”

- **Reducing carbon emission in the goat farms by switching from conventional goat farming to green goat farm typology** (2023, Frontiers in Environmental Science; lisans: cc-by) — https://doi.org/10.3389/fenvs.2023.1289635
  - “Typical Turkish goat farms gained agricultural income by 2.47 USD per kg of GHG emission.”
  - “Based on the research results, typical Turkish goat farms faced with an income sacrifice of 2.85 USD per kg GHG emission reduction to reach the level of environmentally friendly goat farms having minimum GHG emission in a year.”

- **Determination of goat milk cost and assessment of factors affecting the profitability of Saanen goat enterprises in Çanakkale province, Turkey** (2022, Ankara Üniversitesi Veteriner Fakültesi Dergisi; lisans: belirtilmemiş) — https://doi.org/10.33988/auvfd.799114
  - “The cost of 1 L milk and absolute profit in enterprises was determined as 0.42/0.01 $/kg in small-scale, 0.41/0.02 $/kg in medium-scale and 0.38/0.05 $/kg in large-scale enterprises, respectively.”

- **Süt Keçisi Yetiştiren İşletmelerin Ekonomik Sürdürülebilirliği ve Aile Geçimi İçin Sürü Büyüklüğünün Tespiti** (2020, Turkish Journal of Agriculture - Food Science and Technology; lisans: cc-by-nc) — https://doi.org/10.24925/turjaf.v8i11.2491-2497.3981
  - “İşletmelerde 1 lt süt maliyeti 1,73 TL (0,36 Dolar), (2018 yılı 1 Dolar kuru ortalaması 4,81 TL) olarak hesaplanmıştır.”
  - “1 kg keçi sütü fiyatı olan 3 TL (0,62 Dolar), (Çanakkale, Türkiye, satış fiyatı, 2018) dikkate alındığında;”

- **İzmir, Çanakkale ve Balıkesir İllerinde Keçi Sütü Maliyetinin Saptanması Üzerine Bir Araştırma** (2018, Ege Üniversitesi Ziraat Fakültesi Dergisi; lisans: cc-by-nc-nd) — https://doi.org/10.20289/zfdergi.390743
  - “Üretici eline geçen ortalama süt fiyatı 1.31 TL/kg’dır.”
  - “İşletmelerde ortalama süt maliyeti 0.75 TL/kg olarak saptanmıştır.”

## Okunan bilimsel bulgular (OpenAlex özetleri; kısa alıntı, özet metni saklanmadı)

Künye eşleşmelerinden en yeni 40 yayın seçildi; özeti olan 37, sayısal bulgu çıkan **14**. Alıntılar yayın özetindendir (tam metin değil); sayfa bilgisi özet için yoktur. Bulgular doğrulama adayıdır, editör doğrulaması yapılmadı; Türkiye koşuluna aktarımı saha kanıtı ister.

- **Mitigating transport stress in sheep: impacts of intramuscular quercetin and grape seed extract on metabolic, oxidative, and meat quality parameters** (2026, Journal of the Science of Food and Agriculture; lisans: cc-by-nc-nd) — https://doi.org/10.1002/jsfa.70473
  - girdiler: “RESULTS: Twenty-four 12-month-old Akkaraman sheep were randomly allocated to four groups (n = 6): control, GSE50 (50 mg kg-1 grape seed extract), GSE100 (100 mg kg-1 grape seed extract), and QUE100 (100 mg kg-1 quercetin).”
  - anlamlilik: “Transport led to significant body weight loss in all groups (P < 0.001), with the least reduction observed in the QUE100 group (P = 0.105 among groups).”
  - anlamlilik: “In contrast, carcass pH values showed minimal variation among groups, with differences not exceeding 0.22 units (P = 0.155), and fatty acid composition of longissimus thoracis (LT) muscle (P > 0.05 for all fatty acids) did not differ significantly among groups.”
  - uygulanabilirlik: “CONCLUSION: These findings suggest that natural bioactive compounds may be associated with improved physiological responses under transport-related stress conditions. © 2026 Society of Chemical Industry.”

- **Determination of Seroprevalence of Coxiella burnetii Infection in Sheep from Central Anatolia, Türkiye** (2026, Kahramanmaraş Sütçü İmam Üniversitesi Tarım ve Doğa Dergisi; lisans: belirtilmemiş) — https://doi.org/10.18016/ksutarimdoga.vi.1752651
  - verim: “Of the 3,000 serum samples analyzed, 279 tested positive, yielding an overall individual seroprevalence rate of 9.3%.”

- **Some morphological and production traits of Ramlıç sheep raised in a private farm** (2026, Ankara Üniversitesi Veteriner Fakültesi Dergisi; lisans: cc-by-nc) — https://doi.org/10.33988/auvfd.1640755
  - verim: “Mean values for fertility traits were: 87.1% for single birth rate, 12.9% for twin birth rate, 1.1 lambs for litter size, and 104.2% for lamb production.”
  - anlamlilik: “The effect of age was significant (P<0.001) for all traits investigated.”

- **Genetic diversity and phylogenetic position of Manavli goat based on mitochondrial DNA (D-loop) region** (2026, Acta Veterinaria Brno; lisans: cc-by) — https://doi.org/10.2754/avb202695010031
  - anlamlilik: “Results of the analysis of molecular variance (AMOVA) indicated that approximately 10.18% of the total genetic variation was due to differences among populations (Fst = 0.1018, P < 0.01), while 89.82% of the variation occurred within populations.”

- **Validation of a Pregnancy‐Associated Glycoprotein–Based Lateral Flow Assay for Early Pregnancy Detection in Goats** (2026, Veterinary Medicine and Science; lisans: cc-by) — https://doi.org/10.1002/vms3.71022
  - anlamlilik: “Statistical agreement between AOFPT and the reference method was K = 0.55 (82.14%) on Day 21 and K = 0.87 (96.43%) on Day 28 (p <0.001).”
  - anlamlilik: “AOFPT-identified pregnant goats exhibited significantly higher P4 levels (p < 0.001) than non-pregnant goats on Day 21 (5.98 ± 3.21 vs.”

- **Nationwide seroprevalence of paratuberculosis in indigenous Turkish goat breeds reveals extensive herd-level circulation and breed-associated risk** (2026, Irish Veterinary Journal; lisans: cc-by) — https://doi.org/10.1186/s13620-026-00349-z
  - verim: “Overall apparent seroprevalence reached 14.07% (95% CI: 12.83-15.31%), with herd-level positivity of 93.5%-establishing endemic dissemination across geographically and climatically diverse production systems.”

- **Evaluation of the Welfare of Şavak Akkaraman Sheep Raised in Extensive Farming Systems Using AWIN Protocol** (2026, Journal of Applied Animal Welfare Science; lisans: belirtilmemiş) — https://doi.org/10.1080/10888705.2026.2718732
  - anlamlilik: “Significant differences between sexes were observed for thin body condition score, fleece cleanliness, mucosa colour, ocular discharge, fleece quality, and tail length (p < 0.05).”
  - anlamlilik: “Among age groups, significant differences were found for fleece cleanliness, panting, lesions, mucosa colour, and respiration quality (p < 0.05).”

- **Integrating experimental and python-based machine learning analyses to evaluate growth, morpho-physiological responses and nutrient dynamics of buxus species in** (2026, Scientific Reports; lisans: cc-by) — https://doi.org/10.1038/s41598-026-67947-3
  - girdiler: “Wool fertilizer was applied at four doses (0, 50, 100, and 200 g pot⁻¹), and growth, root architecture, chlorophyll content, and leaf and root nutrient concentrations were evaluated.”
  - girdiler: “Leaf potassium concentrations increased by 48.6% in B. sempervirens and 128.2% in B. balearica, while chlorophyll content increased by 29.8% in B. balearica at 100 g.”

- **Molecular and In Silico Characterization of the Endogenous Jaagsiekte Sheep Retrovirus gag Gene Region from a Sheep in Türkiye** (2026, Turkish Journal of Agriculture - Food Science and Technology; lisans: cc-by-nc) — https://doi.org/10.24925/turjaf.v14i10.2834-2841.9015
  - uygulanabilirlik: “These findings suggest that the MW145538 sequence represents a conserved, potentially functional endogenous retroviral element, contributing to the growing understanding of enJSRV diversity and evolution in regional sheep populations.”

- **Genetic parameters of live weight and body measurements in Ramlıç sheep** (2026, Ankara Üniversitesi Veteriner Fakültesi Dergisi; lisans: cc-by-nc) — https://doi.org/10.33988/auvfd.1996392
  - anlamlilik: “Farm and sex significantly affected all traits, while age had a significant effect on live weight, chest width, and shank circumference (P < 0.01).”

- **The Effects of Different Nitrogen Doses on Hay Yield and Forage Quality in Some Oat Genotypes** (2026, Bilecik Şeyh Edebali Üniversitesi Fen Bilimleri Dergisi; lisans: belirtilmemiş) — https://doi.org/10.35193/bseufbd.1944624
  - girdiler: “This study was conducted to determine the effects of five different nitrogen doses (0, 50, 100, 150, and 200 kg ha⁻¹) on hay yield and certain forage quality characteristics of three oat genotypes (Kahraman, Faikbey, and Line 38).”
  - girdiler: “Based on the average of nitrogen treatments, the highest plant height (130.11 cm) was recorded in the Faikbey cultivar, whereas the lowest plant height (110.13 cm) was obtained from the Kahraman cultivar.”
  - girdiler: “Over the genotypes, the highest dry matter yields were obtained from the N200, N150, and N100 nitrogen applications, with values of 14.248, 13.821, and 13.214 kg ha⁻¹, respectively, and these treatments were included in the same statistical group.”
  - girdiler: “In terms of forage quality traits, the highest crude protein content (10.36%) was determined under the N200 nitrogen dose, while no significant differences were observed among genotypes for crude protein content.”

- **Morphological, reproductive and growth performance of the indigenous İspir goat under traditional transhumance systems in northeastern Türkiye** (2026, Ankara Üniversitesi Veteriner Fakültesi Dergisi; lisans: cc-by-nc) — https://doi.org/10.33988/auvfd.2006233
  - verim: “Mean regression-adjusted birth weight was 4.98 ± 0.14 kg, whereas the mean weaning weight at 120 days was 19.68 ± 0.47 kg (range 11.1–33.4 kg) with an average daily weight gain of 122.5 g/day.”
  - verim: “Path coefficient analysis (birth weight, dam live weight, kid sex, birth type and dam age) showed that dam age (0.39) and birth weight (0.32) had the largest adjusted associations with weaning weight (R² = 22.5%), whereas the adjusted associations of dam live weight, sex and birth type were small a…”
  - anlamlilik: “Most body measurements increased significantly with age (P < 0.01), with the largest values generally observed in the 5–6-year age group.”
  - anlamlilik: “Birth type significantly affected birth weight (P < 0.001), and dam age significantly affected weaning weight and daily gain (P < 0.001).”

- **Seasonal variation and environmental transfer of trace elements and heavy metals in a grazing sheep ecosystem** (2026, Revista Científica de la Facultad de Ciencias Veterinarias; lisans: cc-by-nc-sa) — https://doi.org/10.52973/rcfcv-e3711022
  - anlamlilik: “Samples were analyzed using Atomic Absorption Spectrophotometry, and seasonal differences were evaluated using the Mann–Whitney U test, while relationships among variables were assessed using Spearman’s correlation analysis (P < 0.05).”
  - anlamlilik: “Alongside a seasonal decrease in soil pH, copper, zinc, iron, manganese, cadmium, and lead levels in pasture forage increased in autumn (P < 0.001), whilst Mo levels decreased.”
  - anlamlilik: “In autumn, serum copper, ceruloplasmin, iron, and lead levels increased (P < 0.001), whilst manganese levels decreased; cadmium, zinc, and molybdenum levels remained constant.”

- **Assessment of the Efficiency of Combined Seeding Rates of Common Vetch and Ryegrass for Controlling Weed Development in Organic Forage Cultivation Systems** (2025, Life; lisans: cc-by) — https://doi.org/10.3390/life15050731
  - verim: “Results showed that ryegrass-dominant mixtures, particularly 10% vetch/90% ryegrass and 30% vetch/70% ryegrass, achieved the highest forage and dry matter yields while maintaining effective weed suppression.”
  - verim: “Pure ryegrass systems (100% ryegrass) exhibited the highest overall productivity, whereas pure vetch (100% vetch) treatments were less effective in weed control and biomass production.”
  - verim: “Ryegrass-dominated mixtures (30% V 70% RG, 60% V 40% RG) have been shown to provide high yields, effective weed suppression, and better nutritional benefits than vetch.”

## Bakanlık/TAGEM yayınları (OpenAlex künyesi; künye ≠ bulgu)

Bakanlık ve bağlı kuruluş künye listesinde (7585 benzersiz yayın, `datasets/bilim/tob_kunyeler.jsonl.gz`) başlık ya da konu eşleşmesi: **264** yayın; 2010 sonrası 233, açık erişim 209. Bu yayınların bulgu metni bu raporda okunmadı; sayılar yalnız künye sayımıdır.

En yeni 10 yayın:

| Yıl | Başlık | Dergi | Lisans | Bağlantı |
|---|---|---|---|---|
| 2026 | Tetanus case in a herd of sheep in Muğla province | Ankara Üniversitesi Veteriner Fakültesi Dergisi | belirtilmemiş | https://doi.org/10.33988/auvfd.1703561 |
| 2026 | Mitigating transport stress in sheep: impacts of intramuscular quercetin and grape seed extract on metabolic, oxidative, and meat quality pa | Journal of the Science of Food and Agriculture | cc-by-nc-nd | https://doi.org/10.1002/jsfa.70473 |
| 2026 | Assessment of Human–Bear Conflict Through Time and Space: A Case Study from Ilgaz District, Türkiye | Conservation | cc-by | https://doi.org/10.3390/conservation6010013 |
| 2026 | Candidate genes related to growth and milk production in three Anatolian goats revealed by GWAS | Mammalian Genome | cc-by | https://doi.org/10.1007/s00335-026-10203-w |
| 2026 | Determination of Seroprevalence of Coxiella burnetii Infection in Sheep from Central Anatolia, Türkiye | Kahramanmaraş Sütçü İmam Üniversitesi Tarım ve Doğ | belirtilmemiş | https://doi.org/10.18016/ksutarimdoga.vi.1752651 |
| 2026 | Some morphological and production traits of Ramlıç sheep raised in a private farm | Ankara Üniversitesi Veteriner Fakültesi Dergisi | cc-by-nc | https://doi.org/10.33988/auvfd.1640755 |
| 2026 | Assessment of genome-wide genetic variability and population divergence of four native Turkish sheep breeds | Mammalian Genome | cc-by | https://doi.org/10.1007/s00335-026-10213-8 |
| 2026 | Genetic diversity and phylogenetic position of Manavli goat based on mitochondrial DNA (D-loop) region | Acta Veterinaria Brno | cc-by | https://doi.org/10.2754/avb202695010031 |
| 2026 | Machine learning–driven discovery of host genetic factors for paratuberculosis in goats within the one health framework | BMC Veterinary Research | cc-by-nc-nd | https://doi.org/10.1186/s12917-026-05430-x |
| 2026 | Growth performance, survival rates, and reproductive traits of Awassi sheep raised under normal farm conditions in Türkiye | South African Journal of Animal Science | cc-by | https://doi.org/10.17159/sajas.v56i04.03 |
