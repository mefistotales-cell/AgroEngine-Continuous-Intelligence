# Regresyon testleri

Sınav sırasında bulunan hatalar ayrı test dalında (`ai/research/agroengine-benchmark-100`) düzeltildi. Her düzeltmeye bir test eklendi; hiçbir test silinmedi ya da gevşetilmedi.

| Commit | Düzeltme | Test |
|---|---|---|
| 54ab256 | Birim tanıma: Unicode eksi (t ha−1), önde yüzde (%12,5), ppb, µg | `tests/test_arastirma_dersleri.py::test_birim_unicode_eksi_onde_yuzde_ve_ppb` |
| a0a5538 | Retry-After HTTP tarihi; host başına 429 devre kesicisi (2 ardışık 429 → 900 s) | `tests/test_multilingual_pilot.py::test_retry_after_http_tarihi_ve_devre_kesici` |
| 938a579 | Kuyruk keşfi: en uzun görev kalan bütçeye sığmıyorsa yeni görev alma (main'e #447 ile girdi) | `tests/test_cozum_kesfi.py::test_kuyruk_en_uzun_gorev_kalan_butceye_sigmazsa_yeni_gorev_almaz` |
| 7722b02 | Başlığı derleme/meta-analiz olan yayın saha denemesi sayılmaz | `tests/test_global_cozumler20.py::test_basligi_derleme_olan_yayin_saha_denemesi_sayilmaz` |
| 9c1fc25 | Özet cümlelerinde HTML varlık/etiket çözümü | `tests/test_cozum_kesfi.py::test_ozetteki_html_kalintisi_cumlelere_tasinmaz` |

## Tam takım

- `pytest`: **1814 passed**, 1 uyarı (269,9 s).
- `ruff check app tests scripts`: All checks passed.

## Yeniden sınav

Düzeltilmiş kodla aynı 20 görev (41–60) yeniden koşuldu (2. tur):

| | 1. tur | 2. tur |
|---|---|---|
| ilgili | 606 | 592 |
| bulgu | 32 | 33 |
| D06 atlama | 5 | 0 |

Bulgu sayısı değişmedi: düzeltmeler hata giderdi, hedef (≥150) açığını kapatmadı.

## Düzeltilmeyen (açık) hatalar

Bkz. `HATA_VE_KOK_NEDENLER.md`:
- Ön baskı/dergi mükerrerleri
- F görevlerinde ülke süzgeci yok
- Başarısız erişim hafızası yok
- tob_belge tablo başlığı birimleri
- Europe PMC ilgili telemetrisi
- Kuyruk yalnız `tr`
- K1/K2 duyarlılık gerilemesi
