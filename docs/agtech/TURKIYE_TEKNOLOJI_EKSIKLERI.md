# Türkiye teknoloji eksikleri araştırma modülü

`app/agtech_turkiye.py` · yapılandırma `config/teknoloji_eksik.json` · anlık görüntü `datasets/agtech/turkiye_bilim_sayim.json`

Her teknoloji kaydı (20 pilot, `app.agtech_records`) için Türkiye'de neyin bilinmediğini kaynaklı olarak çıkarır. Yayın yok;
yatırım tavsiyesi ve kesin uygunluk sonucu üretilmez; tek toplam puan yoktur (her boyut ayrı yazılır, eksik gizlenmez).

## 1. Bilimsel üretim (dünya – Türkiye – 16 ülke)

OpenAlex üstverisi (CC0), 2016'dan bu yana makale ve derleme, başlık/özet araması.

- **Ana sayım geniş keşif terimiyle yapılır, daraltılmaz.** Kullanılan terimler `app.agtech_discovery.QUERIES`.
- **Odak sütunu:** aynı konunun dar Boolean tanımı (`focus_queries`). Yalnız karşılaştırma içindir; ana sonucu değiştirmez.
- **Göreli yoğunluk** = ülkenin konudaki payı / ülkenin tarım ve biyoloji bilimlerindeki (OpenAlex alan 11) genel payı. 1'in altı, ülkenin konuyu kendi ortalamasından az çalıştığını gösterir.
- **Karşılaştırılan ülkeler:** ES, IT, GR, IL, FR, NL, DE, PL, US, BR, CN, IN, IR, EG, PK, MA.
- **Sayım kuralları:** Ortak yazarlıkta her ülke ayrı sayılır. Sayım bibliyografik düzeydedir (B0): bulgular incelenmemiştir.
- **Erişim:** robots.txt denetlenir. 429'da sunucunun Retry-After süresine (en çok 60 sn) uyulup bir kez yeniden denenir; yine engelse durulur. 401/403 aşılmaz.

**10 Aralık 2026 sayımı.** Hata yok, 20 konu sayıldı.

Baz çizgisi: dünyada 3.591.730 yayın, Türkiye'de 68.699 (%1,91).

| Konu | Göreli yoğunluk (geniş / odak) | Türkiye'de makale sayısı (geniş / odak) | Durum |
|---|---|---|---|
| Akıllı yemleme | 0,28 / 0,18 | 3 / 1 | zayıf |
| Dijital maliyet yönetimi | 0,29 / 0,36 | — | zayıf |
| Düşük maliyetli nem sensörü | 0,51 / 0,20 | 95 / 2 | odakta çok zayıf |
| Robotik ara çapa | 0,68 | — | ortalamanın altında |
| Uydu destekli azot yönetimi | 0,77 | — | ortalamanın altında |
| Ortak makine havuzu | odak 0,36 | 2 (odak) | odakta zayıf |
| Açık kaynak sulama otomasyonu | odak 0,40 | — | odakta zayıf |
| Zirai don uyarısı | 2,83 | — | Türkiye'nin güçlü olduğu alan |
| Budama artıkları | 1,84 | — | Türkiye'nin güçlü olduğu alan |
| Süt sığırında sıcaklık stresi | 1,75 | — | Türkiye'nin güçlü olduğu alan |

"Serada ısı perdesi" konusu geniş terimle (greenhouse energy) 60.277 yayın verir. Odak tanımı (thermal/energy screen) ise 74 yayındır; Türkiye bunların 7'sinde yer alır (yoğunluk 4,95). Geniş sayı konu sınırını aşar, bu yüzden odak sütunu birlikte okunmalıdır.

## 2. Türkiye uyarlaması kanıt boyutları

Boyutlar şunlardır: TRL, Türkiye maliyeti, ekonomik etki, iklim-toprak uyumu, patent-lisans, bakım-servis, ticarileşme, işletme ölçeği, olumsuz sonuçlar ve Türkiye saha denemesi.

Her boyut kayıttaki kaynaklı alandan okunur. Bilgi yoksa boyut `kanıt_gerekli` olarak işaretlenir; ne gerektiği ve bu bilgiyi hangi kurum türünün üretebileceği de yazılır (yönlendirici öneridir).

Kurallar:

- **Maliyet:** Kaynak adresi `.tr` değilse "Türkiye fiyatı doğrulanmadı" yazılır; yabancı maliyet Türkiye maliyeti sayılmaz.
- **Ekonomik etki:** Yalnız "bağımsız saha" ölçüsü sayılır. Üretici beyanı ve model hesabı sayılmaz.
- **Saha denemesi:** Pilot tasarımı saha denemesi sayılmaz; bu boyut her kayıtta `kanıt_gerekli` kalır.
- **Patent:** Patent bulunması teknolojinin çalıştığını, ekonomik olduğunu ya da serbestçe kullanılabildiğini göstermez.

**Sonuç (20 teknoloji).** Eksik olan teknoloji sayıları:

| Boyut | Eksik |
|---|---|
| Türkiye maliyeti | 20 |
| İklim ve toprak uyumu | 20 |
| Patent ve lisans | 20 |
| Bakım ve servis | 20 |
| Ticarileşme | 20 |
| İşletme ölçeği | 20 |
| Türkiye saha denemesi | 20 |
| Olumsuz sonuçlar | 19 |
| Ekonomik etki | 18 |
| TRL | 17 |
| Türkiye bilimsel üretimi | 2 |

## 3. Entegrasyon

Mevcut yapı kullanılır; yeni motor, yeni veritabanı ya da yeni iş akışı yoktur.

