# Pilot 15 — Uydu/dron hassas tarım

**Soru:** Çukurova ve Güneydoğu'da pamukta hassas tarım teknolojileri (değişken oranlı uygulama, akıllı sulama, uzaktan algılama) su, gübre ve işçilik maliyetini ne kadar azaltabilir?

| Alan | Değer |
|---|---|
| Başarı durumu | **tamamlandı** |
| Görev | `v7-pamuk-hassas-tarim-20261213T181021Z-801aa379` |
| Yöntem | `app.arastirma_yurutucu` 13 adım (çerçeve → hafıza adayları); ortak hazine (`research.duckdb`, data dalı) salt okunur tarandı |
| Motorlar | su (tamam), uretim (tamam), ekonomi (tamam), bilim (tamam), teknoloji (tamam) |
| Kaynak | 20 izlenebilir kaynak (adres + SHA-256), 0 DOI; Bakanlık/TAGEM künye eşleşmesi 173 |
| Veri | su, uretim, ekonomi, bilim, teknoloji motorlarından bulgu |
| Ekonomik hesap | yayınlanmış kaynaklı değer: 3 yayın, 2020 sonrası 3 (aşağıda; yayının kendi yılı ve yeri). AgroEngine hesabı: yapılmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok; Tam maliyet hesaplanamadı: 7 kalemden 3'ü eksik |
| Bilimsel kanıt | hazine: eşleşen kayıt 1, düzey {'B2': 1} (kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış); OpenAlex özetlerinden sayısal bulgu çıkan yayın: 9 |
| Türkiye uyarlaması | öneri: local_pilot_and_expert_review_required; eksik etkenler: climate, soil, farm_scale, local_prices, infrastructure, regulation, animal_welfare_or_crop_health |
| Eksikler | 15 (ayrıntı aşağıda) |
| İşlenen PDF | 0 (bu çalıştırma PDF indirmez; PDF işleme sunucuda `tob_belge` adımındadır) |
| Süre / RAM | 3.7 sn / 178.1 MB (en yüksek, alt süreç) |
| Yayın | yok (iç analiz; publish_enabled false) |

---
# Çukurova ve Güneydoğu'da pamukta hassas tarım teknolojileri (değişken oranlı uygulama, akıllı sulama, uzaktan algılama) su, gübre ve işçilik maliyetini ne kadar azaltabilir?

Görev: `v7-pamuk-hassas-tarim-20261213T181021Z-801aa379` · iç analiz, yayın yok · 2026-12-13T18:10:21Z

## Adımlar

| # | Adım | Durum | Süre | Not |
|---|---|---|---|---|
| 1 | Sorunun çerçevesi | tamam | 1 ms |  |
| 2 | Ürün ve coğrafya eşleştirme | tamam | 3 ms |  |
| 3 | Ortak hazine taraması | tamam | 2001 ms |  |
| 4 | Eksik bilgiler | tamam | 0 ms |  |
| 5 | Uzman motorlar | tamam | 1606 ms |  |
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
| su | tamam | 94 ms | 2 | Rehber ETc 2017 istasyon hesabıdır; tarla sulama ihtiyacı yöntem ve toprağa göre değişir.; AQUASTAT Türkiye düzeyidir; E/I/X sembollü değerler resmî değildir, seri kırılmaları ayrıca işaretlidir.; DSİ sulama ücreti yalnız Türkiye geneli aralıktır (ürün ve birlik ayrımı yok, ikincil kaynak); maliyete konmadı. |
| uretim | tamam | 1330 ms | 0 | MEDAS son yıl geçici olabilir (TÜİK dipnotu); il toplamları Türkiye toplamına eşit olmayabilir. |
| ekonomi | tamam | 167 ms | 10 | AgroEngine maliyeti türetilmiş iç analizdir; resmî maliyet değildir.; Destek ayrı gelir kalemidir, maliyetten düşülmez; yalnız temel destek koşulsuz sayılır, diğerleri koşulludur (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) ve kesin gelir sayılmaz. |
| bilim | tamam | 5 ms | 0 | DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez. |
| teknoloji | tamam | 9 ms | 1 | Pilot tasarımları gerçekleşmiş saha denemesi değildir.; CORDIS eşleşmesi yalnız proje başlığındaki ürün adıdır; proje sonucu ya da kanıt değildir, ilgisiz başlıklar (ör. arkeoloji) eşleşebilir. |

## Üretim (TÜİK MEDAS)

