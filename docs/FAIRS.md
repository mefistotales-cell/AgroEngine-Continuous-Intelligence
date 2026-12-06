# Fuar haberleri ve fuar takvimi

- `app/fairs.py` → `detect()`: Haber `config/fairs.json` içindeki bir fuarın adını içeriyorsa o fuara bağlanır. Bilinen bir fuar adı yoksa başlıktaki genel fuar sözcüklerine bakılır (fuar, expo, exhibition, trade show, farm show, feria, feira, fieldays, salon de l'agriculture). "export" kelimesi fuar sayılmaz.
- İnceleme kuyruğunda fuar haberleri ayrı **Fuarlar** bölümünde listelenir (en çok 8). Bu haberler 12 Türkiye + 8 Dünya kotasını kullanmaz.
- **Yaklaşan fuarlar (90 gün)**: Tarihi `verified` (organizatör veya resmi kurum) ya da `aggregator` (fuar takvim sitesi) olan fuarlar listelenir. `aggregator` tarihler "organizatörden teyit edilmeli" notuyla gösterilir. `to_verify` fuarlar listelenmez.
- Her tarih kaynağıyla (`date_source`) birlikte tutulur; kaynaksız tarih girilmez. Şema: `config/schemas/fairs.schema.json`.
- Takvimde tarihi doğrulanacak fuarlar: EIMA, SIMA Paris, Fieragricola. Tarihleri resmi kaynaktan bulunduğunda eklenir.
