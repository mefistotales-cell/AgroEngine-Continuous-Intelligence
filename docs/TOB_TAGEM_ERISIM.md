# Tarım ve Orman Bakanlığı ve TAGEM derin erişim (V7, 13 Aralık 2026)

Bu belge, Tarım ve Orman Bakanlığı (TOB), TAGEM ve bağlı kuruluşların kamuya açık kaynaklarına erişimin nasıl ölçüldüğünü anlatır. Ölçülmüş olanla henüz ölçülmemiş olan ayrı yazılmıştır. Yeni motor yoktur; çalışma şu parçalardan oluşur:

| Parça | Ne yapar |
|---|---|
| `config/tob_kurumlari.json` (şemalı) | Kurumların listesi |
| `app/tob_envanter.py` | Envanter, sunucuda erişim ölçümü ve erişim hafızası |
| `app/tob_belge.py` | Aşama 2: kuyruktaki PDF'lerin Docling ile işlenmesi, Türkçe alan çıkarımı, sayısal kayıtlar |
| `scripts/server/cycle.sh` → `tob_erisim`, `tob_belge` adımları | Sunucuda çalıştırma |
| `server-status.json` → `tob_erisim`, `tob_belge` | Raporlar |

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
| `ortam_ag_kisitlamasi` | Ajan vekil sunucusunun reddi (CONNECT 403) ya da bağlantı sıfırlaması. Ortamın ağ kısıtlamasıdır, kurum hatası sayılmaz ve okuma başarısı paydasına girmez |
| `baglanti_reddi`, `diger` | Diğer bağlantı hataları |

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