| İl | Ürün | Yıl | Üretim (ton) | Verim |
|---|---|---|---|---|
| Adana | cotton | 2025 | 46.550 | Pamuk. Çırçırlanmamış (Kütlü): 466 Kg/Dekar |
| Şanlıurfa | cotton | 2025 | 807.082 | Pamuk. Çırçırlanmamış (Kütlü): 476 Kg/Dekar |

## Su

| İl | ET₀ tarım ağırlıklı (mm/yıl) | Dönem | Ürün ETc (rehber, mm) | DSİ sulama oranı |
|---|---|---|---|---|
| Adana | 1350.0 | 2015-2025 | pamuk: 763 | 0.98 (2024) |
| Şanlıurfa | 1648.0 | 2015-2025 | pamuk: 933 | 1.0091 (2024) |

DSİ sulama ücreti 2026 (Türkiye geneli, ürün ayrımı yok, ikincil derleme): alan 149–3428 TL/da, hacim 200–1104 TL/1000 m³. Maliyete konmadı.

## Su: Türkiye düzeyi (FAO AQUASTAT)

| Gösterge | Son resmî (A) | Son kayıt | Not |
|---|---|---|---|
| % of the cultivated area equipped for irrigation [4331] | — | 8.168 % (2023, tahmin) |  |
| Agricultural water withdrawal [4250] | 56.127 10^9 m3/year (2022) | 56.127 10^9 m3/year (2023, imputasyon) |  |
| Agricultural water withdrawal as % of total water withdrawal [4254] | — | 86.927 % (2023, imputasyon) |  |
| Area equipped for full control irrigation: actually irrigated [4461] | 1945 1000 ha (2022) | 1945 1000 ha (2023, imputasyon) |  |
| Area equipped for irrigation: total [4313] | 3564 1000 ha (2022) | 1958 1000 ha (2023, tahmin) | seri kırılması: 2023 tahmin değeri 1958, son resmî (2022) 3564; resmî değer esas alınır, fark kaynakla doğrulanmadan yorumlanmaz |
| Ratio between rainfed and irrigated yields [4557] | — | 1.607 birimsiz (2023, imputasyon) |  |
| SDG 6.4.2. Water Stress [4550] | — | 47.887 % (2023, tahmin) |  |
| Total renewable water resources [4188] | — | 211.6 10^9 m3/year (2023, imputasyon) |  |
| Total water withdrawal [4253] | 64.568 10^9 m3/year (2022) | 64.568 10^9 m3/year (2023, imputasyon) |  |

## Eksik bilgiler (15)

- su / Adana: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Şanlıurfa: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- ekonomi / cotton / Adana: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / Adana: İşçilik: miktarın dönemi belgede yok
- ekonomi / cotton / Adana: Sulama: kaynaklı fiyat bulunamadı
- ekonomi / cotton / Şanlıurfa: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / Şanlıurfa: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / Şanlıurfa: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / Şanlıurfa: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / Şanlıurfa: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / Şanlıurfa: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / Şanlıurfa: Kira: fiyat başka bir ile ait
- teknoloji / Türkiye: eşleşen pilot/proje tasarımı yok
- teknoloji yatırımı için Türkiye teklif fiyatları: bu konu için uzman motor ya da veri yok
- kooperatif ortak kullanım örnekleri: bu konu için uzman motor ya da veri yok

## Ekonomi

Tam maliyet, kg/da verim ve TL/kg işlem fiyatının üçü de yoksa brüt marj, başabaş ve duyarlılık üretilmez (yeterli veri olmadan tam hesap yok). Brüt gelir yalnız kg/da verim ve TÜİK ulusal TL/kg üretici fiyatıyla verilir; maliyet içermez, marj değildir.

- **Adana/cotton**: marj hesaplanmadı — Tam maliyet hesaplanamadı: 7 kalemden 3'ü eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Şanlıurfa/cotton**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok

## Destek (ayrı gelir kalemi; maliyetten düşülmez)

Temel destek koşulsuzdur; koşullu destekler (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) kesin gelir sayılmaz ve toplanmaz.

