# Hafıza performansı (Bölüm A, görevler 1–10)

Kaynak: `GOREV_SONUCLARI.json`, `KAYNAK_VE_MOTOR_PERFORMANSI.json`. Bilimsel hafıza #443 ile main'e girdi (db5e17c).

| Ölçüt | Sonuç | Hedef / not |
|---|---|---|
| Önceki tam metinlerin yeniden kullanımı | 39/39, ağ isteği 0 (imza `a38800eb1c7efa82`) | ✓ |
| 2. turda hafızadan gelen tam metin | 28/36 (%77,8) | — |
| Ağdan tam metin indirme | 29 → 8 | tekrarlı indirme azalması %77,8 (hedef ≥%50 ✓) |
| Başarısız erişim hafızası | yok: 23 başarısız DOI 2. turda yeniden denendi | ✗ (görev 7) |
| Kaynak/dil seçiminde hafıza | yok: her görevde 8 dil × 4 sağlayıcı sabit | ✗ (görev 8) |
| Toplam süre | 4578,5 → 2642,4 s (−%42,3) | Karışık etkenli; tamamı hafızaya atfedilemez |
| Görevler arası ortak DOI | 3 | Görevler büyük ölçüde ayrık; hafıza kazancı aynı görevin tekrarında |

## Sınırlar

- Hafıza yalnız başarılı tam metni tutuyor; 403/404/429 sonuçları ve sağlayıcı/dil verimi tutulmuyor.
- HTTP önbelleği yok; ağ koşulları turlar arasında farklıydı. Süre farkı akıl yürütme iyileşmesi değildir.
- Ölçüm aynı 20 görevin tekrarıdır (bilinen soru); yeni sorulara genelleme bu tabloda ölçülmedi.

## Öneri (aday, uygulanmadı)

D13 adayı: başarısız erişimi (DOI, HTTP kodu, zaman) hafızaya yaz, 7 gün yeniden deneme. `OGRENILEN_YENI_DERSLER.json`.
