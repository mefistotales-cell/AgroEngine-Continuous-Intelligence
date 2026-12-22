# Sunucu dosyalarının yedeği

`data` dalını `backup.yml` haftada bir yedekler. Yalnız sunucuda duran dosyaları `sunucu-yedegi.yml` her gün yedekler
(22 Aralık 2026 otonomi incelemesi, risk 2).

| | |
|---|---|
| Ne alınır | `/var/lib/agroengine` ve `/var/lib/agroengine-panel` altındaki kalıcı dosyalar: araştırma kuyruğu, ortak bellek, yapay zekâ kuyruğu, bekleyen paketler, durum dosyaları, panel içerikleri, onayları ve denetim geçmişi |
| Ne alınmaz | Yeniden üretilenler (`runs`, `snapshot`, `export`, `stres*`), `tuik.duckdb` (`data` dalında), indirilebilir modeller |
| Gizli bilgi | Parola özeti, oturum ve giriş denemesi pakete girmez. `/etc/agroengine` altındaki anahtarlar okunmaz; yedekleri yoktur, yeni sunucuda yeniden girilir |
| Nerede durur | GitHub yayını `sunucu-yedek-YYYYAAGG-SSDD`, AES-256 ile şifreli; parola `BACKUP_PASSPHRASE` sırrıdır. Son 14 yedek kalır |
| Denetim | Her yedek indirilir, çözülür, boş klasöre açılır; dosya özetleri ve satır sayıları tutmazsa iş düşer. 50 saat yedek alınamazsa sağlık denetimi bildirir |

**Parola kaybolursa yedek açılamaz.** GitHub sırrı geri okunamaz; `BACKUP_PASSPHRASE` ayrıca güvenli bir yerde saklanmalıdır.

## Geri yükleme

Editör kararıyla ve elle yapılır; otomatik geri yükleme yoktur.

```bash
# 1. Son yedeği indir ve çöz (parola sorulur)
gh release download sunucu-yedek-YYYYAAGG-SSDD --repo mefistotales-cell/AgroEngine-Continuous-Intelligence
sha256sum -c sunucu-yedegi.tar.gpg.sha256
gpg -o sunucu-yedegi.tar -d sunucu-yedegi.tar.gpg && tar -xf sunucu-yedegi.tar
# 2. Boş klasöre aç; satır sayıları kendiliğinden denetlenir
for ad in durum panel; do
  mkdir -p acik/$ad && tar -xzf $ad.tar.gz -C acik/$ad
  python scripts/server/sunucu_yedek.py geri-yukle acik/$ad hedef/$ad
done
```

3. Sunucuda döngüyü ve paneli durdur. Bozuk klasörü silme, adını değiştirerek kenara al.
4. `hedef/durum` içeriğini `/var/lib/agroengine` (sahibi `agroengine`), `hedef/panel` içeriğini `/var/lib/agroengine-panel`
   (sahibi `agroengine-panel`, klasör kipi 0700) altına koy; servisleri başlat.
5. Panelde parolalar boştur. Yönetici Cloudflare Access ile girer ve kullanıcılara yeni parola verir.
