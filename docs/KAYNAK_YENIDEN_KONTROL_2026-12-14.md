# Kaynak yeniden kontrolü (14 Aralık 2026)

Kutudan, projenin robots kapısıyla (RFC 9309), en az 1 sn arayla, TLS doğrulaması açık ve dürüst kullanıcı aracısıyla yapıldı. Bot engelleri (403, WAF, captcha) aşılmadı.
Neden sütunu: **doğrulandı** = bu çalışmada ölçüldü ya da sayfadan okundu; **varsayım** = kanıtsız yorum. Tarayıcı gözlemleri Mustafa'nın tarayıcı kontrolünden gelir.

| Kaynak | Durum | Neden | Yol |
|---|---|---|---|
| Online Farm Trials | Çalışıyor | Koşullar otomatik erişimi yasaklamıyor, lisans ve atıf isteniyor (doğrulandı). trial_data_explorer 403 (WAF, tarayıcı gözlemi) | `app/oft_arama.py`, PR 474 |
| OSF (DataCite) | Çalışıyor | api.osf.io robots ile kapalı (doğrulandı); DataCite üstverisi CC0 | `app/datacite_osf.py`, PR 472 |
| CSIRO DAP | Çalışıyor | Arayüz betikle yüklenir; belgelenmiş REST ucu robots ile izinli (doğrulandı). Content-Signal ai-train=no | `app/csiro_dap.py`, PR 475 |
| data.gov.au | Çalışıyor, ilgili veri yok | 'GRDC' kısaltması eşleşmez (sorgu hatası bizdendi, doğrulandı); tam adla 1 ilgisiz sonuç. GRDC verisi orada yok (varsayım) | `app/data_gov_au.py`, PR 477 |
| Research Data Australia | Çalışıyor, lisans alanı yok | 400 eski yöntem adından; query süzmez, title ve class süzer (doğrulandı) | `app/rda_kayitlari.py`, PR 478 |
| GBIF | Çalışıyor | Belgeli açık API (doğrulandı) | `app/gbif_veri.py`, PR 479 |
| OpenAIRE | Eski arama ucu çalışıyor | Graph v1 GET 405 (doğrulandı); api.graph.openaire.eu robots okunamıyor (TLS kopması, doğrulandı). Toplu döküm: Zenodo 10.5281/zenodo.3516917, CC BY 4.0, dosyalar ≤10 GB (sayfadan okundu); okuyucu yazılmadı | `app/openaire_arama.py`, PR 479 |
| ASABE | Üstveri Crossref'ten | asabe.org TLS el sıkışmasında kopuyor (doğrulandı, neden varsayım); elibrary ücretli/girişli; www.asabe.org zaman aşımı (tarayıcı gözlemi) | `app/crossref_oneki.py`, PR 480 |
| NVT (GRDC) | İZİN GEREKLİ | Kullanım koşulları: 'GRDC expressly prohibits scraping or any other unauthorised access' (sayfadan okundu); otomatik okuma yasağı sürer. Mustafa NVT'yi envanterde tutmayı istedi (14 Aralık 2026): durum 'KAPALI' yerine 'İZİN GEREKLİ'. İzin e-postası 14 Aralık 2026 20:30 TSİ'de NVT ekibine gönderildi, yanıt bekleniyor. nvtonline 522 geçici ya da yönlendirme (varsayım) | İzin yanıtı; alternatif adaylar aşağıda (doğrulanmadı) |
| GRDC genel site | Betikle KAPALI | robots.txt 403 (bot engeli); UA'ya iletişim adresi eklenince de 403 (doğrulandı). Koşullar otomatik erişimi yasaklamıyor, telif GRDC'de (sayfadan okundu) | Tarayıcı insan hızında aday; GRDC deneme verisi OFT'den |
| KTBL | KAPALI | Koşullar (AGB § 18): 'Es ist daher nicht gestattet, die Webseite ganz oder teilweise herunterzuladen, zu vervielfältigen und zu verbreiten.' İndirme açıkça yasak (sayfadan okundu). Ayrıca daten.ktbl.de 403 | Yok; tarayıcı adayı değil |
| Interbull | KAPALI | robots.txt 400 (doğrulandı); Code of Practice okundu: otomatik erişim ya da yeniden kullanım hakkında madde yok, gizlilik maddeleri katılımcı değerlendirme sonuçlarıyla ilgili. Açık yasak da açık izin de yok | Tarayıcı aday |
| TÜİK SDMX | KAPALI (anahtar yok) | Anahtarsız 401 (doğrulandı); kutuda anahtar yok | Anahtar güvenli kartla verilirse |
| EPPO data, Zenodo REST, SHARE, AGRIS, OGIMET | KAPALI | robots yasağı (envanterde) | Zenodo için OAI-PMH izinli |

## Tarayıcı çekimi adayları (haftalık, insan hızında)
GRDC genel site ve Interbull. NVT ve KTBL hariç: scraping koşulda açıkça yasak. Aday olmak, bot engelinin aşılabileceği anlamına gelmez; çekimi insan yapar.

## Açık işler
- Betik kullanımı için OFT, GRDC, NVT, KTBL, Interbull ekiplerine izin istemek dış mesajdır; Mustafa'nın onayı olmadan gönderilmez.
- OpenAIRE Graph Zenodo dökümünü okuyacak okuyucu boyut ve disk kararı bekler.
- Hata nedenlerinden 'varsayım' olanlar doğrulanmadı.

## NVT, KTBL ve Interbull için alternatif adaylar (14 Aralık 2026)

Araştırma notu. Hiçbiri doğrulanmış sayılmaz, okuyucu yazılmadı, ağ isteği yapılmadı. KTBL ve Interbull durumları değişmedi.

| Kapalı kaynak | Alternatif aday | Verdiği bilgi | Lisans | Erişim notu |
|---|---|---|---|---|
| NVT | NSW DPIRD Winter Crop Variety Sowing Guide 2026 | NVT uzun dönem verimi, hastalık dereceleri | Kaynak göstererek her amaçla kullanım izni; siteye yeniden yayın izin ister | PDF; robots bilinmiyor (Cloudflare 403) |
| NVT | GRDC NVT Harvest Reports | Lokasyon bazlı 5 yıllık verim, kalite, hastalık | lisans_belirsiz (ücretsiz, ama GRDC yazılı izin olmadan çoğaltmayı yasaklıyor) | PDF |
| NVT | TTSM tescil raporları | 2 yıllık çok lokasyonlu deneme verimi, stabilite, kalite, hastalık (Türkiye) | lisans_belirsiz | robots tüm botları kapatıyor: otomatik okuma yok, yalnız elle indirme |
| KTBL | Destatis GENESIS-Online | Alman tarım istatistikleri | DL-DE-BY-2.0 | API ve CSV; crawl-delay 30 |
| KTBL | EU FADN kamu veritabanı | İşletme geliri ve maliyeti | lisans_belirsiz (katalog: European Commission reuse notice, metin okunmadı) | Katalog |
| KTBL | KTBL CC BY yayınları | KTBL yayınları | lisans_belirsiz (CC BY olduğu doğrulanmadı) | PDF |
| Interbull | Interbull Bulletin | Genetik değerlendirme yöntem makaleleri | CC BY (sürüm belirtilmemiş) | Açık PDF; robots yalnız /cache/ kapalı |
