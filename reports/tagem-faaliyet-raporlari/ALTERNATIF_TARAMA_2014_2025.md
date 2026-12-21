# TAGEM ve Tarım ve Orman Bakanlığı Faaliyet Raporları — Alternatif Resmî Portal Taraması (2014–2025)

Tarama tarihi: 2026-12-21 (`publish_enabled=false`; ham PDF dosyaları depoya konulmadı, yalnız SHA-256 özetleri ve yapılandırılmış çıkarım saklandı).

## 1. Alternatif Resmî Portal Denetimi (`robots.txt` ve Canlı Erişim)

| Alan Adı | Kurum / Portal | `robots.txt` | Erişim Durumu | Kanıt / Not |
|---|---|---|---|---|
| `www.sp.gov.tr` | Cumhurbaşkanlığı Strateji ve Bütçe Başkanlığı (Stratejik Planlama Portalı) | HTTP 200 — izinli (yalnız /wp-admin/ kapalı) | `acik_http_200` | RSS /faaliyet_raporu/feed/ ve WP medya arşivi HTTP 200; 2014–2025 dönemi 12 yıllık TOB/GTHB İdare Faaliyet Raporu PDF'leri canlı doğrulandı. Not: Eski /upload/xSPRapor/files/ bağlantıları Ağustos 2026 WordPress geçişi sonrası HTTP 404 dönüyor; güncel bağlantılar /wp-content/uploads/2026/09/ altında. |
| `www.tarimorman.gov.tr` | T.C. Tarım ve Orman Bakanlığı (Merkez) | HTTP 200 — User-agent: * Disallow: / | `robots_yasagi` | robots.txt genel tarayıcıları yasaklıyor; taranmadı (robots kuralına uyuldu). |
| `arastirma.tarimorman.gov.tr` | TAGEM Tarımsal Araştırma Portalı | HTTP 200 — User-agent: * Disallow: / | `robots_yasagi` | robots.txt genel tarayıcıları yasaklıyor; taranmadı (robots kuralına uyuldu). |
| `sp2.tarimorman.gov.tr` | TOB SharePoint 2 (TAGEM Proje Değerlendirme Toplantıları) | Erişilemedi — TLS el sıkışma hatası | `tls_hatasi` | curl (35) SSL routines::unexpected eof while reading; TLS doğrulaması kapatılmadı. |
| `kutuphane.tarimorman.gov.tr` | TOB Dijital Kütüphane (VuFind) | Erişilemedi — bağlantı zaman aşımı | `zaman_asimi` | curl (28) 20 saniye içinde yanıt vermedi; bağlantıya ulaşılamadı. |
| `web.archive.org` | Internet Archive Wayback Machine | HTTP 404 (kısıtlama yok) | `kismi_arsiv` | tarimorman.gov.tr/TAGEM CDX sorguları 500/503 Temporarily Offline döndü; tarim.gov.tr/TAGEM/Belgeler/ altında 2014–2018 teknik belgeler var ancak yıllık faaliyet raporu bulunamadı. |

## 2. `www.sp.gov.tr` Üzerinden Doğrulanan TOB / GTHB İdare Faaliyet Raporları (2014–2025)

Toplam **12 ardışık yıl (2014–2025)** `www.sp.gov.tr` WordPress medya arşivinden HTTP 200 ile indirildi, doğrulandı ve TAGEM bölümleri ayrıştırıldı:

