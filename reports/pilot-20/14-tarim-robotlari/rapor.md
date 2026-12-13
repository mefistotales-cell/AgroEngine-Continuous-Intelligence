# Pilot 14 — Tarım robotları

**Soru:** Küçük ve orta ölçekli Türkiye işletmelerine uygun (ucuz, ortak kullanılabilir) tarım robotları hangileri, hangi işte işçilik tasarrufu sağlar ve kooperatif kullanımında maliyeti nedir?

| Alan | Değer |
|---|---|
| Başarı durumu | **tamamlandı** |
| Görev | `v7-kucuk-uretici-robot-20261213T181205Z-b420ab3f` |
| Yöntem | `app.arastirma_yurutucu` 13 adım (çerçeve → hafıza adayları); ortak hazine (`research.duckdb`, data dalı) salt okunur tarandı |
| Motorlar | ekonomi (tamam), bilim (tamam), teknoloji (tamam) |
| Kaynak | 4 izlenebilir kaynak (adres + SHA-256), 0 DOI; Bakanlık/TAGEM künye eşleşmesi 1 |
| Veri | ekonomi, bilim, teknoloji motorlarından bulgu |
| Ekonomik hesap | yayınlanmış kaynaklı değer: 2 yayın, 2020 sonrası 2 (aşağıda; yayının kendi yılı ve yeri). AgroEngine hesabı: yapılmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok; kg/da verim yok |
| Bilimsel kanıt | hazine: eşleşen kayıt 4, düzey {'B3': 3, 'B2': 1} (kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış); OpenAlex özetlerinden sayısal bulgu çıkan yayın: 3 |
| Türkiye uyarlaması | öneri: local_pilot_and_expert_review_required; eksik etkenler: climate, soil, water, farm_scale, local_prices, infrastructure, regulation, animal_welfare_or_crop_health |
| Eksikler | 30 (ayrıntı aşağıda) |
| İşlenen PDF | 0 (bu çalıştırma PDF indirmez; PDF işleme sunucuda `tob_belge` adımındadır) |
| Süre / RAM | 3.3 sn / 179.1 MB (en yüksek, alt süreç) |
| Yayın | yok (iç analiz; publish_enabled false) |

---
# Küçük ve orta ölçekli Türkiye işletmelerine uygun (ucuz, ortak kullanılabilir) tarım robotları hangileri, hangi işte işçilik tasarrufu sağlar ve kooperatif kullanımında maliyeti nedir?

Görev: `v7-kucuk-uretici-robot-20261213T181205Z-b420ab3f` · iç analiz, yayın yok · 2026-12-13T18:12:05Z

## Adımlar

| # | Adım | Durum | Süre | Not |
|---|---|---|---|---|
| 1 | Sorunun çerçevesi | tamam | 1 ms |  |
| 2 | Ürün ve coğrafya eşleştirme | tamam | 3 ms |  |
| 3 | Ortak hazine taraması | tamam | 2854 ms |  |
| 4 | Eksik bilgiler | tamam | 0 ms |  |
| 5 | Uzman motorlar | tamam | 305 ms |  |
| 6 | Kaynak doğrulama | tamam | 0 ms |  |
| 7 | Bilimsel kanıt | tamam | 0 ms |  |
| 8 | Türkiye uyarlaması | tamam | 1 ms |  |
| 9 | Ekonomik hesap | tamam | 0 ms |  |
| 10 | Alternatif çözümler | tamam | 0 ms |  |
| 11 | Rapor ve grafik | bu belge | — |  |
| 12 | Belirsizlik ve saha ihtiyacı | tamam | 0 ms |  |
| 13 | Kalıcı hafıza adayları | tamam | 0 ms |  |

## Motorlar

| Motor | Durum | Süre | Eksik | Uyarı |
|---|---|---|---|---|
| ekonomi | tamam | 282 ms | 28 | AgroEngine maliyeti türetilmiş iç analizdir; resmî maliyet değildir.; Destek ayrı gelir kalemidir, maliyetten düşülmez; yalnız temel destek koşulsuz sayılır, diğerleri koşulludur (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) ve kesin gelir sayılmaz. |
| bilim | tamam | 8 ms | 0 | DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez. |
| teknoloji | tamam | 14 ms | 0 | Pilot tasarımları gerçekleşmiş saha denemesi değildir.; CORDIS eşleşmesi yalnız proje başlığındaki ürün adıdır; proje sonucu ya da kanıt değildir, ilgisiz başlıklar (ör. arkeoloji) eşleşebilir. |

## Eksik bilgiler (30)

