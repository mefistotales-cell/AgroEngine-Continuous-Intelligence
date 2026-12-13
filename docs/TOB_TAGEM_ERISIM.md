# Tarım ve Orman Bakanlığı ve TAGEM derin erişim (V7, 13 Aralık 2026)

Bu belge, Tarım ve Orman Bakanlığı (TOB), TAGEM ve bağlı kuruluşların kamuya açık kaynaklarına erişimin nasıl ölçüldüğünü anlatır. Ölçülmüş olanla henüz ölçülmemiş olan ayrı yazılmıştır. Yeni motor yoktur; çalışma şu parçalardan oluşur:

| Parça | Ne yapar |
|---|---|
| `config/tob_kurumlari.json` (şemalı) | Kurumların listesi |
| `app/tob_envanter.py` | Envanter, sunucuda erişim ölçümü ve erişim hafızası |
| `scripts/server/cycle.sh` → `tob_erisim` adımı | Ölçümün sunucuda çalıştırılması |
| `server-status.json` → `tob_erisim` | Rapor |

## Kapsam

- **Kurumlar:**
  - merkez, istatistik portalı ve belge sunucusu
  - araştırma portalı, TAGEM ve TEPGE
  - BÜGEM, HAYGEM, GKGM, TRGM, SYGM, BSGM ve EYDB
  - OGM, DSİ, TİGEM, TMO ve ESK
- **İl müdürlükleri:** 81 il müdürlüğü, `il_merkezleri.json` dosyasından `https://{slug}.tarimorman.gov.tr/` kuralıyla üretilir. Bu kural 25 ilde sunucu keşfiyle doğrulandı, kalan 56 ilde "ölçülmedi" durumundadır.
- **İlçe müdürlükleri:** Ayrı siteleri yoktur. İl sitelerindeki "ilçe" bağlantılarından keşfedilir.
- **TAGEM enstitüleri:** Araştırma portalındaki ilk yol bölümlerinden (`alt_birimler`) keşfedilir. Liste elle yazılmadı, çünkü doğrulanmamış adres girilmez.

## Bilinen durum (kanıtıyla)

| Kurum | Durum | Kanıt |
|---|---|---|
| Bakanlık ana alan adı (www.tarimorman.gov.tr) | robots.txt yasağı | Sunucu okuması, 13 Ara 2026: "robots disallows homepage: robots.txt okundu" |
| Genel müdürlük sayfaları (tarimorman.gov.tr/<kod>) | Büyük olasılıkla aynı yasak | Ana alan adının robots.txt dosyası; her yol ayrıca ölçülür |
| DSİ | robots.txt yasağı | Sunucu okuması, 13 Ara 2026 |
| TAGEM (arastirma.tarimorman.gov.tr/tagem) | HTTP 404 | Sunucu okuması, 13 Ara 2026; portal kökünden yeniden keşif |
| TEPGE | Liste okunabilir | Sunucu keşfi: `/tepge/Haber/` grubunda tarihli örnek var; PDF raporları hazinede |
| TMO | Liste okunabilir | `/kurum-haber/` liste okuyucusu |
| 25 il müdürlüğü | Okunabilir | Sunucu keşfi (`config/kaynak_adaylari.json`) |

Bu bulut oturumundan yapılan ölçümde (13 Ara 2026) bütün `gov.tr` adresleri ajan vekil sunucusu tarafından reddedildi (bağlantı 403). Bu ağ engeli kurumların durumunu göstermez; ölçüm sunucuda yapılır. Okunamayan robots.txt dosyası `robots_erisilemez` olarak kaydedilir, gerçek yasak ise `robots_yasagi` olarak. İki durumda da istek gönderilmez.

## Kök neden sınıfları (§3)

`app.tob_envanter.neden` ve `icerik_sinifi` aşağıdaki sınıfları kullanır:

| Sınıf | Anlamı |
|---|---|
| `dns` | Alan adı çözülemedi |
| `ssl` | Sertifika hatası. SSL doğrulaması kapatılmaz |
| `http_403`, `http_404`, `http_429`, `http_5xx` | HTTP hata kodları |
| `zaman_asimi` | Yanıt süresi aşıldı |
| `adres_degisti` | Onaylı alan adı dışına yönlendirme. Yeni adres insan incelemesiyle eklenir |
| `robots_yasagi`, `robots_erisilemez` | Gerçek robots yasağı / robots.txt okunamadı |
| `sharepoint` | SharePoint sayfası |
| `javascript_icerik` | İçerik JavaScript ile yükleniyor. Playwright değerlendirmesi aşağıda |
| `kodlama` | Karakter kodlaması sorunu. windows-1254 yedeği uygulanır ve kaydedilir |
| `baglanti_reddi`, `baglanti_kesildi`, `diger` | Diğer bağlantı hataları |

Site haritaları robots.txt dosyasından okunur ve rapora yazılır.

**Playwright:** Yalnız `javascript_icerik` sınıfında, robots izni olan kamu içeriği için değerlendirilir. Bu çalışmada açılmadı. Sunucu ölçümü böyle bir kaynak gösterirse ayrı PR ile ve bellek ölçümüyle (4 GB) gelir. Tarayıcı taklidi, çerez ve CAPTCHA çözümü yoktur.

