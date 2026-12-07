# V9 B — Göstergeler
Katalog kaynak keşif hedeflerini gösterir; kurum ana sayfaları doğrulanmış seri veya ölçüm değildir. Gerçek gözlem için kaynak URL, tablo/satır kimliği (source_record), ürün/hayvan (subject), dönem, yöntem, birim, bölge ve değer gerekir. Birim/dönem/yöntem/ürün uyuşmazlığında sayı karşılaştırılmaz. Kur, satın alma gücü ve ölçüm dönüşümleri otomatik yapılmaz. Katalogdaki sıklıklar hedef takip aralığıdır, yayımlanma garantisi değildir.

`app.comparison.indicators.store` ayrı DuckDB tablosuna (`indicator_observations`) sürümlü, tekil kayıt ekler. Kimlik gözlemin tamamının özetidir: aynı gözlem bir daha eklenmez; değer, kaynak, dönem ya da yöntem değişirse yeni satır olur ve eskisi silinmez. `recorded_at` gözlemin ilk görüldüğü andır.

## Kalıcı kayıt (data dalı)
- Kaynak okuma iş akışı, eksik tespitinden sonra `python -m app.comparison.indicators pilot-output/research.duckdb --observations config/indicator_observations.json pilot-output/faostat-observations.json --output pilot-output` çalıştırır. Sunucu döngüsü (`scripts/server/cycle.sh`) aynı adımı yerel arşive uygular.
- `persist-memory` işi tabloyu data dalındaki `archive/research.duckdb` içine `INSERT OR IGNORE` ile birleştirir; mevcut satırlar değişmez.
- `indicator-store.json` raporu: okunan dosyalar, bulunamayan dosyalar, girdi sayısı, yeni satır, toplam ve kaynak alan adına göre dağılım.
- Bulunamayan dosya (ör. FAOSTAT erişilemedi) atlanır ve raporda görünür. Gözlem yoksa arşive dokunulmaz, durum `empty` olur. Geçersiz tek bir gözlem (eksik alan, HTTPS olmayan kaynak, bilinmeyen gösterge) yazımı tamamen durdurur.
- Değerler dönüştürülmez; karşılaştırma yine `compare` ile birim, dönem, yöntem ve ürün aynıysa yapılır. Otomatik yayın yok.