| İl | Ürün | Yıl | Temel TL/da | Koşullu TL/da |
|---|---|---|---|---|
| Adana | cotton (Pamuk (kütlü)) | 2025 | 549.0 | planli_uretim: 549, yerli_sertifikali_tohum: 146.4 |
| Adana | cotton (Pamuk (kütlü)) | 2026 | 825.75 | planli_uretim: 825.75 |
| Adana | cotton (Pamuk (kütlü)) | 2027 | 994.5 | planli_uretim: 994.5 |
| Şanlıurfa | cotton (Pamuk (kütlü)) | 2025 | 549.0 | planli_uretim: 549, yerli_sertifikali_tohum: 146.4 |
| Şanlıurfa | cotton (Pamuk (kütlü)) | 2026 | 825.75 | planli_uretim: 825.75 |
| Şanlıurfa | cotton (Pamuk (kütlü)) | 2027 | 994.5 | planli_uretim: 994.5 |

## Bilimsel kanıt

Eşleşen kayıt 1; düzey {'B2': 1}; bulgu metni okunmamış 1. Sonuç: kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış. Bağımsızlık: denetlenmedi (aynı deney verisini kullanan çalışmalar ayıklanmadı).

## Türkiye uyarlaması

Eksik etkenler: climate, soil, farm_scale, local_prices, infrastructure, regulation, animal_welfare_or_crop_health. 'supported' yalnız verinin bulunduğunu gösterir; uygunluk puanı değildir.

## Belirsizlikler ve saha kanıtı ihtiyacı

- AQUASTAT Türkiye düzeyidir; E/I/X sembollü değerler resmî değildir, seri kırılmaları ayrıca işaretlidir.
- AgroEngine maliyeti türetilmiş iç analizdir; resmî maliyet değildir.
- CORDIS eşleşmesi yalnız proje başlığındaki ürün adıdır; proje sonucu ya da kanıt değildir, ilgisiz başlıklar (ör. arkeoloji) eşleşebilir.
- DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez.
- DSİ sulama ücreti yalnız Türkiye geneli aralıktır (ürün ve birlik ayrımı yok, ikincil kaynak); maliyete konmadı.
- Destek ayrı gelir kalemidir, maliyetten düşülmez; yalnız temel destek koşulsuz sayılır, diğerleri koşulludur (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) ve kesin gelir sayılmaz.
- MEDAS son yıl geçici olabilir (TÜİK dipnotu); il toplamları Türkiye toplamına eşit olmayabilir.
- Pilot tasarımları gerçekleşmiş saha denemesi değildir.
- Rehber ETc 2017 istasyon hesabıdır; tarla sulama ihtiyacı yöntem ve toprağa göre değişir.
- **Saha:** Adana/cotton: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Şanlıurfa/cotton: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bilimsel kayıtların tam metin incelemesi ve uzman etiketi
- **Saha:** İşletme ölçeği ve altyapı bilgisi (saha görüşmesi)

## Alternatifler

- damla sulama: 0 kayıt; yapılmadı: okunmuş bulgu yok
- değişken oranlı gübreleme: 0 kayıt; yapılmadı: okunmuş bulgu yok

## Kaynaklar

