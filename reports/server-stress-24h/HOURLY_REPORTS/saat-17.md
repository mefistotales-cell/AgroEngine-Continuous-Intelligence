# Saat 17 (2026-12-15T05:27:19Z – 2026-12-15T06:27:19Z UTC)

1. **Kapasite:** CPU ort. %26.8 (en çok %87.0, p95 %77.2); RAM ort. %30.3 (en çok %62.8); ölçüm 60 dakika.
2. **Çalışan motorlar (21/23, en az bir görevi başarıyla bitiren):** arge_proje, arsivleme, bilgi_dogrulama, bilim_tablo, bilimsel, cok_dilli, dunya_kaynak, ekonomik_hesap, gorev_yonetimi, grafik_veri, hayvancilik, iklim, kalici_hafiza, ortak_ogrenme, pdf_belge, tarim_istatistik, toprak_sulama, turkiye_kaynak, turkiye_uyarlama, uretim_maliyeti, yem_besleme
3. **Tamamlanan görev:** 44 başarılı, 3 hatalı, 2 durdurulan.
4. **Yeni doğrulanmış bilgi:** ölçülmedi. Test veritabanı satır artışı (doğrulama durumu ayrı): 83.
5. **Hata:** 3; sınıflar: diger 3
6. **Başarısız kaynak/görev:** agtech
7. **Yapay zekâ:** sıra deepseek → groq → openrouter; deepseek 5 çağrı (5 başarılı), groq 0 çağrı (0 başarılı), openrouter 0 çağrı (0 başarılı); DeepSeek bakiyesi: 11.97 USD; test biriminde DeepSeek günlük sınır ve 2 USD tabanı kaldırıldı (editör 16.03), otomatik yükleme yok
8. **Bilgi hazinesi büyümesi (test veritabanı):** {"analysis_queue": 1, "intake_sightings": 27, "intake_versions": 23, "knowledge_entries": 30, "source_yield": 2}
9. **Öğrenme:** öğrenme motoruna bağlı 8 görev (7 başarılı); deneyim belleği kuyrukta (görev günlüğü).
10. **Darboğaz:** bellek baskısı 7 dakika; ortalama 1.5 görev kilit/kapasite bekledi; en uzun görevler: kuyruk_kesfi 695.7 sn, haber_zinciri 515.5 sn, kuyruk_kesfi 485.5 sn
11. **Sonraki saat:** aşama 'yogun_arastirma_ogrenme'; askıdaki görevler: agtech

## Olaylar

- 2026-12-15T05:27:19Z aşama: yogun_arastirma_ogrenme
- 2026-12-15T05:42:36Z agtech 3 kez üst üste başarısız (diger); bu aşama boyunca askıda
- 2026-12-15T06:22:03Z bellek baskısı: kuyruk_kesfi durduruldu, 5 dk sonra yeniden denenecek
- 2026-12-15T06:22:08Z bellek baskısı: tob_belge durduruldu, 5 dk sonra yeniden denenecek

## Görevler

| Görev | Durum | Süre (sn) | Tepe RSS (MB) | Hata |
|---|---|---|---|---|
| agtech | hata | 5.7 | 100.6 | diger |
| iklim | ok | 15.0 | 100.6 |  |
| grafik | ok | 5.0 | 100.6 |  |
| toprak_sulama | ok | 10.0 | 100.6 |  |
| onarim_adaylari | ok | 5.0 | 100.6 |  |
| yem | ok | 5.0 | 100.6 |  |
| maliyet_hesap | ok | 25.0 | 100.6 |  |
| kuresel_kesif | ok | 5.0 | 100.6 |  |
| agtech | hata | 5.0 | 100.6 | diger |
| kaynak_kesfi | ok | 5.0 | 100.6 |  |
| tam_metin | ok | 360.4 | 2124.5 |  |
| bilim | ok | 10.0 | 136.8 |  |
| acik_veri | ok | 5.0 | 100.6 |  |
| tob_belge | ok | 5.0 | 100.6 |  |
| tob_erisim | ok | 5.0 | 100.6 |  |
| arsiv | ok | 5.0 | 100.6 |  |
| kuyruk_kesfi | ok | 695.7 | 100.6 |  |
| agtech | hata | 5.0 | 100.6 | diger |
| tob_erisim | ok | 5.0 | 100.6 |  |
| tam_metin | ok | 450.5 | 2054.7 |  |
| tob_belge | ok | 5.0 | 100.6 |  |
| bilim | ok | 10.0 | 136.7 |  |
| kuyruk_uret | ok | 5.0 | 100.6 |  |
| ekonomi | ok | 5.0 | 113.7 |  |
| tob_erisim | ok | 5.0 | 100.6 |  |
| tam_metin | ok | 400.4 | 2045.8 |  |
| tob_belge | ok | 5.0 | 100.6 |  |
| turkiye_arama | ok | 15.0 | 110.5 |  |
| bilim | ok | 10.0 | 137.2 |  |
| hayvancilik | ok | 10.0 | 259.1 |  |
| grafik | ok | 5.0 | 100.6 |  |
| kuyruk_kesfi | ok | 485.5 | 100.6 |  |
| tob_erisim | ok | 5.0 | 100.6 |  |
| haber_zinciri | ok | 515.5 | 213.2 |  |
| tam_metin | ok | 40.0 | 100.6 |  |
| tob_belge | ok | 5.0 | 100.6 |  |
| bilim | ok | 10.0 | 135.9 |  |
| tam_metin | ok | 30.0 | 100.6 |  |
| tob_erisim | ok | 5.0 | 100.6 |  |
| bilim | ok | 10.0 | 136.2 |  |
| kuyruk_kesfi | durduruldu | 185.2 | 100.6 | bellek |
| tob_belge | durduruldu | 190.2 | 100.6 | bellek |
| kuyruk_uret | ok | 5.0 | 100.6 |  |
| tam_metin | ok | 20.0 | 100.6 |  |
| agris | ok | 5.0 | 100.6 |  |
| borsa | ok | 5.0 | 100.6 |  |
| uyari | ok | 5.0 | 120.9 |  |
| piyasa | ok | 5.0 | 100.6 |  |
| tob_erisim | ok | 25.0 | 100.6 |  |