## Erişim hafızası (§8)

Hafıza `DURUM/tob-erisim.sqlite3` dosyasında tutulur ve üç tablodan oluşur:

- **`profil`:**
  - başarılı yöntem
  - son başarı ve son hata
  - deneme ve başarı sayısı (oran raporda)
  - belge sayısı
  - hata nedeni
  - toplam ve ortalama süre
  - sonraki deneme zamanı
- **`belge`:** URL'ye göre tekil belge kayıtları; aynı belge iki kez sayılmaz.
- **`sayfa`:** Sayfa SHA-256 değeri ve değişti bilgisi.

Sonraki deneme zamanı şöyle belirlenir:

| Sonuç | Sonraki deneme |
|---|---|
| Başarılı | 7 gün sonra |
| robots yasağı | 30 gün sonra |
| Diğer hatalar | 1, 2, 4… gün sonra; en çok 30 gün |

## Sunucu sınırları (§9)

- Her parti 15 kaynaktan oluşur ve istekler sıralı gider.
- Süre bütçesi 900 sn, çalışma sıklığı 6 saatte birdir.
- Süreç bellek sınırı (RLIMIT_AS) 1,5 GB'tır.
- Profil her kaynaktan sonra yazılır. Yarıda kalan iş, sonraki döngüde en eski "sonraki deneme" zamanından devam eder.
- Belge indirilmez. PDF kuyruğu `tob-belge-kuyrugu.json` dosyasına yazılır. İndirme, ETag/SHA-256 karşılaştırması ve Docling işleme var olan `app.pdf_tables` hattına aittir.
- Raporda CPU süresi, tepe bellek ve durum dosyası boyutu yer alır.

## 30 günlük hedefler (§10)

Hedefler geliştirme hedefidir ve tamamlanmış gösterilmez. Rapordaki `hedefler_30_gun` her hedefin yanına ölçülen değeri yazar. Ölçülmeyen alan `olculmedi` olarak kalır.

| Alan | Hedef | Bugün |
|---|---|---|
| İl müdürlüğü envanteri | 81 | 81 envanterde, 25'i sunucuda doğrulandı |
| TAGEM birim keşfi | %100 | Ölçülmedi (birim listesi sunucu keşfinden çıkacak) |
| İzinli kaynak okuma başarısı | ≥%95 | Ölçülmedi (ilk sunucu çalışması bekleniyor) |
| Bilimsel belge keşfi | 5000 | Ölçülmedi |
| Benzersiz belge işleme | 2000 | Ölçülmedi (Docling kuyruğu bağlanacak; aşama 2) |
| Teknik/sayısal kayıt | 50000 | Ölçülmedi (aşama 2) |
| Kaynak bağlantılı kayıt | %100 | Her belge kaydı kaynak kimliği ve il taşır |
| Mükerrer oranı | <%1 | URL tekilliği; içerik tekilliği aşama 2'de SHA-256 ile |

## Pilotlar (§11)

`pilotlar` alanı, keşfedilen belge bağlantılarını bağlantı metnine göre sekiz pilota aday olarak eşler. Mümkün olduğunda her pilot var olan bir araştırma sorusuna bağlanır.

| Pilot | Araştırma sorusu |
|---|---|
| Buğday maliyeti | `v7-bugday-dunya-maliyet` |
| Çukurova mısırı | `prototip-a-cukurova-misir` |
| Süt yem maliyeti | `prototip-b-sut-ekonomisi` |
| Narenciye | `prototip-c-cukurova-narenciye` |
| Yerli ve yabancı teknoloji | `v7-turkiye-teknoloji` |
| Alternatif yem | `v7-yerli-yem` |
| Kuraklığa dayanıklı çeşitler | Yok |
| Su tasarrufu | Yok |

Kuraklığa dayanıklı çeşitler ve su tasarrufu pilotlarının henüz bir araştırma sorusu yoktur. Bu yüzden altı soru (AGENTS.md 11) bu iki pilot için "kanıt gerekli" kalır.

Belge işlenmeden yöntem, bulgu, ekonomik etki ve uygulanabilirlik yazılmaz; bu alanlar "kanıt gerekli" kalır.

## Aşamalar

1. **Bu PR:**
   - envanter
   - sunucuda erişim ölçümü
   - erişim hafızası
   - belge bağlantısı keşfi
   - PDF kuyruğu
   - §13 raporu
2. **Sonraki adım:** PDF kuyruğu `app.pdf_tables` hattına bağlanır (küçük parti, sıralı, ETag/SHA-256 kontrolü). §5'teki alanlar var olan tablo ve metin çıkarımıyla doldurulur; okunamayan tablo doğrulama kuyruğuna gider. Kayıtlar il, ilçe, ürün ve dönem bilgisiyle bağlanır. Aynı kökenden gelen yayınlar bağımsız doğrulama sayılmaz (`corroboration`).
3. **Sunucu ölçümünden sonra:** `adres_degisti` ve 404 alan kurumlar için yeni resmî adresler insan incelemesiyle eklenir.
