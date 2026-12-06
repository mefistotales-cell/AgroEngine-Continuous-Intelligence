# Editörün incelediği kaynak alıntıları

Her eksik için bir dosya: `<eksik-id>.json` (kimlik `gaps-report.json` içinde).

    {"review_status": "reviewed",
     "sources": [{"url": "https://...", "excerpt": "Editörün okuyup doğruladığı kısa alıntı"}]}

- RSS başlığı yeterli değildir; alıntı makalenin kendisinden alınır.
- Alıntılar eksiğin kanıtlarından en az iki farklı yayıncıyı kapsamalıdır.
- Bu klasörde dosya varsa ve depoda `ANTHROPIC_API_KEY` gizli anahtarı tanımlıysa, kaynak okuma iş akışı bu eksik için makale taslağı yazdırır. Taslak editör onayına düşer, yayımlanmaz.

## Hazırlanmış, onay bekleyen alıntılar
Claude'un hazırladığı dosyalar `"review_status": "prepared"` ile gelir. Editör alıntıları kaynaklarından kontrol edip `"reviewed"` yapmadıkça taslak yazılmaz.
- `6500564cb7308b64.json`: buğday verimi (FAOSTAT 2023: Türkiye, İtalya, Fransa, Mısır; TEPGE 2019/20–2023/24)
- `6eb8f8b6d6911011.json`: mısır verimi (FAOSTAT 2022–2023: Türkiye, İtalya, Yunanistan, İspanya; TEPGE 2018/19–2022/23)
FAOSTAT alıntıları veri kaydıdır (kaynak okuma iş akışının FAOSTAT toplu dosyasından aldığı değerler); TEPGE alıntıları rapor tablosundan aynen alınmıştır.
