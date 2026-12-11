# TÜİK SDMX Web Servisi

Kişisel API anahtarı (TÜİK Veri Portalı'nda SMS doğrulamasıyla üretilir) GitHub secret olarak durur. Secret adı olarak sırayla şunlara bakılır: `TUIK_API_KEY`, `TUIK_SDMX_API_KEY`, `TUIK_KEY`, `TUIK_API`. Anahtar `giris.tuik.gov.tr` adresinden kısa ömürlü erişim belirtecine çevrilir, veri `nsiws.tuik.gov.tr/rest` üzerinden çekilir. Anahtar, belirteç ve sunucu yanıt gövdesi hiçbir yere yazdırılmaz.

## İş akışları

| Dosya | Ne zaman | Çıktı |
|---|---|---|
| `tuik-sdmx-indir.yml` | Elle | Actions ZIP (90 gün) |
| `tuik-sdmx-aylik.yml` | Her ayın 6'sı 06.17 TSİ ve elle | Actions ZIP ve `veri-tuik-sdmx` Release eki: `tuik_sdmx_YYYY-AA.zip` ve manifesti (kalıcı) |

İkisi de main ve data dallarına yazmaz.

## İlk koşu (11 Aralık 2026) ve düzeltmeler

- 547 veri seti listelendi. Anahtar çalıştı.
- Erişim belirteci yaklaşık 5 dakikada doldu, sonraki 12 istek 401 aldı (süt ürünleri, üretici fiyatları, girdi fiyat endeksi, traktör, biçerdöver). Düzeltme: belirteç 3 dakikada bir ve her 401'de yenilenir, istek bir kez tekrarlanır.
- Ad sözcüğüyle seçim motorlu taşıt ve konut fiyat setlerini aldı, hayvan sayılarını kaçırdı. Düzeltme: istenen setler kimlikle `config/tuik_sdmx_setleri.json` dosyasında. Keşif yalnız kimlikteki sözcükle yapılır, dışlanan sözcükler (MOTORLU, TASIT, HUFE…) atılır.
- Son 8 yanıt 1.214 baytlık eş boyutlu gövdelerdi. Düzeltme: HTML ya da virgülsüz ilk satır `gecersiz_yanit`, yalnız başlık satırı `bos` sayılır; ikisi de indirilmiş sayılmaz.
- Tam liste her koşuda `dataflows.csv` dosyasına ve koşu kaydına (`LISTE kimlik | ad`) yazılır.

## Kimliği henüz bulunmayan tablolar

Bunlar ilk aylık koşunun listesinden bulunup ayara eklenecek. O zamana kadar keşifle aranır:
- 1: hayvan sayıları
- 6: tarım alanları
- 8: yem bitkileri ve bitkisel üretim
- 9: il bazında üretici fiyatı

5. tablo (girdi fiyatları) için TÜİK endeks yayımlar; TL/birim fiyat bu servisten gelmez.

## Aylık üretici fiyatları (11 Aralık 2026)

`scripts/tuik_uretici_fiyat.py`, `tuik-sdmx-aylik` çalışmasının ZIP'indeki `DF_TARIM_URUNLERI_UFE_MADDE_FIYAT_V2` dosyasını `datasets/pazar/tuik_uretici_fiyat_aylik.csv` biçimine çevirir.
- Girdi: `veri-tuik-sdmx` Release ekindeki `tuik_sdmx_2026-12.zip`.
- Dosyanın SHA-256'sı manifestle karşılaştırılır; uyuşmazsa çalışma durur.
- Künye `tuik_uretici_fiyat_manifest.json` dosyasındadır.

```
python scripts/tuik_uretici_fiyat.py --zip tuik_sdmx_2026-12.zip --manifest tuik_sdmx_2026-12_manifest.json
```

**Ne olduğu.** Türkiye geneli aylık ortalama üretici fiyatıdır. Tarım-ÜFE'nin madde fiyatıdır; il fiyatı ya da borsa işlem fiyatı değildir.
- 101 madde, 2.746 satır, dönem 2024-01 – 2026-10.
- İstek 2019'dan başlıyor, ancak akışın (V2) ilk gözlemi 2024-01.
- Endeks ve değişim satırları alınmaz.

**Kurallar.**
- Birim tablodaki gibi korunur: TL/kg, TL/baş (canlı hayvan), TL/adet (yumurta), TL/m³ ve TL/ster ayrı kalır.
- Boş gözlem ve sezon dışı ay yazılmaz; sıfır fiyat üretilmez.
- Aynı madde ve dönem iki kez gelirse çalışma durur.
- Ürün anahtarı yalnız MEDAS ürün anahtarıyla bire bir örtüşen 29 maddeye verilir. Boş kalanlar ve nedenleri:
  - buğday: TÜİK maddesi durum buğdayını içerir, MEDAS `wheat` içermez;
  - ayçiçeği: yağlık ve çerezlik ayrımı yok;
  - mercimek (iki çeşit) ve biber (üç çeşit): ağırlık olmadan birleştirilmez.

**Lisans ve birim çarpanı.**
- Bu akışta gizlilik (`GIZLILIK`) alanı boş. Kullanım koşulu ayrıca doğrulanmadı: `kanit_gerekli`.
- Siteye yayın kapalıdır.
- Birim çarpanı alanı da boştur.

**Seçilmiş son değerler** (ölçülmüş; aynı ayın bir yıl önceki değeriyle):

| Ürün | Son dönem | TL/kg | Bir yıl önce | Ay sayısı |
|---|---|---|---|---|
| Mısır | 2026-10 | 14,45 | 11,04 | 34 |
| Pamuk (kütlü) | 2026-10 | 36,92 | 28,28 | 34 |
| Çiğ inek sütü | 2026-10 | 25,83 | 17,77 | 34 |
| Domates | 2026-10 | 19,85 | 17,36 | 34 |
| Portakal | 2026-04 | 17,94 | 19,12 | 16 |
| Mandalina | 2026-10 | 8,05 | 13,10 | 13 |
| Limon | 2026-10 | 9,57 | 30,76 | 19 |

Narenciyede ekim ayı sezon başıdır; bu ay sayısı az ve oynaktır. Yıllık karşılaştırma için sezon ortalaması kullanılmalıdır. Portakalın son kaydı 2026-04'tür: sezon dışı aylar boştur, sıfır değildir.
