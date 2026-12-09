# Su ve toprak katmanı

Devir talimatı d.5: iklim katmanının devamı. Su ve toprak göstergeleri iklimle aynı kayıt tanımıyla sayılır (`docs/KAYIT_TANIMI.md`). Bu katman **nedensellik kanıtıdır**: üretimi ölçmez, katı G3 adayı ya da ikinci kaynak (K1) değildir (`config/su_toprak.json` `kanit_rolu`, şema bunu kilitler).

## Durum (9 Aralık 2026)

- Denetim ve sayım kodu hazır: `app/su_toprak.py`. Veri **henüz depoda yok**; çekimi Grok yapıyor (`ai/grok/su-toprak-veri`).
- Kaynaklar: TÜİK (su ve sulama tabloları), FAO AQUASTAT (ülke düzeyi), ISRIC SoilGrids (toprak haritası). Lisans ve robots bilgisi `config/su_toprak.json` ve `config/source_inventory.json` içinde.

## Editör kararları

- **AQUASTAT:** ticari kullanım olmayacak; CC BY-NC-SA 4.0 ile kullanılabilir. Türetilip yayımlanan her şey aynı lisansı ve FAO atfını taşır (9 Aralık 2026, 14.06).
- **Yöntem:** tek hücre ve il ortalaması yan yana tutulur (9 Aralık 2026, 14.08).

## Dosya düzeni (`datasets/su_toprak/`)

- Özet tablolar `.csv.gz`, uzun biçim; her satır bir il × dönem × gösterge × yöntem değeri.
- `manifest.json`: `dosyalar` listesi; her dosya için `dosya`, `kaynak_id`, `erisim_tarihi`, `lisans`, `robots`, `sha256`.
- Ham raster, GeoTIFF, zip ve büyük il sınırı dosyaları depoya girmez; SHA-256'ları manifestte durur.

Sütunlar: `il`, `yil`, `ay` (aylık veride), `gosterge`, `deger`, `birim`, `kaynak_id`, `kaynak_turu`, `yontem`, `erisim_tarihi`, `ham_dosya`, `sha256`, `lisans`.

- `il`: MEDAS yazımı (`datasets/official/medas_il.csv.gz`); ülke düzeyi veride `Türkiye`.
- `yil`: dört hane; zamana bağlı olmayan toprak haritasında `sabit`. Toprak derinliği gösterge adına girer (ör. `kil_0_5cm_yuzde`).
- `yontem`: `tek_hucre`, `il_ortalamasi` ya da `resmi_tablo` (TÜİK, AQUASTAT tabloları).
- `kaynak_turu` ve `lisans` kaynağın `config/su_toprak.json` kaydıyla aynı olmalı.
- Değer yoksa `deger` boş kalır; tahminle doldurulmaz.

## Sayım

Anahtar: (kaynak, il, `su_toprak`, dönem, gösterge).

- Boş değer ve sorunlu satır kayıt değildir; sorunlu satırlar nedenleriyle raporlanır.
- Aynı anahtar, aynı yöntem, aynı değer: mükerrer. Aynı anahtar, aynı yöntem, farklı değer: çelişkili (iki satır kalır, tek kayıt sayılır, raporda listelenir).
- **Öneri (editör onayı bekliyor):** aynı anahtarın tek hücre ve il ortalaması okumaları aynı ölçünün iki okumasıdır; **tek kayıt** sayılır, yöntem başına sayı ayrıca raporlanır. İkisini ayrı kayıt saymak kayıt sayısını yapay olarak ikiye katlar.
- AQUASTAT'ın Türkiye serileri TÜİK kökenlidir; TÜİK ile bağımsız kaynak sayılmaz.

## Komut

```bash
python -m app.su_toprak denetle                 # datasets/su_toprak/
python -m app.su_toprak denetle <dizin>         # başka dizin (ör. Grok'un dalı)
```

Çıkış kodu: 0 geçti ya da veri yok, 1 sorun var. Rapor JSON: gelen satır, sorunlu satır, boş değer, kayıt, mükerrer oranı, çelişkili kayıtlar, yöntem ve kaynak başına sayı, il kapsamı, manifest sorunları, okunamayan dosyalar.

## Açık işler

- Gerçek veri sınaması (81 il) Grok'un çekimi depoya girince.
- AgERA5 için il ortalaması (iklim katmanı) ayrı PR; il sınırı dosyası (geoBoundaries) gerekir, lisansı doğrulanmadı.
- Kayıtların `app/kayit.py` ve hedef raporuna (`app/target_progress.py`) bağlanması, veri girdikten sonra.