| Yıl | Kurum | Sayfa | TAGEM Sayfa | TAGEM Geçiş | SHA-256 (ilk 16) | Resmî PDF Bağlantısı |
|---|---|---:|---:|---:|---|---|
| 2014 | T.C. Gıda, Tarım ve Hayvancılık Bakanlığı | 144 | 12 | 19 | `a338149422d6bade` | [PDF (id:11046)](https://www.sp.gov.tr/wp-content/uploads/2026/09/LHilcTARIM_2014_FAALIYET_RAPORU.pdf) |
| 2015 | T.C. Gıda, Tarım ve Hayvancılık Bakanlığı | 210 | 21 | 39 | `dc58eaf1d99b6792` | [PDF (id:11044)](https://www.sp.gov.tr/wp-content/uploads/2026/09/ghpYm2015_YILI_BAKANLIK_FAALIYET_RAPORU.pdf) |
| 2016 | T.C. Gıda, Tarım ve Hayvancılık Bakanlığı | 244 | 30 | 40 | `4e9ce944e8730558` | [PDF (id:11042)](https://www.sp.gov.tr/wp-content/uploads/2026/09/kKPr62016_YILI_BAKANLIK_FAALIYET_RAPORU.pdf) |
| 2017 | T.C. Gıda, Tarım ve Hayvancılık Bakanlığı | 290 | 37 | 58 | `2e68012fa4ade66b` | [PDF (id:11040)](https://www.sp.gov.tr/wp-content/uploads/2026/09/6sK482017.pdf) |
| 2018 | T.C. Tarım ve Orman Bakanlığı | 416 | 37 | 64 | `bd483715c64e28c8` | [PDF (id:12338)](https://www.sp.gov.tr/wp-content/uploads/2026/09/Cwd1s2018_FAALIYET_RAPORU.pdf) |
| 2019 | T.C. Tarım ve Orman Bakanlığı | 256 | 31 | 49 | `733c48e421a2bd37` | [PDF (id:12762)](https://www.sp.gov.tr/wp-content/uploads/2026/09/tII7cTarim_ve_Orman_Bakanligi_2019_Yili_Faaliyet_Raporu.pdf) |
| 2020 | T.C. Tarım ve Orman Bakanlığı | 342 | 22 | 31 | `0e1ec9715d689245` | [PDF (id:12760)](https://www.sp.gov.tr/wp-content/uploads/2026/09/ilHGKTarim_ve_Orman_Bak_2020_Yili_Faal_Rap_.pdf) |
| 2021 | T.C. Tarım ve Orman Bakanlığı | 367 | 31 | 71 | `70e65914071023f1` | [PDF (id:13876)](https://www.sp.gov.tr/wp-content/uploads/2026/09/KqupcTarim_Orman_21_FR.pdf) |
| 2022 | T.C. Tarım ve Orman Bakanlığı | 397 | 28 | 69 | `e18dd202efe8166c` | [PDF (id:14028)](https://www.sp.gov.tr/wp-content/uploads/2026/09/RQpxATarim_ve_Orman_Bak_2022_Yili_Faal_Rap_.pdf) |
| 2023 | T.C. Tarım ve Orman Bakanlığı | 331 | 25 | 45 | `22d5f99b68235e11` | [PDF (id:14026)](https://www.sp.gov.tr/wp-content/uploads/2026/09/QkhRQTARIM_VE_ORMAN_BAKANLIGI_2023_YILI_IDARE_FAALIYET_RAPORU.pdf) |
| 2024 | T.C. Tarım ve Orman Bakanlığı | 133 | 13 | 21 | `4b07e6ac6d76c77e` | [PDF (id:14114)](https://www.sp.gov.tr/wp-content/uploads/2026/09/0QongTarim_ve_Orman_Bak_2024_Yili_Faal_Rap_.pdf) |
| 2025 | T.C. Tarım ve Orman Bakanlığı | 148 | 13 | 17 | `651c63819fc3bb2e` | [PDF (id:14112)](https://www.sp.gov.tr/wp-content/uploads/2026/09/q7yASFKOWG_Tarim_ve_Orman_Bak_2025_Yili_Faal_Rap_.pdf) |

## 3. 2023 TAGEM Performans Göstergeleri Doğrulaması (17/17 Çözüm)

Daha önce incelenen 2023 TAGEM Birim Faaliyet Raporu (DOCX) tablosundaki 17 göstergenin tamamı 2022 değerlerinin kopyasıydı (`kopya_suphesi`). `www.sp.gov.tr` üzerinden indirilen **T.C. Tarım ve Orman Bakanlığı 2023 Yılı İdare Faaliyet Raporu** (s. 278–321) ile **17 göstergenin 17'sinin de gerçek 2023 değerleri** doğrulandı:

| Kod | Gösterge | 2022 Birim (Hedef / Gerç.) | 2023 Birim (Kopya) | 2023 İdare Gerçek (Hedef / Gerç. / %) | Sayfa | Durum |
|---|---|---|---|---|---:|---|
| PG 1.1.4 | Bitkisel üretim için geliştirilecek çeşit sayısı (Kümülatif) | 394 / 408 | 394 / 408 | **454 / 472** (%104.7) | s. 278 | `duzeltildi_idare_2023` |
| PG 1.1.5 | Bitki sağlığında geliştirilen biyolojik ve/veya biyoteknik müc… | 15 / 15 | 15 / 15 | **18 / 18** (%100) | s. 278 | `duzeltildi_idare_2023` |
| PG 1.2.4 | Geliştirilen biyolojik ürün, teşhis metodu ve epidemiyolojisi … | 25 / 25 | 25 / 25 | **30 / 30** (%100) | s. 280 | `duzeltildi_idare_2023` |
| PG 1.2.5 | Enstitülerde hayvan ıslahına yönelik yürütülen yıllık proje sa… | 10 / 10 | 10 / 10 | **10 / 10** (%100) | s. 280 | `dogrulandi_sabit_deger` |
| PG 1.3.4 | Alt sektörler için hazırlanan orta ve uzun vadeli politika rap… | 20 / 20 | 20 / 20 | **21 / 25** (%125) | s. 282 | `duzeltildi_idare_2023` |
| PG 3.1.3 | Yıllık stokları belirlenen ticari olarak avcılığı yapılan balı… | 5 / 5 | 5 / 5 | **5 / 5** (%100) | s. 296 | `dogrulandi_sabit_deger` |
| PG 5.1.1 | Erozyon ve Çölleşme ile mücadele kapsamında yürütülen ulusal v… | 17 / 18 | 17 / 18 | **20 / 18** (%60) | s. 305 | `duzeltildi_idare_2023` |
| PG 5.1.3 | Erozyon ve çölleşme ile mücadele kapsamında eğitim verilen uzm… | 75 / 75 | 75 / 75 | **95 / 95** (%100) | s. 305 | `duzeltildi_idare_2023` |
| PG 5.2.2 | Arazi tahribatı ve erozyonu önlemeye yönelik sonuçlanan araştı… | 4 / 3 | 4 / 3 | **7 / 4** (%25) | s. 306 | `duzeltildi_idare_2023` |
| PG 5.3.1 | İklim değişikliğine uyum ve tarımsal kuraklık proje sayısı (Kü… | 24 / 29 | 24 / 29 | **26 / 31** (%133.3) | s. 307 | `duzeltildi_idare_2023` |
| PG 5.3.2 | Emisyonları ölçme, izleme ve azaltım proje sayısı (Kümülatif) | 11 / 14 | 11 / 14 | **12 / 16** (%150) | s. 307 | `duzeltildi_idare_2023` |
| PG 5.3.3 | Tarım ve mera topraklarında erozyonu belirlemek ve önlemek içi… | 17 / 17 | 17 / 17 | **19 / 17** (%80) | s. 307 | `duzeltildi_idare_2023` |
| PG 6.1.1 | Halk elinde ve Araştırma Enstitülerinde canlı olarak korunan h… | 27 / 27 | 27 / 27 | **27 / 31** (%300) | s. 309 | `duzeltildi_idare_2023` |
| PG 6.1.2 | Arazi ve tohum gen bankalarında korunan bitki örneğindeki artı… | 0.5 / 1.87 | 0.5 / 1.87 | **0.5 / 2.2** (%440) | s. 309 | `duzeltildi_idare_2023` |
| PG 6.1.3 | Gıda endüstrisinde kullanılan yerli starter kültürlerin gelişt… | 5 / 6 | 5 / 6 | **6 / 6** (%100) | s. 309 | `duzeltildi_idare_2023` |
| PG 7.3.2 | Hizmet içi eğitimler kapsamında yabancı dil eğitimine katılan … | 323 / 267 | 323 / 267 | **393 / 418** (%107.3) | s. 320 | `duzeltildi_idare_2023` |
| PG 7.4.2 | Ar-Ge destek programı ve Kamu – Özel sektör işbirliği kapsamın… | 216 / 214 | 216 / 214 | **246 / 225** (%89.2) | s. 321 | `duzeltildi_idare_2023` |

## 4. AgroEngine Sürekli Kaynak Hattı Entegrasyonu

- `config/global_sources.json`: `Strateji ve Bütçe Başkanlığı Faaliyet Raporları (sp.gov.tr — TOB/TAGEM)` kaynağı `feed_url: https://www.sp.gov.tr/faaliyet_raporu/feed/`, `discovery_method: rss`, `filter: agri_only`, `enabled: true`, `status: ok` olarak eklendi.
- `config/tob_kurumlari.json`: `sp-gov-tr-tob` açık resmî alternatif arşiv kaydı (`bilinen_erisim: liste_okunabilir`) eklendi.
- Kapsam güvenliği: `publish_enabled=false`, sıfır PII/sır, maliyetlendirme/kârlılık hesabı üretilmedi.
