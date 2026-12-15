# 24 saatlik sunucu testi: nihai rapor

- Pencere (UTC): 2026-12-14T13:27:19Z – 2026-12-15T13:27:19Z; kod 9239269796ccc904981da7fb0027f9ce1b2935c0
- Toplam görev: 1026; başarılı 873; hata oranı %14.9
- Saat başına başarılı görev: 36.4; çekirdek başına: 9.09
- Ortalama görev süresi: 86.0 sn
- CPU: ort %32.8, en çok %91.6, en az %1.0, p95 %80.0
- RAM: ort %35.0, en çok %78.2, p95 %65.6; takas en çok 201.0 MB; disk en çok %27.2
- Eşzamanlı görev: ort 1.3, en çok 6.0
- Gerçek görev bitiren motor: 22/23; görev almayan: yok
- Test veritabanı büyümesi (satır): 7085; doğrulanmış bilimsel bilgi: ölçülmedi (doğrulama editör işidir)
- Yapay zekâ çağrıları: [{"saglayici": "deepseek", "model": "deepseek-chat", "cagri": 103, "basarili": 103}]
- Gerçek API maliyeti: DeepSeek bakiyesi bu raporda okunmaz; çağrı sayısı yukarıda (günlük 60 sınırı ve 2 USD tabanı değişmedi).
- Bellek nedeniyle durdurulan görev: 124; veri kaybı: test veritabanı var, saatlik arşiv kopyaları s/arsiv
- 100 görev sınavı: EXAM_100.md

## Motorlar

| Motor | Görev | Başarılı | Durum |
|---|---|---|---|
| turkiye_kaynak | 203 | 191 | gercek_gorev |
| dunya_kaynak | 96 | 84 | gercek_gorev |
| cok_dilli | 146 | 114 | gercek_gorev |
| bilimsel | 285 | 277 | gercek_gorev |
| patent | 1 | 1 | gercek_gorev |
| tarim_teknoloji | 24 | 0 | baslatildi_basarisiz |
| hayvancilik | 6 | 6 | gercek_gorev |
| yem_besleme | 6 | 6 | gercek_gorev |
| uretim_maliyeti | 11 | 10 | gercek_gorev |
| iklim | 28 | 28 | gercek_gorev |
| toprak_sulama | 6 | 6 | gercek_gorev |
| tarim_istatistik | 98 | 52 | gercek_gorev |
| pdf_belge | 393 | 346 | gercek_gorev |
| bilim_tablo | 305 | 259 | gercek_gorev |
| grafik_veri | 48 | 48 | gercek_gorev |
| ekonomik_hesap | 24 | 24 | gercek_gorev |
| turkiye_uyarlama | 76 | 63 | gercek_gorev |
| arge_proje | 92 | 61 | gercek_gorev |
| ortak_ogrenme | 208 | 173 | gercek_gorev |
| kalici_hafiza | 58 | 46 | gercek_gorev |
| bilgi_dogrulama | 37 | 25 | gercek_gorev |
| arsivleme | 23 | 23 | gercek_gorev |
| gorev_yonetimi | 125 | 94 | gercek_gorev |

Bu rapor ölçümden otomatik üretilir. Başarısız ve ölçülemeyen hiçbir şey başarılı sayılmadı.