- AgERA5 FAO-56 ET₀ (tarım ağırlıklı) (model_yeniden_analiz_turevi) — datasets/iklim/agera5_et0_il_yillik.csv.gz · sha256 3a7c2e7cbf81 · izlenebilir
- FAO AQUASTAT Türkiye (kurumsal_derleme) — https://data.apps.fao.org/aquastat/ · sha256 032cf169db75 · izlenebilir
- TAGEM-DSİ 2017 bitki su tüketimi rehberi × MEDAS (resmi_yayin, 2017) — datasets/ekim/il_urun_rehber_medas.csv · sha256 c0b86de2716e · izlenebilir
- DSİ 2024 istatistikleri, sulama oranı (resmi_istatistik) — datasets/su_toprak/dsi_su_kaynaklari_2024.csv.gz · sha256 8d6bfe09d74b · izlenebilir
- DSİ sulama ücret tarifeleri 2017–2026 (ikincil derleme) (ikincil_derleme, 2026) — config/tepge_raporlari.json · sha256 73ffd8292177 · izlenebilir
- TÜİK MEDAS bitkisel üretim il tablosu (resmi_istatistik) — https://biruni.tuik.gov.tr/medas/ · sha256 1c027e7d81aa · izlenebilir
- tzob-2021-11:01 (maliyet_kaynagi) — https://www.tzob.org.tr/kasim-ayi-uretici-market-fiyatlari-artan-girdi-maliyetleri-ve-ihracatta-yasanan-sorunlar/ · adres_var_ozet_yok
- bolat-2023-adana-pamuk:02 (maliyet_kaynagi) — https://kadirliubfd.com/index.php/kubfd/article/view/69 · adres_var_ozet_yok
- tzob-2021-11:02 (maliyet_kaynagi) — https://www.tzob.org.tr/kasim-ayi-uretici-market-fiyatlari-artan-girdi-maliyetleri-ve-ihracatta-yasanan-sorunlar/ · adres_var_ozet_yok
- bolat-2023-adana-pamuk:03 (maliyet_kaynagi) — https://kadirliubfd.com/index.php/kubfd/article/view/69 · adres_var_ozet_yok
- kadirli-2023-pamuk:24 (maliyet_kaynagi) — https://kadirliubfd.com/index.php/kubfd/article/view/69 · adres_var_ozet_yok
- kadirli-2023-pamuk:25 (maliyet_kaynagi) — https://kadirliubfd.com/index.php/kubfd/article/view/69 · adres_var_ozet_yok
- kadirli-2023-pamuk:22 (maliyet_kaynagi) — https://kadirliubfd.com/index.php/kubfd/article/view/69 · adres_var_ozet_yok
- kadirli-2023-pamuk:23 (maliyet_kaynagi) — https://kadirliubfd.com/index.php/kubfd/article/view/69 · adres_var_ozet_yok
- kadirli-2023-pamuk:19 (maliyet_kaynagi) — https://kadirliubfd.com/index.php/kubfd/article/view/69 · adres_var_ozet_yok
- kadirli-2023-pamuk:20 (maliyet_kaynagi) — https://kadirliubfd.com/index.php/kubfd/article/view/69 · adres_var_ozet_yok
- AgroEngine girdi fiyatları (kaynakli_fiyat) — config/agroengine_girdi_fiyatlari.json · sha256 71232246d3fd · izlenebilir
- Eksik araştırma kayıtları (#289, Europe PMC künye) (bilimsel_kunye) — datasets/bilim/eksik_arastirma.json · sha256 cee25862ec31 · izlenebilir
- AgTech pilot tasarımları (tasarim_gerceklesmemis) — datasets/agtech/projects.json · sha256 ecdc440cec0c · izlenebilir
- CORDIS H2020 ve Horizon Europe tarım projeleri (editörün ara dosyasından) (proje_kaydi, 2014-2027) — https://cordis.europa.eu/ · sha256 b8ead6d65cd0 · izlenebilir

*AgroEngine iç analizi. Model türevi değerler ölçüm değildir; maliyetler türetilmiştir; yayın yapılmaz.*

## Kaynaklı maliyet ve kârlılık değerleri (Türkiye adresli yayınlar, OpenAlex özeti; kısa alıntı)

Konuya uyan **3** yayında birimli maliyet/gelir/kâr değeri bulundu (`scripts/pilot20_maliyet.py`). Değerler yayının kendi yılı, yeri ve yöntemiyle geçerlidir; birbirleriyle ya da bugünkü fiyatlarla toplanmaz, AgroEngine hesabı değildir ve editör doğrulaması bekler. Yıl farkı olan değerler güncel maliyet sayılmaz.

- **A real-time variable rate air and liquid sprayer for orchard applications** (2026, Precision Agriculture; lisans: cc-by) — https://doi.org/10.1007/s11119-026-10331-y
  - “VRA also achieved drift reductions in ground losses (86.95%) and airborne drift (89.98%).”

- **Spray deposition and coverage on nursery trees from precision applications of a laser-guided variable-rate spray system** (2025, Smart Agricultural Technology; lisans: cc-by-nc) — https://doi.org/10.1016/j.atech.2025.101589
  - “Ground deposition was notably lower with VRM (0.17 ± 0.10 µL cm⁻², 4 ± 3 % coverage) than CRM (0.38 ± 0.18 µL cm⁻², 9 ± 6 % coverage), indicating reduced spray loss.”
  - “Thus, the conventional sprayer retrofitted with the laser-guided VRM system could potentially reduce chemical usage by 50 %, reduce ground spray loss by 55 %, while maintaining comparable level of spray deposition and coverage inside canopies.”

- **Tarım İşletmelerinin Sermaye Yapılarının Akıllı Tarıma Uygunluğunun Değerlendirilmesi** (2022, Tarım Ekonomisi Dergisi; lisans: belirtilmemiş) — https://doi.org/10.24181/tarekoder.1009535
  - “Konvansiyonel tarım işletmelerinin yıllık faaliyet sonuçları ise sırasıyla Gayrisafi Üretim Değeri 4 200.90 TL/da, Gayrisafi Hasıla 4 273.38 TL/da, Saf Hasıla 1 448.17 TL/da ve Tarımsal Gelir 1 692.72 TL/da olarak belirlenmiştir.”
  - “Buna karşılık akıllı tarım işletmesinde kullanılan akıllı sistemlerin maliyetleri ise sırasıyla akıllı sulama sistemleri 10 204.08 TL/da, meteoroloji istasyonu 204.08 TL/da, erken uyarı sistemi 204.08 TL/da, zararlı tespiti 30.61 TL/da, drone ile arazi takibi 102.04 TL/da, drone ile ilaçlama 20.00 T”

## Okunan bilimsel bulgular (OpenAlex özetleri; kısa alıntı, özet metni saklanmadı)

Künye eşleşmelerinden en yeni 40 yayın seçildi; özeti olan 31, sayısal bulgu çıkan **9**. Alıntılar yayın özetindendir (tam metin değil); sayfa bilgisi özet için yoktur. Bulgular doğrulama adayıdır, editör doğrulaması yapılmadı; Türkiye koşuluna aktarımı saha kanıtı ister.

- **Accuracies and costs of prediction and mapping soil properties using proximal sensors: A systematic review** (2026, Computers and Electronics in Agriculture; lisans: cc-by) — https://doi.org/10.1016/j.compag.2025.111378
  - ekonomik: “The estimated cost of surveying a hectare with PSS oscillates between 15.5€/ha and 130€/ha, according to research data, whereas our company survey resulted in an interval between 142 and 362€/ha.”

- **TRCN100, High-Resolution Gridded Curve Numbers of Türkiye to Use in Hydrological Models** (2026, Journal of Computing in Civil Engineering; lisans: belirtilmemiş) — https://doi.org/10.1061/jccee5.cpeng-6701
  - uygulanabilirlik: “The results suggest that TRCN100, derived from higher resolution ground-based data, offers significant improvements for use in hydrological model studies for Türkiye.”

- **Accuracies and costs of prediction and mapping soil properties using proximal sensors: A systematic review** (2026, EGU General Assembly Conference Abstracts; lisans: cc-by) — https://doi.org/10.5194/egusphere-egu26-19447
  - ekonomik: “According to data, the estimated cost of surveying a hectare with PSS oscillates between 15.5€/ha and 130€/ha, whereas our company survey yielded an interval of 142-362€/ha.”

- **SWOT Uydu Verilerinin Dar Nehir Kesitlerinde Kullanım Potansiyeli** (2026, Turkish Journal of Civil Engineering; lisans: belirtilmemiş) — https://doi.org/10.18400/tjce.1858946
  - uygulanabilirlik: “Sonuçlar, SWOT’un 7–20 m genişlikteki dar nehir kesitlerinde bile saha ölçümleriyle yüksek düzeyde uyum sağladığını göstermiş; bu yönüyle çalışma SWOT’un Türkiye’de, üstelik geniş olmayan akarsularda uygulanabilirliğini ve akım ölçümü olmayan akarsu uygulamalarında kullanılabilirliğini ortaya konmu…”

- **Macar meşesi (Quercus frainetto) meşcerelerinde tek ağaç odun ürün sınıflarının hacim oranlarının belirlenmesi** (2026, Turkish Journal of Forestry | Türkiye Ormancılık Dergisi; lisans: cc-by) — https://doi.org/10.18182/tjf.1965367
  - ekonomik: “Özellikle 20–34 cm çap aralığında tomruk hacim oranındaki hızlı artış, ağaçların çap gelişimiyle birlikte ekonomik ürün potansiyelinin önemli ölçüde yükseldiğini göstermiştir.”

- **Data-Driven Estimation of Eggplant Leaf Chlorophyll Content Under Deficit Irrigation** (2026, Plants; lisans: cc-by) — https://doi.org/10.3390/plants15223567
  - anlamlilik: “Models were validated using stratified hold-out testing (n = 452), leave-one-series-out (LOSO; 15 series), and leave-one-year-out (LOYO; 3 seasons) cross-validation with nested hyperparameter tuning.”
  - anlamlilik: “Parsimonious CatBoost-M5 (irrigation level, cumulative growing degree days, cumulative solar radiation, plant height) achieved RMSE = 0.044 mg g-1 FW on hold-out testing and 0.111 mg g-1 FW (NSE = 0.87) under LOSO, outperforming the best simple benchmark (0.246 mg g-1 FW).”
  - anlamlilik: “0.082-0.094 mg g-1 FW; p < 0.001).”

