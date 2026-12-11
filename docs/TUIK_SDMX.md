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
