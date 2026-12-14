# AgroEngine V7: 100 görevlik yeterlilik sınavı

- Tarih: 2026-12-14, 06:00–08:00 UTC.
- Dal: `ai/research/agroengine-benchmark-100`. Bu dal bir test dalıdır; main'e birleştirme editör kararıdır.
- Sonuç: **hazır değil, 52/100**. Bkz. `NIHAI_YETERLILIK_RAPORU.md`.

## Dosyalar

| Dosya | İçerik |
|---|---|
| `GOREV_SONUCLARI.json` | 100 görevin durumu, sonucu ve kanıtı: 48 tamamlandı, 44 kısmi, 4 başarısız, 4 ölçülemedi |
| `NIHAI_YETERLILIK_RAPORU.md` | Hedefler, puan tablosu, hazır olmama gerekçesi |
| `OGRENME_KARSILASTIRMASI.json` | Dersler kapalı/açık A/B: P, R, F1, DP/YP/YN/DN |
| `BILIMSEL_DOGRULUK.md` | Bulgu kesinliği, çalışma türü, mükerrer, hakemsiz |
| `HAFIZA_PERFORMANSI.md` | Tam metin yeniden kullanımı, tekrarlı indirme |
| `DOCLING_KALITE_RAPORU.md` | Docling ile pdfplumber, 9 DergiPark PDF |
| `YENI_BILIMSEL_BULGULAR.json` | 32 bulgu adayı (doğrulanmamış; hazineye yazılmadı) |
| `YENI_HIPOTEZLER.md` | 23 hipotez (kanıtlanmış değil) |
| `ARGE_PROJELERI.md` | 12 Ar-Ge adayı (özgünlük iddiası yok) |
| `DUNYA_TURKIYE_KARSILASTIRMASI.md` | 8 ülke ile Türkiye karşılaştırması, aktarılabilirlik |
| `KAYNAK_VE_MOTOR_PERFORMANSI.json` | Sağlayıcı ve dil verimi, 429, erişim denetimi |
| `SUNUCU_DAYANIKLILIK_RAPORU.md` | Kuyruk, yedek/geri yükleme, kaynak kullanımı |
| `HATA_VE_KOK_NEDENLER.md` | 14 hata ve kök nedenleri |
| `OGRENILEN_YENI_DERSLER.json` | D13–D21 aday dersler (kalıcılaştırılmadı) |
| `REGRESYON_TESTLERI.md` | 5 düzeltme ve testleri; 1814 test geçti |
| `ONCELIKLI_GELISTIRME_PLANI.md` | Sıradaki işler |
| `ham/` | 1. tur görev çıktıları (41–60) |

## Yeniden üretme

```
python3 scripts/agroengine_benchmark100.py   # görev yapılandırması: config/agroengine_benchmark100.json
```

## Sınırlar

- A/B etiketleri, aday önbelleği ve özetler depoya konmadı: tam özet koyma kuralı.
- Bulgu ve hipotezler doğrulanmamıştır; ana hazineye yazılmadı.