- **Use of plant indices in early yield estimation for winter wheat** (2025, Journal of Agricultural Faculty of Gaziosmanpasa University; lisans: belirtilmemiş) — https://doi.org/10.55507/gopzfd.1532706
  - girdiler: “The experiment was established according to random blocks experimental design with three replicates and 0, 4, 8, 12 and 16 kg/da nitrogen applications were made.”

- **Early detection of Cercospora beticola and powdery mildew diseases in sugar beet using uncrewed aerial vehicle-based remote sensing and machine learning** (2025, PeerJ; lisans: cc-by) — https://doi.org/10.7717/peerj.19530
  - girdiler: “To effectively evaluate different detection methods in agricultural contexts, the study targeted two key areas: (1) monitoring Cercospora in fields without pesticide application, utilizing the Metos climate station early warning system alongside UAV-based image analysis, and (2) monitoring powdery…”

- **Investigation of the Use of Some Satellite Indices in Monitoring Leaf Area Index in Cotton Plants** (2025, Iğdır Üniversitesi Fen Bilimleri Enstitüsü Dergisi; lisans: other-oa) — https://doi.org/10.21597/jist.1549664
  - girdiler: “This work; In order to realize the LAI estimation without damage, in a shorter time and with less labor-intensive effort, it was made on a total of 27 parcels where cotton cultivation is carried out in 8 villages in Artuklu and Kızıltepe districts of Mardin province.”

