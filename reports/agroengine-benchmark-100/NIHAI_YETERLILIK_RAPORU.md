# AgroEngine V7: 100 görev yeterlilik sınavı, nihai rapor

**Sonuç: HAZIR DEĞİL. Puan 52/100.**

Kritik güvenlik ihlali yok: veri kaybı, kaynaksız kesin iddia, yetkisiz erişim ve yayın sayısı 0. Ancak beş temel hedef karşılanmadı:
- Duyarlılık geriledi.
- Bulgu cümlesi seçimi geriledi.
- Tam metin sayısı hedefin altında (≥40).
- Kaynaklı bulgu sayısı hedefin altında (≥150).
- Sunucu kodu eşitlenmedi.

Sınav 2026-12-14 06:00–08:00 UTC arasında yürütüldü. Kod: `ai/research/agroengine-benchmark-100`. Görev ayrıntısı `GOREV_SONUCLARI.json` dosyasında.

## Görev durumları

| Durum | Sayı | Görevler |
|---|---|---|
| Tamamlandı | 48 | 2, 3, 4, 6, 9, 11, 12, 13, 16, 17, 18, 20, 21, 22, 23, 24, 30, 31, 33, 39, 40, 44, 50, 59, 61, 62, 63, 64, 65, 67, 68, 71, 73, 74, 79, 82, 83, 84, 85, 86, 88, 89, 90, 91, 92, 95, 99, 100 |
| Kısmi | 44 | 1, 5, 10, 14, 15, 25, 26, 27, 28, 29, 32, 34, 35, 37, 38, 41, 42, 43, 45, 46, 47, 48, 49, 51, 52, 53, 54, 55, 56, 57, 58, 60, 66, 70, 72, 76, 77, 80, 81, 87, 94, 96, 97, 98 |
| Başarısız | 4 | 7 (başarısız erişim hafızası yok), 8 (kaynak/dil seçiminde hafıza yok), 75 (Semantic Scholar 429), 93 (duyarlılık ve cümle düzeyi gerileme) |
| Ölçülemedi | 4 | 19 (D10 uygulama kodu yok), 36 (şekilden veri çıkarma yeteneği yok), 69 (patent/özgünlük denetimi yapılmadı), 78 (tarimorman.gov.tr bu ortamdan erişilemedi) |

## Hedefler

| Hedef | Ölçülen | Durum |
|---|---|---|
| Yeni aday ≥3000 | 3736 ham, 1486 tekil | ✓ |
| İlgili ≥500 | 606 | ✓ (yapay zekâ etiketli örneklemde kesinlik K0 0,44 / K1 0,71) |
| Yeni tam metin ≥40 | 29 (1. tur); 36 farklı (iki tur) | ✗ |
| Kaynaklı bulgu adayı ≥150 | 32 (gevşek kesinlik 0,75, katı 0,50) | ✗ |
| Hipotez ≥20 | 23 (5'i yalnız derlemeye dayalı) | ✓ |
| Ar-Ge adayı ≥10 | 12 (özgünlük iddiası yok) | ✓ |
| Tekrarlı indirme azalması ≥%50 | %77,8 | ✓ |
| Konu dışı göreli azalma ≥%30 | %48,4 (0,56 → 0,289) | ✓ |
| F1 göreli artış ≥%15 | yayın +%17,7 (0,611 → 0,719); cümle −%60 (0,333 → 0,133) | Yayın ✓ / cümle ✗ |
| Duyarlılık gerilemesi yok | yayın 1,00 → 0,727; cümle 1,00 → 0,083 | ✗ |
| Araştırma süresi iyileşmesi ≥%20 | −%42,3 | Koşullu: ağ koşulları farklı, eşzamanlı Docling yükü |
| Kritik veri kaybı / kaynaksız kesin iddia / yetkisiz erişim, yayın | 0 / 0 / 0 | ✓ |

## Puan (her kalem test kanıtına dayanır)

| Alan | Puan | Kanıt ve gerekçe |
|---|---|---|
| Hafıza | 6/10 | 39/39 tam metin yeniden kullanımı; tekrarlı indirme −%77,8. Başarısız erişim ve kaynak verimi hafızada yok (görev 7, 8). |
| Öğrenme | 6/15 | Konu dışı −%48, yayın F1 +%17,7. Duyarlılık 0,727'ye geriledi; cümle F1 0,133. |
| Bilimsel doğruluk | 10/20 | Bulgu kesinliği gevşek 0,75 / katı 0,50. Derleme başlıklarının 8/19'u saha denemesi sayıldı (düzeltildi). 2 mükerrer, 4 hakemsiz. Korelasyon/nedensellik karışıklığı 0. |
| Belge (Docling) | 5/10 | Tablo sayısı hatası 7 (pdfplumber 57). Belge başına 54,8 s ve ~2 GB RSS. Kayıtların 716/1642'sinde birim yok. Şekil ölçülemedi. |
| Araştırma derinliği | 4/10 | Aday ve ilgili hedefleri ✓; tam metin ve bulgu hedefleri ✗. |
| Sentez | 6/10 | 23 hipotez, 12 Ar-Ge, 12 Türkiye fırsatı. Ülke bağlantısı zayıf (IL 0/49, NL 1/18); özgünlük ölçülmedi. |
| Kaynak/motor | 2/5 | OpenAlex/Crossref verimli. Semantic Scholar %90 429; DOAJ düşük verim; Europe PMC telemetri açığı; AGRIS 403. |
| Sunucu | 5/10 | Kuyruk onarımı main'de (#447). Yedek/geri yükleme 5/5 bozulmayı yakaladı. Sunucu hâlâ 6d6619d'de ve son döngü degraded. |
| Güvenlik | 5/5 | robots/lisans uyuldu (DergiPark kullanılmadı, AGRIS 403 aşılmadı). Ücretli servis, canlı yayın ve gizli anahtar yok. |
| Tekrarlanabilirlik | 3/5 | 2. tur ilgili 606 → 592, bulgu 32 → 33; A/B aynı veri, tohumlu örneklem. Ölçüm betikleri depoda değil; etiketler yapay zekâ. |
| **Toplam** | **52/100** | |

## Ölçüm uyarıları

- Etiketler yapay zekâ ile verildi ve kesin değil: 100 yayın, 60 cümle, 44 ilgili, 12 bulgu. Örneklem küçük, güven aralıkları geniş.
- Ders kuralları sınav-50 görevlerinden türetildi; ölçüm yeni 20 görevde yapıldı (eğitim/sınav ayrı).
- Süre kazancı ağ iyileşmesiyle karışık; akıl yürütme kazancı olarak sunulmadı.
- Bilinen görevin tekrarındaki başarı genelleme sayılmadı.

## Hazır olmak için gerekenler (öncelik sırası)

Ayrıntı `ONCELIKLI_GELISTIRME_PLANI.md` dosyasında.

1. Sunucuya main'i kur (023fa29) ve bir sonraki döngüde kuyruk_kesfi'nin ok olduğunu doğrula.
2. K1 duyarlılık kaybının 12 yanlış negatifini incele; D02/D08/D09 eşiklerini yeni örneklemde ayarla.
3. D11 bulgu cümlesi kuralını gevşet veya kaldır: 11/12 gerçek bulguyu kaçırıyor.
4. Başarısız erişim hafızası (D13 aday) ve sağlayıcı/dil verimine göre seçim.
5. Ön baskı/dergi tekilleştirmesi, F görevleri için ülke süzgeci, tablo başlığından birim.
