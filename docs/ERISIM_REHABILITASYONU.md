# CLC Aşama 4.1 — Erişim rehabilitasyonu ve kesintisiz bilgi akışı

13 Aralık 2026. V7 Küresel Sürekli Bilgi Akışı talimatı: 1. aşama (envanter ve erişim denetimi) ve 2. aşamanın başı
(RSS, API ve açık veri bağlantılarının onarımı).

Soru şuydu: erişemediğimizi düşündüğümüz kaynakların bir kısmında sorun karşı tarafta değil, bizim yazılımımızda mı?
Cevap: evet, önemli bir kısmında.

## 1. Yöntem

`app/erisim_denetimi.py` her kaynağı katman katman dener: DNS → TLS → robots.txt (RFC 9309) → ana sayfa → akış.
Her katmanda boru hattıyla aynı TLS bağlamı ve ajan adı kullanılır. Ardından yalnız dürüst seçenekler denenir:
www'li/www'siz ad, uzun zaman aşımı, robots yönlendirmesini izleme, ilan edilmemiş akış yolları (robots izniyle).
Tarayıcı taklidi, çerez, JavaScript ya da bot doğrulamasını aşma yoktur.

- Haber kataloğu: `python -m app.erisim_denetimi --cikti erisim.json --ortam <ağ>` (168 kaynak, boru hattı dahil)
- Veri/API adresleri: `python -m app.erisim_denetimi --adresler --cikti adres.json` (16 yapılandırma, 257 adres;
  `api_veri` ve `sayfa` kanalları ayrı sayılır)

Sınıflar: `calisiyor`, `bizde` (kaynak açık, sorun bizim kayıt ya da kodumuzda), `karsi_taraf` (DNS yok, robots
yasak, bot doğrulaması, her yolda 403), `belirsiz` (yalnız bu ağdan karar verilemedi).

## 2. Ölçümler

| Ortam | Ölçüm | Sonuç |
|---|---|---|
| GitHub (run_ledger, 7–13 Aralık, 57 çalışma) | haber kataloğu | son çalışma 123/168; 42 kaynak 57 çalışmanın hepsinde başarısız, 29 kaynak arada düşüyor |
| Bulut oturumu, eski kod | haber kataloğu | 117/168 (ağ farkı: Türkiye kamu alanları bu ağdan bağlantıyı kesiyor) |
| Bulut oturumu, yeni kod | haber kataloğu | 128/168; onarım zinciri 7 kaynağı bu çalışmada geri kazandı |
| Bulut oturumu | 257 veri/API adresi | 143 çalışıyor, 39 karşı taraf, 71 belirsiz, 4 bizde (taşınmış adres) |
| Sunucu (Hetzner) | — | bu oturumdan erişim yok; `server-status.json` son çalışma "ok", kaynak bazında kayıt depoda yok. Ölçülmedi. |

Belirsiz 71 adresin 58'i `*.tarimorman.gov.tr`, TMO, TÜİK MEDAS, DSİ ve CHIRPS: bu ağdan bağlantı karşı taraftan
kesiliyor (`connection reset`). GitHub koşucusunda da aynı alanlar TLS el sıkışmasında zaman aşımına düşüyor. Yabancı
IP engeli olasıdır. Bu adresler sunucudan ölçülmeden "çalışmıyor" sayılmaz.

## 3. Bizden kaynaklanan hatalar ve düzeltmeleri

