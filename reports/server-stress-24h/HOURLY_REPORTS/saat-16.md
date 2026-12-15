# Saat 16 (2026-12-15T04:27:19Z – 2026-12-15T05:27:19Z UTC)

1. **Kapasite:** CPU ort. %55.8 (en çok %91.6, p95 %82.8); RAM ort. %44.6 (en çok %70.0); ölçüm 59 dakika.
2. **Çalışan motorlar (16/23, en az bir görevi başarıyla bitiren):** arge_proje, arsivleme, bilgi_dogrulama, bilim_tablo, bilimsel, cok_dilli, dunya_kaynak, gorev_yonetimi, grafik_veri, iklim, kalici_hafiza, ortak_ogrenme, pdf_belge, tarim_istatistik, turkiye_kaynak, turkiye_uyarlama
3. **Tamamlanan görev:** 29 başarılı, 2 hatalı, 8 durdurulan.
4. **Yeni doğrulanmış bilgi:** ölçülmedi. Test veritabanı satır artışı (doğrulama durumu ayrı): 1012.
5. **Hata:** 2; sınıflar: zaman_asimi 2
6. **Başarısız kaynak/görev:** tam_metin
7. **Yapay zekâ:** sıra deepseek → groq → openrouter; deepseek 1 çağrı (1 başarılı), groq 0 çağrı (0 başarılı), openrouter 0 çağrı (0 başarılı); DeepSeek bakiyesi: 11.97 USD; test biriminde DeepSeek günlük sınır ve 2 USD tabanı kaldırıldı (editör 16.03), otomatik yükleme yok
8. **Bilgi hazinesi büyümesi (test veritabanı):** {"analysis_queue": 13, "intake_sightings": 410, "intake_versions": 282, "knowledge_entries": 291, "open_data_records": 8, "source_yield": 8}
9. **Öğrenme:** öğrenme motoruna bağlı 9 görev (7 başarılı); deneyim belleği kuyrukta (görev günlüğü).
10. **Darboğaz:** bellek baskısı 14 dakika; ortalama 2.1 görev kilit/kapasite bekledi; en uzun görevler: tob_belge 605.7 sn, kuyruk_kesfi 530.6 sn, haber_zinciri 490.5 sn
11. **Sonraki saat:** aşama 'yogun_arastirma_ogrenme'; askıdaki görevler: yok

## Olaylar

- 2026-12-15T04:36:51Z bellek baskısı: haber_zinciri durduruldu, 5 dk sonra yeniden denenecek
- 2026-12-15T04:36:56Z bellek baskısı: tob_belge durduruldu, 5 dk sonra yeniden denenecek
- 2026-12-15T04:48:42Z bellek baskısı: kuyruk_kesfi durduruldu, 5 dk sonra yeniden denenecek
- 2026-12-15T04:48:47Z bellek baskısı: haber_zinciri durduruldu, 5 dk sonra yeniden denenecek
- 2026-12-15T04:48:52Z bellek baskısı: tob_belge durduruldu, 5 dk sonra yeniden denenecek
- 2026-12-15T05:00:17Z bellek baskısı: haber_zinciri durduruldu, 5 dk sonra yeniden denenecek
- 2026-12-15T05:00:22Z bellek baskısı: kuyruk_kesfi durduruldu, 5 dk sonra yeniden denenecek
- 2026-12-15T05:00:27Z bellek baskısı: tob_belge durduruldu, 5 dk sonra yeniden denenecek

## Görevler

| Görev | Durum | Süre (sn) | Tepe RSS (MB) | Hata |
|---|---|---|---|---|
| kuyruk_kesfi | ok | 486.3 | 100.6 |  |
| tam_metin | hata | 451.3 | 2069.2 | zaman_asimi |
| derin_arastirma | ok | 5.0 | 100.6 |  |
| grafik | ok | 5.0 | 100.6 |  |
| kuresel_kesif | ok | 5.0 | 100.6 |  |
| kaynak_kesfi | ok | 5.0 | 100.6 |  |
| haber_zinciri | durduruldu | 415.5 | 156.6 | bellek |
| tob_belge | durduruldu | 420.5 | 100.6 | bellek |
| bilim | ok | 5.0 | 100.6 |  |
| tob_erisim | ok | 5.0 | 100.6 |  |
| arsiv | ok | 5.0 | 100.6 |  |
| tam_metin | ok | 305.3 | 1987.9 |  |
| kuyruk_kesfi | durduruldu | 230.2 | 100.6 | bellek |
| haber_zinciri | durduruldu | 395.4 | 156.1 | bellek |
| tob_belge | durduruldu | 400.4 | 100.6 | bellek |
| bilim | ok | 5.0 | 100.6 |  |
| tob_erisim | ok | 5.0 | 100.6 |  |
| kuyruk_uret | ok | 5.0 | 100.6 |  |
| tam_metin | ok | 265.2 | 1987.8 |  |
| turkiye_arama | ok | 15.0 | 110.4 |  |
| haber_zinciri | durduruldu | 390.5 | 159.8 | bellek |
| kuyruk_kesfi | durduruldu | 400.5 | 100.6 | bellek |
| tob_belge | durduruldu | 395.5 | 100.6 | bellek |
| tob_erisim | ok | 5.0 | 100.6 |  |
| grafik | ok | 5.0 | 100.6 |  |
| tam_metin | ok | 330.3 | 1981.2 |  |
| bilim | ok | 5.0 | 100.6 |  |
| onarim_kesfi | ok | 5.0 | 100.6 |  |
| kuyruk_kesfi | ok | 530.6 | 100.6 |  |
| haber_zinciri | ok | 490.5 | 219.3 |  |
| tob_belge | ok | 605.7 | 2088.7 |  |
| tob_erisim | ok | 5.0 | 100.6 |  |
| kuyruk_uret | ok | 5.0 | 100.6 |  |
| tam_metin | hata | 450.4 | 2162.2 | zaman_asimi |
| bilim | ok | 10.0 | 137.0 |  |
| uyari | ok | 5.0 | 120.8 |  |
| turkiye_arama | ok | 15.0 | 110.3 |  |
| tob_belge | ok | 5.0 | 100.6 |  |
| tob_erisim | ok | 5.0 | 100.6 |  |
