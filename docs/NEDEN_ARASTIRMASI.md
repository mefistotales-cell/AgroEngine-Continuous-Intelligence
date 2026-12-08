# Neden araştırması

Sıçrama gruplarının kaynaklı açıklaması. Plan ve bağlayıcı kararlar: `docs/NEDEN_PLANI.md` (bölüm 9). Sıralama girdisi: `docs/neden/55_yaygin_gruplar_siralama.csv` (55 grup). Bu belge yapılan dilimi anlatır. Yapay zekâ neden yazmaz. Kaynak yoksa cümle "neden bilinmiyor" olur. `publish_enabled` kapalı kalır.

## N1 — kaynak kataloğu

`config/cause_sources.json` planın 3. bölümündeki kaynakları tutar. Şema: `config/schemas/cause_sources.schema.json`. Doğrulama: `app/cause_sources.py`.

Her satırda kimlik, ad, https adres (yoksa `null`), kategori (`iklim`, `ekonomi`, `bilimsel`, `veri_tanim`), biçim, yıl kapsamı, il düzeyi, lisans notu, yayıncı, köken, güven tavanı ve kullanım vardır. Katalog alıntı, neden cümlesi ve ölçüm taşımaz. Lisans şartı bu dilimde okunmadı; alan `doğrulanmadı`dır. Okununca değer `okundu: ` ile başlar.

Güven tavanı, o kaydın yalnız başına çıkabileceği en yüksek düzeydir. Başarılan güven değildir.

| Durum | Tavan |
|---|---|
| Hesap yok, kullanılmaz, adres yok, gönderilmez | G0 |
| Haber, ikincil kaynak veya belirli belge olmayan kapı | G1 |
| Tek birincil belge | G2 |

"Açıklandı" yalnız G3 (iki köken-bağımsız birincil kaynak) veya G4 (editör onayı) sayılır. G3 bu dilimde üretilmez. `origins_differ` iki köken kimliğinin ayrı olup olmadığına bakar; alıntı ve eşleşme yokken True, neden kuruldu demek değildir. `dogrulanmadi` köken çifte girmez. `same_origin_as` ile bağlanan kökler ayrı sayılmaz.

Köken notları (ihtiyat, `config/source_provenance.json` ile aynı çizgi):

- Bakanlık bitkisel üretim bülteni, TEPGE ürün raporu ve FAOSTAT Türkiye üretim sayısı: köken `tuik`.
- TMO söyleşisi: köken `tmo` (yayıncı dergi).
- MGM yayınları: `mgm`. NASA POWER: `nasa`.
- Open-Meteo: `open-meteo`, `ecmwf` ile bağlı, kullanılmaz.
- Şûra belgesi, GTB raporu, DergiPark kapısı ve EDO: tablo veya makale kökeni okunmadı (`dogrulanmadi`).

İklim özeti (sonraki toplama) yalnız `mgm` ve `nasa` satırlarındadır. Copernicus CDS hesabı açılmaz; `cds.climate.copernicus.eu` yoklanmaz. `data.tuik.gov.tr` ve `veriportali.tuik.gov.tr` katalogda adres olarak durmaz. TÜİK yöntem sorusu gönderilmez.

Veri/tanım değişikliği her grupta aday olarak kalır (`data_definition_always_candidate`). Katalog bunu bir kural olarak kilitler; henüz bir gruba neden diye yazmaz.

## Erişim sınaması

CI ve testler ağa çıkmaz. Erişim, elle çalıştırılır:

```bash
python -m app.cause_sources validate
python -m app.cause_sources check-access --timeout 20
python -m app.cause_sources check-access --id nasa-power
```

Komut robots.txt kapısından geçer, TLS doğrulamasını kapatmaz, gövdenin ilk 512 baytından fazlasını okumaz ve gövdeyi yazmaz. Ulaşılamayan adres komutu düşürmez; satır `erişilemedi` olur. `probe: false` olan satıra (hesap yok, kullanılmaz, adres yok, gönderilmez) istek gitmez. Sonuçlar: `erişildi`, `erişilemedi`, `robots yasak`, `giriş veya yasak`, `yönlendi`, `http`, `yoklanmaz`.

`access_note` alanındaki 2026-12-08 kayıtları plan taramasının notudur. Bu komut çalışmadan o not yenilenmez.

## Bu dilimde olmayanlar

Hazine tablosu, kanıt alıntısı, iklim özeti indirmesi, aday arama, `neden-incelemesi` issue'su ve `neden-arastirmasi` iş akışı yok. server-sync bu kataloğu çalıştırmaz. `#170` değişmez.