| # | Hata | Etkilediği | Düzeltme |
|---|---|---|---|
| 1 | robots.txt yönlendirmesi onaylı yayıncı dışına gidince "erişilemez → tümü yasak" | All About Feed, Dairy Global, CEPEA, ODEPA | `source_intake.fetch_robots`: RFC 9309 §2.3.1.2 gereği 5 yönlendirmeye kadar, alan değişse de izlenir (yalnız https) |
| 2 | `urllib.robotparser` aynı ajanın birden çok grubunu birleştirmiyor, `*` ve `$` tanımıyor | AGRIS (ve joker kullanan her site) | `robots_gate.Rfc9309`: grup birleştirme, en uzun eşleşme, eşitlikte Allow, joker karakterler |
| 3 | Boş robots.txt'ye `text/html` yazan sunucu "HTML engel sayfası" sayılıyordu | Kalkınma Kütüphanesi | Boş gövde: kural yok, tümü serbest |
| 4 | robots.txt yerine ana sayfa (soft 404) "engel sayfası" sayılıyordu | EPDK | Engel izi (Cloudflare, captcha, "erişim engellendi" vb.) yoksa robots.txt yok sayılır (4xx gibi). Engel izi varsa tümü yasak kalır. |
| 5 | İstekte `Accept` başlığı yok; bazı WAF'lar 403 veriyordu | Drovers (başlıksız 403, başlıkla 200) | Akış ve HTML için açık `Accept` başlığı; ajan adı değişmedi |
| 6 | 7 sn zaman aşımı | TÜİK, TKDK, La France Agricole | 25 sn |
| 7 | http'ye yönlendirme reddediliyordu | INTA, ERS, DergiPark DOI'leri | Aynı adresin https biçimi denenir; http hiç açılmaz |
| 8 | 2 MB'tan büyük ana sayfada akış keşfi düşüyordu | Crossref | Ana sayfa keşfinde ilk 2 MB okunur (akış bağlantısı `<head>` içindedir) |
| 9 | Sonu bozuk akışın tamamı atılıyordu | MPOB (kapanmamış CDATA) | Son tam öğeye kadar kurtarılır; bozuk öğe atılır |
| 10 | Kayıtta yanlış ya da eski adres | MAFF, Çin İstatistik (DNS yok), ICAR (icar.gov.in), USDA AMS (sertifika süresi dolmuş), CONAB (gov.br'ye taşınmış), INTA, Çin Tarım Bakanlığı | `config/global_sources.json` güncellendi; her değişiklikte `access_note` gerekçesi yazılı |
| 11 | İlan edilmemiş akış | USDA ERS (`/rss.xml`), WATT Poultry (`/rss`, Cloudflare dışında) | `feed_url` kaydedildi |

## 4. Kendini onaran akış (`app/erisim_onarim.py`)

İlk okuma başarısız olursa `source_intake.read_source` onarım zincirini çalıştırır. Kaynak başına en çok 8 deneme
yapılır, süre sınırı 60 sn'dir:

1. `gecici_yeniden`: zaman aşımı, bağlantı kesilmesi, 5xx, 429 → 3 sn sonra bir kez. Sunucu ağ düzeyinde yanıt
   vermiyorsa aynı sunucuda başka yol denenmez.
2. `bilinen_iyi`: arşivdeki `erisim_hafizasi` tablosundan bu kaynağın son çalışan akışı.
3. `kesif`: kayıtlı akış düştüyse ana sayfadan yeniden keşif.
4. `tasinmis`: yayıncının kendi yönlendirmesi başka alana gidiyorsa yeni adres.
5. `alan_adi`: DNS, TLS ya da sertifika sorununda www'li/www'siz ad. Bu durumda bozuk adın yolları denenmez.
6. `akis_yolu`: `/rss.xml`, `/feed`, `/rss` vb.; her biri robots.txt izniyle. Gerçek `Disallow` varsa tahmin yapılmaz.

Onarım kaydı değiştirmez (V7 §19 güvenli öğrenme sınırı). Her çalışma `erisim-onarim.json` yazar:

- `onarilan`: hangi yolla geri kazanıldı, kalıcı kayıt önerisi;
- `cozumsuz`: hata sınıfı ve somut çözüm önerisi (`COZUMLER`: sunucudan dene, resmî API ara, ara sertifika ekle vb.);
- `kayit_degistirildi: false`.

`run_ledger` çalışma özetine `sources_repaired` yazar. Arşive kaynak başına son çalışan akışı, ardışık başarı ve
başarısızlık sayısını ve son hatayı yazar (`erisim_hafizasi`). Bir sonraki çalışma bu hafızayı `bilinen_iyi` olarak
kullanır.

Not: `source-intake` iş akışında arşiv, kaynak okumasından sonra geri yükleniyor. Bu yüzden GitHub'da
`bilinen_iyi` dondurma bitene kadar boş kalır; sunucuda ve diğer adımlarda çalışır. Geri yüklemeyi okumadan önceye
almak iş akışı değişikliğidir: 14 Aralık 13.50 TSİ sonrasına, editör onayına bırakıldı.

## 5. Karşı taraftaki kaynaklar: izinli başka kanallar

| Kaynak | Engel | İzinli kanal | Durum |
|---|---|---|---|
| USDA AMS | ams.usda.gov sertifikasının süresi dolmuş | www.ams.usda.gov/rss.xml | çalışıyor (10 öğe) |
| WATT Poultry | Ana sayfada Cloudflare | wattagnet.com/rss | çalışıyor (10 öğe) |
| ICAR India | Yanlış alan adı | icar.org.in/rss.xml | çalışıyor (10 öğe) |
| Çin Tarım Bakanlığı | www.moa.gov.cn robots yasak | english.moa.gov.cn (robots izinli) | adres düzeltildi, akış yok |
| FAO AGRIS | Arama Cloudflare doğrulaması (403) | Site haritası + kayıt sayfası (robots izinli): `app/agris_kanali.py` | çalışıyor |
| Successful Farming, AgWeb, Western Producer, MLA, IBGE, CSIRO, Fruitnet, USDA FAS | Bot doğrulaması her yolda | Bulunamadı | Aşılmadı; resmî API ya da e-bülten araştırılacak |

### FAO AGRIS kanalı

- Arama (`/search/en?query=`) robots'ta izinli ama Cloudflare doğrulaması istiyor; o kanal çalışmaz.
- Kayıt sayfaları (`/search/<dil>/providers/<sağlayıcı>/records/<kimlik>`) robots'ta izinli ve 200 dönüyor.
  Künye, özet, AGROVOC anahtar kelimeleri, DOI, dil, tür, sağlayıcı kurum ve AGRIS'e giriş tarihi okunur.
- Site haritası: 1.727 sağlayıcı, 3.121 harita dosyası, kayıt başına `lastmod`. Hasat sağlayıcı bazında artımlıdır.
- İstekler arasında en az 1 sn beklenir; bot doğrulaması görülürse durulur; çıktı aday kayıttır, kanıt değildir.

```
python -m app.agris_kanali saglayicilar --cikti agris_saglayicilar.json
python -m app.agris_kanali hasat --saglayici <kimlik> --sonra 2026-01-01 --sinir 50 --cikti agris.jsonl
```

## 6. Testler

`tests/test_erisim_onarim.py` (20 test, ağsız). Düzeltilen her hata için ayrı bir test var: RFC 9309 birleştirme ve
joker karakterler, boş ve soft-404 robots, engel sayfası, https yükseltme, robots yönlendirmesi, `Accept` başlığı,
2 MB kırpma, akış kurtarma, tahmini akışta robots izni, onarım zinciri sırası, deneme sınırı, rapor, hafıza ve
doğrulanmış kayıt düzeltmelerinin geri alınmaması. Ayrıca `tests/test_agris_kanali.py`.

## 7. Kalanlar

- Sunucu (Hetzner) ölçümü: Türkiye kamu alanlarının (Bakanlık, TMO, TÜİK, DSİ, TKDK) gerçek erişimi. Bu oturumdan
  sunucuya erişim yok.
- 9 kaynakta site haritası haber tarihi taşımıyor (Agri-Pulse, Farmers Weekly, DLG, INRAE, DairyNZ, Dairy Australia,
  World Bank, OpenAlex, Notícias Agrícolas). Editör kuralı: `lastmod` yayın tarihi sayılmaz. Bunlar için izinli HTML
  liste okuyucusu gerekiyor (V7 talimatı §20 madde 14).
- Haber akışı olmayan veri kurumları (Eurostat, EU Agri-food Data, TCMB) API kanalına taşınmalı (§20 madde 1–2).
- Ana sayfası taşınmış ama akışı olmayan kaynaklar (CONAB, Çin İstatistik, Dairy Global, All About Feed): kayıt
  `manual_review` durumunda kaldı.
