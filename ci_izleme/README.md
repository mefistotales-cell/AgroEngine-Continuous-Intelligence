# CI test süresi izleme

`Core tests` iş akışındaki `tests` işinin süre günlüğü. Amaç, zaman içinde üç etkeni birbirinden ayırabilmek: runner farklılıkları, test paketindeki gerçek yavaşlama ve CI altyapısındaki dalgalanma.

Bu dizin üretim kodundan, testlerden ve verilerden bağımsızdır. Ana test paketine girmez; `testpaths` tanımlı olmadığı için dosya adları bilerek `test_*` biçiminde değildir.

## Dosyalar

| Dosya | İçerik |
|---|---|
| `ci_test_sureleri.csv` | Her tamamlanmış koşu için bir satır (yalnız eklenir). |
| `zincir_referansi.csv` | Her eklemeden sonra satır sayısı ve son zincir özeti (yalnız eklenir). |
| `sure_gunlugu.py` | `ekle`, `dogrula` ve `analiz` komutları. |
| `oz_denetim.py` | Ağsız öz denetim; geçici kopyada çalışır, gerçek günlüğe dokunmaz. |

## Kullanım

```
python3 ci_izleme/sure_gunlugu.py ekle <commit-sha> [...]
python3 ci_izleme/sure_gunlugu.py dogrula --gecmis [--referans <son zincir özeti>]
python3 ci_izleme/sure_gunlugu.py analiz
python3 ci_izleme/oz_denetim.py
```

`ekle` komutu GitHub'ın herkese açık koşu meta verisini `gh` CLI'nin kendi oturumuyla okur. Kimlik bilgisi dosyaya yazılmaz.

## Kurallar

- **Tamamlanmış koşular:** Yalnız tamamlanmış (`completed`) işler kaydedilir; süren koşu atlanır ve bitince eklenir. Zaman aşımına uğrayan koşu da tamamlanmış sayılır ve `not=zaman_asimi` ile işaretlenir. Bu koşuların süresi analizde tamamlanmış süreye katılmaz.
- **Tekillik:** Anahtar `run_id + deneme`; aynı anahtar ikinci kez yazılmaz.
- **Değiştirilemezlik:**
  - Eski satırı değiştiren ya da silen bir komut yoktur; günlük ve referans dosyası yalnız sona ekleme kipinde açılır.
  - Her satır `zincir = SHA-256(önceki zincir | satır alanları)` değerini taşır.
  - Zincir tek başına yeterli değildir, çünkü bütünü yeniden hesaplanabilir. Bu yüzden ayrıca:
    1. Her referans satırı, günlükteki o satırın zinciriyle eşleşmelidir.
    2. `--gecmis`: git geçmişindeki her sürüm, bugünkü dosyanın birebir öneki olmalıdır. Main'de force-push kural setiyle engellidir.
    3. `--referans`: depo dışında saklanan bir özetle karşılaştırma yapılır.
- **Bozuk günlük:** Zincir, referans ya da geçmiş denetimi başarısızsa `ekle` hiçbir şey yazmaz.
- **Runner imajı:** Yalnız iş günlüğünün `Runner Image` bölümünden okunur. Okunamazsa (örneğin günlüğün süresi dolmuşsa) `bilinmiyor` yazılır; tahmin yapılmaz.
- **Gizli bilgi:** URL, token, gizli değişken ya da anahtar kalıbı içeren bir alan yazılmaz. `ekle` bu durumda durur, `dogrula` da hata verir.
- **Analiz:** Önce timeout değerine göre ayrılır, böylece 10 ve 20 dakikalık koşular karışmaz. Her grup içinde runner imajı, runner grubu, olay ve commit kırılımı verilir.
