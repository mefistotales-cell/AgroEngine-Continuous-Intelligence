# TÜİK ham tablolar (sürümlü)

Editörün TÜİK veri portalından indirdiği üç tablo (TD 6.1_2, TD 6.1_3, TD 6.1_4). Kamuya açık genel istatistik; kişisel veri yok.

- `manifest.json`: her tablo için dosya adı, SHA-256, kaynak adresi, indirme tarihi ve depo yolu. Şema: `config/schemas/tuik_raw_manifest.schema.json`.
- Sayılar (gözlemler): `config/official_tables.json`. Manifestteki SHA-256 bu dosyadakilerle aynı olmalıdır (test denetler).
- Ham dosyayı eklemek: `python -m app.official_tables add-raw <xls dosyaları>`. SHA-256 manifestle uyuşmazsa dosya reddedilir; uyuşursa buraya kopyalanır ve `in_repo`/`size_bytes` güncellenir.
- Denetim: `python -m app.official_tables verify-raw`. Depodaki dosyanın SHA-256'sı manifestle tutmuyorsa hata verir; depoda olmayan dosya "ham dosya depoda yok" diye ayrıca listelenir (geçti sayılmaz).
- robots.txt: `https://veriportali.tuik.gov.tr/robots.txt`: `User-agent: *` için `Allow: /` (9 Aralık 2026); adlı bazı yapay zekâ botları için ayrı kurallar var. Portal etkileşimli bir uygulamadır, doğrudan dosya bağlantısı yoktur; otomatik indirme yapılmaz.
- MEDAS il tabloları ayrıdır: `../medas_il.csv.gz` (MEDAS robots.txt'si 503 verdiği için editör indirir).

## Durum (9 Aralık 2026)

Üç ham dosya TÜİK veri portalının istatistiksel tablo listesinden (`/api/tr/data/statistical-themes`) bulunan indirme bağlantılarıyla kutuda indirildi ve `add-raw` ile eklendi. Üçünün de SHA-256'sı `config/official_tables.json` ile aynı: `verify-raw` üçü için de **doğrulandı** diyor. Dosyalar depodaki ayrıştırıcıyla (`rows_of` + `parse`) okunduğunda çıkan gözlemler (300 + 125 + 144) config'deki gözlemlerle birebir aynı.

Sürüm kuralı: indirilen dosyanın SHA-256'sı farklıysa `add-raw --sheet DOSYA=TD X` ile **yeni sürüm** kaydı açılır (ayrı dosya adı `__<sha12>`), eski kayıt silinmez ve "eski sürüm" olur. 20 MB üstü dosya depoya konmaz, manifestte SHA ve adresle listelenir. `verify-raw` durumları: doğrulandı / yeni sürüm: config farklı SHA taşıyor / eski sürüm, ham dosya yok / ham dosya depoda yok / hata.
