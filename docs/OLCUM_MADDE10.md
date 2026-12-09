# Madde 10: Aday kayıtların dürüst ölçümü (9 Aralık 2026)

Talimat: "Bilimsel kalite ve hedefler için uygulama talimatı (9 Aralık 2026)", madde 10.
Komut: `python -m app.target_progress audit` (hazineye yazmaz; arşivin kopyası salt okunur açılır).
Kayıt tanımı (aşamalı bilgi hazinesi ölçümleri, Mustafa, 9 Aralık 2026): `docs/KAYIT_TANIMI.md`. **Not:** Bu belgedeki sayılar eski mükerrer anahtarıyla (değer ve birim dahil, kaynak yok) ölçüldü. Kayıt tanımıyla anahtar kaynak + il + ürün/tür + dönem + gösterge oldu; aynı anahtarda farklı değer "çelişkili" sayılır ve tek kayıt kalır. Aynı sayıyı farklı kaynaklar yayımlıyorsa (FAOSTAT ve TÜİK) artık iki kayıttır (canlı arşiv kopyasında 406 gösterge gözlemi önceden TÜİK mükerreri sayılıyordu).

## 1. "9.114 aday kayıt" nereden geliyor

- **Dosya:** `data` dalı, `archive/TARGET_PROGRESS.md` ve `archive/target-progress.json`, satır
  "Durumlara göre kayıtlar: aday 9114, künye 87, doğrulandı 68, editör onaylı 23".
- **Commit'ler:** `a991267` (2026-12-09 02:45 UTC, 05:45 TSİ) ve `5e5cb95` (04:21 UTC, 07:21 TSİ).
  Sonraki `d23fe01` (05:14 UTC, 08:14 TSİ) commit'inde sayı 9179 oldu (bilgi kayıtları 3529 → 3594).
- **Kod:** `app/target_progress.py` → `measure(db)["status_counts"]["aday"]`. Tablo dökümü (`by_table`):

| Tablo | Aday |
|---|---|
| knowledge_entries (en son sürüm, durumu aday) | 3529 |
| indicator_verifications (doğrulanmamış, tekil ölçü) | 3 |
| indicator_observations | 2716 |
| cost_observations (reddedilen ve onaylı hariç) | 2538 |
| turkey_candidates | 328 |
| **Toplam** | **9114** |

- **Yeniden üretim:** `git show a991267:archive/research.duckdb > /tmp/r.duckdb` (SHA-256 `6eec1271…a623b`) ve
  `measure()` → `aday 9114`. Yeni `candidates()` aynı kurallarla kayıtları tek tek listeler; sayı rapordakinden
  farklıysa komut durur.

`knowledge_entries` içindeki 3529 aday kaydın türleri: haber (`development`, intake) 2725, kaynak güvenilirliği
ölçümü (`source_reliability`, sistem) 598, kurumsal eksik (`institutional_gap`, sistem) 104, öneri sonucu
(`recommendation_outcome`, sistem) 97, elle girilen araştırma künyesi 5.

## 2. Denetim yöntemi

Her kayıt dört denetimden geçer. "Denetlenmedi" ve "denetlenemedi" **geçti sayılmaz**.

1. **Köken:** Sistemin kendi ürettiği kayıt (kaynak güvenilirliği, kurumsal eksik, öneri sonucu; `origin = system`)
   motor çıktısıdır, bağımsız kanıt değildir: kalır.
2. **Mükerrerlik:** Aynı bilgi bir kez sayılır. Anahtar: haberde normalize başlık ya da adres; sayıda ölçü, konu,
   bölge, dönem, değer ve birim; maliyette ürün, etiket, bölge, dönem, değer ve birim; arama sonucunda adres.
   Grubun temsilcisi önce dış kaynaklı, sonra erişim ve içerik denetiminden geçen kayıttır. Örnek: FAOSTAT'ın
   TÜİK'ten aktardığı Türkiye üretim sayısı ile TÜİK portalındaki aynı sayı tek kayıttır.
