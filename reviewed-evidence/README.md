# Editörün incelediği kaynak alıntıları

Her eksik için bir dosya: `<eksik-id>.json` (kimlik `gaps-report.json` içinde).

    {"review_status": "reviewed",
     "sources": [{"url": "https://...", "excerpt": "Editörün okuyup doğruladığı kısa alıntı"}]}

- RSS başlığı yeterli değildir; alıntı makalenin kendisinden alınır.
- Alıntılar eksiğin kanıtlarından en az iki farklı yayıncıyı kapsamalıdır.
- Bu klasörde dosya varsa ve depoda `ANTHROPIC_API_KEY` gizli anahtarı tanımlıysa, kaynak okuma iş akışı bu eksik için makale taslağı yazdırır. Taslak editör onayına düşer, yayımlanmaz.
