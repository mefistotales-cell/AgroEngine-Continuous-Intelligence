# V4 başlangıç denetimi (11 Aralık 2026)

V4 §3 başlangıç durumu. Bu belgeden sonraki bütün V4 iyileştirmeleri bu durumla karşılaştırılır.

## Kayıt bilgisi

| Alan | Değer |
|---|---|
| Rapor tarihi | 11 Aralık 2026, 11.00–11.30 UTC |
| Ana dal (`main`) | `4c39ffd` (#319 birleşmesi) |
| Veri dalı (`data`) | `d5c1b3e` (09.53 UTC eşitleme) |
| Sunucu kod sürümü | `fb400c5`; sunucunun 05.34 UTC dışa aktarımına göre. Sonraki dağıtımlar (`a934077`, `3841889`) dışa aktarıma henüz yansımadı. **Güncel sürüm ÖLÇÜLMEDİ.** |
| Ölçüm araçları | `scripts/sistem_paneli.py` (veri dalı + GitHub REST), DuckDB sayımları, `pytest --cov`, GitHub iş kayıtları |

**İşaret kuralı**
- "ÖLÇÜLMEDİ": değer ölçülmedi; tahmin yazılmadı.
- "Doğruluk" sütunu yalnız bağımsız bir denetim varsa dolar. Motorun çalışıyor olması doğru sonuç ürettiği anlamına gelmez (V4 §1).

## 1. Açık PR'lar

| PR | Konu | Durum |
|---|---|---|
| #304 | NASA POWER aylık iş akışı | Testler geçti. Dondurma nedeniyle 14 Aralık 13.50 TSİ sonrasını bekliyor. |
| #310 | DeepSeek iş akışı bağlantısı | Testler geçti. Dondurma nedeniyle 14 Aralık 13.50 TSİ sonrasını bekliyor. |
| #260 | ERA5-Land saatlik ham veri | Editör kararıyla birleştirme listesi dışında. İndirme sürüyor. |

Bugün birleştirilenler: #294–#300, #305–#309, #311, #313, #315–#320.

## 2. Modüller ve motorlar

Kaynak: `docs/MOTOR_ENVANTERI.md`, statik kod denetimi.

| Ölçü | Değer |
|---|---|
| `app` modülü | 116 |
| Motor kaydındaki motor (`config/engines.json`) | 32; 28'i aktif, 3'ü pilot arşivi, 1'i kurulu değil (scrapy) |
| Sunucu döngüsünde doğrudan çağrılan modül | 18 |
| Sunucuda yüklü modül (doğrudan ya da içe aktarılarak) | 54 |
| GitHub iş akışında yüklü modül | 70 |
| Hiçbir otomatik çalıştırıcıya ulaşmayan modül | 24 |
| Birebir aynı gövdeli işlev grubu | 2 |

### Motor başına durum (V4 §5)

**İşletme sütunu**
- Son çalışmada (`run_ledger` 48756574612) katkı ve sunucu adımı başarısı.
- "Katkı 0" başarısızlık demek değildir; yeni girdi olmayabilir. Nedeni araştırılacak.

**Doğruluk sütunu**
- Bağımsız denetim yoksa ÖLÇÜLMEDİ yazılır.

| Motor | Nerede | İşletme (son çalışma) | Doğruluk |
|---|---|---|---|
| source_intake | GitHub + sunucu | Çalışıyor; 168 kaynaktan 118'i başarılı | ÖLÇÜLMEDİ |
| content_intake | GitHub + sunucu | Çalışıyor; 20 denemenin 13'ü okunabilir | ÖLÇÜLMEDİ |
| corroboration | GitHub + sunucu | Çalışıyor | ÖLÇÜLMEDİ |
| research_scoring | GitHub + sunucu | Çalışıyor | ÖLÇÜLMEDİ |
| seo_preview | GitHub | Çalışıyor | ÖLÇÜLMEDİ |
| research_memory | GitHub + sunucu | +346 kayıt | ÖLÇÜLMEDİ |
| match | GitHub + sunucu | Dünya hunisi: 1.136 haber → 42 Türkiye eşleşmesi | ÖLÇÜLMEDİ |
| events | GitHub + sunucu | Katkı 0 | ÖLÇÜLMEDİ |
| faostat | GitHub + sunucu | API HTTP 521, toplu indirme başarılı (1.735 gözlem) | ÖLÇÜLMEDİ |
| gaps | GitHub + sunucu | 99 açık eksik | ÖLÇÜLMEDİ |
| indicators | GitHub + sunucu | Katkı 0 | KISMEN DOĞRULANDI (aşağıda) |
| pdf_tables | GitHub | Katkı 0; toplam 5 doğrulama kaydı | ÖLÇÜLMEDİ |
| cost_discovery | GitHub | Katkı 0 | ÖLÇÜLMEDİ |
| science | GitHub + sunucu | +74 kayıt | ÖLÇÜLMEDİ |
| recommend | GitHub + sunucu | Çalışıyor | ÖLÇÜLMEDİ |
| editor_feedback | GitHub | Katkı 0 | ÖLÇÜLMEDİ |
| knowledge | GitHub + sunucu | +270 kayıt | KISMEN DOĞRULANDI (aşağıda) |
| draft | GitHub | Katkı 0; 5 taslak kuyrukta | BAŞARISIZ (işletme) |
| image_check | GitHub | Çalışıyor | ÖLÇÜLMEDİ |
| analysis_queue | GitHub + sunucu | 5 bekleyen; en eskisi 91,4 saat (sınır 48) | ÖLÇÜLMEDİ |
| model_router | GitHub | 19 çağrı, 0 başarılı (son çalışma) | BAŞARISIZ (işletme) |
| review_queue | GitHub | +20 | ÖLÇÜLMEDİ |
| run_ledger | GitHub + sunucu | Çalışıyor | ÖLÇÜLMEDİ |
| server_sync | GitHub + sunucu | +3 sunucu çalışması | ÖLÇÜLMEDİ |
| turkey_search | sunucu | +14 aday | ÖLÇÜLMEDİ |
| searxng | sunucu | Motor ölçümü henüz gelmedi | ÖLÇÜLMEDİ |
| agrovoc | GitHub | Çalışıyor | ÖLÇÜLMEDİ |
| hayvancilik | GitHub | 30.460 kayıt | ÖLÇÜLMEDİ |
| scrapy | — | Kurulu değil | ÇALIŞTIRILMIYOR |
| master_orchestrator, engine_evolution, continuous | — | Pilot arşivi | ÇALIŞTIRILMIYOR |

**Var olan bağımsız denetimler** (V4 §4 bunları kullanacak):
- **`sample_audit`** (`audit_results`): 20 kayıt, 20'si "doğru".
  - Haftalık editör denetimi; örneklem çok küçük, oran açıklanmaz.
- **`cross_verify`** (`cross_verifications`): 703 kayıt.
  - 66 doğrulandı, 268 çelişkili, 59 tanım farkı nedeniyle karşılaştırılamaz, 310 aktarım tutarlılığı.
- **`consistency`** (`consistency.duckdb`): toplam 505.047 sayım.
  - Dağılım: 305.119 tutarlı, 13.162 sıçrama işaretli, 186.758 test edilemedi, 8 testten kaldı.
  - Bu toplam, 318.289 satırlık `consistency_checks` tablosundan farklı; sayım tanımı ayrıca incelenecek.
- **`decisions`:** 15 editör kararı.

## 3. Bilgi hazineleri (satır)

| Veritabanı | Boyut | Tablolar |
|---|---|---|
| research | 67,1 MB / 90 | 25 tablo (aşağıda) |
| tuik | 63,5 MB / 90 | `regional_statistics` 533.668, `tuik_observations` 178.499, `tuik_flows` 43 |
| consistency | 37,8 MB / 90 | `consistency_checks` 318.289, `consistency_untested_cells` 8.054, `consistency_untested_reasons` 6, `consistency_counts` 4 |

research tablo satırları:

| Tablo | Satır |
|---|---|
| `livestock_identity` / `livestock_records` / `livestock_versions` | 30.460 (her biri) |
| `intake_sightings` | 7.361 |
| `knowledge_entries` | 6.564 |
| `intake_versions` | 4.246 |
| `open_data_records` | 3.773 |
| `indicator_observations` | 2.716 |
| `cost_observations` | 2.565 |
| `model_usage` | 945 |
| `cross_verifications` | 703 |
| `turkey_candidates` | 484 |
| `review_queue_listings` | 293 |
| `comparisons` | 124 |
| `analysis_queue` | 103 |
| `run_ledger` | 45 |
| `server_runs` | 35 |
| `audit_results` | 20 |
| `cost_doc_progress`, `decisions` | 15 (her biri) |
| `indicator_verifications` | 5 |
| `target_progress` | 4 |
| `source_yield` | 3 |
| `feasibility_studies`, `source_files` | 1 (her biri) |

- **Son 24 saatte yeni:** `intake_versions` +882, `knowledge_entries` +2.064.
- **Kanıt sözleşmesi uyumu:** %99,6 (16.678 kayıt).
  - `knowledge_entries` tablosunda 70 kayıt uyumsuz (%98,9).

## 4. Kaynak, arama ve yapay zekâ

- **Kaynak erişimi:** 168 kayıtlı kaynaktan 118'i çalışıyor (%70,2), 50'si başarısız.
  - Başarısızlık nedenleri henüz kayıtlı değil. #320 birleşti; ilk `main` çalışmasında kaydedilecek. **Neden dağılımı ÖLÇÜLMEDİ.**
- **Arama motorları:** ÖLÇÜLMEDİ. #316 ve #317 dağıtıldı; ilk ölçüm sunucunun bir sonraki döngüsünde gelecek.
- **Yapay zekâ (7 gün, `model_usage`, başarılı/toplam çağrı):**

| Sağlayıcı | Başarılı / toplam |
|---|---|
| groq | 108 / 347 |
| openrouter | 14 / 256 |
| mistral | 0 / 182 |
| gemini | 0 / 62 |
| sambanova | 0 / 31 |
| ollama | 0 / 23 |
| claude | 44 / 44 |

- **Claude çağrıları:** 44 çağrının hepsi 7 Aralık 05.34–07.39 UTC arasında yapıldı. Günlük bütçe kuralı (#71) 07.43 UTC'de birleşti; o tarihten beri Claude çağrısı yok.
- **Devre kesici:** #318 birleşti; etkisi bir sonraki çalışmada ölçülecek.
- **Token tüketimi ve gerçek maliyet:** ÖLÇÜLMEDİ (`model_usage` token tutmuyor).

## 5. Kuyruk, sunucu, yedek, testler

- **Analiz kuyruğu:** 98 tamamlandı, 5 bekliyor; en eskisi 91,4 saat. #315 ile bekleme süresi geldi.
- **Sunucu** (05.34 UTC; 4 CPU, 3.915 MB RAM):
  - 1 dakikalık yük ortalaması 0,11;
  - boş bellek 3.011 MB;
  - boş disk 70,3 GB.
  - Ağ kullanımı, adım başına CPU ve en yüksek RAM: **ÖLÇÜLMEDİ** (kayıt yok).
- **Yedek:**
  - Son gerçek yedek 10 Aralık 10.50 UTC; elle başlatıldı, şifreli (`ENCRYPTED=1`), geri yükleme testi başarılı.
  - Kapsam yalnız `research.duckdb` ve `gaps-registry.json`; **tuik ve consistency yedekte yok** (dondurma sonrası).
  - Geri yükleme süresi ve veri kaybı aralığı: ÖLÇÜLMEDİ.
- **Testler:**
  - 155 test dosyası, 1.382 test; hepsi geçti.
  - `app` satır kapsamı %85 (19.082 satırdan 2.956'sı çalışmıyor).
  - Satır kapsamı, testlerin hata yakalama gücünü göstermez. Mutasyon ya da hata enjeksiyonu ölçümü: **ÖLÇÜLMEDİ**.
- **GitHub Actions (son 10 çalışma, başarılı/toplam):**

| İş akışı | Başarılı / toplam |
|---|---|
| source-intake | 2 / 10 |
| server-sync | 10 / 10 |
| health-check | 10 / 10 |
| test | 9 / 9 |
| backup | 3 / 3 |
| provider-check | 4 / 4 |
| pilot-report | 3 / 3 |

  - Not: source-intake'in 10 çalışmalık penceresi 10 Aralık'taki başarısızlıkları içeriyor. 11 Aralık 03.43 UTC'den beri başarılı.

## 6. İlk kusur listesi

Kusur kayıt altyapısı kurulunca bu liste oraya aktarılacak. Öncelikler V4 §19'a göre verildi; "durum" kapanış demek değildir.

| Kimlik | Öncelik | Kusur | Kanıt | Durum |
|---|---|---|---|---|
| K-001 | P1 | 50 kaynak başarısız (%29,8); neden bilinmiyor | `run_ledger` 48756574612 | Neden kaydı birleşti (#320); gerçek nedenler bekleniyor |
| K-002 | P2 | Mistral her çalışmada bütün modellerde HTTP 402; 3 günde 177 boş çağrı | `model_usage` | Düzeltme #318; yeniden doğrulama bekliyor |
| K-003 | P2 | OpenRouter günlük ücretsiz kota dolu iken modeller tek tek deneniyor ve 65 sn bekleyip yeniden deneniyor | `model_usage` | Düzeltme #318; yeniden doğrulama bekliyor |
| K-004 | P1 | Taslak motoru 3+ gündür taslak üretmiyor; son çalışmada 19 çağrıdan 0'ı başarılı | `run_ledger`, `model_usage` | Kısmi düzeltme: #315, #318 ve Groq 413 kısaltması. DeepSeek #310 ile. Açık. |
| K-005 | P2 | Analiz kuyruğunda 91 saatlik bekleme (sınır 48) | panel | #315 sonrası izleniyor; açık |
| K-006 | P2 | Yedek iş akışı, parola sırrı yoksa herkese açık depoya şifresiz yedek yüklüyor; yorumda depo "özel" sanılıyor | `.github/workflows/backup.yml` | Gizli risk (sır şu an tanımlı). Düzeltme dondurma sonrası. |
| K-007 | P1 | tuik ve consistency veritabanları yedekte yok | `backup.yml` | Dondurma sonrası |
| K-008 | P2 | `model_usage` token ve maliyet tutmuyor; V4 §13 harcama karşılaştırması yapılamıyor | tablo şeması | Açık |
| K-009 | P2 | 6 motor son çalışmada katkı vermedi: events, indicators, pdf_tables, cost_discovery, draft, editor_feedback | `run_ledger` | Neden araştırılacak |
| K-010 | P2 | 24 modül hiçbir otomatik çalıştırıcıya ulaşmıyor | `MOTOR_ENVANTERI.md` | Görevleri belirlenecek; silinmeyecek (V4 §5) |
| K-011 | P1 | `cross_verifications` içinde 268 çelişkili gösterge (ör. Türkiye mısır verimi 2022: FAO, TÜİK ve USDA arasında %27 fark) | `cross_verifications` | Çelişki raporlanıyor; neden sınıflaması eksik |
| K-012 | P3 | Sunucu kod sürümü dışa aktarımı dağıtımdan sonra gecikmeli görünüyor | `server-status.json` | İzlenecek |
| K-013 | P2 | `knowledge_entries` içinde 70 kayıt kanıt sözleşmesine uymuyor | `run_ledger` evidence_contract | Açık |

Bu tabloda P0 kusur yok. Yetkisiz harcama, uydurulmuş kaynak ve veri kaybı için kanıt bulunmadı. Bu "P0 yok" demek değildir: §7 bilimsel ve §8 ekonomik denetimler henüz yapılmadı.

## 7. Bilinen veri eksiklikleri

Kaynak: `docs/ARASTIRMA_YURUTUCU.md`, `docs/BILGI_HAZINESI_EKSIKLERI.md`.

- **Ekonomi:** Adana ve Mersin'de mısırın 7 maliyet kaleminin 7'si eksik. Doğrulanmış TL/kg işlem fiyatı yok.
- **Bilim:**
  - Eşleşen kayıtların çoğunda bulgu metni okunmamış.
  - Tam metin kaydı yalnız 17 (`knowledge_entries:origin=science_fulltext`).
- **İklim:**
  - AgERA5 il tablosu tek hücre; Adana ve Mersin hücreleri kıyı tarımını temsil etmiyor. Yürütücü bunu uyarıyor.
  - ERA5-Land 132 ay: indirme sürüyor (#260). Bütünlüğü ÖLÇÜLMEDİ.

## 8. Sonraki adımlar (V4 §25, 1–5. gün)

1. **Kusur kayıt altyapısı** (V4 §18): `research.duckdb` içinde, yeni veritabanı kurmadan, sürüm geçmişi korunarak; bu listenin aktarımı.
2. **50 soruluk pilot sınav** (V4 §6):
   - cevap anahtarları hazine dışında;
   - 35 geliştirme, 15 nihai soru;
   - en az 8 soru "bilmiyorum / yeterli kanıt yok" senaryosu.
3. **Gerçek nedenlere göre kaynak düzeltmesi** (K-001).
