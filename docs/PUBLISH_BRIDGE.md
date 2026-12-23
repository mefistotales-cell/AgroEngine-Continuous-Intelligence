# Güvenli yayın köprüsü sözleşmesi (taslak istek)

**Durum:** kod hazır, **kapalı** doğar (`app/yayin_koprusu.py`, 23 Aralık 2026). `AGENTS.md` kural 6'nın tek istisnasıdır. Panelde onaylanan yazıyı on beş dakikada bir site deposuna taslak istek olarak gönderir.

## Açma ve kapatma
1. Editör GitHub'da yalnız `tarimdapusula-brecete` deposu için, yalnız **Contents** ve **Pull requests** yazma yetkili, süreli bir anahtar (fine-grained token) üretir.
2. Anahtar bu deponun `SITE_TASLAK_TOKEN` secret'ına, `PUBLISH_BRIDGE` değişkenine `on` yazılır.
3. Sunucu kurulumu (`deploy`) çalışır. İkisinden biri eksikse köprü kapalı kurulur.

Kapatmak için `PUBLISH_BRIDGE` değişkeni `off` yapılıp yeniden kurulur; hemen durdurmak için GitHub'da anahtar iptal edilir.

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
- Site deposuna erişim: yalnızca o depoya, yalnızca `contents` ve `pull_requests` yazma yetkili, süreli (fine-grained) token. `main`'e doğrudan yazma yok; dal adı `agroengine/<yazı kimliği>`.
- PR her zaman **draft** açılır, birleştirme ve otomatik birleştirme yapılmaz.

## İçerik sözleşmesi (site deposuna giden dosya)
- Tek dosya: `taslaklar/oto-<kimlik>.json`, sitenin kendi yazı şemasıyla (`yayin/araclar/yazi-ekle.mjs`): `id`, `tur`, `tarih`, `yer`, `etiket`, `kategori`, `baslik`, `ozet`, `govde`, `kaynaklar`. Metin değiştirilmez.
- Site deposu herkese açıktır: editörün adı, panel notu ve onay kaydı gönderilmez.
- Yalnızca son kararı **onay** olan taslak gider; sonradan `ret` ya da `düzelt` yazılırsa PR kapatılır ya da güncellenir.
- Başlığı, metni ya da kaynakçası eksik yazı gönderilmez.
- Görsel dosyası indirilmez; yalnızca kaynak bağlantısı ve atıf gider, görsel seçimi editörde kalır.

## Güvenlik ve geri dönüş
- **Tek istek:** her yazı için tek PR; yeniden çalışma yeni PR açmaz. Editörün kapattığı PR yeniden açılmaz.
- **İzinli adresler:** kod yalnız listelenen GitHub adreslerine istek atabilir; birleştirme, silme ve `main`'e yazma listede yoktur (`_IZINLI`).
- **Kapatma anahtarı:** `PUBLISH_BRIDGE` `on` değilken hiçbir şey gönderilmez; varsayılan kapalı.
- **Kayıt:** `/var/lib/agroengine-panel/yayin-koprusu.json` (yazı kimliği, PR numarası, durum); günlüğe yalnız sayılar düşer.
- **Geri alma:** site deposunda PR'ı geri almak (revert) yeterli; AgroEngine yayın durumunu değiştirmez.
- `publish_enabled` AgroEngine içinde hiçbir yerde `true` olmaz; yayın kararı site deposundaki insan birleştirmesidir.