- ekonomi / tomato / Antalya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Antalya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Antalya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Antalya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Antalya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Antalya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Antalya: Kira: kaynaklı fiyat bulunamadı
- ekonomi / pepper / Antalya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / pepper / Antalya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / pepper / Antalya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / pepper / Antalya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / pepper / Antalya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / pepper / Antalya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / pepper / Antalya: Kira: kaynaklı fiyat bulunamadı
- ekonomi / tomato / Mersin: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Mersin: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Mersin: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Mersin: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Mersin: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Mersin: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Mersin: Kira: kaynaklı fiyat bulunamadı
- ekonomi / pepper / Mersin: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / pepper / Mersin: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / pepper / Mersin: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / pepper / Mersin: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / pepper / Mersin: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / pepper / Mersin: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / pepper / Mersin: Kira: kaynaklı fiyat bulunamadı
- robotların Türkiye fiyatı ve servis ağı: bu konu için uzman motor ya da veri yok
- küçük işletmede işçilik süresi kaydı: bu konu için uzman motor ya da veri yok

## Ekonomi

Tam maliyet, kg/da verim ve TL/kg işlem fiyatının üçü de yoksa brüt marj, başabaş ve duyarlılık üretilmez (yeterli veri olmadan tam hesap yok). Brüt gelir yalnız kg/da verim ve TÜİK ulusal TL/kg üretici fiyatıyla verilir; maliyet içermez, marj değildir.

- **Antalya/tomato**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Antalya/pepper**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Mersin/tomato**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Mersin/pepper**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok

## Destek (ayrı gelir kalemi; maliyetten düşülmez)

Temel destek koşulsuzdur; koşullu destekler (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) kesin gelir sayılmaz ve toplanmaz.

| İl | Ürün | Yıl | Temel TL/da | Koşullu TL/da |
|---|---|---|---|---|
| Antalya | tomato (Diğer ürünler) | 2025 | 244.0 | — |
| Antalya | tomato (Diğer ürünler) | 2026 | 367.0 | — |
| Antalya | tomato (Diğer ürünler) | 2027 | 442.0 | — |
| Antalya | pepper (Diğer ürünler) | 2025 | 244.0 | — |
| Antalya | pepper (Diğer ürünler) | 2026 | 367.0 | — |
| Antalya | pepper (Diğer ürünler) | 2027 | 442.0 | — |
| Mersin | tomato (Diğer ürünler) | 2025 | 244.0 | — |
| Mersin | tomato (Diğer ürünler) | 2026 | 367.0 | — |
| Mersin | tomato (Diğer ürünler) | 2027 | 442.0 | — |
| Mersin | pepper (Diğer ürünler) | 2025 | 244.0 | — |
| Mersin | pepper (Diğer ürünler) | 2026 | 367.0 | — |
| Mersin | pepper (Diğer ürünler) | 2027 | 442.0 | — |

## Bilimsel kanıt

Eşleşen kayıt 4; düzey {'B3': 3, 'B2': 1}; bulgu metni okunmamış 4. Sonuç: kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış. Bağımsızlık: denetlenmedi (aynı deney verisini kullanan çalışmalar ayıklanmadı).

## Türkiye uyarlaması

Eksik etkenler: climate, soil, water, farm_scale, local_prices, infrastructure, regulation, animal_welfare_or_crop_health. 'supported' yalnız verinin bulunduğunu gösterir; uygunluk puanı değildir.

## Belirsizlikler ve saha kanıtı ihtiyacı

- AgroEngine maliyeti türetilmiş iç analizdir; resmî maliyet değildir.
- CORDIS eşleşmesi yalnız proje başlığındaki ürün adıdır; proje sonucu ya da kanıt değildir, ilgisiz başlıklar (ör. arkeoloji) eşleşebilir.
- DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez.
- Destek ayrı gelir kalemidir, maliyetten düşülmez; yalnız temel destek koşulsuz sayılır, diğerleri koşulludur (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) ve kesin gelir sayılmaz.
- Pilot tasarımları gerçekleşmiş saha denemesi değildir.
- **Saha:** Antalya/tomato: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Antalya/pepper: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Mersin/tomato: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Mersin/pepper: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bilimsel kayıtların tam metin incelemesi ve uzman etiketi
- **Saha:** İşletme ölçeği ve altyapı bilgisi (saha görüşmesi)

## Alternatifler

- ot alma robotu: 0 kayıt; yapılmadı: okunmuş bulgu yok
- kooperatif ortak kullanım: 0 kayıt; yapılmadı: okunmuş bulgu yok

## Kaynaklar