- **Ortak hazine:** `knowledge.from_agtech` hazineye 20 `institutional_gap` (Türkiye eksiği) kaydı yazar. Anahtarlar `tech-gap-NN` biçimindedir.
  - Değişmeyen kayıt yeni sürüm üretmez.
  - Yeni sayım ya da kayıt değişikliği yeni sürüm yazar; eski sürüm silinmez.
- **Rapor:** `python -m app.agtech <çıktı>` raporu `teknoloji-turkiye-eksikleri.{json,md,csv}` dosyalarını üretir. Bu çalıştırma ağsızdır ve kayıtlı anlık görüntüyü kullanır.
- **Sayımı yenileme:** `python -m app.agtech_turkiye <çıktı> --refresh` komutu elle çalıştırılır. Yaklaşık 60 OpenAlex isteği yapar, maliyeti yaklaşık 0,06 $'dır (günlük ücretsiz kotanın içinde).

## 4. Türkiye'ye uyarlanabilirlik (ön değerlendirme)

Her teknoloji için beş koşul ayrı ayrı yazılır. Koşullar birleştirilmez ve puana çevrilmez:

| Koşul | Kaynak |
|---|---|
| İl ön eleme | `app.agtech.province_matrix`: ürün üretim kaydı (MEDAS) ve iklim kaydı (AgERA5) eşleşen il sayısı. Hayvancılık pilotlarında hayvan varlığı verisi olmadığı için `kanıt_gerekli` |
| Bilimsel birikim | OpenAlex göreli yoğunluğu (bölüm 1) |
| İncelenmiş kanıt | Hazinede tam metni incelenmiş (B3+) çalışma; başlık konu terimini içermeli; Türkiye ve dış çalışma ayrı sayılır |
| Türkiye maliyeti | `.tr` kaynaklı maliyet |
| Saha | Türkiye saha denemesi |

**Sonuç alanı.** Saha denemesi ve Türkiye maliyeti yoksa sonuç her zaman "ön değerlendirme: kanıt gerekli" olur.

**Sıradaki kanıt adımı.** Elde edilmesi en kolay eksikten sahaya doğru seçilir:
1. tam metin incelemesi;
2. il verisi;
3. Türkiye tez ve proje taraması;
4. tarihli Türkiye teklifi;
5. kontrol gruplu saha denemesi.

**10 Aralık sonucu.**
- İl ön elemesinde 14 bitkisel teknoloji 18–80 ilde eşleşti. Hayvancılık pilotları, nem sensörü, don uyarısı ve dijital maliyet yönetimi `kanıt_gerekli` kaldı.
- Hazinede hiçbir teknoloji için başlığı eşleşen B3 çalışma yok.
- 20 teknolojinin hiçbirinde Türkiye maliyeti ve saha denemesi yok.

## 5. Bilim → ekonomi bağlantısı

`app/feasibility.py` → `science_report` salt okur ve hazineye yazmaz. Komut: `python -m app.feasibility --assumptions … --archive … --science çıktı.json`.

Her fizibilite vakası için `yield_gain`, `cost_saving`, `opex_change` ve `price` girdilerine karşılık gelen incelenmiş makale sonuçları listelenir. Kurallar:

- **Eşleşme:** Ürün eşleşmesi tek başına yetmez. Vaka adındaki müdahale de (ör. "damla" → drip/trickle, "sulama" → irrigat) makale başlığında ya da sonuç cümlesinde geçmelidir.
- **Türkiye:** Konumu Türkiye olmayan çalışma için "Türkiye dışı ya da konum bilinmiyor: Türkiye etkisi sayılmaz" yazılır.
- **Alıntı:** Sonuç cümlesi, konumu ve tablo eşleşmesi aynen alıntılanır. Birim dönüşümü ve yorum yapılmaz.
- **Girdi:** Ekonomik girdi değişmez; eşleşme "editör onayı bekleyen bilimsel kanıt adayı"dır. `capex` bilimsel sonuçtan okunmaz.
- **10 Aralık sonucu:** Damla sulama mısır vakası için hazinede 4 mısır makalesi var (B3), hiçbiri damla sulama üzerine değil. Sonuç: `yield_gain` ve `price` için kanıt gerekli.

## 6. Kanıt talepleri ve hazineyi büyütme

`teknoloji-turkiye-eksikleri` çalışması `kanit-talepleri.json` dosyasını da yazar. Bu dosya iki tür eksik için Europe PMC sorgusu içerir:
- incelenmiş çalışması olmayan teknolojiler (geniş keşif terimi, daraltılmaz);
- bilimsel kanıtı olmayan fizibilite girdileri (ürün AND müdahale).

10 Aralık'ta 21 talep üretildi: 20 teknoloji ve 1 fizibilite vakası.

`python -m app.comparison.science_fulltext seed <çıktı> --requests kanit-talepleri.json --archive research.duckdb` komutu `science-seed.json` dosyasını yazar:
- **Kapsam:** Her talep için Europe PMC açık erişim alt kümesinden CC lisanslı, PMC tam metinli en çok N künye alınır. Künyeler B1'dir; bulgu okunmamıştır.
- **Anahtar:** biçim `doi:<doi>|<eksik>`. Hazinede olan anahtar yeniden yazılmaz.
- **Hazineye giriş:** `knowledge.run` bu dosyayı künye dosyasıyla birleştirir. Tam metin katmanı kaydı bir sonraki çalışmada JATS kanalından inceler ve B2/B3 düzeyine yükseltebilir.
- **Erişim kuralları:** robots.txt ve Crawl-Delay 10 sn'ye uyulur. Kapalı ya da lisanssız içerik alınmaz.
- **Üretim:** Bu adım üretim akışına 14 Aralık 13.50'den sonra bağlanacak. O zamana kadar elle çalıştırılır.