- Erişim ölçümü: parti 10 kaynak, istekler sıralı, süre bütçesi 300 sn (`timeout 420`), 6 saatte bir.
- Belge işleme: parti 2 PDF, sıralı, 600 sn bütçe (`timeout 900`), en çok 60 sayfa ve 30 MB, 6 saatte bir. Döngü servisi 3 GB bellek (14 Aralık 2026'ya kadar 2 GB) ve 45 dk ile sınırlıdır; bütçeler buna göre seçildi. Docling her belgede ayrı süreçte çalışır (bellek belgeden sonra bırakılır); tek belge en çok `tek_belge_sn`, bütçede `en_az_kalan_sn` kalmadıysa yeni belgeye başlanmaz. Ölçüm: tek belgenin tepe belleği 2,1–2,4 GB. Docling'i hafifletmek denendi (sayfa partisi 4→1, iş parçacığı 4→1/2): tablo çıktısı aynı kaldı, ama tepe bellek yalnız %0–7 düştü (TURJAF 2.509→2.393 MB, pensoft 2.141→2.003 MB) ve süre %30'a kadar uzadı. Bu yüzden Docling ayarları değiştirilmedi; servis sınırı 3 GB'a çıkarıldı.
- Süreç bellek sınırı (RLIMIT_AS) 1,5 GB'tır.
- Profil her kaynaktan sonra yazılır. Yarıda kalan iş, sonraki döngüde en eski "sonraki deneme" zamanından devam eder.
- Erişim ölçümü belge indirmez; PDF bağlantılarını `belge` tablosuna yazar. Belge işleme bu tablodan okur.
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
2. **Aşama 2 (`app/tob_belge.py`):** aşağıdaki bölüme bakın.
3. **Sunucu ölçümünden sonra:** `adres_degisti` ve 404 alan kurumlar için yeni resmî adresler insan incelemesiyle eklenir.

## Aşama 2: belge işleme (`app/tob_belge.py`)

Yeni motor yoktur. Var olan parçalar kullanılır:

| Parça | Görev |
|---|---|
| `source_files.fetch` | Koşullu indirme (ETag / Last-Modified) ve SHA-256; değişmeyen belge yeniden indirilip işlenmez |
| `science_fulltext.convert`, `blocks_from_docling`, `sectioned`, `numbers`, `table_matches` | Docling dönüştürme, blok/tablo yapısı, bölümleme, sayı–tablo eşleşmesi |
| `pdf_tables.number` | Türkçe sayı biçimi; belirsiz sayı alınmaz |
| `robots_gate` | Her belge adresinde robots.txt |

Çıkarım Türkçe kurallarla yapılır (yapay zekâ yok). Bölümler: Özet, Giriş, Amaç, Materyal ve Yöntem, Bulgular, Tartışma, Sonuç ve Öneriler, Kaynaklar. §5 alanları:

- başlık, kurum, tarih (belgede yazan yıl; kaynakça hariç), bölge (keşif ili, metindeki iller ve ilçeler; ilçe listesi `ziraat_odalari.json`), ürün (`urun_sozlugu`)
- amaç, yöntem ve deneme deseni, kullanılan girdiler, kontrol grubu
- tablolar (no, sayfa, başlık), verim sonuçları (birimli sayı), ekonomik sonuçlar, istatistiksel anlamlılık
- sınırlılıklar, uygulanabilirlik/öneri, kaynak bağlantısı, sayfa numarası, lisans (yazmıyorsa "belgede belirtilmemiş")

Her öğe özgün metinden kısa alıntı ve sayfa numarasıdır; sayısal sonuç tablolarla karşılaştırılır ("tabloyla eşleşti" / "yalnız metinde"). Bulunmayan alan boş kalır.

**Sayısal kayıtlar:** tablolardaki etiketli sayısal hücreler: satır etiketi, sütun başlığı, ham hücre, sayı, birim, il, yıl, ürün, kaynak adresi, köken (belge SHA-256). Birim ya da satır etiketi yoksa kayıt doğrulama kuyruğuna da yazılır.

**Doğrulama kuyruğu:** okunamayan tablo, sayısal hücresi olmayan tablo, birimsiz ya da etiketsiz hücre, Docling hatası.

**Tablo çıkarma kuralları (ayrıştırıcı sürümü 2, 14 Aralık 2026):** Yalnız belgede açıkça yazan alınır.
- Tanımlayıcı ilk sütun: ilk sütun başlığı GN, genotip, hat, çeşit, no, kod, accession, izolat, ID, parsel, plot, uygulama, örnek gibi bir tanımlayıcıysa, o sütundaki sayısal ve alfasayısal kodlar satır etiketi olur ("GN 15"). Metin etiketlere ("Geleneksel") başlık eklenmez.
- Çok satırlı başlık: üstte kalan ve ilk sütun dışında sayı içermeyen satırlar başlıktır. Üst başlık satırlarındaki boş hücre birleştirilmiş hücre sayılır ve soldan doldurulur; yalnız başlık satırlarında yapılır. Sütun başlığı katların birleşimidir ("Control / Fruit Weight (g) / 1st Harv"). Birim, en alttan üste ilk açık birimdir.
- Docling başlığı tanımazsa sütun adları 0, 1, 2… olur: bu satır başlık sayılmaz, altındaki başlık satırları kullanılır.
- İstatistik satırları (LSD, CV, SD, SE, SEM, P, F, df, ortalama…) `tur: "istatistik"` olarak işaretlenir. Bulgu değildir ama silinmez.
- Tahmin yok: yıl başlıklı sütunda birim yazmıyorsa birim boş kalır. Parantez içindeki salt sayı ya da yıl ("(2023)") birim sayılmaz.
- Birim kabı parantez ya da köşeli parantezdir ("[g · kg -1 ]" bütünüyle birimdir). Kabın içeriği ancak bütün sözcükleri birim sözcüğüyse birimdir; "(large fish)", "(n=3)", "(2023)" birim değildir. Kap dışında üs gösterimi varsa ("kg ha-1") tek başına "kg" alınmaz. Yanlış birim atamaktansa birimsiz bırakıp doğrulamaya göndermek yeğlenir.
- Ara başlık: bütün veri sütunlarına yayılmış tek metinli satır ("Proximate composition [%]") ara başlıktır. Birimi sonraki ara başlığa kadar geçerlidir (`birim_kaynagi: "ara_baslik"`).
- Çelişki: başlıktaki birim ile satır etiketindeki birim farklıysa birim seçilmez ve hücre "birim çelişkili (başlık ve satır)" ile kuyruğa gider.
- Sıra sütunu: ilk sütun sıra numarası ("N") ve ikinci sütun tanımlayıcıysa ("GN"), etiket ikinci sütundan alınır.
- Yapı denetimi: veri hücrelerinin %5'inden çoğu birleşik çoklu sayıysa ("12.4 105.3 10.1"; ± ile yazılan değer hariç) sütun hizası güvenilmez. Bu tabloda birim atanmaz, hücreler "tablo yapısı şüpheli (birleşik hücre)" ile kuyruğa gider.
- Ortalama ± hata (sürüm 3): "30.20 ± 0.48 a" hücresinde değer ortalamadır, hata `sapma`, önemlilik harfi ya da yıldızı `onem` olarak ayrı tutulur. SD mi SE mi olduğu başlıkta yazar, tahmin edilmez. Başlık satırı denetimi de bu ayrıştırıcıyı kullanır.
- Birimin tablo başlığından (caption) alınması aday derstir (D21). Varsayılan kapalıdır (`belge_isleme.tablo_basligi_birimi: false`); açmak editör onayı ister. Açıldığında yalnız başlıkta tek bir açık birim varsa uygulanır ve kayıt `birim_kaynagi: "tablo_basligi"` taşır.

**Ön tarama (`dogrulama_on_tarama`):** Kuyruk hücre başınadır, editörün iş birimi ise tablodur. Rapordaki blok `dogrulama` ile `sayisal` tablolarını birleştirerek hesaplanır; yeni tablo ya da veritabanı açılmaz, `dogrulama_kuyrugu` ve `dogrulama_nedenleri` aynı anlamda kalır. Alanlar: `kuyruk_satiri`, `incelenecek_tablo` ((köken, tablo) çiftleri), `siniflar` (tablo_okunamadi, istatistik_satiri, etiket_yok_tanimlayici_olabilir, birim_ust_baslikta_olabilir, birim_belgede_yok, insan_incelemesi), `en_buyuk_tablolar` (ilk 10). Ön tarama doğrulama değildir; hiçbir kayıt doğrulanmış sayılmaz ve ana hazineye yazılmaz.

**Yeniden işleme:** Eski kayıtlarda ilk sütunun ham değeri saklanmadığı için geriye dönük düzeltme yapılamaz. `belge_isleme.yeniden_isleme_parti` (varsayılan 0 = kapalı) eski ayrıştırıcı sürümüyle işlenmiş belgeleri, yeni belgelerden sonra kalan bütçeyle, en çok doğrulama satırı olandan başlayarak koşulsuz yeniden indirir ve işler. Eski satırlar ancak yeni çözümleme başarılı olursa silinir. Sunucuda açmak editör onayı ister; TURJAF 1808 tek başına Docling'de yaklaşık 350 sn sürdüğü için parti 1 önerilir. Ölçüm: `reports/dogrulama-kuyrugu/OLCUM.md`.

**Tekillik ve köken:** Belge içerik özetiyle tekildir; farklı adreslerden gelen aynı dosya tek belgedir (`kopyalar`), mükerrer oranı raporda. Aynı kökenli kayıtlar bağımsız doğrulama sayılmaz; her kayıt `koken` taşır.

**Docling kurulumu:** Docling (torch CPU) ağırdır ve sunucuda editör kararıyla kurulur. Kararın iki yolu vardır: sunucudaki `/etc/agroengine/docling-enabled` dosyası ya da depodaki `deploy/server/docling-enabled` kaydı (editör kararı, 13 Aralık 2026, #419). Depodaki kayıt kurulumda sunucuya kopyalanır. Model dosyaları (sayfa düzeni, tablo yapısı, form alanı) kurulumda bir kez `/var/lib/agroengine/docling-modeller` klasörüne indirilir (`tob_belge.modelleri_indir`). İndirilemezse `docling-modeller.json` dosyasına "ortam_hatasi" yazılır; bu belge hatası sayılmaz. Döngü modelleri yeniden indirmez: `DOCLING_ARTIFACTS_PATH` ile bu klasörü kullanır ve `HF_HUB_OFFLINE=1` ile çalışır. Docling kurulamazsa `tob_belge` metin tabanlı PDF'lerde pdfplumber ile sürer. Docling, pdfplumber ve künye listesinin üçü birden yoksa adım istek göndermeden atlanır.

**Sınanma durumu:** Testler sahte Docling belgesiyle çalışır (`tests/test_tob_belge.py`). Bu bulut oturumunda Docling kurulamadı (torch CPU deposu ağ politikasıyla kapalı) ve `gov.tr` adreslerine erişilemedi. Gerçek TAGEM PDF'iyle ilk deneme sunucuda Docling kurulduktan sonra yapılacak; bellek tüketimi (2 GB servis sınırı) o denemede ölçülmelidir.

**Pilotlar:** `pilotlar` raporu artık işlenmiş belgelerden kaynak, kurum, yıl, yöntem, bulgu (verim alıntısı), ekonomik etki ve uygulanabilirlik verir; belgede yoksa "kanıt gerekli" yazar.

## Tamamlayıcı parçalar (13 Aralık 2026)

| Talimat | Nasıl karşılandı |
|---|---|
| §3 site haritaları | robots.txt'de ilan edilen site haritaları (dizin dahil, kaynak başına en çok 3 dosya) okunur; kurumun alan adındaki belge adresleri `belge` tablosuna girer, metin adresteki dosya adıdır |
| §4 bilgi türleri | `konu_sozlugu` (19 tür: araştırma projesi, ıslah, tescilli çeşit, bölge verim denemesi, gübreleme, sulama, hastalık-zararlı, biyolojik mücadele, hayvan besleme, yem bitkileri, hayvan ıslahı, mekanizasyon, teknoloji, maliyet, iklim-kuraklık, toprak verimliliği, hasat-depolama, tarım ekonomisi, teknik yayın); işlenen her belge sözcük eşleşmesiyle sınıflanır, raporda `kapsam.konular` |
| §4 dönem önceliği | Kuyrukta adresinde ya da bağlantı metninde 2010-2029 yılı geçen belge önce işlenir; eski arşiv kapsam dışı bırakılmaz |
| §5 araştırmacılar, deneme süresi | Ön kısımdaki "Proje Yürütücüsü / Hazırlayan / Yazarlar:" satırları; "2021-2023 yılları", "iki yıl süreyle" gibi süre cümleleri |
| §6 il düzeyi bilgi | `yerel_bilgi_sozlugu` (13 kategori: ekim-hasat takvimi, ürün deseni, üretim miktarı, hastalık-zararlı uyarısı, zirai don-kuraklık, destek, demonstrasyon, çeşit denemesi, eğitim, sulama, yerel proje, hayvancılık istatistiği, yatırım); il sitelerinin bağlantı metinleri sınıflanır (`yerel` tablosu) |
| §6 81 il envanteri | Raporda `il_envanteri`: her il için adres, doğrulama, erişim durumu (ölçülmediyse "olculmedi"), belge, ilçe bağlantısı ve yerel bilgi kategorileri |
| §7 motor entegrasyonu | `tob_belge.kanitlar()` okuma noktası; bilim motoru (`arastirma_yurutucu.motor_bilim`) ürün anahtarıyla eşleşen TOB/TAGEM belgelerini kaynağıyla verir. Derin araştırma sunucuda `--tob-durum` ile bağlanır. Aynı başlıklı yayınlar tek köken grubudur (`bagimsiz_koken`) |
| §8 benzersiz kayıt | Profilde kaynak başına `benzersiz_kayit` (aşama 2 sayısal kayıtları) |
| §13 rapor | Bilimsel araştırma kaydı (yöntem bölümü ya da deneme deseni bulunan belge), il ve ilçe kapsamı, durum dosyası boyutu. "etiket_ve_birimli" kayıt yapısal denetimdir, editör doğrulaması değildir |

Sözcük eşleşmesi yaklaşıktır: bir konu ya da kategori etiketi belgenin o konuda bulgu içerdiğini kanıtlamaz, yalnız aramayı daraltır.

## Bilimsel yayınlar ve Bakanlığın açık kanalları (#419 devam, 13 Aralık 2026)

### Kullanım amacı

Editör kararı, 13 Aralık 2026:

- Yayınlar yalnız bilgi çıkarımı için kullanılır: bulgu, sayı, yöntem ve künye.
- Yayın, yeniden dağıtım ve ticari kullanım yoktur. Yayında kaynak bağlantısı verilir.
- Ham PDF ve özet metni depoya, data dalına ve siteye girmez.
- Hazineye yalnız şunlar yazılır: kısa alıntı (en çok 300 karakter), sayfa numarası, tablo yeri (no, sayfa, boyut) ve künye. Tablo ve şekil kopyalanmaz.
- Siteye giden taslakta yalnız bulgu, sayı ve kaynak bağlantısı yer alır; editör onayı şarttır.

### Künye listesi (kodla üretilir)

`scripts/tob_openalex.py`, kurumları OpenAlex'in Türkiye kurumlarından seçer. Kurum listesi elle yazılmadı. Bir kurum şu durumlardan birinde seçilir:

- Ana sayfasının alan adı Bakanlık ya da bağlı kuruluş alan adıdır.
- Soy ağacında Bakanlık vardır.
- Bakanlık kaydında öncül ya da ardıl olarak geçer.

Yayınlar `authorships.institutions.id` filtresiyle alınır; yazarlardan birinin kurumu listede olmalıdır. OpenAlex'te kurum kaydı olmayan TMO, TİGEM ve ESK için yazar adres metni aranır; yalnız Türkiye yazarlı yayınlar alınır. Adres eşleşmesi kurum kimliği kadar kesin değildir.

Tekillik OpenAlex kimliği ve DOI ile sağlanır. Bir yayın birden çok kurumdan gelirse tek kayıt olur ve kurumları listelenir.

Eski adlar:

| Ad | Sonuç |
|---|---|
| Gıda, Tarım ve Hayvancılık Bakanlığı | OpenAlex'te var |
| Orman ve Su İşleri Bakanlığı | Bakanlığın öncülü olarak var |
| Tarım ve Köyişleri Bakanlığı | "kayıt yok" (tahminle eşleştirilmedi) |

İlk üretimin sayıları (`config/tob_openalex.json` → `ozet`, 2026-12-13):

| Ölçü | Değer |
|---|---|
| Kurum | 19 |
| Kurum başına yayın toplamı | 8462 |
| Benzersiz künye | 7585 (tekilleştirme oranı %10.36) |
| 2010–2026 | 7123 |
| Açık erişim | 5782 |
| Açık PDF adresi | 4649 (CC lisanslı 2511, lisansı belirtilmemiş 2090) |
| Kapalı erişim | 1803 |
| Yalnız adres eşleşmesiyle gelen | 213 |

OpenAlex, imleçle sayfalama için API anahtarı istiyor ve anahtar kullanıcının e-postasıyla alınıyor. Anahtar alınmadı. Bunun yerine sorgu yıl aralıklarına bölünür ve sayfa numarasıyla okunur. Erişim kuralları:

- saniyede en çok 1 istek
- 429 ve 5xx yanıtında Retry-After ya da artan bekleme
- User-Agent `AgroEngineResearch`; e-posta ya da kişisel bilgi gönderilmez

### Lisans kuralı

Kural `config/bilim_tam_metin.json` → `lisans_kurali` içindedir.

| Erişim | İşlem |
|---|---|
| CC lisanslı açık erişim | Önce işlenir |
| Lisansı belirtilmemiş ya da CC dışı lisanslı açık erişim | Yalnız bilgi çıkarımı için işlenir. Kayıtta "lisans: belirtilmemiş; kullanım: yalnız bilgi" ya da "lisans: <ad>; kullanım: yalnız bilgi" yazar |
| Kapalı erişim (ücretli ya da giriş gerektiren) | Tam metni işlenmez; yalnız künye ve OpenAlex özetinden bilgi çıkarılır |

Şunlar hiçbir durumda işlenmez:

- robots yasağı olan adres
- PDF yerine giriş ya da engel sayfası dönen adres (`pdf_degil`)

### Belge hattı (yalnız sunucuda)

`tob_belge` adımı her çalışmada şunları yapar:

1. Künye listesindeki açık PDF'leri kuyruğa ekler (`kunye_yukle`). Sıra: CC lisanslılar, kurum sitelerinin belgeleri, sonra "yalnız bilgi" belgeleri. Her grupta 2010–2026 önce gelir.
2. PDF'leri işler:
   - Her adreste robots.txt denetlenir.
   - İndirme `source_files.fetch` ile yapılır (ETag ve SHA-256).
   - Yayıncı başına en az 10 sn beklenir. 429 ya da 503 alan alan adı o çalışmada bir daha denenmez; Retry-After süresi kadar ertelenir.
   - Çözümleyici Docling'dir. Docling kurulu değilse metin tabanlı PDF için pdfplumber kullanılır; mimari aynı kalır. İngilizce bölüm adları da tanınır.
   - Model dosyası indirilemezse kayıt `ortam_hatasi` olur, belge hatası sayılmaz ve kalan belgeler o çalışmada denenmez.
3. Kapalı erişim dahil künyelerden OpenAlex özetiyle bilgi çıkarır (`ozet_bilgi`, çalışma başına 200 yayın, 50'lik toplu istek). Kapalı erişimli yayınlar önce gelir. Özet metni saklanmaz.

Rapor `tob-belge.json` → `kunye` bölümüdür: kuyruktaki belgeler, kullanım türü, işlenen PDF, sayısal veri çıkan belge ve özet bilgisi.

### Bakanlık alt alan adları ve ağ teşhisi

Envantere `olculmedi` durumuyla eklenenler (adresler OpenAlex/ROR kaydından ve sunucu keşfinin dış bağlantılarından):

- 9 TAGEM enstitüsü: `arastirma.tarimorman.gov.tr/<yol>`
- 3 veteriner kontrol enstitüsü
- kutuphane., bulten. ve akademi. alt alan adları

Adres düzeltmeleri:

- Eski alan adları yenileriyle eşlenir: `arastirma.tarim.gov.tr`, `vetkontrol.tarim.gov.tr`, `www.tarim.gov.tr` (`alan_adi_karsiliklari`).
- Resmî adreslerde http ve `http://…:80` site haritası adresleri https'e çevrilir.

Ajan vekil sunucusunun reddi ve bağlantı sıfırlaması `ortam_ag_kisitlamasi` olarak sınıflanır. Geliştirme ortamı kurum erişiminin ölçütü değildir.

### Ana site ve izin

`tob-erisim.json` → `ana_site` şunu yazar: "robots_yasagi; açık kanallardan N yayın; izin taslağı hazır". Bu durum başarı sayılmaz. İzin başvurusu taslağı `docs/izin-basvurusu/tarim-orman-bakanligi.md` dosyasındadır: kişisel bilgiler yer tutucudur ve başvuruyu yalnız editör gönderir.

### Kabul ölçütleri (sunucu raporuyla gösterilir)

Aşağıdaki ölçütler `tob-erisim.json` → `kabul` ve `tob-belge.json` → `kunye` bölümlerinden okunur. HTTP 200 tek başına başarı sayılmaz.

| Ölçüt | Hedef |
|---|---|
| Sunucudan okunan enstitü | En az 10 |
| Okunan Bakanlık alt alan adı | En az 3 |
| İşlenen PDF | En az 5 |
| Kaynaklı sayısal veri çıkarılan belge | En az 3 |

Bu belge yazılırken sunucu ölçümü yoktu. Ölçütler sunucuya kurulumdan sonraki döngülerde ölçülecek.


## Okuma protokolü düzeltmesi (14 Aralık 2026)

Mustafa'nın isteği: TAGEM ve enstitüleri, 81 il tarım ve orman müdürlüğü ve DSİ verisi izin verilen her yoldan çekilsin. Sunucu tarayıcısı robots.txt'ye uymayı sürdürür; kimlik taklidi, engel ya da CAPTCHA aşımı yoktur, TLS doğrulaması kapatılmaz.

### Önceki ölçüm: neden okunamıyordu

Sunucu raporu (`server-status.json` → `tob_erisim`, 14 Ara 2026 15.11 TSİ): 113 kaynağın 5'i okundu. Hata dağılımı:

| Neden | Kaynak | Gerçek durum |
|---|---|---|
| `sharepoint` | 96 | 81 il müdürlüğü ve araştırma portalındaki enstitüler SharePoint ile kurulu. Sayfa okunuyordu, ama gövdede `_layouts/` stil bağlantısı geçtiği için `icerik_sinifi` sayfayı içeriksiz saydı ve bağlantılar hiç çıkarılmadı. Kutu ölçümünde Adana ana sayfasında 100'ü aşkın bağlantı, "Yayınlarımız" sayfasında 15 PDF var. |
| `robots_yasagi` | 10 | www.tarimorman.gov.tr (genel müdürlükler ve TAGEM), istatistik.tarimorman.gov.tr ve dsi.gov.tr robots.txt'de yalnız arama motorlarına izin verir, `User-agent: *` için `Disallow: /` yazar. Yasak gerçektir. |
| `http_404` | 1 | TAGEM'in kayıtlı adresi (arastirma.tarimorman.gov.tr/tagem) yanlıştı. TAGEM sayfaları ve belgeleri www.tarimorman.gov.tr/TAGEM altında, yani robots yasağının içinde. |
| `robots_erisilemez` | 1 | kutuphane.tarimorman.gov.tr: TLS el sıkışması zaman aşımı (sunucu ve kutu). |

### Yapılan değişiklik

`config/tob_kurumlari.json` → `okuma_protokolu` (şemalı) ve `app/tob_envanter.py`:

1. **SharePoint:** Bağlantı içeren SharePoint sayfası okunmuş sayılır, sayfaya `platform: sharepoint` yazılır. Yalnız bağlantısı `sharepoint_en_az_baglanti` değerinin (5) altında kalan sayfa `sharepoint` nedeniyle başarısız sayılır.
2. **İkinci katman:** Okunan ana sayfadaki aynı alan adı bağlantılarından metni ya da yolu `derin_anahtar_sozcukler` içerenler (yayın, istatistik, brifing, tarımsal veri, rapor, faaliyet, tarım takvimi, ürün deseni, çiftçi kayıt, bülten, sonuçlanan projeler…) kaynak başına en çok `derin_sayfa_siniri` (6) sayfa okunur. `derin_haric_sozcukler` (ihale, personel, sınav, KVKK…) geçen bağlantılar okunmaz. Her sayfa için robots.txt yeniden sorulur.
3. **Kibar aralık:** Aynı alan adına iki istek arasında en az `istek_araligi_sn` (1 sn) beklenir; robots.txt istekleri de bu sınıra girer (`Nazik`).
4. **Belge yolları:** `/BelgelerArsiv/` ve `/SiteAssets/` belge yolu sayılır. Eski `<il>.tarim.gov.tr` alan adı `<il>.tarimorman.gov.tr` adresine çevrilir (site haritaları eski adı taşıyor).
5. **DSİ, izinli yol:** DSİ'nin faaliyet raporları, performans programı ve mali durum raporu Bakanlık belge sunucusunda (cdniys.tarimorman.gov.tr) da yayımlanıyor. Bu sunucunun robots.txt'si HTTP 404 döner; RFC 9309'a göre izinlidir. Bu belgeler `dogrudan_belgeler` ile kuyruğa eklenir, `app.tob_belge` indirmeden önce robots.txt'ye yeniden bakar.
6. **Tarayıcı listesi:** Robots yasağı, 403, TLS hatası, zaman aşımı ya da JavaScript yüzünden okunamayan sayfalar ve `tarayici_belgeleri` içindeki değerli belgeler `tarayici-indirme-listesi.json` dosyasına yazılır (adres, kurum, ne olduğu, neden önemli, engel). Bu adreslere sunucudan istek gitmez; liste kutudaki tarayıcıyla, insan hızında tek tek indirilir.
7. **TAGEM ve enstitüler:** TAGEM kaydı www.tarimorman.gov.tr/TAGEM adresine düzeltildi (`robots_yasagi_olasi`). Kutuda doğrulanan 4 enstitü eklendi: batem, tarlabitkileri, marem, pamuk. Çukurova (cukurovataem) web aramasıyla bulundu ve `olculmedi` durumunda.
8. **İl keşif yolu:** Var olmayan `/Haber` ve `/Duyuru` yolları yerine `/HaberArsivi` kullanılır. Yayın ve istatistik sayfaları ikinci katmanda bulunur, çünkü menü numaraları ilden ile değişir. İl adları yine `il_merkezleri.json` dosyasından gelir.

### DergiPark

DergiPark robots.txt'si `User-agent: *` için `/tr/journal/`, `/tr/search` ve `/api/` yollarını kapatır. Yorumdaki kullanım ilkesi toplu tarama ve toplu PDF indirmeyi yasaklar. Bu yüzden enstitü dergileri DergiPark'tan taranmaz. Künyeler OpenAlex'ten gelir (`tob_openalex`, açık kanal yayınları); tek tek gereken makaleler kutudaki tarayıcıyla açılır.

### Etki

Değişiklik sunucuda deploy sonrası çalışır. Ölçüm sunucunun bir sonraki `tob_erisim` döngüsünde `server-status.json` → `tob_erisim` (`okuma_protokolu`, `tarayici_listesi`) alanlarına yazılır. Kutu ölçümü gösterge niteliğindedir: kutunun ağ çıkışı gov.tr adreslerinde sık sık zaman aşımına düşüyor, bu yüzden yalnız sunucu ölçümü esas alınır.
