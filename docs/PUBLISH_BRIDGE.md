# Güvenli yayın köprüsü sözleşmesi (Cloudflare) — YALNIZCA TASARIM

**Durum:** kod yok. `AGENTS.md` kural 6 gereği AgroEngine siteye, `tarimdapusula-brecete` deposuna ve Cloudflare'a yazmaz. Bu belge köprünün açılma şartlarını ve sınırlarını tanımlar; açılması ayrı bir editör kararıdır.

## Açılma şartları (hepsi birlikte)
1. Yedi günlük kesintisiz pilot tamamlandı (çalışma süresi sunucuda servis başlatıldığı andan ölçülür).
2. En az **5 taslak editörce onaylandı** (`editor_feedback` → `recommendation_outcome: editör onayladı`).
3. Sıfır harcama denetimi (`spend` işi) ve altın değerlendirme seti son 7 günde yeşil.
4. Editör bu belgeyi onaylayıp köprü kodu için ayrı PR açılmasını açıkça istedi.

## Akış: AgroEngine yayımlamaz, yalnızca taslak PR açar
```
onaylı taslak issue  →  AgroEngine: site deposuna TASLAK (draft) PR  →  editör inceler ve birleştirir  →  Cloudflare site deposundan yayımlar
```
- AgroEngine'in Cloudflare anahtarı **olmaz**. Yayın yalnızca site deposundaki mevcut Cloudflare bağlantısıyla, insan birleştirmesinden sonra olur.
- Site deposuna erişim: yalnızca o depoya, yalnızca `contents` ve `pull_requests` yazma yetkili, süreli (fine-grained) token. `main`'e doğrudan yazma yok; dal adı `agroengine/<gap_id>-<key>`.
- PR her zaman **draft** açılır, birleştirme ve otomatik birleştirme yapılmaz.

## İçerik sözleşmesi (site deposuna giden dosya)
- Ön bilgi: `title`, `category` (`app/category_map.CATEGORIES`), `gap_id`, `draft_key`, `approved_by`, `approved_at`, `sources` (https), `evidence_kinds`, `computed_numbers`, `images` (lisans, atıf, "temsili görsel" etiketi), `ai_assisted: true`.
- Yalnızca son kararı **onay** olan taslak gider; sonradan `ret` ya da `düzelt` yazılırsa PR kapatılır ya da güncellenir.
- Kaynaksız sayı, eksik bölüm veya bağımsız denetimde "düzeltilmeli" olan taslak gönderilmez.
- Görsel dosyası indirilmez; yalnızca kaynak bağlantısı ve atıf gider, görsel seçimi editörde kalır.

## Güvenlik ve geri dönüş
- **İdempotens:** aynı `gap_id` + `draft_key` için tek PR; yeniden çalışma yeni PR açmaz.
- **Kapatma anahtarı:** depo değişkeni `PUBLISH_BRIDGE=off` iken hiçbir şey gönderilmez; varsayılan kapalı.
- **Kayıt:** her gönderim `run_ledger`'a yazılır (zaman, gap_id, key, PR numarası).
- **Geri alma:** site deposunda PR'ı geri almak (revert) yeterli; AgroEngine yayın durumunu değiştirmez.
- `publish_enabled` AgroEngine içinde hiçbir yerde `true` olmaz; yayın kararı site deposundaki insan birleştirmesidir.