3. **Kaynağa erişim (ağ):** robots.txt kapısı (`app/robots_gate.py`), TLS doğrulaması açık (`app/tls.py`), alan
   adı başına istekler arası 1,5 sn. "Robots izin vermedi" ve "erişilemedi" ayrı sayılır.
4. **İçerik uyumu:** Haber ve arama sonucu: başlığın (4+ harfli) sözcüklerinin en az %80'i sayfada. USDA CSV:
   aynı satırda değer ve dönem. FAOSTAT: toplu dosyada (`Production_Crops_Livestock_E_All_Data_(Normalized).zip`)
   aynı alan/ürün/öğe/yıl satırında aynı değer. PDF: değer belgede geçiyor (satır/etiket eşleşmesi editörde).
   Araştırma künyesi: bulgudaki sayılar belgede. TÜİK veri portalı dinamik sayfadır, ham tablo depoda yok:
   "denetlenemedi".

## 3. Sonuç (arşiv `a991267`, 9 Aralık 2026 09.22 TSİ, tam liste, örneklem değil)

Komut:
```
python -m app.target_progress audit --archive /tmp/r.duckdb --network --cache net_cache.json \
    --out net.json --records net_records.jsonl --markdown net.md
```
2973 adres (270 alan adı) denetlendi.

**Toplam aday 9114 | geçti 7049 | kaldı 2065**

İlk kalma nedeni (her kayıt bir kez, denetim sırasına göre):

| Neden | Kayıt |
|---|---|
| Köken: motor çıktısı | 799 |
| Mükerrer | 596 |
| Erişilemedi | 290 |
| robots.txt izin vermedi | 188 |
| İçerik denetlenemedi: TÜİK dinamik portal, ham tablo depoda yok | 163 |
| İçerik: başlık sayfada bulunamadı | 25 |
| İçerik: değer kaynakta bulunamadı | 3 |
| İçerik denetlenemedi: bulguda sayı yok | 1 |
| **Toplam kalan** | **2065** |

Denetim bazında (bir kayıt birden çok denetimde kalabilir): mükerrer 667; erişilemedi 308; robots izin vermedi 213;
TÜİK portalı denetlenemedi 569 (406'sı FAOSTAT'taki aynı sayının mükerreri olduğu için ilk nedeni mükerrerlik).

Tablo bazında (toplam / geçti): knowledge_entries 3529 / 2279; indicator_verifications 3 / 0 (TEPGE PDF'i, robots
izin vermedi); indicator_observations 2716 / 2143 (FAOSTAT toplu dosyası); cost_observations 2538 / 2484;
turkey_candidates 328 / 143.

İçerik uyumunda geçenlerin yöntemi: başlık sayfada 2549; CSV satırında dönem ve değer 2405; FAOSTAT toplu dosyasında
aynı değer 2143; değer PDF'te geçiyor 86; bulgudaki sayılar belgede 3.

**Hedefe etkisi:** Kalan 2065 kayıt 5.000 hedefine eklenmez. Geçen 7049 kayıt 5.000 hedefi için **üst sınırdır**,
kendiliğinden sayılmaz: geçenlerin 2549'u haber başlığıdır (haberin var olduğunu gösterir, kanıt değeri ayrı),
2405'i ABD maliyet tablosu satırıdır, 2143'ü FAOSTAT satırıdır (Türkiye dışı ülkeler dahil). Hangilerinin
"araştırma ve kanıt kaydı" sayılacağı editör kararıdır (aşağıda).

Erişim sonuçları 9 Aralık sabahının durumudur; "erişilemedi" geçici olabilir. Önbellek dosyası silinip komut
yeniden çalıştırılırsa yeniden denenir.

## 4. "~700 editör onaylı" tahmininin katı G3 ile yeniden hesabı

**Eski tahmin:** Kaynağı depoda yok (sohbetteki hız tahmini; yöntemi yazılmamış). Bu yüzden karşılaştırma değil,
yeni hesap yapıldı.

