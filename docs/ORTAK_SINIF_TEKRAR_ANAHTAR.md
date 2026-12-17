# Teknik iyileştirme önerisi: ortak sınıflandırmada aynı anahtarı taşıyan kayıtlar

**Tür:** iyileştirme, hata değil. +3.012 ek sürüm satırı hata olarak sınıflanmaz; mevcut anahtar tasarımının
beklenen sonucudur. Veri kaybı ve gerçek mükerrer yoktur.
**Durum:** açık, ayrı geliştirme (issue #511). Bellek optimizasyonuna (`claude/bellek-akis`) dahil **değildir**; o dal
sınıflandırma davranışını aynen korur ve bu davranışı da değiştirmez.
**Etki alanı:** yalnız ortak sınıflandırmanın **test** veritabanı (`ortak_sinif_test.sqlite`, `sinif_gecmisi`).
Araştırma arşivi (`research.duckdb`) salt okunur açılır; ona yazım yoktur ve etkilenmez.
**Bulunduğu yer:** 17 Aralık 2026 bellek karşılaştırmasının kesinti/yeniden koşu testi.

## Gözlem
Aynı veri kopyasında (`research.duckdb`, SHA-256 `84b9c2537c6c7a9c…`), aynı test veritabanı üzerinde
`karsilastir` ikinci kez çalıştırılınca `sinif_gecmisi` 193.728 → 196.740 satıra çıkar (+3.012).

> **+3.012 satır, 3.012 mükerrer kayıt değildir.** Bunlar aynı anahtara düşen ve kararı farklı olan adaylar için
> yazılan **ek sürüm satırlarıdır**. Denetime göre gerçek mükerrer (birebir aynı) kayıt sayısı **0**'dır.
- 6975fb5 (eski) ve bellek optimizasyonu dalı birebir aynı sonucu verir: bu yeni bir hata değildir.
- Her koşu: `yeni_surum` 1.506 (kural) + 1.506 (son), `ayni` 197.612.
- Koşu içinde aynı anahtara 44'e kadar sürüm yazılır (ilk koşuda 210 anahtar, sürüm 2 ve üstü).

## Ölçüm: 8.193 "yinelenen anahtar" ne?
`mutabakat.yinelenen_anahtar = 8.193`, aynı `anahtar`ı taşıyan **fazla** kayıt sayısıdır. Bu, kayıtların
mükerrer olduğu anlamına **gelmez**. Analiz salt okuma ile yapıldı; veri kopyasının SHA'sı değişmedi.

| Kayıt | Değer |
|---|---|
| Okunan kayıt | 199.118 |
| Farklı anahtar | 190.925 |
| Birden çok kaydı olan anahtar | 3.443 |
| Fazla kayıt (yinelenen_anahtar) | 8.193 |

| Sınıf | Anahtar | Fazla kayıt | Tablo | Açıklama |
|---|---:|---:|---|---|
| 1. Birebir aynı kayıt (gerçek mükerrer) | **0** | **0** | — | Tüm alanları aynı iki kayıt yok |
| 2. Aynı anahtarda farklı sürüm özeti (digest) | 0 | 0 | — | Sürümler anahtara digest ile ayrılıyor |
| 3. Aynı metin, farklı üst alan | 3.233 | 6.892 | `intake_sightings` | Aynı haber sürümünün **farklı tarihlerdeki görülmeleri** |
| 4. Farklı içerik, sürüm özeti yok | 210 | 1.301 | `turkey_candidates` 138, `world_candidates` 72 | Aynı boşluğa (`gap_id`) bağlı **farklı URL/başlıklı adaylar** |

Sınıflandırma kararı (durum, sınıf, motor, neden, yöntem) aynı anahtardaki kayıtlar arasında:
- sınıf 3: 3.233 anahtarın hepsinde aynı. Test veritabanında ek sürüm üretmez (`ayni`).
- sınıf 4: 199 anahtarda farklı, 11 anahtarda aynı. Ek sürümlerin kaynağı bunlardır.

## Mimari ilke: üç ayrı olay
| Olay | Örnek | Kimlik | İlişki |
|---|---|---|---|
| Aynı haberin yeniden görülmesi | `intake_sightings` (6.892) | `identity` + `digest` + `observed` | sürüme bağlı görülme olayı, yeni bilgi kaydı değil |
| Aynı boşluğa bağlı farklı adaylar | `turkey_candidates`, `world_candidates` (1.301) | `gap_id` + `url` | aynı boşluğun ayrı adayları, her birinin kendi kararı |
| Birebir aynı kaydın tekrar gelmesi | şu an 0 | tüm alanlar | gerçek mükerrer, tek kayıt; geliş sayısı ayrıca izlenir |

AgroEngine bu üç olayı ayrı kimlik ve ilişki kurallarıyla yönetmelidir. Anahtar tasarımı değiştirilirken
**6.892 gözlemin ve 1.301 farklı adayın kimlikleri korunmalıdır**: birleştirme, kayıp ya da üzerine yazma olmamalıdır.

## Kök neden
`app/ortak_sinif.py::_kararli_anahtar`, tablonun birincil anahtarının tamamını anahtara katmıyor.

| Tablo | Birincil anahtar | Sınıflandırma anahtarı | Düşen alan |
|---|---|---|---|
| `turkey_candidates`, `world_candidates` | `(gap_id, url)` | `depo|gap_id:` | `url` |
| `intake_sightings` | `(identity, digest, observed)` | `depo|identity:digest` | `observed` |

Sonuç olarak farklı kaynak kayıtları tek sınıflandırma kimliğine düşer. Sınıf 4'te bu kayıtların kararları
farklı olduğundan `kararlari_yaz` her birini bir önceki sürümden farklı görür ve sırayla yeni sürüm yazar.
Bu yüzden aynı koşu tekrarlanınca sürüm sayısı artar (idempotent değil). Tek bir anahtarın "son kararı"
da hangi adayın en son okunduğuna bağlıdır.

## Etki (hata değil, tasarım sonucu)
- Veri kaybı yok: kaynak kayıtların hepsi okunur ve sınıflandırılır; araştırma arşivine yazım yoktur.
- Test veritabanında gereksiz **sürüm** birikmesi (koşu başına +3.012 sürüm satırı; mükerrer kayıt değil).
- Sınıf 4'te bir boşluğun 1.301 adayının kararı ayrı kimlikle izlenemiyor; anahtar başına yalnız son
  okunan adayın kararı "son karar" görünüyor. Bilgi silinmiyor ama ilişki kimliği belirsiz.
- `yinelenen_anahtar` metriği mükerrer kayıt gibi okunabiliyor; gerçekte 0 mükerrer var.

## Teknik öneri (ayrı dal ve ayrı PR; onay olmadan uygulanmaz)
1. **Anahtar = tablonun birincil anahtarının tamamı.** `_kararli_anahtar`, `config/sinif_sozlugu.json`
   içindeki tablo sözleşmesinden PK sütunlarını alsın:
   - `turkey_candidates|<gap_id>|<url özeti>`
   - `intake_sightings|<identity>:<digest>@<observed>`
   Bu, anahtar değişimidir. Mevcut test veritabanındaki geçmiş korunmalı, eski ve yeni anahtar ilişkisi
   bir eşleme tablosuyla tutulmalı. Silme ya da yeniden yazma yapılmamalı.
2. **Görülme kayıtları ayrı sınıflandırılmasın.** `intake_sightings`, sınıflandırmada sürümün (`intake_versions`)
   görülme olayıdır. Karar `identity:digest` başına bir kez verilsin, görülme tarihleri sayı ve tarih listesi
   olarak eklensin. Sınıflandırma sonucu değişmez; 6.892 fazla kayıt "görülme" olarak raporlanır.
3. **Metrik ayrımı.** `mutabakat` ayrı ayrı göstersin:
   - `ayni_anahtar_birebir_ayni` (gerçek mükerrer);
   - `ayni_anahtar_farkli_gorulme`;
   - `ayni_anahtar_farkli_icerik`;
   - `ayni_anahtar_farkli_surum`.
4. **Kabul ölçütleri.**
   - Aynı veriyle ikinci koşu: `yeni_surum = 0`.
   - Kaynak kayıt kaybı 0, sürüm geçmişi kaybı 0, yanlış birleştirme 0.
   - Sınıf 1–3 kayıtların kararları değişmez.
   - Sınıf 4'te her adayın kendi kararı olur.
   - Eski anahtarla yazılmış test geçmişi silinmez.

## Uygulama ve test planı (karar: 17 Aralık 2026)
- Bu model `claude/tekrar-anahtar-raporu` dalında **öneri** olarak kalır.
- Uygulama **ayrı bir geliştirme dalında** yapılır ve **ayrı PR** açılır. Bellek optimizasyonundan (`claude/bellek-akis`) bağımsızdır.
- **Kod yazımına ve birleştirmeye başlamadan önce kullanıcı onayı beklenir.**

Kabul testleri (her senaryo ayrı test):

| # | Senaryo | Beklenen |
|---|---|---|
| T1 | **Aynı haber farklı günlerde gelir** (6.892 gözlem) | **Yeni bilgi kaydı oluşmaz**; **görülme geçmişi kaybolmaz** (her `observed` tarihi kayıtlı ve sayılabilir) |
| T2 | **Aynı boşluğa bağlı farklı adaylar** (1.301 aday) | Her aday **kendi kimliğini ve kararını** korur; adaylar tek kayda **indirgenmez** |
| T3 | **Birebir aynı kayıt tekrar gelir** (gerçek mükerrer) | Tek kayıt kalır; **yeni kayıt ya da yeni sürüm oluşmaz**; geliş sayısı izlenir |
| T4 | **Eski kayıtlarla geriye dönük uyumluluk** | Eski anahtarlı test geçmişi silinmez, değişmez. Eski→yeni eşleme kayıt kayıt doğrulanır: kaynak kayıt kaybı 0, sürüm geçmişi kaybı 0, yanlış birleştirme 0 |
| T5 | **Aynı veriyle ikinci koşu** | `yeni_surum = 0`, satır sayısı değişmez |
| T6 | **Gerçek veri kopyası** | Korunan kaynak arşivin SHA-256 özeti değişmez; çalışma kopyalarında mantıksal veri eşitliği ayrıca doğrulanır (ayrıntı aşağıda) |

### T6 ayrıntısı: gerçek veri kopyasıyla doğrulama
1. **Korunan kaynak:** gerçek data arşivinin değişmez bir kopyası alınır. Dosya salt okunur yapılır (`chmod a-w`), testler ona hiç yazmaz.
2. **Başlangıç kaydı:**
   - korunan kaynağın SHA-256 özeti;
   - **tablo bazında kayıt envanteri** (tablo → satır sayısı, birincil anahtar listesi özeti, içerik özeti).
3. **İzole test kopyaları:** T1–T5 yalnızca korunan kaynaktan türetilen ayrı çalışma kopyalarında koşar. Her senaryonun kendi kopyası olur; kopyalar birbirini etkilemez.
4. **Sıfır olması gerekenler:**
   - kayıp kayıt;
   - yanlış birleştirme;
   - kaybolan görülme geçmişi;
   - aynı veriyle ikinci koşuda yeni sürüm.
5. **İki ayrı doğrulama (karıştırılmaz):**
   - **SHA-256:** yalnız **korunan kaynak arşivin** değişmediğini kanıtlar. Testlerin koştuğu çalışma kopyasının özeti değişebilir; bu beklenir ve başarısızlık sayılmaz.
   - **Mantıksal veri eşitliği:** çalışma kopyasındaki kayıtlar kaynakla kimlik ve içerik bazında karşılaştırılır: her kaynak kaydı aynı içerikle var mı, yeni anahtarla eşleşiyor mu, görülme tarihleri eksiksiz mi.
6. **Raporlama:** sonuçlar tablo bazında ve kayıt kimliği bazında verilir. Kayıp, yanlış birleştirme veya kaybolan görülme varsa ilgili kimlikler tek tek listelenir.

### Güvenlik ayrıntıları (onaylı test planına ek)
- **Kaynak SHA-256 test öncesi ve sonrası** ölçülür ve karşılaştırılır. Fark varsa test başarısızdır.
- **Yazma izni yokluğu doğrulanır.** Test süreci salt okunur kaynağa yazmayı dener (açma, ekleme, yeniden adlandırma) ve bunun **reddedildiği** kaydedilir. Yazma kabul edilirse test durur.
- **Süreç yetkisi de doğrulanır; dosya izni tek başına yeterli değildir.** 17 Aralık 2026'da bu çalışma ortamında
  denendi: süreç **root (uid 0)** olarak çalışıyor ve root, salt okunur (`a-w`) dosyaya **yazabildi**. Bu yüzden
  kaynağa erişen test süreci:
  - **yetkisiz bir kullanıcıyla** çalışır (`setpriv --reuid=65534 --regid=65534 --clear-groups`);
  - **tüm yetenekleri (capabilities) kaldırılmış** olarak çalışır (`--inh-caps=-all --bounding-set=-all`).

  Testin başında süreç kimliği (`uid`, `gid`) ve `CapEff` / `CapBnd` değerleri rapora yazılır. Uid 0 ya da sıfırdan
  farklı bir yetenek görülürse test başlamaz. Aynı denemede yetkisiz süreç kaynağı okuyabildi; ekleme, yeniden
  adlandırma ve yeni dosya oluşturma reddedildi.

**Yetki denemesinin sonucu (17 Aralık 2026, bu çalışma ortamı):**

| Kontrol | Sonuç |
|---|---|
| Test sürecinin kullanıcısı | `nobody` (uid 65534, gid 65534; ek grup yok) |
| Linux yetenekleri | tümü kaldırıldı (`CapEff=0000000000000000`, `CapBnd=0000000000000000`) |
| Korunan kaynağı okuma | başarılı |
| Ekleme (append) | reddedildi (Permission denied) |
| Yeniden adlandırma | reddedildi (Permission denied) |
| Kaynak dizinde yeni dosya | reddedildi (Permission denied) |
| Kaynağa müdahale | yok; içerik deneme öncesiyle aynı |

Karşılaştırma: aynı ortamda root, salt okunur dosyaya yazabildi. Bu yüzden T6'da yetkisiz kullanıcı ve yeteneksiz
süreç **zorunludur**. Uygulama testinin raporunda kullanıcı kimliği (`uid`, `gid`, gruplar), yeteneklerin kaldırıldığı
(`CapEff`, `CapBnd`, `CapPrm`) ve her reddedilen yazma denemesinin sonucu (işlem, hedef, hata) **saklanır**.
- **Eski→yeni anahtar eşlemesi kalıcı rapor** olarak saklanır. Raporda her satır için şunlar yer alır: eski anahtar, yeni anahtar(lar), tablo, kaynak birincil anahtarı, eşleme yöntemi, sonuç. Rapor test çıktısıyla birlikte arşivlenir; üzerine yazılmaz.
- **Birden çok eşleşme otomatik karara bağlanmaz.** Bir eski kayıt birden fazla yeni kayıtla eşleşirse ne birleştirme ne seçim yapılır; kayıt **inceleme** listesine ayrılır.
- **Tutarsızlıkta durma.** Kayıp kayıt, yanlış birleştirme, kaybolan görülme, beklenmeyen yeni sürüm ya da kaynak SHA farkı görülürse test **durur**. İlgili **kayıt kimlikleri** raporlanır; kısmi sonuç başarı sayılmaz.

### Onay durumu
- **T1–T6 test planı: onaylandı** (17 Aralık 2026).
- **Tekrar anahtarı değişikliğinin kodlanması ve birleştirilmesi: henüz onaylanmadı.** Ayrı onay beklenir.

### Dalların ayrılığı
| Çalışma | Dal | İçerik |
|---|---|---|
| Bellek optimizasyonu | `claude/bellek-akis` (`ede860d`) | akış tabanlı okuma, tek hazırlama, seçici `_kayit`, bellek ölçümleri. Kayıt kimliğine dokunmaz |
| Tekrar anahtarı | ayrı geliştirme dalı (onaydan sonra açılacak) | T1–T6, eski→yeni anahtar eşlemesi, kayıt kimliği düzenlemesi |

İki çalışma birbirinin sonuçlarını etkilemez. Biri diğerinin dalına taşınmaz, ölçümleri ve testleri ayrı yürütülür.


## Kanıt dosyaları (oturum çalışma alanı)
- Analiz betiği ve çıktısı: `tekrar/analiz.py`, `tekrar/analiz.json` (salt okuma).
- İkinci koşu karşılaştırması: `bel2/ikinci/` (eski ve yeni kod: +3.012 satır, aynı).