- AgroEngine girdi fiyatları (kaynakli_fiyat) — config/agroengine_girdi_fiyatlari.json · sha256 71232246d3fd · izlenebilir
- Eksik araştırma kayıtları (#289, Europe PMC künye) (bilimsel_kunye) — datasets/bilim/eksik_arastirma.json · sha256 cee25862ec31 · izlenebilir
- AgTech pilot tasarımları (tasarim_gerceklesmemis) — datasets/agtech/projects.json · sha256 ecdc440cec0c · izlenebilir
- CORDIS H2020 ve Horizon Europe tarım projeleri (editörün ara dosyasından) (proje_kaydi, 2014-2027) — https://cordis.europa.eu/ · sha256 b8ead6d65cd0 · izlenebilir

*AgroEngine iç analizi. Model türevi değerler ölçüm değildir; maliyetler türetilmiştir; yayın yapılmaz.*

## Kaynaklı maliyet ve kârlılık değerleri (Türkiye adresli yayınlar, OpenAlex özeti; kısa alıntı)

Konuya uyan **2** yayında birimli maliyet/gelir/kâr değeri bulundu (`scripts/pilot20_maliyet.py`). Değerler yayının kendi yılı, yeri ve yöntemiyle geçerlidir; birbirleriyle ya da bugünkü fiyatlarla toplanmaz, AgroEngine hesabı değildir ve editör doğrulaması bekler. Yıl farkı olan değerler güncel maliyet sayılmaz.

- **Cost analysis in peanut bagging (human labor & prototype bagging machine)** (2022, Mustafa Kemal Üniversitesi Tarım Bilimleri Dergisi; lisans: belirtilmemiş) — https://doi.org/10.37908/mkutbd.1056912
  - “As a result of the cost analysis made within the scope of the study, the cost of bagging using human labor costs 7.2 $ t-1, and the prototype bagging machine costs 9.6 $ t-1.”
  - “It was determined that an average of 2.5% loss occurs due to crushing while the bags were filled with human labor.”

- **Determination of Cost Components Concerning Combine Harvester Use: A Case of Yozgat Province** (2020, Tarım Makinaları Bilimi Dergisi; lisans: belirtilmemiş) — https://openalex.org/W3082052085
  - “According to the research findings, the annual total income regarding combine harvester use was calculated as 18 416 USD and the annual total cost as 14 703 USD.”
  - “The annual net profit was 3 713 USD and the annual profitability was 7.45%.”

## Okunan bilimsel bulgular (OpenAlex özetleri; kısa alıntı, özet metni saklanmadı)

Künye eşleşmelerinden en yeni yayınlar (eşleşme azsa Türkiye adresli OpenAlex aramasıyla tamamlanır; `kaynak: openalex_tr_arama`) — toplam 31 yayın seçildi; özeti olan 31, sayısal bulgu çıkan **3**. Alıntılar yayın özetindendir (tam metin değil); sayfa bilgisi özet için yoktur. Bulgular doğrulama adayıdır, editör doğrulaması yapılmadı; Türkiye koşuluna aktarımı saha kanıtı ister.

- **TobSet: A New Tobacco Crop and Weeds Image Dataset and Its Utilization for Vision-Based Spraying by Agricultural Robots** (2022, Applied Sciences; lisans: cc-by · Türkiye adresli arama) — https://doi.org/10.3390/app12031308
  - girdiler: “Moreover, the precise smart application of pesticides with the proposed system offered a 52% reduction in pesticide usage by spotting the targets only, i.e., tobacco plants.”

- **Adaptive Metaheuristic-Based Methods for Autonomous Robot Path Planning: Sustainable Agricultural Applications** (2022, Applied Sciences; lisans: cc-by · Türkiye adresli arama) — https://doi.org/10.3390/app12030943
  - ekonomik: “According to the simulation results, the proposed method based on the Ex-GWO algorithm has a better success rate of 55.56% in optimal path cost.”

- **Digital Agriculture in Fruit Production** (2026, Erciyes Tarım ve Hayvan Bilimleri Dergisi; lisans: cc-by-nc · Türkiye adresli arama) — https://doi.org/10.55257/ethabd.1867683
  - verim: “Image processing and deep learning–based algorithms (e.g., YOLO, Faster R-CNN) achieve accuracy levels exceeding 90% in fruit detection and disease classification, providing significant advantages for pre-harvest planning and yield forecasting.”
  - girdiler: “As the global population is projected to approach 10 billion by 2050, the resulting increase in food demand, combined with challenges such as climate change, water scarcity, and labor shortages, has made technology-driven approaches in agriculture indispensable.”
  - girdiler: “In fruit production, which is characterized by high labor intensity, this transformation is taking place within the framework of Agriculture 4.0 (Digital Agriculture), through the digitalization of production processes and the integration of Precision Agriculture practices based on the 5R principle…”

## Bakanlık/TAGEM yayınları (OpenAlex künyesi; künye ≠ bulgu)

Bakanlık ve bağlı kuruluş künye listesinde (7585 benzersiz yayın, `datasets/bilim/tob_kunyeler.jsonl.gz`) başlık ya da konu eşleşmesi: **1** yayın; 2010 sonrası 1, açık erişim 1. Bu yayınların bulgu metni bu raporda okunmadı; sayılar yalnız künye sayımıdır.

En yeni 10 yayın:

| Yıl | Başlık | Dergi | Lisans | Bağlantı |
|---|---|---|---|---|
| 2022 | Elhik’s Metamathematics and the robot Philia: Internet Communication Protocol Modelling of Observeds according to Observers | European Journal of Artificial Intelligence and Ma | cc-by-nc | https://doi.org/10.24018/ejai.2022.1.2.3 |