**Katı G3 kuralı (#204, `app/cause_evidence.assess`):** aynı ölçünün farklı kökenden en az iki bağımsız K1'i;
verinin kendi kökeni (Türkiye için TÜİK), öngörü ve haber sayılmaz; K2 ve K3 bağımsızlık eklemez.

**Ölçüm (arşiv `a991267`):**
- Çapraz doğrulamada eski kuralla "doğrulandı" 66 kayıt; hepsinin kökeni "TÜİK + USDA FAS (ataşe tahmini)".
  TÜİK verinin kendi kökeni olduğu için katı G3'te geriye tek K1 (USDA FAS) kalıyor: **katı G3 = 0**.
- #204'teki gerçek 10 neden grubunun hiçbiri G3 değil (#204 PR gövdesi).
- Bugün editör onaylı kayıt: **23** (`status_counts`, `a991267` ve `d23fe01`).
- Editör onaylı sayının geçmişi (`data` dalı, `target-progress.json`): 9 (8 Aralık 04.34 UTC) → 15 → 18 → 23
  (8 Aralık 14.05 UTC) → 23 (9 Aralık 05.14 UTC). Bir günlük geçmiş, hız çıkarmaya yetmez.
- B türü taslak: son 7 günde editör onaylı 7 (`TARGET_PROGRESS.md`).

**Yeni hesap (7 Ocak 2027'ye 29 gün):**

| Bileşen | Sayı | Dayanak |
|---|---|---|
| Bugün editör onaylı | 23 | arşiv |
| Katı G3'le doğrulanmış (editörün "doğrulandı" diye onaylayabileceği sayısal kayıt) | 0 | çapraz doğrulama 66 → 0 |
| Ölçülen taslak hızıyla (7/hafta × 29 gün) | 29 | haftalık taslak ölçümü |
| **K2 hariç tahmin** | **52** | 23 + 0 + 29 |
| #205'teki zirai don K2 adayları (editör tek tek/grup grup kabul ederse; doğrulanmış sayılmaz) | en çok 722 | #203/#205 |
| **K2 kabulleri sayılırsa üst sınır** | **774** | 52 + 722 |

Sonuç: Katı G3 ile ~700'e yalnız editörün #205'teki K2 adaylarını büyük ölçüde kabul etmesi ve bu kabullerin
"editör onaylı kayıt" sayılmasıyla yaklaşılır. K2 kabulleri sayılmazsa ölçülen hızla tahmin 52'dir. Sayı zorlanmadı.

## 5. Editör kararı gereken noktalar

1. **5.000 hedefinin kapsamı:** Denetimden geçen 7049 kaydın hangi türleri sayılsın? (haber başlığı 2549, ABD
   maliyet satırı 2405, FAOSTAT satırı 2143 — Türkiye dışı ülkeler dahil).
2. **A2 (300 hedefi) ile katı G3:** 66 "doğrulandı" kaydı (TÜİK + USDA FAS) katı G3'te 0 oluyor. Katı G3 A2
   hedefine de uygulanacak mı? USDA FAS ataşe tahmini "öngörü" sayılacak mı?
3. **700 hedefinde K2:** #205'te kabul edilen don K2 kayıtları "editör onaylı kayıt" sayılacak mı?
4. **TÜİK portal kayıtları (569):** Ham tablo depoda olmadığı için içerik denetlenemiyor. Editörün indirdiği
   dosyaların depoya (ya da SHA ile bir sürüme) konması gerekiyor mu?
5. **robots izin vermeyen kaynaklar (213):** TEPGE PDF'lerinin bir kısmı dahil; editör elle denetleyebilir.


## 6. İlkelerle güncellenen sayım (editör kararı, 9 Aralık 2026)

Editör beş sayım sorusunu ilkelere göre karara bağladı: hızdan önce doğruluk, bilgi miktarından önce bilgi
kalitesi, varsayımlardan önce bilimsel kanıt. Amaç Türkiye'deki tarım sorunlarını çözmek; kayıt sayısı değil.

| Karar | Uygulama |
|---|---|
| 1. 5.000 hedefi | Yalnız Türkiye kapsamlı, kaynağıyla doğrulanmış **sayısal** kayıt. Haber başlığı ve arama sonucu sayılmaz, **sinyal** olarak tutulur. ABD (USDA ERS) maliyet satırları ve Türkiye dışı FAOSTAT satırları **dünya karşılaştırması** olarak ayrı raporlanır (teknoloji/dünya katmanı için referans). İki sayı da yazılır. |
| 2. 300 hedefi | Katı G3 uygulanır. USDA FAS ataşe tahmini **öngörüdür**, ölçüm değildir, bağımsız doğrulama sayılmaz. |
| 3. 700 hedefi | Don K2 adayları toplu sayılmaz. Yalnız #205'te editörün ilk satırı `k2-kabul:` olan yorumla kabul ettikleri ayrı satırda gösterilir. |
| 4. TÜİK portalı (569) | Ham tablolar SHA-256 ile depoda sürümlenir (plan aşağıda). Şimdilik depodaki `config/official_tables.json` (aynı ham dosyaların SHA-256'sı ve satır atfıyla çıkarılmış gözlemler) ile karşılaştırılır. |
| 5. robots.txt izin vermeyenler (213) | robots aşılmaz. Kayıt "denetlenemedi" olur, Bilgi Eksiklikleri Atlası tohumuna yazılır; yol: resmî yol / elle indirme, TEPGE önce. |

**Kapsam kuralı (`turkey_scope`):** yalnız kayıtta yazılı alanlara bakılır: bölge alanı "Türkiye" ya da
"<il> (il)" ise Türkiye; bölge alanı başka bir ülke/kıta ise dünya; bölge alanı boş ya da "belirtilmedi" ise
"belirlenmedi". İki istisna, ikisi de kayıtta yazılı: USK (Ulusal Süt Konseyi, Türkiye ulusal kurumu) belgesi ve
etiketinde Türkiye bölge adı yazan maliyet satırı Türkiye sayılır. Araştırma künyesinde konum alanı
(Türkiye, Çukurova, Adana ...) okunur. DergiPark maliyet satırları ("makaledeki bölge") belirlenmedi kalır.

**Türkiye sorununa katkı (`problem_chain`):** sayılan kayıtlar dört zincire eşlenir:
iklim→verim→üretim maliyeti; hayvancılık→yem→bitkisel üretim→kârlılık; teknoloji→girdi tasarrufu→ekonomik
fizibilite; bilimsel kanıt→kök neden→uygulanabilir çözüm. Eşleme yalnız kayıtta yazılı ölçü, kalem ve türden
çıkarılır (verim/üretim/alan ve maliyet kalemleri → ilk zincir; yem kalemi, süt verimi → ikinci zincir;
araştırma künyesi → dördüncü zincir). Çıkarılamazsa "belirlenmedi". Bu bir etiketlemedir, nedensellik hükmü değildir.

### Sonuç (arşiv `a991267`, ağ önbelleği 9 Aralık 2026 sabahı; tam liste)

```
python -m app.target_progress audit --archive /tmp/r.duckdb --network --cache net_cache.json \
    --frost-decisions 205_bodies.jsonl --out net2.json --records net2_records.jsonl --markdown net2.md --gaps gaps.jsonl
```

Dört denetim: toplam aday 9114 | geçti 7212 | kaldı 1902. Artış (7049 → 7212), TÜİK portal kayıtlarının 163
tekil kaydının depodaki TÜİK tablo gözlemleriyle eşleşmesinden geliyor (kalan 406'sı FAOSTAT'taki aynı sayının
mükerreri). robots.txt izin vermeyen 213 kayıt artık "kaldı" değil, "denetlenemedi".

| Sayım sınıfı | Kayıt |
|---|---|
| **5.000 hedefi: sayılan (Türkiye, sayısal, kaynakla doğrulanmış)** | **857** |
| sinyal (haber başlığı 2276, arama sonucu 143) | 2419 |
| dünya karşılaştırması (USDA ABD maliyet 2405, FAOSTAT Türkiye dışı 1471) | 3876 |
| kapsam belirlenmedi (DergiPark maliyet satırları) | 60 |
| dört denetimi geçmeyen | 1902 |
| **Toplam** | **9114** |

Sayılan 857'nin dağılımı:
- FAOSTAT Türkiye satırları 457 (433 bitkisel ölçü + 24 süt verimi);
- TÜİK portalı (depodaki tablo gözlemiyle eşleşen, FAOSTAT ile mükerrer olmayan) 378;
- USK süt maliyeti belgesi 17;
- Adana (il) buğday maliyeti, Bloomberg HT haberi içindeki Adana Çiftçiler Birliği hesabı 2 (haber kaynağı;
  birincil belge değil, editör bakabilir);
- araştırma künyesi 3.

Türkiye sorununa katkı (sayılan 857):

| Zincir | Kayıt |
|---|---|
| iklim→verim→üretim maliyeti | 818 |
| hayvancılık→yem→bitkisel üretim→kârlılık | 36 |
| bilimsel kanıt→kök neden→uygulanabilir çözüm | 3 |
| teknoloji→girdi tasarrufu→ekonomik fizibilite | 0 |
| belirlenmedi | 0 |

Teknoloji zincirine hizmet eden sayılan kayıt yok. Bu, teknoloji katmanının eksikliğini gösteren bir bulgudur.

**300 hedefi (bağımsız doğrulama, katı G3): 0.** Çapraz doğrulamada eski kuralla "doğrulandı" 66 kaydın hepsi
"TÜİK + USDA FAS (ataşe tahmini)"; TÜİK verinin kendi kökeni, USDA FAS öngörü. Kalan bağımsız K1: 0.

**700 hedefi:** bugün editör onaylı 23. Don K2 editör kabulü (#205, ayrı satır): **0**. 9 Aralık 2026 saat
09.34 TSİ itibarıyla #205'te ilk satırı `k2-kabul:` ya da `k2-ret:` olan yorum yok.

### TÜİK ham tablolarını sürümlü tutma planı (karar 4)

- **Yer:** `datasets/official/tuik/` (mevcut `datasets/official/medas_il.csv.gz` yanında). Yeni veritabanı yok.
- **Manifest:** `config/official_tables.json` içindeki `files[]` zaten her tablo için `file`, `sha256`, `sheet`,
  `title`, `imported` tutuyor. Öneri: her dosyaya `repo_path` (depodaki kopya), `downloaded_at`, `downloaded_by`
  (editör) alanları eklenir; şema `config/schemas/official_tables.schema.json` ile güncellenir.
- **Doğrulama:** denetim komutu, depodaki kopyanın SHA-256'sını manifest ile karşılaştırır; uyuşmazsa içerik
  "denetlenemedi".
- **Boyut:** ham xls dosyaları küçük (editörün indirdiği 3 tablo); indirme yok, editör dosyaları PR ile ekler.
  İş akışlarına ve `data` dalına dokunulmaz.

### Bilgi Eksiklikleri Atlası tohumu (karar 5)

213 kayıt, 42 alan adı (`--gaps` çıktısı). En büyükleri: arastirma.tarimorman.gov.tr (TEPGE) 75 kayıt / 20 adres,
www.farmersweekly.co.nz 30, valenciafruits.com 15, www.hortgro.co.za 11, www.agronewscastillayleon.com 10,
www.tarimorman.gov.tr 10. "robots izin vermedi" iki farklı nedenden geliyor: robots.txt yerine HTML/engel sayfası
dönmesi ya da robots.txt'ye bağlantı kurulamaması (RFC 9309'a göre ikisi de yasak sayılır). Atlas alanları:
alan adı, kayıt, adres, robots nedeni, aranan bilgi, durum, izlenecek yol, öncelik (TEPGE/Bakanlık 1).


## 7. Güncelleme: birincil belge olmayan maliyet kayıtları ve onay hızı (9 Aralık 2026, 09.43 TSİ)

**Birincil belge değil:** Adana (il) buğday maliyeti 2 kayıt, Bloomberg HT haberinde aktarılan Adana Çiftçiler
Birliği hesabıdır. Kaydın kendi yöntem alanı: "birlik/oda hesabı, resmî değil (… Bloomberg HT haber aktarımı,
birliğin resmî sitesi doğrulanamadı)". Kalite ilkesine göre 5.000 sayımından çıkarıldı; ayrı sınıf:
**"birincil belge değil (haber aktarımı; sayılmaz)" = 2**.

| Sayım sınıfı | Kayıt |
|---|---|
| **5.000 hedefi: sayılan (Türkiye, sayısal, kaynakla doğrulanmış, birincil belge)** | **855** |
| sinyal (haber başlığı 2276, arama sonucu 143) | 2419 |
| dünya karşılaştırması (USDA ABD 2405, FAOSTAT Türkiye dışı 1471) | 3876 |
| kapsam belirlenmedi (DergiPark) | 60 |
| birincil belge değil (haber aktarımı) | 2 |
| dört denetimi geçmeyen | 1902 |
| **Toplam** | **9114** |

Sayılan 855: FAOSTAT Türkiye 457, TÜİK portalı 378, USK 17, araştırma künyesi 3.
Türkiye sorununa katkı (855): iklim→verim→üretim maliyeti 816; hayvancılık→yem→bitkisel üretim→kârlılık 36;
bilimsel kanıt→kök neden→uygulanabilir çözüm 3; teknoloji→girdi tasarrufu→ekonomik fizibilite 0.

**Onay hızı (haftalık/hedef raporuna eklendi; `editor_approval_pace`):**
- Ana sayı 700 tanımıyla aynıdır: origin = editor bilgi kayıtları + örneklem denetiminde karşılaştırma 'doğru'.
  Aynı eksik için editor_correction ve recommendation_outcome varsa tek sayılır.
- Ayrı satırlar (eklenmez): örneklem denetiminde bilgi kaydı 'doğru' (künye doğruluğu) 14; #170 editör kararları
  (A1 incelemesi) 15; don K2 #205 k2-kabul 0.
- Gerçek çıktı (arşiv `a991267`, bugün 2026-12-09):

```
**Onay hızı (700 hedefi, 2027-01-07):** bu hafta editörün onayladığı kayıt sayısı (son 7 gün, 700 tanımı, tekil): 15
- ayrı satırlar (tüm zamanlar, ana sayıya eklenmez): örneklem denetimi: bilgi kaydı 'doğru' (künye doğruluğu; sayılmaz) 14, #170 editör kararları (A1 incelemesi; sayılmaz) 15
- bugün editör onaylı: 23; kalan: 677; kalan gün: 29; gereken haftalık hız: 163.4; ölçülen haftalık hız: —
- veri yalnız 4 günü kapsıyor (ilk kayıt 2026-12-06); haftalık hız ölçülmedi; son 7 gün sayısı 15, gereken 163.4
- don K2 editör kabulü (#205, ayrı satır, 700'e eklenmez): 0
```

- Not: hedef raporundaki "editör onaylı 23" ile tekil 15 arasındaki fark, aynı eksik için iki tür kaydın
  (editor_correction + recommendation_outcome) ve bir "draft-" kopyasının ayrı sayılmasından gelir. Tekilleştirme
  kuralı madde 6'da ayrıca yazılacak; burada stok olarak raporun 23'ü kullanıldı.
- Veri yalnız 4 günü kapsıyor; haftalık hız için ölçüm yok. Son 7 gündeki 15 onay, gereken 163,4/hafta'nın çok
  altında; bu bir erken uyarı işaretidir ama 7 günlük ölçüm değildir.


## 8. Editör kararlarının uygulanması (9 Aralık 2026, 5 karar; `ai/grok/olcum-madde10-takip`)

Aynı arşiv (`a991267`) ve aynı ağ önbelleği; bu çalışmada ağa çıkılmadı (2973 adresin 2973'ü önbellekte). Kod, #209 sonrası `main` üzerinde.

### 8.1 DergiPark maliyet satırları 5.000 hedefine sayılır

Karar: kaynağı belli, hakemli makaleden gelen, sayısal, Türkiye kapsamlı. Haber başlıkları sinyaldir, sayılmaz. USDA ABD maliyet ve Türkiye dışı FAOSTAT satırları "dünya karşılaştırması"dır, sayılmaz, ayrı raporlanır. DergiPark satırları dökümde ayrı satır olarak görünür kalır.

| Sayım sınıfı | Kayıt |
|---|---|
| **5.000 hedefi: sayılan** | **915** (855 + DergiPark 60) |
| sinyal (haber başlığı 2276, arama sonucu 143) | 2419 |
| dünya karşılaştırması (USDA ABD 2405, FAOSTAT Türkiye dışı 1471) | 3876 |
| kapsam belirlenmedi | 0 |
| birincil belge değil (haber aktarımı) | 2 |
| dört denetimi geçmeyen | 1902 |
| **Toplam** | **9114** |

Sayılan 915, kaynak grubuna göre: FAOSTAT Türkiye 457, TÜİK portalı 378, **DergiPark 60**, USK 17, araştırma künyesi 3.
Türkiye sorununa katkı: iklim→verim→üretim maliyeti 841, hayvancılık→yem→bitkisel üretim→kârlılık 36, bilimsel kanıt→kök neden→uygulanabilir çözüm 3, teknoloji→girdi tasarrufu→ekonomik fizibilite 0, belirlenmedi 35 (DergiPark satırlarından kalemi yazılı olmayan 35'i; etiketlerinden zincir çıkarılamadı, tahmin edilmedi).
Sayılanlar hâlâ yalnız "kaynakta var ve eşleşiyor" demektir; hepsi bağımsız doğrulanmış sayılmaz.

### 8.2 300 bağımsız doğrulama ve katı G3: analiz (editör onayı bekliyor)

Katı G3 kuralı **değişmedi** (kodda `strict_g3` aynı; bunu bir test de denetler). Aşağıdakiler yalnız öneridir.

66 kaydın hepsi katı G3'te aynı yerde takılıyor; koşullar:

| Koşul | Takılan kayıt |
|---|---|
| K-a: verinin kendi kökeni (TÜİK) bağımsız K1 sayılmaz | 66 |
| K-b: öngörü (USDA FAS ataşe tahmini) K1 sayılmaz (9 Aralık editör kararı; #204'teki `assess` USDA'yı adıyla anmaz) | 66 |
| K-c: aynı kökenin yeniden yayımı (FAO'daki Türkiye değeri TÜİK'ten gelir) K3'tür | 36 |
| K-d: farklı kökenden iki bağımsız K1 yok | 66 |

Yol bazında: TÜİK + USDA 30 (K-a, K-b); FAO + TÜİK + USDA 23 (K-a, K-b, K-c); FAO + USDA 13 (K-a, K-b, K-c).
K-a ve K-b'den yalnız biri gevşetilirse sonuç yine 0 (geriye tek K1 kalır); ikisi birlikte gevşetilirse 66.
Yani sorun bir eşik ayarı değil, yapısal: Türkiye ulusal üretim istatistiği için TÜİK'ten bağımsız, ölçüm niteliğinde ikinci bir kaynak yok; ikinci kaynak her seferinde tahmin (USDA) ya da aktarım (FAO).

**Öneri A: "bağımsız tahminle tutarlı" etiketi (G3'ten ayrı):** mevcut A2 kuralı (`config/cross_verify.json`: farklı köken, tolerans içinde) korunur, ama sonuç "bağımsız doğrulama" değil "ulusal resmî istatistik + bağımsız tahminle tutarlı" etiketiyle ayrı bir satırda sayılır. G3 sayısı 0 kalır. Sonuç: **66**. Korunan kanıt standardı: iki ayrı kurum, farklı kökenler, değerler tolerans içinde. Korunmayan: ikinci kaynağın ölçüm olması.

**Öneri B: A + sıkılaştırma:** yalnız tamamlanmış dönem (hasat yılı bu yıldan önce; ikinci kaynak revize edebilir) ve sapma, tahmin kurumuna tanınan gevşek tolerans yerine deponun genel toleransı (%1) içinde. Sonuç: **15** (yol bazında 3 + 6 + 6). Korunan standart: A'nın hepsi, artı tahminin revize edilmemiş olması ve değerlerin neredeyse aynı olması.

**Durum: editör onayı bekliyor.** Hiçbiri uygulanmadı; seçim, karar ve sentez en sona bırakıldı. Sayım komutu: `python -m app.target_progress audit` çıktısındaki "Katı G3 analizi" bölümü.

### 8.3 700 editör onaylı kayıt: tekilleştirme

`status_counts` "editör onaylı" artık aynı eksik için tek sayar: `editor_correction` ile `recommendation_outcome` kaydı ve `draft-` kopyası aynı onaydır (`approval_key`). **23 → 15** (gerçek ölçüm, arşiv `a991267`). Önceki iki sayı arasındaki fark (23 ve 15) bu mükerrerlikti. Hız raporu (`editor_approval_pace`) zaten tekildi; artık iki sayı aynı. #205'te editörün kendi kabulleri (`k2-kabul`) ayrı satırda: şu an **0**; toplu sayılmaz.
Etki: 700 tahmininin bugünkü payı 15; kalan 685, gereken hız haftada 165,3; ölçülen hız ilk veri 6 Aralık olduğu için henüz yok.

### 8.4 TÜİK ham tabloları

`datasets/official/tuik/manifest.json` (3 tablo: TD 6.1_2, 6.1_3, 6.1_4): dosya adı, SHA-256, kaynak adresi, indirme tarihi, depo yolu; şema `config/schemas/tuik_raw_manifest.schema.json`. SHA-256'lar `config/official_tables.json` ile aynıdır (test denetler).
**Ham `.xls` dosyaları bu PR'da yok:** bu kutuda ve editörün bilgisayarında dosya adıyla aradığım klasörlerde (İndirilenler, Masaüstü, Belgeler) bulunamadı. Editör ekler: `python -m app.official_tables add-raw <3 xls>` (SHA-256 manifestte yoksa reddeder; uyuşuyorsa kopyalar). Denetim: `python -m app.official_tables verify-raw` (şu an: 3 dosya "ham dosya depoda yok"; geçti sayılmaz). Dosyalar küçük, kamu verisi, portalın robots.txt'sinde genel kural `Allow: /`.

### 8.5 TÜİK ham tabloları eklendi (9 Aralık 2026, "İNDİR EKLE")

Önce robots.txt okundu: `User-agent: *` için `Allow: /`; listelenen adlı botlar için de aynı kural. Dürüst kullanıcı aracısı (`AgroEngine-research/1.0`) kullanıldı; bağlantı bir kez koptu, bekleyip yeniden denendi. Tablo listesi `/api/tr/data/statistical-themes` üzerinden alındı (bu uç `X-Requested-With: XMLHttpRequest` başlığıyla yanıt veriyor).

| Tablo | Depodaki dosya | Boyut | SHA-256 | Sonuç |
|---|---|---|---|---|
| TD 6.1_2 | Tahıllar_ve_Diğer_Bitkisel_Ürünlerin_Alan_ve_Üretim_Miktarları__Seçilmiş_Ürünlerde_.xls | 44.544 bayt | 400209e6716b… | config ile aynı, **doğrulandı** |
| TD 6.1_3 | Sebzelerin_Üretim_Miktarları__Seçilmiş_Ürünlerde_.xls | 39.936 bayt | 8cd154b1db4e… | config ile aynı, **doğrulandı** |
| TD 6.1_4 | Meyveler__İçecek_ve_Baharat_Bitkilerin_Üretim_Miktarları__seçilmiş_ürünlerde_.xls | 40.448 bayt | 3b96034cbae2… | config ile aynı, **doğrulandı** |

Dosyalar depodaki ayrıştırıcıyla okundu: 300, 125 ve 144 gözlem; `config/official_tables.json` içindeki gözlemlerle birebir aynı. Yeni sürüm yok. Mustafa'nın bilgisayarına dokunulmadı.
