# 24 saatlik sunucu testi: nihai rapor

- Pencere (UTC): 2026-12-15T17:44:56Z – 2026-12-16T17:44:56Z; kod 10a5a5a2b1b4e2ae73f3f47732d0900e9b27caea; test erken durduruldu (2026-12-16T16:51:47Z)
- Toplam görev: 893; başarılı 892; hata oranı %0.1
- Saat başına başarılı görev: 37.2; çekirdek başına: 3.1
- Ortalama görev süresi: 86.5 sn
- CPU: ort %7.2, en çok %47.5, en az %0.1, p95 %34.9
- RAM: ort %5.3, en çok %13.4, p95 %10.7; takas en çok 0.0 MB; disk en çok %9.7
- Eşzamanlı görev: ort 0.9, en çok 7.0
- Gerçek görev bitiren motor: 23/23; görev almayan: yok
- Test veritabanı büyümesi (satır): 32806; doğrulanmış bilimsel bilgi: ölçülmedi (doğrulama editör işidir)
- Yapay zekâ çağrıları: [{"saglayici": "deepseek", "model": "deepseek-chat", "cagri": 26, "basarili": 26}]
- Gerçek API maliyeti: DeepSeek bakiyesi bu raporda okunmaz; çağrı sayısı yukarıda (günlük 60 sınırı ve 2 USD tabanı değişmedi).
- Bellek nedeniyle durdurulan görev: 0; veri kaybı: test veritabanı var, saatlik arşiv kopyaları s/arsiv
- 100 görev sınavı: EXAM_100.md

## Motorlar

| Motor | Görev | Başarılı | Durum |
|---|---|---|---|
| turkiye_kaynak | 174 | 174 | gercek_gorev |
| dunya_kaynak | 76 | 76 | gercek_gorev |
| cok_dilli | 118 | 118 | gercek_gorev |
| bilimsel | 289 | 288 | gercek_gorev |
| patent | 1 | 1 | gercek_gorev |
| tarim_teknoloji | 4 | 4 | gercek_gorev |
| hayvancilik | 6 | 6 | gercek_gorev |
| yem_besleme | 6 | 6 | gercek_gorev |
| uretim_maliyeti | 10 | 10 | gercek_gorev |
| iklim | 26 | 26 | gercek_gorev |
| toprak_sulama | 6 | 6 | gercek_gorev |
| tarim_istatistik | 52 | 52 | gercek_gorev |
| pdf_belge | 390 | 390 | gercek_gorev |
| bilim_tablo | 310 | 310 | gercek_gorev |
| grafik_veri | 42 | 42 | gercek_gorev |
| ekonomik_hesap | 23 | 23 | gercek_gorev |
| turkiye_uyarlama | 62 | 62 | gercek_gorev |
| arge_proje | 67 | 67 | gercek_gorev |
| ortak_ogrenme | 171 | 170 | gercek_gorev |
| kalici_hafiza | 44 | 44 | gercek_gorev |
| bilgi_dogrulama | 25 | 25 | gercek_gorev |
| arsivleme | 21 | 21 | gercek_gorev |
| gorev_yonetimi | 97 | 97 | gercek_gorev |

Bu rapor ölçümden otomatik üretilir. Başarısız ve ölçülemeyen hiçbir şey başarılı sayılmadı.

## Gündem alanı dağılımı

Ölçü 'gorev': sunucu görev çalışmaları (görev adına bağlı etiket); 'kuyruk': araştırma kuyruğundan o saat alınan görevler. 'belirsiz': alan belirlenemedi (ayrı sayılır); 'diger': konusu gündemde ağırlıksız olarak bildirilmiş.

| Ölçü | Alan | Sayı | Süre (sn) | Pay % | Hedef % |
|---|---|---|---|---|---|
| gorev | tarim_teknolojisi | 4 | 215.0 | 0.4 | 25 |
| gorev | hayvancilik_yem | 12 | 100.0 | 1.3 | 25 |
| gorev | uretim_maliyetleri | 16 | 6564.1 | 1.8 | 25 |
| gorev | patent_arge | 1 | 90.1 | 0.1 | 15 |
| gorev | iklim_su_toprak | 32 | 295.0 | 3.6 | 10 |
| gorev | diger | 79 | 2777.0 | 8.8 |  |
| gorev | belirsiz | 749 | 67116.5 | 83.9 |  |
| kuyruk | tarim_teknolojisi | 0 |  | 0.0 | 25 |
| kuyruk | hayvancilik_yem | 5 |  | 35.7 | 25 |
| kuyruk | uretim_maliyetleri | 9 |  | 64.3 | 25 |
| kuyruk | patent_arge | 0 |  | 0.0 | 15 |
| kuyruk | iklim_su_toprak | 0 |  | 0.0 | 10 |
| kuyruk | diger | 0 |  | 0.0 |  |
| kuyruk | belirsiz | 0 |  | 0.0 |  |