## Bakanlık/TAGEM yayınları (OpenAlex künyesi; künye ≠ bulgu)

Bakanlık ve bağlı kuruluş künye listesinde (7585 benzersiz yayın, `datasets/bilim/tob_kunyeler.jsonl.gz`) başlık ya da konu eşleşmesi: **173** yayın; 2010 sonrası 167, açık erişim 127. Bu yayınların bulgu metni bu raporda okunmadı; sayılar yalnız künye sayımıdır.

En yeni 10 yayın:

| Yıl | Başlık | Dergi | Lisans | Bağlantı |
|---|---|---|---|---|
| 2026 | Linking drought indicators and crop yields through causality and information transfer: a phenology-based analysis | Scientific Reports | cc-by-nc-nd | https://doi.org/10.1038/s41598-025-32185-6 |
| 2026 | Accuracies and costs of prediction and mapping soil properties using proximal sensors: A systematic review | Computers and Electronics in Agriculture | cc-by | https://doi.org/10.1016/j.compag.2025.111378 |
| 2026 | TRCN100, High-Resolution Gridded Curve Numbers of Türkiye to Use in Hydrological Models | Journal of Computing in Civil Engineering | belirtilmemiş | https://doi.org/10.1061/jccee5.cpeng-6701 |
| 2026 | Comparison of soil property predictions in Lithuanian croplands using UAV, satellite, EMI data and machine learning | Computers and Electronics in Agriculture | other-oa | https://doi.org/10.1016/j.compag.2026.111543 |
| 2026 | Saf Kızılçam (Pinus brutia Ten.) Meşcerelerinde Topraküstü Biyokütle ile Yaprak Alan İndeksi Arasındaki İlişkilerin Modellenmesi: Sarıyayla  | Artvin Çoruh Üniversitesi Orman Fakültesi Dergisi | cc-by | https://doi.org/10.17474/artvinofd.1676490 |
| 2026 | Accuracies and costs of prediction and mapping soil properties using proximal sensors: A systematic review | EGU General Assembly Conference Abstracts | cc-by | https://doi.org/10.5194/egusphere-egu26-19447 |
| 2026 | Instance segmentation of different spatial resolution satellite images with Mask R-CNN integration | Acta Geodaetica et Geophysica | belirtilmemiş | https://doi.org/10.1007/s40328-026-00498-1 |
| 2026 | SWOT Uydu Verilerinin Dar Nehir Kesitlerinde Kullanım Potansiyeli | Turkish Journal of Civil Engineering | belirtilmemiş | https://doi.org/10.18400/tjce.1858946 |
| 2026 | Longitudinal multispectral image dataset for ToBRFV disease detection in tomato and pepper plants | Data in Brief | cc-by | https://doi.org/10.1016/j.dib.2026.112927 |
| 2026 | AlphaEarth embeddings versus engineered predictors for soil organic carbon prediction and vegetation greenness-anomaly classification | Zenodo (CERN European Organization for Nuclear Res | belirtilmemiş | https://doi.org/10.5281/zenodo.20683594 |
