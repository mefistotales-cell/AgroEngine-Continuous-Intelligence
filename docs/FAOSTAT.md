# FAOSTAT toplu veri (11 Aralık 2026)

`.github/workflows/faostat-toplu.yml` her pazartesi 07.23 TSİ'de ve elle çalışır (editör kararı 11 Aralık 2026; önce ayın 12'si). FAOSTAT'ın herkese açık toplu dosyalarını (`bulks-faostat.fao.org`, anahtarsız) indirir. Dosya adları FAOSTAT'ın kendi listesinden (`datasets_E.json`) okunur.

| Kod | İçerik | Bizde ne işe yarar |
|---|---|---|
| QCL | Üretim, ekili ve hasat alanı, verim, hayvan sayıları, hayvansal ürünler | TÜİK SDMX'te olmayan hayvan sayıları için ikinci tablo; ülke karşılaştırması |
| PP | Üretici fiyatları (yerel para ve ABD doları) | Türkiye fiyatını rakip ülkelerle karşılaştırma |
| RL | Arazi kullanımı: tarım alanı, ekilebilir alan, sulanan alan | SDMX'te olmayan tarım alanı tablosuna ulusal düzeyde karşılık |
| RFN | Besin maddesine göre gübre (N, P₂O₅, K₂O): kullanım, üretim, ticaret | Gübre yoğunluğu, maliyet motoru |
| RP | Tarım ilacı kullanımı | Girdi yoğunluğu karşılaştırması |

- **Ülkeler (M49):** Türkiye 792 ve karşılaştırma için Yunanistan, İspanya, İtalya, Mısır, İran, Bulgaristan, Fas, Özbekistan, Ukrayna, Rusya. Her veri seti için bu ülkelerin satırları `faostat_<kod>_tr_karsilastirma.csv.gz` dosyasına ayıklanır. Ham ZIP de saklanır.
- **Çıktı:** `veri-faostat` Release eki; aynı adlı ek her ay yenilenir. Manifest kaynak adresini, FAOSTAT güncelleme tarihini ve SHA-256'yı verir.
- **Kaynak bağımsızlığı:** FAOSTAT'ın Türkiye verisi büyük ölçüde TÜİK kökenlidir; bayrak sütununa bakılır. Bağımsız ikinci kaynak sayılmaz; aktarım tutarlılığı ve ülke karşılaştırması için kullanılır (`app/official_tables.py`, `app/hayvancilik.py`).
- **Lisans:** FAO, CC BY-NC-SA 3.0 IGO. Kaynak gösterilir.

`FAOSTAT/faostat-api` deposu FAO'nun sunucu tarafı Java kodudur (son değişiklik 2016, GPL-2). Veri ya da istemci içermediği için kullanılmadı.
