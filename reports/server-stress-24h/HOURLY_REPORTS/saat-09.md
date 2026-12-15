# Saat 09 (2026-12-14T21:27:19Z – 2026-12-14T22:27:19Z UTC)

1. **Kapasite:** CPU ort. %16.9 (en çok %80.0, p95 %72.4); RAM ort. %26.1 (en çok %65.5); ölçüm 60 dakika.
2. **Çalışan motorlar (21/23, en az bir görevi başarıyla bitiren):** arge_proje, arsivleme, bilgi_dogrulama, bilim_tablo, bilimsel, cok_dilli, dunya_kaynak, ekonomik_hesap, gorev_yonetimi, grafik_veri, hayvancilik, iklim, kalici_hafiza, ortak_ogrenme, pdf_belge, tarim_istatistik, toprak_sulama, turkiye_kaynak, turkiye_uyarlama, uretim_maliyeti, yem_besleme
3. **Tamamlanan görev:** 45 başarılı, 3 hatalı, 4 durdurulan.
4. **Yeni doğrulanmış bilgi:** ölçülmedi. Test veritabanı satır artışı (doğrulama durumu ayrı): 54.
5. **Hata:** 3; sınıflar: diger 3
6. **Başarısız kaynak/görev:** agtech
7. **Yapay zekâ:** sıra deepseek → groq → openrouter; deepseek 5 çağrı (5 başarılı), groq 0 çağrı (0 başarılı), openrouter 0 çağrı (0 başarılı); DeepSeek bakiyesi: 11.98 USD; test biriminde DeepSeek günlük sınır ve 2 USD tabanı kaldırıldı (editör 16.03), otomatik yükleme yok
8. **Bilgi hazinesi büyümesi (test veritabanı):** {"intake_sightings": 15, "intake_versions": 15, "knowledge_entries": 22, "source_yield": 2}
9. **Öğrenme:** öğrenme motoruna bağlı 8 görev (8 başarılı); deneyim belleği kuyrukta (görev günlüğü).
10. **Darboğaz:** bellek baskısı 9 dakika; ortalama 1.6 görev kilit/kapasite bekledi; en uzun görevler: kuyruk_kesfi 595.4 sn, kuyruk_kesfi 455.3 sn, haber_zinciri 385.2 sn
11. **Sonraki saat:** aşama 'hayvancilik_yem_maliyet'; askıdaki görevler: agtech

## Olaylar

- 2026-12-14T21:27:22Z aşama: hayvancilik_yem_maliyet
- 2026-12-14T21:42:39Z agtech 3 kez üst üste başarısız (diger); bu aşama boyunca askıda
- 2026-12-14T22:10:00Z bellek baskısı: tuik_sdmx durduruldu, 5 dk sonra yeniden denenecek
- 2026-12-14T22:10:30Z bellek baskısı: tob_belge durduruldu, 5 dk sonra yeniden denenecek
- 2026-12-14T22:20:15Z bellek baskısı: tuik_sdmx durduruldu, 5 dk sonra yeniden denenecek
- 2026-12-14T22:20:45Z bellek baskısı: tob_belge durduruldu, 5 dk sonra yeniden denenecek

## Görevler

| Görev | Durum | Süre (sn) | Tepe RSS (MB) | Hata |
|---|---|---|---|---|
| agtech | hata | 5.6 | 100.6 | diger |
| iklim | ok | 15.0 | 100.6 |  |
| grafik | ok | 5.0 | 100.6 |  |
| onarim_adaylari | ok | 5.0 | 100.6 |  |
| toprak_sulama | ok | 10.0 | 100.6 |  |
| maliyet_hesap | ok | 20.0 | 100.6 |  |
| kuresel_kesif | ok | 5.0 | 100.6 |  |
| yem | ok | 5.0 | 100.6 |  |
| kaynak_kesfi | ok | 5.0 | 100.6 |  |
| agtech | hata | 5.0 | 100.6 | diger |
| tam_metin | ok | 110.1 | 100.6 |  |
| acik_veri | ok | 5.0 | 100.6 |  |
| tob_belge | ok | 5.0 | 100.6 |  |
| tob_erisim | ok | 5.0 | 100.6 |  |
| bilim | ok | 10.0 | 133.7 |  |
| tam_metin | ok | 120.1 | 100.6 |  |
| agtech | hata | 5.0 | 100.6 | diger |
| agris | ok | 5.0 | 100.6 |  |
| borsa | ok | 5.0 | 100.6 |  |
| ekonomi | ok | 5.0 | 113.0 |  |
| kuyruk_kesfi | ok | 595.4 | 100.6 |  |
| tob_belge | ok | 5.0 | 100.6 |  |
| tob_erisim | ok | 5.0 | 100.6 |  |
| tam_metin | ok | 110.1 | 100.6 |  |
| bilim | ok | 10.0 | 134.0 |  |
| kuyruk_uret | ok | 5.0 | 100.6 |  |
| haber_zinciri | ok | 385.2 | 202.8 |  |
| hayvancilik | ok | 10.0 | 258.3 |  |
| tam_metin | ok | 5.0 | 100.6 |  |
| tob_belge | ok | 5.0 | 100.6 |  |
| tob_erisim | ok | 35.0 | 100.6 |  |
| uyari | ok | 5.0 | 120.5 |  |
| turkiye_arama | ok | 15.0 | 109.7 |  |
| bilim | ok | 10.0 | 134.9 |  |
| grafik | ok | 5.0 | 100.6 |  |
| tam_metin | ok | 10.0 | 100.6 |  |
| arsiv | ok | 5.0 | 100.6 |  |
| tam_metin | ok | 10.0 | 100.6 |  |
| kuyruk_kesfi | ok | 455.3 | 100.6 |  |
| bilim | ok | 10.0 | 134.8 |  |
| tuik_sdmx | durduruldu | 345.3 | 592.4 | bellek |
| tob_belge | durduruldu | 300.3 | 100.6 | bellek |
| derin_arastirma | ok | 40.0 | 100.6 |  |
| tob_erisim | ok | 5.0 | 100.6 |  |
| tam_metin | ok | 10.0 | 100.6 |  |
| bilim | ok | 10.0 | 135.4 |  |
| kuyruk_uret | ok | 5.0 | 100.6 |  |
| tuik_sdmx | durduruldu | 315.3 | 592.4 | bellek |
| tob_belge | durduruldu | 315.3 | 100.6 | bellek |
| tam_metin | ok | 20.0 | 100.6 |  |
| tob_erisim | ok | 5.0 | 100.6 |  |
| piyasa | ok | 5.0 | 100.6 |  |
