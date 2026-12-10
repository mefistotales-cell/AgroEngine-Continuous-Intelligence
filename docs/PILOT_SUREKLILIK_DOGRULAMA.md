# Kesintisiz pilot ve yedekleme doğrulaması (10 Aralık 2026, 17.00–17.30 TSİ)

Kaynaklar şunlardır: GitHub Actions çalışma kayıtları (main), `data` dalı `archive/` içeriği ve `archive/server-status.json`. Ayrıca yedek çalışması 48529183013'ün günlüğü okundu. Hiçbir şey `data` dalına yazılmadı, sunucuya bağlanılmadı, iş akışı dosyası değiştirilmedi.

## Özet

| Bileşen | Durum | Kanıt |
|---|---|---|
| Sunucu çalışması | sağlıklı | `server-status.json`: son 3 çalışma `ok`, 1155 haber öğesi, 70,5 GB boş disk, 3,0 GB boş bellek |
| Sunucu eşitlemesi (`server-sync`) | sağlıklı | 9 Aralık 09.00'dan bu yana main üzerinde 15 çalışmanın 15'i başarılı; `data` başı "Server sync 48571223088" (10 Aralık 14.49 UTC) |
| Kaynak okuma (`source-intake`) | **bozuk; bu PR onarır** | 9 Aralık 18.42'den beri 12 çalışmanın 11'i `intake / pytest` adımında düştü, 1'i iptal edildi. `persist-memory` atlandı. Bekçi 25,8 saattir başarılı çalışma görmüyor ve çalışmayı her seferinde yeniden tetikliyor ("kicked"). |
| Bağımsız şifreli yedek (`backup`) | çalışıyor; **kapsamı eksik** | 10 Aralık 10.50: paket hazırlama, yayın ve geri yükleme adımlarının hepsi başarılı. `sha256sum -c` OK; paket şifreli (gzip okuyamıyor); 25 tablonun satır sayıları manifestle aynı (`problems: []`) |
| Bekçi (watchdog) | çalışıyor | `github_schedule.status: gecikme`; gecikmeleri görüp tetikliyor |

## Bulgu 1: kaynak okuma testte düşüyor (onarıldı)

- **Neden:** `intake` işi yalnız `requirements.txt` paketlerini kurar ve `jsonschema` bu listede yoktur. İki test bu paketi doğrudan içe aktarıyor:
  - `tests/test_hayvancilik.py`
  - `tests/test_mgm_istasyon.py`
- **Kanıt:** çalışma 48571217976 ("2 failed, 1079 passed"); çalışma 48377013692'de ilk düşüş ("1 failed").
- **Etki:** kaynak okuma çıktıları 9 Aralık 12.41'den (son başarılı çalışma 48304202076) bu yana `data` dalındaki araştırma hafızasına yazılmadı. Sunucu tarafındaki haber toplama sürdü; sunucu eşitlemesi de hazineye yazmaya devam etti.
- **Onarım:** iki test öteki şema testleri gibi `pytest.importorskip` kullanıyor.
- **Doğrulama:** yalnız `requirements.txt` ve pytest kurulu temiz bir ortamda tam paket çalıştırıldı: 1112 geçti, 7 atlandı.
- **Birleştirmeden sonra:** ilk main çalışmasının yeşil olduğu ve `persist-memory` adımının koştuğu ayrıca doğrulanmalıdır.

## Bulgu 2: bağımsız yedek iki veritabanını kapsamıyor (öneri; iş akışı dondurulmuş)

`data` dalı `archive/` içeriği:

| Dosya | Boyut | Şifreli yedekte |
|---|---|---|
| `research.duckdb` | 81,8 MB | var |
| `tuik.duckdb` | 35,1 MB | **yok** |
| `consistency.duckdb` | 37,5 MB | **yok** |
| `gaps-registry.json` | 0,4 MB | var |

`backup.yml` yalnız `research.duckdb` ve `gaps-registry.json` dosyalarını kopyalıyor. Oysa `scripts/backup_verify.py` öteki iki veritabanını da sayacak şekilde yazılmış (`EXTRA_DBS`), ama dosya pakete girmediği için denetlenmiyor (`"databases": {}`).

Bu iki veritabanının şu an tek kopyası `data` dalının git geçmişidir. Dal korunduğu sürece veri kaybı yoktur, ancak bağımsız (dal dışı) kopya da yoktur.

Önerilen değişiklik 14 Aralık 13.50'den sonra ve editör onayıyla uygulanmalıdır:

```diff
--- a/.github/workflows/backup.yml
+++ b/.github/workflows/backup.yml
@@
           mkdir -p backup
           cp data-branch/archive/research.duckdb backup/
+          for f in tuik.duckdb consistency.duckdb; do
+            if [ -f "data-branch/archive/$f" ]; then cp "data-branch/archive/$f" backup/; fi
+          done
           if [ -f data-branch/archive/gaps-registry.json ]; then cp data-branch/archive/gaps-registry.json backup/; fi
```

Paket büyüklüğüne etkisi: şifreli paket bugün 18,2 MB. İki veritabanı sıkıştırılınca birkaç on MB eklenir. Bu, GitHub sürüm dosyası sınırının (2 GB) çok altındadır.

## Bulgu 3: `research.duckdb` 90 MB sınırına yaklaşıyor

Dosya 81,8 MB, yani sınırın %91'i. `consistency.shrink_if_large` sıkıştırmayı yapıyor ve dosya sınırın altında kalıyor. Parquet geçişinin 2. adımı (`docs/ARSIV_DEPOLAMA.md`, 14 Aralık sonrası) bu baskıyı kaldırır. Sınır değiştirilmedi.

## Bulgu 4: GitHub zamanlaması gecikiyor (bilinen)

Bekçi üç iş akışını da "gecikme" olarak görüp elle tetikliyor. Bu durum 9 Aralık belgesindeki (`docs/PILOT_GERI_YUKLEME_SINAMASI.md`) gözlemle aynıdır ve kod değişikliği gerektirmez.
